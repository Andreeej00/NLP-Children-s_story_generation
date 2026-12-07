"""Clean raw Wikisource wikitext into plain Latin-script text and make train/val/test splits.

Usage:
    python src/data/clean_tales.py

Reads  data/raw/<source>/*.json   (from download_tales.py)
Writes data/processed/tales.jsonl              all kept texts, with a "split" field
       data/processed/{train,val,test}.jsonl   the same texts, one file per split
       data/processed/dropped.tsv              what was removed and why
"""

import html
import json
import random
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

from download_tales import SOURCES, part_order
from translit import cyr_to_lat

ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = ROOT / "data" / "raw"
OUT_DIR = ROOT / "data" / "processed"

MIN_WORDS = 50            # shorter pages are fragments or notes (short fables are ~60-150 words)
MAX_VERSE_SHARE = 0.35    # poems: >35% of lines end mid-sentence; prose texts here stay below ~25%
MAX_SPEAKER_SHARE = 0.15  # plays: >15% of lines start with a speaker name; prose texts here have ~0%
# "MILKA:", "Milka (žešće):", "PRVI SELJAK." - a capitalised name of 1-3 words, optional stage direction
SPEAKER_RE = re.compile(r"[A-ZČĆĐŠŽ][\wčćđšž]+(?:[ -][A-ZČĆĐŠŽ][\wčćđšž]+){0,2}\s*(?:\([^)]*\))?\s*:(?:\s|$)"
                        r"|[A-ZČĆĐŠŽ]{3,}(?:[ -][A-ZČĆĐŠŽ]+)*\s*(?:\([^)]*\))?\s*\.(?:\s|$)")
SPLIT = (0.70, 0.15, 0.15)
SEED = 42

SOURCE_HEADINGS = r"(Izvor|Извор|Izvori|Извори|Napomene|Напомене|Bilješke|Белешке|Literatura|Литература)"


def strip_templates(text: str) -> str:
    """Remove {{...}} templates, innermost first, so nested ones go too."""
    prev = None
    while prev != text:
        prev = text
        text = re.sub(r"\{\{[^{}]*\}\}", "", text)
    return text


def clean_wikitext(wt: str, title: str) -> tuple[str, list[str]]:
    """Return (plain text, list of raw lines before joining) for one page."""
    wt = re.sub(r"<!--.*?-->", "", wt, flags=re.S)
    wt = re.sub(r"-\{(.*?)\}-", r"\1", wt, flags=re.S)  # sr.wikisource script-conversion markers
    wt = re.sub(r"<ref[^>]*/>|<ref[^>]*>.*?</ref>", "", wt, flags=re.S | re.I)
    wt = re.sub(r"\{\{\s*dropinitial\s*\|\s*([^}|]+)\}\}", r"\1", wt, flags=re.I)  # keep the letter
    wt = strip_templates(wt)
    # everything after a "Source"/"Notes" heading is metadata
    wt = re.split(rf"^=+\s*{SOURCE_HEADINGS}\s*=+\s*$", wt, flags=re.M)[0]
    # categories, files, images, interwiki
    wt = re.sub(r"\[\[(Kategorija|Категорија|Category|Datoteka|Датотека|File|Slika|Слика|Image)\s*:[^\]]*\]\]", "", wt, flags=re.I)
    wt = re.sub(r"\[\[[^\]|]*\|([^\]]*)\]\]", r"\1", wt)  # [[target|label]] -> label
    wt = re.sub(r"\[\[([^\]]*)\]\]", r"\1", wt)           # [[target]] -> target
    wt = re.sub(r"\[https?://\S+\s*([^\]]*)\]", r"\1", wt)
    wt = re.sub(r"'{2,}", "", wt)                            # bold / italics
    wt = re.sub(r"<br\s*/?>", "\n", wt, flags=re.I)
    wt = re.sub(r"</?\w+[^>]*>", "", wt)                     # remaining tags, keep inner text
    wt = html.unescape(wt)

    lines = []
    for line in wt.splitlines():
        line = line.strip().lstrip(":*#").strip()
        if not line:
            continue
        if re.fullmatch(r"=+.*=+", line):                    # section heading
            continue
        if re.fullmatch(r"[IVXLC]+\.?|\d+\.?|[*\s]+|[-–—\s]+", line):  # chapter numbers, *** separators
            continue
        if line.strip(" .") == title.split("/")[0].strip():  # repeated title
            continue
        lines.append(line)
    return "\n\n".join(lines), lines


