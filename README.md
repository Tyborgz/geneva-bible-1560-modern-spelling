# Geneva Bible 1560 – Modern Spelling Edition (with Apocrypha and Marginal Notes)

A complete, easy-to-read digital edition of the **1560 Geneva Bible**, the first edition of the Geneva Bible, printed at Geneva by Rouland Hall in 1560. It contains the **Old Testament**, the full **Apocrypha**, and the **New Testament**, together with the original **book arguments** (introductions), **chapter summaries**, **marginal study notes**, and **cross-references**.

Only the **spelling** has been modernized. The words and word order are those of 1560.

* **PDF for reading on a phone:** [`Geneva-Bible-1560.pdf`](Geneva-Bible-1560.pdf) (4 × 7 in pages, 4,278 pages, tappable contents and bookmarks down to each chapter, notes linked to the text)
* **Machine-readable text:** [`text/`](text/) (Markdown by testament, one combined plain-text file, one JSON file)
* **Internet Archive copy:** https://archive.org/details/geneva-bible-1560-modern-spelling

## What is in this edition

| Part | Books |
|---|---|
| Old Testament (40) | Genesis; Exodus; Leviticus; Numbers; Deuteronomy; Joshua; Judges; Ruth; 1 Samuel; 2 Samuel; 1 Kings; 2 Kings; 1 Chronicles; 2 Chronicles; The Prayer of Manasseh (placed here, as in 1560); Ezra; Nehemiah; Esther; Job; Psalms; Proverbs; Ecclesiastes; Song of Solomon; Isaiah; Jeremiah; Lamentations; Ezekiel; Daniel; Hosea; Joel; Amos; Obadiah; Jonah; Micah; Nahum; Habakkuk; Zephaniah; Haggai; Zechariah; Malachi |
| Apocrypha (13) | 1 Esdras; 2 Esdras; Tobit; Judith; The Rest of Esther; The Wisdom of Solomon; Ecclesiasticus; Baruch (with the Epistle of Jeremiah); The Song of the Three Children; Susanna; Bel and the Dragon; 1 Maccabees; 2 Maccabees |
| New Testament (27) | Matthew; Mark; Luke; John; Acts; Romans; 1 Corinthians; 2 Corinthians; Galatians; Ephesians; Philippians; Colossians; 1 Thessalonians; 2 Thessalonians; 1 Timothy; 2 Timothy; Titus; Philemon; Hebrews; James; 1 Peter; 2 Peter; 1 John; 2 John; 3 John; Jude; Revelation |

It also includes the two prefaces of the 1560 edition: the dedication "To the most virtuous and noble Queen Elizabeth" and the epistle "To our beloved in the Lord the brethren of England, Scotland, Ireland, etc."

Totals: 80 books, 1,361 chapters, 36,794 verses, 26,156 marginal notes on the books and chapters (15,987 lettered study notes, 6,666 cross-references, 3,327 glosses, chiefly "Or," alternative readings, and 161 margin headings).

## Source

The text comes from the **Early English Books Online Text Creation Partnership (EEBO-TCP)** transcription **A10675** (STC 2093, "The Bible and Holy Scriptures conteyned in the Olde and Newe Testament… At Geneva: Printed by Rouland Hall, 1560"):

* Repository: <https://github.com/textcreationpartnership/A10675>
* Oxford Text Archive record: <https://ota.bodleian.ox.ac.uk/repository/xmlui/handle/20.500.12024/A10675>
* License of the source: **CC0 1.0 Universal**

No other edition was used for the text. In particular, this is **not** the 1599 edition, and no words were taken from the 1599 Geneva Bible.

## What was modernized (spelling only)

* **u/v and i/j** as in modern use: *vnto → unto*, *haue → have*, *iudge → judge*, *Iesus → Jesus*
* **Tilde/macron contractions** written out: *vpō → upon*, *cōmanded → commanded*
* **Accent marks** on names removed: *Mosés → Moses*, *Israél → Israel*
* **Old spellings** replaced with modern ones: *sonne → son*, *shal → shall*, *beleue → believe*, *broght → brought*, *shalbe → shall be*
* **& → and**, **&c. → etc.**, **ô → O**
* Line-break splits rejoined where the joined form is a real word

**What was not changed:**

* Archaic **words** are kept: *hath*, *thee*, *ye*, *doth*, *shew*, and verb endings such as *-eth*.
* Proper names keep their 1560 form unless the difference is only trivial spelling (*Jaakob*, *Salomon* stay).
* Words the 1560 translators supplied for sense stay in parentheses, as in the original.
* No rewording or paraphrase.

Every spelling change is listed with its rule and how often it occurs in [`reports/spelling_dictionary.tsv`](reports/spelling_dictionary.tsv). Words that could not be matched to a modern spelling are listed in [`reports/spelling_unresolved.tsv`](reports/spelling_unresolved.tsv). Manual overrides go in [`data/spelling_overrides.tsv`](data/spelling_overrides.tsv).

## Words the transcribers could not read: […]

Where you see **[…]**, the EEBO-TCP transcribers could not read a word in the surviving copy. These gaps are left as they are and are **not** guessed or filled from another edition.

| Where | Illegible words |
|---|---:|
| Bible text (verses) | 3,109 |
| Arguments, chapter summaries and headings | 1,108 |
| Marginal notes | 27,449 |
| Prefaces | 67 |

The marginal notes are the most affected, because the margin print is tiny in the microfilm.

Other small transcription slips remain, for example words split by a margin line break ("cove red") and misreadings such as "letthe" or "Marth." for "Matt.".

## Verse and chapter numbering

Numbering follows 1560, which differs from later Bibles in some places:

