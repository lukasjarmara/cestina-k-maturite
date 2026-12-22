# Čeština k maturitě

[Otevřít Češtinu k maturitě](https://lukasjarmara.github.io/cestina-k-maturite/)

Procvičujte jednotlivé typy úloh, vraťte se k chybám nebo si zkuste celý didaktický test za 85 minut. Bez instalace si můžete vyzkoušet šest vymyšlených úloh.

## Jak přidat test

1. Na [webu CERMATu](https://maturita.cermat.gov.cz/menu/testy-a-zadani-z-predchozich-obdobi/cesky-jazyk-a-literatura/testy-a-zadani-cesky-jazyk) stáhněte zadání a klíč ze stejného termínu a obě PDF vyberte v aplikaci. Texty, zadání, možnosti a odpovědi uzavřených úloh z nich vytáhne přímo v prohlížeči, nikam je neposílá. Při prvním použití si stáhne asi 22 MB převodníku.
2. Zkopírujte prompt a pošlete ho do chatu [Gemini](https://gemini.google.com/app) nebo [Claude](https://claude.ai/new). Test je součástí promptu, PDF nepřikládejte. Chat doplní jen typ úlohy, vysvětlení a odpovědi otevřených úloh, texty nepřepisuje. Prompt je vyzkoušený s modely Gemini Helium a Claude Sonnet 5.6 přes agenta, ne přímo v jejich webových chatech.
3. Vložte odpověď z chatu. Když v ní něco chybí nebo nesedí, zkopírujte chybu zpět do chatu, stačí poslat opravené úlohy.

Části stejného testu se spojí. Chybějící čísla uvidíte v přehledu. Procvičovat můžete hned, celý test spustíte až se všemi 32 úlohami za 50 bodů. Odpovědi ověřte v klíči, chat se může splést.

Testy i postup ukládá aplikace v tomto prohlížeči. Po vymazání dat webu o ně přijdete. Přes **Přidat nebo odebrat test** můžete test odebrat a později znovu nahrát se zachovaným postupem.

**Web ani repozitář neobsahují úlohy CERMATu.** Zadání, klíče a komentáře patří [CERMATu](https://maturita.cermat.gov.cz/) a bez jeho písemného souhlasu se [nesmějí dál šířit](https://maturita.cermat.gov.cz/files/files/CZVV_pravidla-vyuziti-webstrankyo.pdf). Repozitář obsahuje aplikaci, formát dat a postup, jak si je z veřejných PDF připravit pro sebe. Výsledek nezveřejňujte, `.gitignore` ho proto vynechává.

S CERMATem projekt nijak nesouvisí.

## Více testů najednou s agentem

Příkazy spouštějte z kořene projektu. Na Windows použijte místo `python3` příkaz `py -3` a místo `.venv/bin/python` cestu `.venv\Scripts\python.exe`.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install pymupdf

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

## Sestavení a kontrola

`python3 tools/build.py --web` vytvoří veřejný `web/index.html` pouze s vymyšlenou ukázkou. Do [promptu pro chat](docs/CHAT.md) doplní [typy a pravidla](tools/typy.txt), test k němu přidá až prohlížeč. PDF tam převádí stejné skripty jako u postupu s agentem (`tools/text.py`, `tools/draft.py`), spouští je [Pyodide](https://pyodide.org/) z jsDelivr. GitHub Pages používají jen složku `web/` z větve `main`.

Pro testy potřebujete i lokální sestavení v `dist/`. Pokud nemáte vlastní data, spusťte `python3 tools/build.py --ukazka`.

```sh
npm install
npx playwright install chromium
npm test
```

Testy ověří nahrávání, ukládání a odebrání testu. U každé úlohy v `dist/` kontrolují bodování správné, špatné a prázdné odpovědi a to, že se vejde na mobil široký 360 px.

## Licence

Kód je pod licencí [MIT](LICENSE). Na testy CERMAT se nevztahuje.
