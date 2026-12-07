"""Run the element checker over a file of generated stories.

    python -m checker --stories results/stories.jsonl --out results/checker.csv
    python -m checker --stories results/stories.jsonl --moral embedding --lemmatizer classla

Stories: one JSON object per line with at least "story_id", "prompt_id" and "text"
(extra fields such as "method" are copied to the output). Prompts come from
data/prompts/prompts.jsonl. The output CSV has the rating-sheet columns
(story_id, char_1..char_3, setting, moral) plus moral_score and coverage, so it can be compared
with data/annotations/*.csv by src/evaluation/checker_eval.py.
"""

import argparse
import csv
import json
import sys
from pathlib import Path

from checker.element_checker import ElementChecker

ROOT = Path(__file__).resolve().parents[2]
PROMPTS = ROOT / "data" / "prompts" / "prompts.jsonl"


def load_jsonl(path: Path) -> list[dict]:
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stories", required=True, type=Path)
    ap.add_argument("--prompts", default=PROMPTS, type=Path)
    ap.add_argument("--out", default=ROOT / "results" / "checker.csv", type=Path)
    ap.add_argument("--lemmatizer", default="auto", choices=["auto", "classla", "stem"])
    ap.add_argument("--moral", default="lexical", choices=["lexical", "embedding"])
    ap.add_argument("--min-mentions", default=None, type=int)
    args = ap.parse_args()

    prompts = {p["id"]: p for p in load_jsonl(args.prompts)}
    kw = {"lemmatizer": args.lemmatizer, "moral": args.moral}
    if args.min_mentions is not None:
        kw["min_mentions"] = args.min_mentions
    checker = ElementChecker(**kw)

    rows = []
    for s in load_jsonl(args.stories):
        p = prompts.get(s["prompt_id"])
        if p is None:
            print(f"skip {s.get('story_id')}: unknown prompt {s['prompt_id']}", file=sys.stderr)
            continue
        r = checker.check(s["text"], p)
        rows.append({"story_id": s["story_id"], "prompt_id": s["prompt_id"], "method": s.get("method", ""),
                     **{k: v for k, v in r.items() if k != "details"}, "coverage": round(checker.coverage(r), 3)})

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    cov = sum(r["coverage"] for r in rows) / max(len(rows), 1)
    print(f"{len(rows)} stories, mean element coverage {cov:.3f} -> {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
