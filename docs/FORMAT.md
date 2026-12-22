# Formát dat

Jeden test je jeden soubor `data/<test>.json`. Úplný příklad se všemi formami úloh je v [`ukazka/2000i.json`](../ukazka/2000i.json).

`<test>` je rok a písmeno termínu: `j` jaro, `p` podzim, `m` mimořádný termín, `i` ilustrační test. Třeba `2026j`.

```json
{
  "test": "2000i",
  "texty": [
    { "id": "t1", "nadpis": "TEXT 1", "html": "Text se značkami <b> <i> <u>.\nNový řádek je \\n." }
  ],
  "ulohy": [
    {
      "c": 1,
      "typ": "vetne-cleny",
      "body": 1,
      "texty": ["t1"],
      "forma": "vyber",
      "zadani": "Otázka",
      "pozn": "(Poznámka pod otázkou.)",
      "moznosti": { "A": "…", "B": "…", "C": "…", "D": "…" },
      "odp": "B",
      "vysv": "Proč platí B."
    }
  ]
}
```

## Text

| Pole | Význam |
|---|---|
| `id` | `t` + číslo první úlohy, ke které patří (`t12`). Víc textů u stejných úloh: `t12-1`, `t12-2`. |
| `nadpis` | Nepovinný, např. `TEXT 1`. |
| `html` | Povolené jsou jen značky `<b>`, `<i>`, `<u>`. Řádek je `\n`, mezera mezi slokami `\n\n`. Řádky s ` \| ` se vykreslí jako tabulka. |

## Úloha

| Pole | Význam |
|---|---|
| `c` | Číslo úlohy v testu. |
| `typ` | Typ podle [`tools/typy.txt`](../tools/typy.txt). |
| `body` | Maximum bodů. |
| `texty` | Seznam `id` textů, které se u úlohy zobrazí. Bez textu `[]`. |
| `forma` | Způsob odpovědi, viz níže. |
| `zadani`, `pozn` | Otázka a menší poznámka pod ní. |
| `moznosti` | Možnosti `A` až `F`. |
| `pod` | Podúlohy `{ "id": "1.1", "text": "…", "odp": …, "vysv": "…" }`. |
| `odp` | Správná odpověď, tvar závisí na formě. |
| `vysv` | Vysvětlení po odpovědi. |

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
| `spatne` | Jen u typu `pravopis-oprav-text`: chybná slova přesně tak, jak stojí v textu, ve stejném pořadí jako `odp`. `build.py` je najde sám podle podobnosti, vyplňte je jen tehdy, když se splete. Každé musí být v textu právě jednou. |
| `kde` | Jen u typu `pravopis-oprav-text`: část textu, kde se hledá, např. `"ve druhé části"`. |

### Obrázek místo textu podúlohy

`"obr": "data/soubor.png"` a `"popis": "co na něm je"` u položky v `pod`. Obrázek se při sestavení vloží přímo do dat.

## Bodování

- `vyber`, `serad`: všechno, nebo nic.
- `an`: za každou chybu bod dolů, nejméně 0.
- `prirad`: body v poměru ke správným podúlohám.
- `otevrena`: za chybějící i nesprávně přidané slovo bod dolů.

## Co přidává `build.py`

`dist/data.json` má tvar `{ "typy": […], "testy": […] }`. `texty` jsou v něm objekt podle `id`, prázdná pole chybí a u otevřených úloh, jejichž odpověď je celá v textu, přibude `"tuk": 1`. V aplikaci pak stačí na slovo klepnout.
