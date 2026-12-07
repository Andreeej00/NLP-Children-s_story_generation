"""RQ3: how well does the element checker agree with the human raters?

    python src/evaluation/checker_eval.py --checker results/checker.csv \
        --annotations data/annotations/Andrej.csv data/annotations/Elvir.csv

Compares the checker's char_1..char_3 / setting / moral columns with the raters' columns from
the rating sheet (docs/ANNOTATION_GUIDELINES.md). With two annotation files the gold label is
their agreement (rows where the raters disagree are skipped for that element, since those are
resolved by discussion); pass --gold data/annotations/final.csv to use resolved labels instead.
Prints precision, recall and F1 per element and overall, and writes results/tables/checker_eval.md.
"""

import argparse
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ELEMENTS = ["char_1", "char_2", "char_3", "setting", "moral"]


def read_csv(path: Path) -> dict[str, dict]:
    with path.open(encoding="utf-8") as f:
        return {r["story_id"]: r for r in csv.DictReader(f)}


def to_int(v: str | None) -> int | None:
    return None if v in (None, "", "None") else int(float(v))


def prf(tp: int, fp: int, fn: int) -> tuple[float, float, float]:
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    f = 2 * p * r / (p + r) if p + r else 0.0
    return p, r, f


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--checker", default=ROOT / "results" / "checker.csv", type=Path)
    ap.add_argument("--annotations", nargs="+", type=Path, default=[])
    ap.add_argument("--gold", type=Path, help="resolved labels; overrides --annotations")
    ap.add_argument("--out", default=ROOT / "results" / "tables" / "checker_eval.md", type=Path)
    args = ap.parse_args()

    pred = read_csv(args.checker)
    raters = [read_csv(args.gold)] if args.gold else [read_csv(a) for a in args.annotations]
    if not raters:
        ap.error("give --gold or at least one --annotations file")

    counts = {e: [0, 0, 0, 0] for e in ELEMENTS}  # tp, fp, fn, tn
    for sid, p in pred.items():
        if any(sid not in r for r in raters):
            continue
        for e in ELEMENTS:
            labels = {to_int(r[sid].get(e)) for r in raters}
            if len(labels) != 1 or None in labels:  # raters disagree or element not requested
                continue
            gold, got = labels.pop(), to_int(p.get(e))
            if got is None:
                continue
            idx = 0 if gold and got else 1 if got else 2 if gold else 3
            counts[e][idx] += 1

    lines = ["| Element | n | TP | FP | FN | Precision | Recall | F1 |", "|---|---|---|---|---|---|---|---|"]
    tot = [0, 0, 0, 0]
    for e in ELEMENTS + ["characters (all)", "all"]:
        if e == "characters (all)":
            c = [sum(counts[k][i] for k in ("char_1", "char_2", "char_3")) for i in range(4)]
        elif e == "all":
            c = tot
        else:
            c = counts[e]
            tot = [tot[i] + c[i] for i in range(4)]
        p, r, f = prf(c[0], c[1], c[2])
        lines.append(f"| {e} | {sum(c)} | {c[0]} | {c[1]} | {c[2]} | {p:.2f} | {r:.2f} | {f:.2f} |")
    table = "\n".join(lines)
    print(table)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text("# Checker vs human raters (RQ3)\n\n" + table + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
