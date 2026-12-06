// Kafejnīcas „Pupiņa” lapas loģika: ielādē ēdienkarti, sūta pasūtījumu, pārbauda statusu.
// Tikai parasts JavaScript un fetch, bez bibliotēkām.

// Kategoriju virsraksti lapā
const KATEGORIJU_NOSAUKUMI = {
  "deserts": "Deserti",
  "dzēriens": "Dzērieni",
  "ēdiens": "Ēdieni",
};

// Ēdienu cenas pēc id, lai varētu pārrēķināt kopsummu
const cenas = {};

// Lapas elementi
const edienkarte = document.getElementById("edienkarte");
const forma = document.getElementById("pasutijuma-forma");
const klientaLauks = document.getElementById("klients");
const kopaTeksts = document.getElementById("kopa");
const pasutijumaZina = document.getElementById("pasutijuma-zina");
const statusaForma = document.getElementById("statusa-forma");
const numuraLauks = document.getElementById("pasutijuma-nr");
const statusaRezultats = document.getElementById("statusa-rezultats");

// Pārvērš centus tekstā formātā "12,34 €"
function eiro(centi) {
  return (centi / 100).toFixed(2).replace(".", ",") + " €";
}

// Izveido HTML elementu ar tekstu. Teksts tiek ievietots kā teksts, nevis HTML,
// tāpēc lietotāja ievadītais vārds nevar „salauzt” lapu.
function elements(tags, teksts, klase) {
  const el = document.createElement(tags);
  if (teksts !== undefined) el.textContent = teksts;
  if (klase) el.className = klase;
  return el;
}

// Parāda paziņojumu: veids "labi" (zaļš) vai "kluda" (sarkans)
function paradiZinu(vieta, teksts, veids) {
  vieta.textContent = teksts;
  vieta.className = "zina " + veids;
}

// Nosūta pieprasījumu serverim un atgriež {ok, statuss, dati}
async function pieprasit(url, iestatijumi) {
  const atbilde = await fetch(url, iestatijumi);
  let dati = null;
  try {
    dati = await atbilde.json();
  } catch (e) {
    dati = null; // atbilde nebija JSON
  }
  return { ok: atbilde.ok, statuss: atbilde.status, dati: dati };
}

// ---------- Ēdienkarte ----------

async function ieladetEdienkarti() {
  try {
    const { ok, dati } = await pieprasit("/api/edieni");
    if (!ok) throw new Error("serveris atbildēja ar kļūdu");
    zimetEdienkarti(dati);
  } catch (e) {
    const p = edienkarte.querySelector(".info");
    paradiZinu(p, "Neizdevās ielādēt ēdienkarti. Mēģini pārlādēt lapu.", "kluda");
  }
}

// Sagrupē ēdienus pa kategorijām un katram izveido rindu ar daudzuma lauku
function zimetEdienkarti(edieni) {
  edienkarte.querySelector(".info").remove();

  // Serveris jau atdod sakārtotu sarakstu, tāpēc grupas paliek tajā pašā secībā
  const grupas = {};
  for (const e of edieni) {
    if (!grupas[e.kategorija]) grupas[e.kategorija] = [];
    grupas[e.kategorija].push(e);
  }

  for (const kategorija in grupas) {
    edienkarte.appendChild(elements("h3", KATEGORIJU_NOSAUKUMI[kategorija] || kategorija));

    for (const e of grupas[kategorija]) {
      cenas[e.id] = e.cena_centi;

      const rinda = elements("div", undefined, "ediens");
      const nosaukums = elements("label", e.nosaukums);
      nosaukums.htmlFor = "daudzums-" + e.id;
      const cena = elements("span", eiro(e.cena_centi), "cena");

      const lauks = document.createElement("input");
      lauks.type = "number";
      lauks.id = "daudzums-" + e.id;
      lauks.min = 0;
      lauks.max = 10;
      lauks.step = 1;
      lauks.value = 0;
      lauks.dataset.edienaId = e.id;
      lauks.setAttribute("aria-label", "Daudzums: " + e.nosaukums);
      lauks.addEventListener("input", atjaunotKopsummu);

      rinda.append(nosaukums, cena, lauks);
      edienkarte.appendChild(rinda);
    }
  }
}

// ---------- Pasūtījums ----------

// Visi daudzuma lauki ēdienkartē
function daudzumaLauki() {
  return edienkarte.querySelectorAll("input[data-ediena-id]");
}

// Pārrēķina „Kopā: … €”, ņemot vērā tikai derīgus daudzumus
function atjaunotKopsummu() {
  let summa = 0;
  for (const lauks of daudzumaLauki()) {
    const d = Number(lauks.value);
    if (Number.isInteger(d) && d > 0 && d <= 10) {
      summa += d * cenas[lauks.dataset.edienaId];
    }
  }
  kopaTeksts.textContent = "Kopā: " + eiro(summa);
}

