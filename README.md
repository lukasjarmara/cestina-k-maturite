# Čeština k maturitě

Webová aplikace na procvičování didaktického testu z češtiny. Úlohy jsou rozdělené do 28 typů (oprava chyb v textu, větné členy, autoři a díla…), chyby se samy vracejí k opakování a celý test jde projít nanečisto s časem a bodováním.

**Úlohy tu nejsou.** Zadání, klíče a komentáře patří [CERMATu](https://maturita.cermat.gov.cz/) a bez jeho písemného souhlasu se [nesmějí dál šířit](https://maturita.cermat.gov.cz/files/files/CZVV_pravidla-vyuziti-webstrankyo.pdf). Repozitář obsahuje aplikaci, formát dat a postup, jak si je z veřejných PDF připravit pro sebe. Výsledek nezveřejňujte, `.gitignore` ho proto vynechává.

S CERMATem projekt nijak nesouvisí.

## Vyzkoušet na vymyšlených úlohách

Stačí Python 3:

```sh
python3 tools/build.py --ukazka
```

Potom otevřete `dist/cestina-k-maturite.html` v prohlížeči.

## Sestavit ze skutečných testů

```sh
python3 -m venv .venv && .venv/bin/pip install pymupdf

python3 tools/stahni.py            # PDF z webu CERMATu -> src/pdf/
.venv/bin/python tools/text.py     # text se značkami a obrázky stran -> src/rich/, src/img/
python3 tools/draft.py             # hrubý převod -> draft/
```

Hrubý převod má texty, zadání, možnosti a odpovědi z klíče. Typ úlohy, vysvětlení a opravy převodu doplní AI agent, který umí číst a zapisovat soubory: dejte mu [docs/PROMPT.md](docs/PROMPT.md). Pro každý test zapíše jeden soubor do `patch/`. Pak:

```sh
python3 tools/merge.py             # draft/ + patch/ -> data/, vypíše chyby a neshody s klíčem
python3 tools/build.py             # data/ -> dist/
```

Všechny testy najednou nepotřebujete, aplikace funguje i s jedním.

`dist/cestina-k-maturite.html` je celá aplikace v jednom souboru. Na vlastní server patří dvojice `dist/index.html` a `dist/data.json`, ale jen tam, kam se nedostane nikdo další. Postup se ukládá v prohlížeči.

Formát dat popisuje [docs/FORMAT.md](docs/FORMAT.md). Kdo chce, může podle něj napsat i vlastní úlohy.

## Kontrola

```sh
npm install && npx playwright install chromium
npm test
```

U každé úlohy v `dist/` ověří bodování správné, špatné a prázdné odpovědi a to, že se vejde na mobil široký 360 px.

## Licence

Kód je pod licencí [MIT](LICENSE). Na testy CERMAT se nevztahuje.