def normalise(text: str) -> str:
    text = unicodedata.normalize("NFC", cyr_to_lat(text))
    text = text.replace(" ", " ").replace("­", "")  # nbsp, soft hyphen
    text = re.sub(r"\s\|\s", " ", text)                        # printed-page break markers
    text = re.sub(r"[ьъ]", "", text)                           # old yer letters (umrьo -> umro)
    text = re.sub(r"\.(?:[ \t]?\.)+", "...", text)              # ". . ." and ".." -> "..."
    text = re.sub(r"[ \t]+", " ", text).replace(" \n", "\n")
    return text.strip()


def word_count(text: str) -> int:
    return len(re.findall(r"\w+", text))


def main():
    sources = json.loads(SOURCES.read_text(encoding="utf-8"))
    excluded = {(s["id"], t) for s in sources for t in s.get("exclude", [])}
    kept, dropped = [], []
    for path in sorted(RAW_DIR.glob("*/*.json")):
        rec = json.loads(path.read_text(encoding="utf-8"))
        title = cyr_to_lat(rec["title"]).split("/")[-1]
        if (rec["source"], rec["title"]) in excluded:  # also covers raw files downloaded before the exclusion
            dropped.append((rec["source"], title, "excluded in sources.json"))
            continue
        all_lines, parts = [], []
        for part in sorted(rec["parts"], key=lambda p: part_order(p["title"])):
            text, lines = clean_wikitext(part["wikitext"], rec["title"])
            all_lines += lines
            if text:
                parts.append(text)
        text = normalise("\n\n".join(parts))
        n = word_count(text)
        paras = text.split("\n\n")
        # verse lines often end in a comma or a bare word; prose paragraphs almost never do
        open_ends = sum(bool(re.search(r"[,;\w—–-]$", p)) for p in paras)
        verse_share = open_ends / len(paras) if len(paras) >= 8 else 0.0  # too few lines to judge
        # plays have lines like "MILKA (sama): ..." -> speaker names in capitals before a colon
        speaker_share = sum(bool(SPEAKER_RE.match(p)) for p in paras) / len(paras)

        reason = None
        if n < MIN_WORDS:
            reason = f"too short ({n} words)"
        elif speaker_share > MAX_SPEAKER_SHARE:
            reason = f"drama ({speaker_share:.0%} speaker lines)"
        elif verse_share > MAX_VERSE_SHARE:
            reason = f"verse/poem ({verse_share:.0%} of lines end mid-sentence)"
        if reason:
            dropped.append((rec["source"], title, reason))
            continue
        kept.append({
            "id": f"{rec['source']}/{path.stem}",
            "source": rec["source"], "label": rec["label"], "title": title,
            "author": rec["author"], "url": rec["url"], "n_words": n, "text": text,
        })

    # The same tale can appear in two collections (e.g. Vuk and the Croatian folk-tale category).
    # Keep the copy from the source listed first in data/sources.json.
    priority = {s["id"]: i for i, s in enumerate(sources)}
    kept.sort(key=lambda r: (priority[r["source"]], r["id"]))
    seen, unique = {}, []
    for r in kept:
        key = re.sub(r"\W+", " ", r["title"].lower()).strip()
        if key in seen:
            dropped.append((r["source"], r["title"], f"duplicate of {seen[key]}"))
            continue
        seen[key] = r["id"]
        unique.append(r)

    # stratified split by label
    rng = random.Random(SEED)
    by_label = defaultdict(list)
    for r in unique:
        by_label[r["label"]].append(r)
    for items in by_label.values():
        rng.shuffle(items)
        n = len(items)
        n_train, n_val = round(n * SPLIT[0]), round(n * SPLIT[1])
        for i, r in enumerate(items):
            r["split"] = "train" if i < n_train else "val" if i < n_train + n_val else "test"

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    unique.sort(key=lambda r: r["id"])

    def dump(path, rows):
        with open(path, "w", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")

    dump(OUT_DIR / "tales.jsonl", unique)
    for s in ("train", "val", "test"):
        dump(OUT_DIR / f"{s}.jsonl", [r for r in unique if r["split"] == s])
    with open(OUT_DIR / "dropped.tsv", "w", encoding="utf-8") as f:
        f.write("source\ttitle\treason\n")
        for row in dropped:
            f.write("\t".join(row) + "\n")

    print(f"kept {len(unique)}, dropped {len(dropped)}")
    print(Counter((r["label"], r["split"]) for r in unique))
    print(Counter(reason.split(" (")[0] for _, _, reason in dropped))


if __name__ == "__main__":
    main()
