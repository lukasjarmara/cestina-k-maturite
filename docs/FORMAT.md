# Formát dat

Jeden soubor JSON obsahuje jeden test nebo jeho část. Příklad se všemi formami úloh je v [`ukazka/2000i.json`](../ukazka/2000i.json).

`id` je rok a písmeno termínu: `j` jaro, `p` podzim, `m` mimořádný termín, `i` ilustrační test. Třeba `2026j`.

```json
{
  "id": "2000i",
  "texty": [
    { "id": "t1", "nadpis": "TEXT 1", "html": "<u>Eva</u> čte.\nVenku prší." }
  ],
  "ulohy": [
    {
      "c": 1,
      "typ": "vetne-cleny",
      "body": 1,
      "texty": ["t1"],
      "forma": "vyber",
      "zadani": "Jakým větným členem je podtržené slovo?",
      "pozn": "(Poznámka pod otázkou.)",
      "moznosti": { "A": "předmět", "B": "podmět", "C": "přívlastek" },
      "odp": "B",
      "vysv": "Kdo čte? Eva. Je původcem děje, předmět by označoval například čtenou knihu."
    }
  ]
}
```

Web přijímá také doplnění k převedeným PDF, jeho tvar je v [promptu pro chat](CHAT.md). Tady je popsaný celý test.

Přijímá i původní klíč `test` místo `id`, pole testů a sestavený `dist/data.json`. Název `nazev` je nepovinný. Části se stejným `id` se spojují podle čísla úlohy. Novější úloha nahradí starší. Každá část má obsahovat všechny své výchozí texty se stejnými identifikátory. Úplný test má úlohy 1–32 za 50 bodů.

## Text

| Pole | Význam |
|---|---|
| `id` | `t` + číslo první úlohy, ke které patří (`t12`). Víc textů u stejných úloh: `t12-1`, `t12-2`. |
| `nadpis` | Nepovinný, např. `TEXT 1`. |
| `html` | Povolené jsou jen značky `<b>`, `<i>`, `<u>`. Řádek je `\n`, mezera mezi slokami `\n\n`. Tabulky rozepište po řádcích bez oddělovačů. |

## Úloha

| Pole | Význam |
|---|---|
| `c` | Číslo úlohy v testu. |
| `typ` | Typ podle [`tools/typy.txt`](../tools/typy.txt). |
| `body` | Maximum bodů. |
| `texty` | Seznam `id` textů, které se u úlohy zobrazí. Bez textu `[]`. |
| `forma` | Způsob odpovědi, viz níže. |
| `zadani`, `pozn` | Otázka a menší poznámka pod ní. |
| `moznosti` | Tři až šest možností od `A` bez mezer v řadě. |
| `pod` | Podúlohy `{ "id": "1.1", "text": "…", "odp": …, "vysv": "…" }`. |
| `odp` | Správná odpověď, tvar závisí na formě. |
| `vysv` | U `an` a `prirad` alespoň 15 znaků u každé podúlohy, jinak alespoň 40 znaků u úlohy. |

### Formy a tvar `odp`

| `forma` | Co student dělá | `odp` |
|---|---|---|
| `vyber` | vybere jednu možnost | `"B"` |
| `an` | u každé podúlohy ano, nebo ne | v `pod[].odp`: `"A"` (ano) / `"N"` (ne) |
| `prirad` | ke každé podúloze přiřadí možnost | v `pod[].odp`: `"C"` |
| `serad` | seřadí části textu | `["B", "A", "D", "C"]` |
| `otevrena` | píše slova | seznam hledaných položek, každá je seznam přijatelných zápisů: `[["mráz"], ["Seifert", "Jaroslav Seifert"]]`. S podúlohami patří do `pod[].odp`. |

### Jen u otevřených úloh

| Pole | Význam |
|---|---|
| `presne` | `true`: záleží na diakritice a velikosti písmen. `false`: nezáleží. |
| `staci` | Kolik položek z `odp` stačí uvést. |
| `spatne` | Jen u typu `pravopis-oprav-text`: chybná slova přesně tak, jak stojí v textu, ve stejném pořadí jako `odp`. Vyplňte vždy. Web test bez nich odmítne, `build.py` je odhadne podle podobnosti a může se splést. Každé musí být v textu právě jednou. |
| `kde` | Jen u typu `pravopis-oprav-text`: část textu, kde se hledá, např. `"ve druhé části"`. |

### Obrázek místo textu podúlohy

`"obr": "data/soubor.png"` a `"popis": "co na něm je"` u položky v `pod`. Tato cesta funguje jen pro místní sestavení. Web přijímá v `obr` jen obrázek vložený přímo jako `data:image/png;base64,…` (také JPEG nebo WebP) s textovým popisem v `popis`. Takto ho vloží i sestavení do `dist/data.json`.

## Bodování

- `vyber`, `serad`: všechno, nebo nic.
- `an`: za každou chybu bod dolů, nejméně 0.
- `prirad`: body v poměru ke správným podúlohám.
- `otevrena`: za chybějící i nesprávně přidané slovo bod dolů.

## Co přidává `build.py`

`dist/data.json` má tvar `{ "typy": […], "testy": […] }`. `texty` jsou v něm objekt podle `id`, prázdná pole chybí a u otevřených úloh, jejichž odpověď je celá v textu, přibude `"tuk": 1`. V aplikaci pak stačí na slovo klepnout.
