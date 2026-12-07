# Kafejnīca „Pupiņa”: pasūtījumu lietotne

Vienkārša tīmekļa lietotne kafejnīcai. Klients pārlūkā redz ēdienkarti, izvēlas ēdienus un nosūta pasūtījumu, bet pēc pasūtījuma numura var pārbaudīt, vai tas ir gatavs. Barista maina pasūtījuma statusu, izmantojot REST API.

Lietotnei ir trīs slāņi:

- **Saskarne:** HTML, CSS un parasts JavaScript (`fetch`).
- **Serveris:** Python un Flask.
- **Datu bāze:** SQLite.

Pilnas prasības ir failā [prasibas.md](prasibas.md).

## Uzstādīšana

Vajadzīgs **Python 3.10 vai jaunāks**. Vienīgā ārējā bibliotēka ir Flask.

Projekta mapē izveido virtuālo vidi un instalē Flask. Tas jādara tikai vienreiz.

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

**Windows (PowerShell):**
```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Vide ir aktivizēta, ja komandrindas sākumā redzams `(.venv)`. Katrā jaunā termināļa logā vide atkal jāaktivizē ar `activate` komandu.

## Palaišana

```bash
python app.py
```

Pēc tam pārlūkā atver **http://127.0.0.1:5000**. Serveri aptur ar `Ctrl+C`.

Pirmajā palaišanā blakus `app.py` automātiski tiek izveidots datu bāzes fails `kafejnica.db`. Tajā ir sākuma dati: 8 ēdieni un 5 pasūtījumi. Ja vēlies sākt no jauna, aptur serveri un izdzēs `kafejnica.db`. Nākamajā palaišanā fails tiks izveidots no jauna.

> **macOS: kļūda 403 „Access to 127.0.0.1 was denied”.** Portu 5000 aizņem macOS AirPlay Receiver. Izslēdz to: **System Settings → General → AirDrop & Handoff → AirPlay Receiver** un pārlādē lapu.

## Testi

```bash
python testi.py          # visi 26 testi
python testi.py db       # datu bāzes shēma (7)
python testi.py sql      # SQL vaicājumi (3)
python testi.py api      # REST API (13)
python testi.py ui       # saskarnes faili (3)
```

Testi katram testam izveido atsevišķu pagaidu datu bāzi, tāpēc `kafejnica.db` netiek mainīts.

SQL vaicājumu var izpildīt ar sākuma datiem un redzēt rezultātu tabulā:

```bash
python palaist_sql.py vaicajumi/v1.sql
python palaist_sql.py "SELECT * FROM edieni"
```

## Failu struktūra

```
mi-pd5-kafejnica/
├── app.py               serveris: REST API un lapas atdošana (Flask)
├── shema.sql            datu bāzes tabulas un ierobežojumi
├── sakuma_dati.sql      sākuma dati: 8 ēdieni, 5 pasūtījumi, 10 rindas
├── vaicajumi/
│   ├── v1.sql           pieejamie ēdieni pēc kategorijas un cenas
│   ├── v2.sql           katra pasūtījuma kopsumma
│   └── v3.sql           trīs visvairāk pārdotie ēdieni
├── static/
│   ├── index.html       lapas saturs: ēdienkarte, pasūtījuma forma, statusa pārbaude
│   ├── style.css        lapas izskats (arī telefonam)
│   └── app.js           lapas loģika: sazinās ar API un atjauno lapu
├── testi.py             automātiskie testi
├── palaist_sql.py       palīgrīks SQL vaicājumu izpildei
├── prasibas.md          lietotnes prasības un precizējumi
├── requirements.txt     ārējās bibliotēkas (Flask)
├── AGENTS.md            norādījumi MI aģentam
└── kafejnica.db         datu bāze (izveidojas automātiski, nav Git)
```

## REST API

Visi pieprasījumi un atbildes ir JSON formātā. Naudas summas ir **centos**, piemēram, 320 nozīmē 3,20 €. Kļūdas gadījumā atbilde ir `{"kluda": "<paskaidrojums>"}`.

| Metode | Adrese | Ko dara | Pieprasījuma saturs | Atbilde |
|---|---|---|---|---|
| `GET` | `/api/edieni` | Ēdienkarte: tikai pieejamie ēdieni, sakārtoti pēc kategorijas un cenas | – | `200`: `[{"id", "nosaukums", "kategorija", "cena_centi"}, …]` |
| `POST` | `/api/pasutijumi` | Izveido pasūtījumu | `{"klients": "Marta", "rindas": [{"ediena_id": 2, "daudzums": 2}]}` | `201`: `{"id", "klients", "statuss", "kopsumma_centi"}`<br>`400`: nederīgi dati |
| `GET` | `/api/pasutijumi/<id>` | Viens pasūtījums ar rindām | – | `200`: `{"id", "klients", "statuss", "izveidots", "rindas", "kopsumma_centi"}`<br>`404`: nav atrasts |
| `PATCH` | `/api/pasutijumi/<id>` | Maina statusu par vienu soli uz priekšu | `{"statuss": "gatavo"}` | `200`: pasūtījums (kā `GET`)<br>`400`: neatļauta maiņa<br>`404`: nav atrasts |

**Svarīgākie noteikumi:**

- **Statusi:** `jauns → gatavo → gatavs → izsniegts`. Statusu var mainīt tikai uz nākamo. Atpakaļ vai ar pārlēcienu nevar.
- **Pasūtījuma pārbaudes:**
  - vārds nedrīkst būt tukšs un drīkst būt līdz 40 rakstzīmēm;
  - pasūtījumā jābūt vismaz vienai rindai;
  - daudzums ir vesels skaitlis no 1 līdz 10;
  - ēdienam jāeksistē un jābūt pieejamam.
- **Vienādi ēdieni:** ja viens ēdiens norādīts vairākās rindās, tās apvieno un daudzumus saskaita. Kopējais daudzums nedrīkst pārsniegt 10.
- **Kļūda neko nesaglabā:** ja kaut viena rinda ir kļūdaina, netiek saglabāts nekas.
- **Cena:** katrai pasūtījuma rindai saglabā ēdiena cenu pasūtīšanas brīdī.

**Piemērs: statusa maiņa ar `curl`:**
```bash
curl -X PATCH http://127.0.0.1:5000/api/pasutijumi/5 \
     -H "Content-Type: application/json" \
     -d '{"statuss": "gatavo"}'
```

Lapa ir atrodama adresē `/`, un tā izmanto failus `/style.css` un `/app.js`.
