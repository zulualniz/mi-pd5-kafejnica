# Uzvedņu veidnes darbam ar MI aģentu

Trīs atkārtoti izmantojamas veidnes. Pirms nosūtīšanas **aizvieto katru `<…>` lauku** ar konkrētu tekstu.
Ja kāds lauks nav vajadzīgs, izdzēs visu rindu. Neatstāj `<…>` uzvednē, jo aģents nezinās, ko ar to darīt.

**Pirms katras uzvednes:** saglabā iepriekšējo darbu commit. Tad pēc uzdevuma `git diff --stat` parādīs tieši to, ko mainīja aģents.

---

## 1. Plāns pirms koda

Izmanto, kad vispirms vajag saprast, kā kaut kas tiks izveidots, un pārbaudīt, vai aģents prasības saprot pareizi.

```text
Izlasi <faili vai prasību sadaļas>. NERAKSTI KODU un nemaini failus.
Uzraksti plānu:
1) kādas <funkcijas / faili / tabulas> būs <fails> un ko katra dara;
2) <kādas pārbaudes notiks un kādu rezultātu / statusa kodu katra atgriež>;
3) kā tiks ievēroti <precizējumi vai noteikumi, piemēram, P1–P4>;
4) <cits jautājums, uz kuru plānam jāatbild>.
Uzdod līdz <skaits> jautājumiem par to, kas prasībās nav skaidrs vai nav pateikts.
Raksti cilvēkam bez programmēšanas pieredzes.
```

**Piemērs:** „Izlasi `prasibas.md` sadaļas „REST API” un „Precizējumi”. NERAKSTI KODU … 1) kādas funkcijas būs `app.py` un kuru galapunktu katra apkalpo …”

---

## 2. Jauna funkcionalitāte ar ierobežojumiem un testiem

Izmanto, kad jāizveido jauns fails vai jauna iespēja, un ir testi, kas to pārbauda.

```text
Izveido <faili> pēc <prasību sadaļa vai apstiprinātais plāns>.
Ierobežojumi:
- tikai <tehnoloģijas, piemēram, HTML, CSS un parasts JavaScript (fetch)>, bez ārējām bibliotēkām;
- maini tikai <faili vai mape>;
- nemaini <faili, ko nedrīkst aiztikt, piemēram, testi.py, app.py>.
  Ja bez tā nevar, vispirms paskaidro, kāpēc, un pagaidi manu atļauju.
Kad pabeidz, palaid <testa komanda, piemēram, python testi.py api>.
Ja tests neizdodas, labo <faili>, nevis testu.
Beigās uzraksti:
- kurus failus mainīji un ko tie dara;
- kura <funkcija / koda daļa> atbilst kuram testam;
- kā es to varu pārbaudīt pats (<pārlūkā / terminālī>).
```

**Piemērs:** „Izveido saskarni mapē `static`: `index.html`, `style.css` un `app.js` pēc `prasibas.md` sadaļas „Saskarne” … Nemaini `app.py` … palaid `python testi.py`.”

---

## 3. Precīza izmaiņa vienā failā

Izmanto mazām izmaiņām: krāsai, tekstam, vienai pārbaudei. Ielīmē **pilnu prasības tekstu**, nevis tikai tās apzīmējumu (piemēram, „S1”), jo aģents tavu uzdevumu dokumentu neredz.

```text
Maini TIKAI failu <fails>.
Prasība: <pilns prasības teksts>.
Nemaini <citi faili> un <kas šajā failā jāatstāj, piemēram, klašu nosaukumi>.
Pēc izmaiņas parādi, kuras rindas mainīji: rindas numurs, kas bija un kas ir tagad.
Pēc tam palaid <testa komanda>.
```

**Piemērs:** „Maini TIKAI failu `static/style.css`. Prasība: galvenā krāsa kafijas brūna `#6f4e37`, fons `#faf6f1` … Nemaini HTML, JavaScript un klašu nosaukumus …”

---

## Lauki īsumā

| Lauks | Ko tur rakstīt | Piemērs |
|---|---|---|
| `<fails>` / `<faili>` | precīzs ceļš no projekta mapes | `app.py`, `static/style.css`, `vaicajumi/` |
| `<prasību sadaļa>` | sadaļas nosaukums `prasibas.md` failā | „REST API”, „Saskarne” |
| `<testa komanda>` | komanda no AGENTS.md | `python testi.py`, `python testi.py ui` |
| `<pilns prasības teksts>` | prasība vārds vārdā | „Šaurā ekrānā (līdz 600px) daudzuma lauks ir zem ēdiena nosaukuma” |
| `<skaits>` | cik jautājumu gaidi | `5` |
