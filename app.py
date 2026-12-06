"""Kafejnīcas „Pupiņa” serveris: lapa un REST API.

Palaišana: python3 app.py, pēc tam pārlūkā http://127.0.0.1:5000
"""
import sqlite3
from pathlib import Path

from flask import Flask, g, jsonify, request, send_from_directory

# Mape, kurā atrodas šis fails. Pārējos failus meklē blakus tam,
# lai serveris strādātu neatkarīgi no tā, no kuras mapes to palaiž.
MAPE = Path(__file__).resolve().parent
STATIC = MAPE / "static"

# Statusu secība. P1: statusu drīkst mainīt tikai uz nākamo šajā sarakstā.
STATUSI = ["jauns", "gatavo", "gatavs", "izsniegts"]

app = Flask(__name__, static_folder=None)
app.config["KAFEJNICA_DB"] = "kafejnica.db"
app.json.ensure_ascii = False  # garumzīmes JSON atbildēs rāda kā burtus, nevis \u kodus


# ---------- Datu bāze ----------

def izveidot_db(cels):
    """Izveido jaunu datu bāzi no shema.sql un sakuma_dati.sql."""
    db = sqlite3.connect(cels)
    try:
        db.execute("PRAGMA foreign_keys = ON")
        db.executescript((MAPE / "shema.sql").read_text(encoding="utf-8"))
        db.executescript((MAPE / "sakuma_dati.sql").read_text(encoding="utf-8"))
        db.close()
    except Exception:
        # Ja kaut kas neizdevās, izdzēš pusgatavo failu, lai nākamreiz mēģinātu no jauna.
        db.close()
        Path(cels).unlink(missing_ok=True)
        raise


def savienojums():
    """Atgriež savienojumu ar datu bāzi (vienu katram pieprasījumam)."""
    if "db" not in g:
        # Ceļu nolasa katru reizi no jauna, jo testi to maina.
        cels = Path(app.config.get("KAFEJNICA_DB", "kafejnica.db"))
        if not cels.is_absolute():
            cels = MAPE / cels
        # Pārbauda PIRMS connect, jo connect pats izveidotu tukšu failu.
        if not cels.exists():
            izveidot_db(cels)
        g.db = sqlite3.connect(cels)
        g.db.execute("PRAGMA foreign_keys = ON")
        g.db.row_factory = sqlite3.Row  # kolonnas var nolasīt pēc nosaukuma
    return g.db


@app.teardown_appcontext
def aizvert_savienojumu(_kluda):
    """Pēc katra pieprasījuma aizver savienojumu ar datu bāzi."""
    db = g.pop("db", None)
    if db is not None:
        db.close()


# ---------- Palīgfunkcijas ----------

def kluda(teksts, kods):
    """Kļūdas atbilde formātā {"kluda": "..."} ar norādīto statusa kodu."""
    return jsonify({"kluda": teksts}), kods


def ir_vesels_skaitlis(vertiba):
    """True, ja vērtība ir vesels skaitlis (2.5 un true/false neder)."""
    return isinstance(vertiba, int) and not isinstance(vertiba, bool)


def nolasit_pasutijumu(db, pasutijuma_id):
    """Nolasa pasūtījumu ar rindām un kopsummu. Ja tāda nav, atgriež None."""
    p = db.execute(
        "SELECT id, klients, statuss, izveidots FROM pasutijumi WHERE id = ?",
        (pasutijuma_id,),
    ).fetchone()
    if p is None:
        return None
    rindas = db.execute(
        "SELECT e.nosaukums, r.daudzums, r.cena_centi "
        "FROM pasutijuma_rindas AS r JOIN edieni AS e ON e.id = r.ediena_id "
        "WHERE r.pasutijuma_id = ? ORDER BY r.id",
        (pasutijuma_id,),
    ).fetchall()
    rindas = [dict(r) for r in rindas]
    return {
        "id": p["id"],
        "klients": p["klients"],
        "statuss": p["statuss"],
        "izveidots": p["izveidots"],
        "rindas": rindas,
        "kopsumma_centi": sum(r["daudzums"] * r["cena_centi"] for r in rindas),
    }


