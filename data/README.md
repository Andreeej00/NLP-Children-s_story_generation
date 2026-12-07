# Data

## Public-domain tales (Wikisource)

All texts are public domain (the authors died before 1950). Wikisource pages are listed in `sources.json`. Wikisource's own additions, such as headers and notes, are CC BY-SA, and they are removed during cleaning.

| Source id | Wikisource | Label | Kept texts | Words | Notes |
|---|---|---|---|---|---|
| `hr_narodne_price` | hr: Kategorija:Hrvatske narodne priče | folk | 62 | 58,621 | Short folk tales and fables; 3 tales built on ethnic stereotypes excluded |
| `vuk_pripovijetke` | sr: Srpske narodne pripovijetke (Vuk Karadžić, 1870) | folk | 43 | 44,205 | Ijekavian; Cyrillic converted to Latin |
| `price_iz_davnine` | hr: Priče iz davnine (Ivana Brlić-Mažuranić) | children | 8 | 43,979 | Literary fairy tales; long texts |
| `corovic_pripovijetke` | sr: Svetozar Ćorović (Mostar) | adult | 37 | 76,750 | Ijekavian short stories, adult contrast set |

Labels: `folk` and `children` are texts for or told to children; `adult` is the readability contrast set.

## Reproduce

```bash
pip install -r requirements.txt
python src/data/download_tales.py   # -> data/raw/<source>/*.json   (raw wikitext, ~3 min, rate-limited)
python src/data/clean_tales.py      # -> data/processed/
```

## Cleaning steps (`src/data/clean_tales.py`)

1. Remove wiki markup: templates, categories, images, references, HTML tags, headings, chapter numbers, and "Source"/"Notes" sections.
2. Join multi-part texts (e.g. `Regoč/I` … `Regoč/X`) into one text, in chapter order.
3. Convert Cyrillic to Latin and normalise Unicode (NFC). Remove page-break markers and old yer letters (`umrьo` → `umro`), and write spaced ellipses (`. . .`) as `...`. Punctuation is otherwise left as in the source.
4. Drop pages that are:
   - too short (< 50 words);
   - poems (> 35% of lines end mid-sentence);
   - plays (> 15% of lines start with a speaker name, e.g. `MILKA (sama):`).
5. Skip titles listed under `exclude` in `sources.json`: index pages, and folk tales built on ethnic or religious stereotypes. Those are unsuitable as style examples for children's stories.
6. Drop duplicate tales that appear in two collections (matched by title). The copy from the source listed first in `sources.json` is kept.
7. Split 70/15/15 into train/val/test, stratified by label (seed 42).

Each dropped text and the reason is logged in `processed/dropped.tsv`.

## Output format

`processed/tales.jsonl` (plus `train/val/test.jsonl`), one JSON object per line:

```json
{"id": "vuk_pripovijetke/pepeljuga", "source": "...", "label": "folk", "title": "...", "author": "...",
 "url": "...", "n_words": 1234, "text": "...", "split": "train"}
```

## Known limitations

- The `children` class has only 8 (long) texts. More public-domain children's prose is needed before using it as its own class.
- Croatian folk tales are partly ikavian/ekavian, not ijekavian Bosnian.
- Vuk's tales use 19th-century spelling (`šćer`, `pošljednji`), so they are not modern Bosnian.
- The split is random per label. Adding or removing a source reshuffles it, so freeze `processed/` once experiments start.
- Duplicates are matched by title only. A retold tale under a different title would not be caught. A 3-gram overlap check found no such pairs in the current data.
