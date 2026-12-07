"""Validate data/prompts/prompts.jsonl. Run after adding prompts:

    python src/data/check_prompts.py

Checks the fields, age groups and ids; that the test set has exactly 10 prompts per age group
and has not been changed (fingerprint); and that no two prompts share the same characters and
setting. Prints the counts per group.
"""

import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

PROMPTS = Path(__file__).resolve().parents[2] / "data" / "prompts" / "prompts.jsonl"
FIELDS = {"id", "age_group", "characters", "setting", "moral", "split", "author"}
AGE_GROUPS = ["3-5", "6-8", "9-11"]
TEST_PER_GROUP = 10
TARGET_PER_GROUP = 40
ID_RE = re.compile(r"p\d{3}")
# Fingerprint of the frozen test set (p001-p030). If the team agrees to change a test prompt,
# update it with the value this script prints, and say so in the commit message.
TEST_SHA256 = "891d4b07933e4279cff8f51b5485e2f8c677b1e064d2920cc92e65a690228a47"


def test_fingerprint(rows: list[dict]) -> str:
    test = sorted((p for p in rows if p.get("split") == "test"), key=lambda p: p.get("id", ""))
    blob = "\n".join(json.dumps(p, ensure_ascii=False, sort_keys=True) for p in test)
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()


def main() -> int:
    errors, rows = [], []
    for n, line in enumerate(PROMPTS.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        try:
            p = json.loads(line)
        except json.JSONDecodeError as e:
            errors.append(f"line {n}: invalid JSON ({e})")
            continue
        if not isinstance(p, dict):
            errors.append(f"line {n}: must be a JSON object")
            continue
        rows.append(p)
        where = f"line {n} ({p.get('id', '?')})"
        if set(p) != FIELDS:
            errors.append(f"{where}: fields must be exactly {sorted(FIELDS)}")
            continue
        if not all(isinstance(p[f], str) for f in FIELDS - {"characters"}):
            errors.append(f"{where}: all fields except characters must be strings")
            continue
        if not ID_RE.fullmatch(p["id"]):
            errors.append(f"{where}: id must look like p001")
        if p["age_group"] not in AGE_GROUPS:
            errors.append(f"{where}: age_group must be one of {AGE_GROUPS}")
        if p["split"] not in ("dev", "test"):
            errors.append(f"{where}: split must be 'dev' or 'test'")
        if not (isinstance(p["characters"], list) and 1 <= len(p["characters"]) <= 3
                and all(isinstance(c, str) and c.strip() for c in p["characters"])):
            errors.append(f"{where}: characters must be a list of 1-3 non-empty strings")
        if not p["setting"].strip() or not p["moral"].strip():
            errors.append(f"{where}: setting and moral must not be empty")

    ids = Counter(p.get("id") for p in rows)
    errors += [f"duplicate id {i}" for i, c in ids.items() if c > 1]
    combos = Counter((tuple(sorted(p.get("characters", []))), p.get("setting")) for p in rows)
    errors += [f"duplicate characters+setting: {c}" for c, k in combos.items() if k > 1]

    counts = Counter((p.get("age_group"), p.get("split")) for p in rows)
    for g in AGE_GROUPS:
        if counts[(g, "test")] != TEST_PER_GROUP:
            errors.append(f"test set must have {TEST_PER_GROUP} prompts for {g}, has {counts[(g, 'test')]}")

    fingerprint = test_fingerprint(rows)
    if fingerprint != TEST_SHA256:
        errors.append("the frozen test set (p001-p030) was changed. If the team agreed to this, set "
                      f"TEST_SHA256 = \"{fingerprint}\" in this script.")

    print(f"{'age':6} {'test':>5} {'dev':>5} {'total':>6}  (target {TARGET_PER_GROUP} per group)")
    for g in AGE_GROUPS:
        t, d = counts[(g, "test")], counts[(g, "dev")]
        print(f"{g:6} {t:5} {d:5} {t + d:6}")
    if errors:
        print("\n".join(["", "ERRORS:"] + errors))
        return 1
    print("\nOK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