def parbaudit_pasutijumu(dati, db):
    """Pārbauda POST datus.

    Atgriež (kļūdas_teksts, None), ja kaut kas nav kārtībā,
    vai (None, (klients, rindas)), kur rindas ir saraksts ar
    (ediena_id, daudzums, cena_centi) – jau apvienotas (P2).
    """
    if not isinstance(dati, dict):
        return "Pieprasījumam jābūt JSON objektam", None

    klients = dati.get("klients")
    if not isinstance(klients, str) or not klients.strip():
        return "Ievadi vārdu", None
    klients = klients.strip()
    if len(klients) > 40:
        return "Vārds nedrīkst būt garāks par 40 rakstzīmēm", None

    rindas = dati.get("rindas")
    if not isinstance(rindas, list) or len(rindas) == 0:
        return "Izvēlies vismaz vienu ēdienu", None

    # P2: vienādus ēdienus apvieno, saskaitot daudzumus.
    daudzumi = {}  # ediena_id -> kopējais daudzums
    for rinda in rindas:
        if not isinstance(rinda, dict):
            return "Nepareiza pasūtījuma rinda", None
        ediena_id = rinda.get("ediena_id")
        daudzums = rinda.get("daudzums")
        if not ir_vesels_skaitlis(ediena_id):
            return "Nepareizs ēdiena numurs", None
        if not ir_vesels_skaitlis(daudzums) or not 1 <= daudzums <= 10:
            return "Daudzumam jābūt veselam skaitlim no 1 līdz 10", None
        daudzumi[ediena_id] = daudzumi.get(ediena_id, 0) + daudzums

    gatavas_rindas = []
    for ediena_id, daudzums in daudzumi.items():
        if daudzums > 10:
            return "Kopējais daudzums vienam ēdienam nedrīkst pārsniegt 10", None
        ediens = db.execute(
            "SELECT nosaukums, cena_centi, pieejams FROM edieni WHERE id = ?",
            (ediena_id,),
        ).fetchone()
        if ediens is None:
            return f"Ēdiens Nr. {ediena_id} neeksistē", None
        if ediens["pieejams"] != 1:  # P3
            return f"Ēdiens „{ediens['nosaukums']}” šobrīd nav pieejams", None
        # Saglabā ēdiena PAŠREIZĒJO cenu.
        gatavas_rindas.append((ediena_id, daudzums, ediens["cena_centi"]))

    return None, (klients, gatavas_rindas)


# ---------- Lapa (statiskie faili) ----------

@app.get("/")
def sakums():
    return send_from_directory(STATIC, "index.html")


@app.get("/style.css")
def stils():
    return send_from_directory(STATIC, "style.css")


@app.get("/app.js")
def skripts():
    return send_from_directory(STATIC, "app.js")


# ---------- REST API ----------

@app.get("/api/edieni")
def edienkarte():
    """Ēdienkarte: tikai pieejamie ēdieni (P3), pēc kategorijas un cenas."""
    db = savienojums()
    edieni = db.execute(
        "SELECT id, nosaukums, kategorija, cena_centi FROM edieni "
        "WHERE pieejams = 1 ORDER BY kategorija, cena_centi"
    ).fetchall()
    return jsonify([dict(e) for e in edieni]), 200


@app.post("/api/pasutijumi")
def izveidot_pasutijumu():
    """Izveido jaunu pasūtījumu."""
    db = savienojums()
    teksts, rezultats = parbaudit_pasutijumu(request.get_json(silent=True), db)
    if teksts:
        return kluda(teksts, 400)  # P4: nekas vēl nav ierakstīts
    klients, rindas = rezultats

    # P4: pasūtījumu un rindas ieraksta vienā transakcijā.
    # Ja kaut kas neizdodas, "with db" atceļ visus ierakstus.
    with db:
        kursors = db.execute("INSERT INTO pasutijumi (klients) VALUES (?)", (klients,))
        pasutijuma_id = kursors.lastrowid
        db.executemany(
            "INSERT INTO pasutijuma_rindas (pasutijuma_id, ediena_id, daudzums, cena_centi) "
            "VALUES (?, ?, ?, ?)",
            [(pasutijuma_id, eid, daudz, cena) for eid, daudz, cena in rindas],
        )

    return jsonify({
        "id": pasutijuma_id,
        "klients": klients,
        "statuss": "jauns",
        "kopsumma_centi": sum(daudz * cena for _, daudz, cena in rindas),
    }), 201


@app.get("/api/pasutijumi/<int:pasutijuma_id>")
def paradit_pasutijumu(pasutijuma_id):
    """Parāda vienu pasūtījumu."""
    pasutijums = nolasit_pasutijumu(savienojums(), pasutijuma_id)
    if pasutijums is None:
        return kluda("Pasūtījums nav atrasts", 404)
    return jsonify(pasutijums), 200


@app.patch("/api/pasutijumi/<int:pasutijuma_id>")
def mainit_statusu(pasutijuma_id):
    """Maina pasūtījuma statusu (P1: tikai par vienu soli uz priekšu)."""
    dati = request.get_json(silent=True)
    jauns = dati.get("statuss") if isinstance(dati, dict) else None
    if jauns not in STATUSI:
        return kluda(f"Statusam jābūt vienam no: {', '.join(STATUSI)}", 400)

    db = savienojums()
    pasutijums = nolasit_pasutijumu(db, pasutijuma_id)
    if pasutijums is None:
        return kluda("Pasūtījums nav atrasts", 404)

    pasreizejais = pasutijums["statuss"]
    vieta = STATUSI.index(pasreizejais)
    if vieta == len(STATUSI) - 1:
        return kluda(f"Pasūtījums jau ir „{pasreizejais}”, statusu vairs nevar mainīt", 400)
    nakamais = STATUSI[vieta + 1]
    if jauns != nakamais:
        return kluda(f"Statusu „{pasreizejais}” var mainīt tikai uz „{nakamais}”", 400)

    with db:
        db.execute("UPDATE pasutijumi SET statuss = ? WHERE id = ?", (jauns, pasutijuma_id))
    return jsonify(nolasit_pasutijumu(db, pasutijuma_id)), 200


# ---------- Kļūdas ----------

@app.errorhandler(404)
def nav_atrasts(_kluda):
    return kluda("Šāda adrese neeksistē", 404)


@app.errorhandler(405)
def nav_atlauts(_kluda):
    return kluda("Šai adresei šāda metode nav atļauta", 405)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
