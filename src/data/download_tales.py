"""Download public-domain tales from Wikisource as raw wikitext.

Usage:
    python src/data/download_tales.py            # all sources in data/sources.json
    python src/data/download_tales.py --only vuk_pripovijetke

Output: data/raw/<source_id>/<slug>.json, one file per text:
    {"source", "wiki", "title", "label", "author", "url", "parts": [{"title", "wikitext"}]}
Texts split into subpages (e.g. "Regoč/I", "Regoč/II") are stored as one file with several parts.
"""

import argparse
import json
import re
import time
import unicodedata
from pathlib import Path
from urllib.parse import quote

import requests

from translit import cyr_to_lat

ROOT = Path(__file__).resolve().parents[2]
SOURCES = ROOT / "data" / "sources.json"
RAW_DIR = ROOT / "data" / "raw"

HEADERS = {"User-Agent": "Pricaonica-NLP-student-project/0.1 (IBU IT3004)"}
SLEEP = 1.0  # be polite to the API


def api(wiki: str, **params) -> dict:
    params = {"format": "json", "formatversion": "2", **params}
    for attempt in range(6):
        r = requests.get(f"https://{wiki}.wikisource.org/w/api.php", params=params, headers=HEADERS, timeout=30)
        if r.status_code == 429:  # rate limited: wait and retry
            time.sleep(int(r.headers.get("Retry-After", 5 * (attempt + 1))))
            continue
        r.raise_for_status()
        time.sleep(SLEEP)
        return r.json()
    r.raise_for_status()


def query_all(wiki: str, **params):
    """Yield every response of a query, following the API's "continue" paging."""
    cont = {}
    while True:
        data = api(wiki, action="query", **params, **cont)
        yield data
        if "continue" not in data:
            return
        cont = data["continue"]


ROMAN = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100}


def part_order(title: str):
    """Sort key for subpages: Regoč/I < Regoč/II < ... < Regoč/X, and 1 < 2 < 10."""
    last = title.rsplit("/", 1)[-1].strip(" .").upper()
    if last.isdigit():
        return (1, int(last), "")
    if last and all(c in ROMAN for c in last):
        vals = [ROMAN[c] for c in last]
        return (1, sum(-v if i + 1 < len(vals) and v < vals[i + 1] else v for i, v in enumerate(vals)), "")
    return (0, 0, last)  # non-numbered parts (e.g. a title page) first


def list_titles(src: dict) -> list[str]:
    """Top-level text titles for a source (category members or links from an index page)."""
    wiki, exclude = src["wiki"], set(src.get("exclude", []))
    if src["kind"] == "category":
        titles = [m["title"] for d in query_all(wiki, list="categorymembers", cmtitle=src["title"],
                                                cmnamespace=0, cmlimit=500)
                  for m in d["query"]["categorymembers"]]
    else:
        titles = [l["title"] for d in query_all(wiki, prop="links", titles=src["title"], plnamespace=0, pllimit=500)
                  for l in d["query"]["pages"][0].get("links", [])]
        # links like "Collection/Story" are fine; keep only subpages of the index if it has them
        sub = [t for t in titles if t.startswith(src["title"] + "/")]
        if sub:
            titles = [t for t in sub if t.count("/") == 1]
    # drop the index page itself and its own subpages listed in a category
    titles = [t for t in titles if t != src["title"] and t not in exclude]
    return sorted(set(titles))


def subpages(wiki: str, title: str) -> list[str]:
    pages = [p["title"] for d in query_all(wiki, list="allpages", apprefix=title + "/", apnamespace=0, aplimit=500)
             for p in d["query"]["allpages"]]
    # only direct children (Regoč/I, not Regoč/I/notes), in reading order
    return sorted((p for p in pages if p.count("/") == title.count("/") + 1), key=part_order)


def get_wikitext(wiki: str, titles: list[str]) -> dict[str, str]:
    out = {}
    for i in range(0, len(titles), 50):
        for d in query_all(wiki, prop="revisions", rvprop="content", rvslots="main", titles="|".join(titles[i:i + 50])):
            for p in d["query"]["pages"]:
                if "revisions" in p:
                    out[p["title"]] = p["revisions"][0]["slots"]["main"]["content"]
    return out


def slugify(text: str) -> str:
    text = unicodedata.normalize("NFKD", text.split("/")[-1]).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_") or "text"


def download_source(src: dict) -> int:
    wiki = src["wiki"]
    out_dir = RAW_DIR / src["id"]
    out_dir.mkdir(parents=True, exist_ok=True)
    titles = list_titles(src)
    texts = get_wikitext(wiki, titles)
    saved, seen = 0, set()
    for title in titles:
        text = texts.get(title, "")
        # only look for subpages when the page links to them (e.g. "[[Regoč/I|I]]")
        parts = subpages(wiki, title) if (f"[[{title}/" in text or "[[/" in text) else []
        if parts:  # multi-part text: fetch the parts in order
            part_text = get_wikitext(wiki, parts)
            part_list = [{"title": p, "wikitext": part_text[p]} for p in parts if p in part_text]
        else:
            part_list = [{"title": title, "wikitext": text}]
        if not any(p["wikitext"].strip() for p in part_list):
            print(f"  skip (empty): {title}")
            continue
        slug = slugify(cyr_to_lat(title))
        while slug in seen:
            slug += "_2"
        seen.add(slug)
        record = {
            "source": src["id"], "wiki": wiki, "title": title,
            "label": src["label"], "author": src["author"],
            "url": f"https://{wiki}.wikisource.org/wiki/{quote(title.replace(' ', '_'))}",
            "parts": part_list,
        }
        (out_dir / f"{slug}.json").write_text(json.dumps(record, ensure_ascii=False, indent=1), encoding="utf-8")
        saved += 1
    return saved


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", help="download a single source id")
    args = ap.parse_args()
    sources = json.loads(SOURCES.read_text(encoding="utf-8"))
    for src in sources:
        if args.only and src["id"] != args.only:
            continue
        print(f"{src['id']} ({src['wiki']}: {src['title']})")
        print(f"  saved {download_source(src)} texts")


if __name__ == "__main__":
    main()
