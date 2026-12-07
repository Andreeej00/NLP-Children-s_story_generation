"""First results for the one-shot baseline: element coverage (checker) and readability per age group.

    PYTHONPATH=src python src/evaluation/baseline_report.py \
        --stories results/stories_baseline_dev.jsonl --checker results/checker_baseline_dev.csv

Writes results/tables/baseline_generation.md. Coverage comes from the automatic checker, not from
human ratings. The checker is not yet validated (RQ3), and the lexical moral check is weak.
"""

import argparse
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from readability.features import extract_features  # noqa: E402

GROUPS = ["3-5", "6-8", "9-11"]
TARGET = {"3-5": (150, 250), "6-8": (300, 450), "9-11": (500, 700)}  # matches prompt_template.LENGTH


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stories", default=ROOT / "results" / "stories_baseline_dev.jsonl", type=Path)
    ap.add_argument("--checker", default=ROOT / "results" / "checker_baseline_dev.csv", type=Path)
    ap.add_argument("--out", default=ROOT / "results" / "tables" / "baseline_generation.md", type=Path)
    args = ap.parse_args()

    stories = pd.DataFrame([json.loads(l) for l in args.stories.read_text(encoding="utf-8").splitlines()
                            if l.strip()])
    chk = pd.read_csv(args.checker)
    df = stories.merge(chk.drop(columns=["prompt_id", "method"], errors="ignore"), on="story_id")
    if len(df) < len(stories):
        print(f"warning: {len(stories) - len(df)} stories have no checker row", file=sys.stderr)

    feats = pd.DataFrame([extract_features(t) for t in df["text"]])
    df = pd.concat([df.reset_index(drop=True), feats], axis=1)
    df["in_length"] = [TARGET[g][0] <= n <= TARGET[g][1] for g, n in zip(df["age_group"], df["n_words"])]

    char_cols = ["char_1", "char_2", "char_3"]
    df["chars_present"] = df[char_cols].sum(axis=1, min_count=1)
    df["chars_total"] = df[char_cols].notna().sum(axis=1)
    df["all_present"] = df["coverage"] >= 1.0

    def summarise(g: pd.DataFrame) -> dict:
        return {
            "stories": len(g),
            "characters": g["chars_present"].sum() / g["chars_total"].sum(),
            "setting": g["setting"].mean(),
            "moral": g["moral"].mean(),
            "element coverage": g["coverage"].mean(),
            "all elements present": g["all_present"].mean(),
        }

    def readab(g: pd.DataFrame) -> dict:
        return {
            "words": g["n_words"].mean(),
            "in target length": g["in_length"].mean(),
            "words per sentence": g["avg_sentence_len"].mean(),
            "syllables per word": g["avg_word_syll"].mean(),
            "share 4+ syllables": g["long_word_share"].mean(),
            "LIX": g["lix"].mean(),
        }

    rows = [(grp, df[df["age_group"] == grp]) for grp in GROUPS] + [("all", df)]
    cov = pd.DataFrame({name: summarise(g) for name, g in rows if len(g)}).T
    rea = pd.DataFrame({name: readab(g) for name, g in rows if len(g)}).T
    cov["stories"] = cov["stories"].astype(int).astype(str)  # keep floatfmt off the count

    model = ", ".join(sorted(df["model"].unique())) if "model" in df else "?"
    md = [
        "# One-shot baseline: first results",
        "",
        f"{len(df)} stories from the dev prompts, one per prompt, generated with `{model}` "
        "(`src/generation/baseline.py`). No outline, few-shot examples, verification or regeneration.",
        "",
        "## Element coverage (automatic checker)",
        "",
        "Share of requested elements the checker finds (`python -m checker`). `all elements present` "
        "is the story-level rate. These are checker estimates, not human labels: the checker is not "
        "yet validated against annotations (RQ3), and the lexical moral check is weak.",
        "",
        cov.to_markdown(floatfmt=".2f"),
        "",
        "## Readability of the generated stories",
        "",
        "Mean per story (`src/readability/features.py`). `in target length` is the share of stories "
        "within the requested word range (3-5: 150-250, 6-8: 300-450, 9-11: 500-700).",
        "",
        rea.to_markdown(floatfmt=".2f"),
        "",
    ]
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    sys.exit(main())