* **The Prayer of Manasseh** is one unnumbered block of prose in 1560, shown here as a single verse.
* **The Rest of Esther** has 6 chapters, numbered 11–16 as in the Vulgate tradition.
* **The Song of the Three Children** keeps its Daniel numbering, verses 24–90.
* **Job 38–41, Ecclesiasticus, Wisdom of Solomon, 2 Esdras 16** and a few other places are divided differently from the KJV.

A chapter-by-chapter comparison with the KJV (including its Apocrypha) is in [`reports/versification.md`](reports/versification.md). A word-count comparison of every chapter found no missing text; the flagged chapters are all places where 1560 divides chapters differently.

## Files

| File | Description |
|---|---|
| `Geneva-Bible-1560.pdf` | The complete phone-sized PDF (4 × 7 in), with title page, note page, tappable contents, bookmarks, running headers, and notes at the end of each chapter |
| `text/geneva-1560-modern-prefaces.md` | The two 1560 prefaces, Markdown |
| `text/geneva-1560-modern-old-testament.md` | Old Testament, Markdown |
| `text/geneva-1560-modern-apocrypha.md` | Apocrypha, Markdown |
| `text/geneva-1560-modern-new-testament.md` | New Testament, Markdown |
| `text/geneva-1560-modern-complete.txt` | The whole Bible in one plain-text file (UTF-8) |
| `text/geneva-1560-modern.json` | Structured JSON: prefaces, books → chapters → verses, with notes |
| `data/bible_modern.json` | The exact modern-spelling text behind the PDF and the text exports |
| `data/dict_aligned.tsv` | Spelling equivalents learned by aligning 1560 verses with modern Bible English (input to `modernize.py`) |
| `scripts/` | Build scripts and the Typst page template |
| `data/spelling_overrides.tsv` | Manual spelling overrides |
| `reports/spelling_dictionary.tsv` | Every spelling change (original → modern, rule, count) |
| `reports/spelling_joins.tsv` | Every word split at a margin line break in the source and rejoined (fragments, joined spelling, count) |
| `reports/spelling_unresolved.tsv` | Words left as they are |
| `reports/versification.md` | Verse and chapter numbering check |
| `LICENSE` | CC0 1.0 Universal |

### Text format

In the Markdown and plain-text files, each verse is one line in the form

```
Genesis 1:1 In the{a} beginning {*}God created the heaven and the earth
```

Books are `#`/`##` headings, chapters are `###` headings, and the italic chapter summary follows the chapter heading. Note markers in the text are shown in curly brackets:

* `{a}`, `{b}`, … lettered **study notes**
* `{*}` **cross-references**
* `{†}` **glosses**, chiefly "Or," alternative readings
* `{‡}` **margin headings**

The notes of each chapter follow it under "Notes", each with its marker, the verse it belongs to, and its type.

The JSON file has `prefaces` and `books`. Each book has `id`, `name`, `section` (`OT`, `AP`, `NT`), `original_heading`, `argument`, `front_notes`, and `chapters`. Each chapter has `n`, `summary`, `blocks` (verses, titles, extra text) and `notes` (each with `mark`, `kind`, `verse`, `text`).

## How to rebuild

Requirements: Python 3.9+ with `lxml` and `typst` (the Python package, which bundles the Typst compiler), and the **Liberation Serif** font (`fonts-liberation` on Debian/Ubuntu).

```bash
pip install lxml typst            # or: python3 -m venv venv && venv/bin/pip install lxml typst

# 1. Get the source transcription (CC0) into source/
mkdir -p source
curl -L -o source/A10675.xml https://raw.githubusercontent.com/textcreationpartnership/A10675/master/A10675.xml

# 2. Parse the TEI source -> data/bible_raw.json
python3 scripts/parse_tcp.py
```

To re-derive the learned spelling dictionary, the spelling step also uses modern English Bible word lists as a reference vocabulary (not as text): the KJV, ASV and WEB from <https://ebible.org/Scriptures/> (`eng-kjv_usfm.zip`, `eng-asv_usfm.zip`, `eng-web_usfm.zip`, unzipped into `source/kjv/`, `source/asv/`, `source/web/`) and an English word list (`source/words_alpha.txt`, from <https://github.com/dwyl/english-words>). Then:

```bash
# 3. Learn spelling equivalents, then modernize spelling -> data/bible_modern.json
python3 scripts/build_dictionary.py
python3 scripts/modernize.py

# 4. Build the PDF and the text exports
python3 scripts/render_typst.py --out Geneva-Bible-1560.pdf
python3 scripts/export_text.py

# 5. Checks
python3 scripts/verify_versification.py
python3 scripts/verify_pdf.py
python3 scripts/validate_publish.py
```

Each script finds the repository root from its own location, so it can be run from any folder.

**Reproducibility.** The pipeline is deterministic: `parse_tcp.py` → `build_dictionary.py` → `modernize.py` → `render_typst.py` produces exactly the published `data/bible_modern.json`, text exports and PDF text (checked with different Python hash seeds; the spelling step does not depend on set order). Hand corrections live only in `data/spelling_overrides.tsv`, never as edits to `bible_modern.json`. `reports/spelling_joins.tsv` lists every word that was split at a margin line break in the source and rejoined.

The PDF here is a compressed version of the Typst output (same text, outline and links, smaller file). Typst produces the larger file directly.

## Report a spelling error or correction

Please open a **GitHub issue** with the book, chapter and verse (for example "Genesis 1:11") and the word as it appears. Corrections to spelling only will be added to `data/spelling_overrides.tsv`.

## License

This edition is released under **CC0 1.0 Universal** (public domain dedication), the same terms as the EEBO-TCP source transcription. See [`LICENSE`](LICENSE). The editor can change this license if needed.

The 1560 Geneva Bible itself is in the public domain.