// Savāc rindas ar daudzumu > 0. Ja kāds daudzums nav derīgs, atgriež null.
function savaktRindas() {
  const rindas = [];
  for (const lauks of daudzumaLauki()) {
    const teksts = lauks.value.trim();
    const d = teksts === "" ? 0 : Number(teksts);
    if (!Number.isInteger(d) || d < 0 || d > 10) {
      lauks.focus();
      return null;
    }
    if (d > 0) {
      rindas.push({ ediena_id: Number(lauks.dataset.edienaId), daudzums: d });
    }
  }
  return rindas;
}

// Atgriež formu sākuma stāvoklī
function notiritFormu() {
  klientaLauks.value = "";
  for (const lauks of daudzumaLauki()) lauks.value = 0;
  atjaunotKopsummu();
}

forma.addEventListener("submit", async function (notikums) {
  notikums.preventDefault(); // neļauj pārlūkam pārlādēt lapu

  // Pārbaudes lapā, pirms sūtīt serverim
  const klients = klientaLauks.value.trim();
  if (klients === "") {
    paradiZinu(pasutijumaZina, "Ievadi savu vārdu.", "kluda");
    klientaLauks.focus();
    return;
  }
  const rindas = savaktRindas();
  if (rindas === null) {
    paradiZinu(pasutijumaZina, "Daudzumam jābūt veselam skaitlim no 0 līdz 10.", "kluda");
    return;
  }
  if (rindas.length === 0) {
    paradiZinu(pasutijumaZina, "Izvēlies vismaz vienu ēdienu.", "kluda");
    return;
  }

  const poga = forma.querySelector("button");
  poga.disabled = true; // lai nejauši nenosūta divreiz
  try {
    const { ok, dati } = await pieprasit("/api/pasutijumi", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ klients: klients, rindas: rindas }),
    });
    if (ok) {
      paradiZinu(pasutijumaZina,
        "Pasūtījums Nr. " + dati.id + " pieņemts. Kopā " + eiro(dati.kopsumma_centi) + ".",
        "labi");
      notiritFormu();
    } else {
      // Rāda servera kļūdas tekstu
      paradiZinu(pasutijumaZina, (dati && dati.kluda) || "Pasūtījumu neizdevās nosūtīt.", "kluda");
    }
  } catch (e) {
    paradiZinu(pasutijumaZina, "Neizdevās sazināties ar serveri.", "kluda");
  } finally {
    poga.disabled = false;
  }
});

// ---------- Statusa pārbaude ----------

statusaForma.addEventListener("submit", async function (notikums) {
  notikums.preventDefault();
  statusaRezultats.replaceChildren();

  const nr = Number(numuraLauks.value);
  if (!Number.isInteger(nr) || nr < 1) {
    statusaRezultats.appendChild(elements("p", "Ievadi pasūtījuma numuru.", "kluda"));
    return;
  }

  try {
    const { ok, statuss, dati } = await pieprasit("/api/pasutijumi/" + nr);
    if (statuss === 404) {
      statusaRezultats.appendChild(elements("p", "Pasūtījums nav atrasts", "kluda"));
    } else if (!ok) {
      statusaRezultats.appendChild(
        elements("p", (dati && dati.kluda) || "Neizdevās pārbaudīt pasūtījumu.", "kluda"));
    } else {
      zimetPasutijumu(dati);
    }
  } catch (e) {
    statusaRezultats.appendChild(elements("p", "Neizdevās sazināties ar serveri.", "kluda"));
  }
});

// Parāda pasūtījuma statusu un rindas tabulā
function zimetPasutijumu(p) {
  const virsraksts = elements("p");
  virsraksts.append("Pasūtījums Nr. " + p.id + " (" + p.klients + "): ",
    elements("span", p.statuss, "statusa-nosaukums"));

  const tabula = document.createElement("table");
  const galva = document.createElement("tr");
  galva.append(elements("th", "Ēdiens"), elements("th", "Daudz.", "skaitlis"),
    elements("th", "Cena", "skaitlis"));
  tabula.appendChild(galva);

  for (const r of p.rindas) {
    const tr = document.createElement("tr");
    tr.append(elements("td", r.nosaukums), elements("td", String(r.daudzums), "skaitlis"),
      elements("td", eiro(r.cena_centi), "skaitlis"));
    tabula.appendChild(tr);
  }

  const kopa = elements("p", "Kopā: " + eiro(p.kopsumma_centi), "kopa");
  statusaRezultats.append(virsraksts, tabula, kopa);
}

// Kad lapa atvērta, uzreiz ielādē ēdienkarti
ieladetEdienkarti();
