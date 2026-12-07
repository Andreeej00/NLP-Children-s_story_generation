"""One-shot baseline (proposal, "Method"): one LLM call per prompt, with no outline, no few-shot
examples, no verification and no regeneration.

Uses the Gemini API free tier with Gemini 3.5 Flash Lite (500 requests/day free). Gemma 4 31B
(--model gemma-4-31b-it) was tried first but returned 503 "high demand" errors on the free tier.
Get a free key at https://aistudio.google.com/apikey and keep it out of the repo:

    pip install google-genai
    export GEMINI_API_KEY=...                                 # never commit the key
    python src/generation/baseline.py --list-models           # check the model id is available
    python src/generation/baseline.py --dry-run --limit 3     # print requests, no API call
    python src/generation/baseline.py --limit 3               # try 3 stories first
    python src/generation/baseline.py                         # all 90 dev prompts
    PYTHONPATH=src python -m checker --stories results/stories_baseline_dev.jsonl \
        --out results/checker_baseline_dev.csv

Output: one JSON object per line with story_id, prompt_id, method, text (the fields the checker
reads) plus model, date and token counts. Prompts already in the output file are skipped, so a
stopped run (crash, or the daily quota) continues where it left off.

The free tier limits requests and tokens per minute (Flash Lite: 15 RPM, 250K TPM), so the script waits
--min-interval seconds between calls and backs off on 429 errors.

Runs on the dev split by default. The 30 test prompts are rated blind by Andrej and Elvir
(docs/ANNOTATION_GUIDELINES.md), so test stories should only be generated once both methods
exist, then shuffled and anonymised with the method key kept from the raters. The main method must
use the same model as the baseline, so the comparison (RQ2) is fair.
"""

import argparse
import datetime as dt
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from prompt_template import SYSTEM, build_request  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
PROMPTS = ROOT / "data" / "prompts" / "prompts.jsonl"
MODEL = "gemini-3.5-flash-lite"
METHOD = "baseline"
MAX_OUTPUT_TOKENS = 4096  # longest target (700 words) is ~1,500 tokens
RETRIES_429 = 5


class DailyQuotaExceeded(Exception):
    pass


def load_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


def generate(client, prompt: dict, model: str, thinking: str) -> dict:
    from google.genai import errors, types

    cfg = {"system_instruction": SYSTEM, "max_output_tokens": MAX_OUTPUT_TOKENS}
    if thinking != "none":  # "minimal" = (almost) no thinking, "high" = full
        cfg["thinking_config"] = types.ThinkingConfig(thinking_level=thinking)

    for attempt in range(RETRIES_429 + 1):
        try:
            resp = client.models.generate_content(
                model=model,
                contents=build_request(prompt),
                config=types.GenerateContentConfig(**cfg),
            )
            break
        except (errors.ClientError, errors.ServerError) as e:
            # 429 = rate limit; 500/503 = the free-tier model is overloaded. Both are temporary.
            if e.code != 429 and e.code < 500:
                raise
            if e.code == 429 and ("per day" in str(e).lower() or "PerDay" in str(e)):
                raise DailyQuotaExceeded(str(e)) from e
            if attempt == RETRIES_429:
                raise
            wait = 30 * (attempt + 1)
            reason = "rate limited" if e.code == 429 else f"model busy ({e.code})"
            print(f"  {reason}, waiting {wait}s", file=sys.stderr)
            time.sleep(wait)

    cand = resp.candidates[0] if resp.candidates else None
    finish = cand.finish_reason.name if cand and cand.finish_reason else "NONE"
    text = (resp.text or "").strip()
    if finish != "STOP" or not text:
        raise RuntimeError(f"no complete story (finish_reason={finish})")
    usage = resp.usage_metadata
    return {
        "story_id": f"{METHOD}_{prompt['id']}",
        "prompt_id": prompt["id"],
        "method": METHOD,
        "age_group": prompt["age_group"],
        "text": text,
        "model": model,
        "thinking": thinking,
        "date": dt.date.today().isoformat(),
        "input_tokens": getattr(usage, "prompt_token_count", None),
        "output_tokens": getattr(usage, "candidates_token_count", None),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--split", default="dev", choices=["dev", "test"])
    ap.add_argument("--allow-test", action="store_true",
                    help="required with --split test (breaks rater blinding if a rater runs it)")
    ap.add_argument("--prompts", default=PROMPTS, type=Path)
    ap.add_argument("--out", type=Path, help="default: results/stories_baseline_<split>.jsonl")
    ap.add_argument("--model", default=MODEL, help=f"Gemini API model id (default {MODEL})")
    ap.add_argument("--thinking", default="minimal", choices=["minimal", "low", "medium", "high", "none"],
                    help="thinking level; 'none' sends no thinking config (default minimal)")
    ap.add_argument("--min-interval", default=8.0, type=float,
                    help="seconds between calls, to stay under the tokens-per-minute limit (default 8)")
    ap.add_argument("--limit", type=int, help="only the first N remaining prompts")
    ap.add_argument("--dry-run", action="store_true", help="print the requests, call nothing")
    ap.add_argument("--list-models", action="store_true", help="list model ids your key can use")
    args = ap.parse_args()

    if args.list_models:
        from google import genai

        client = genai.Client()  # keep a reference: the pager fetches lazily through it
        for m in client.models.list():
            if "generateContent" in (m.supported_actions or []):
                print(m.name.removeprefix("models/"))
        return 0

    if args.split == "test" and not args.allow_test:
        ap.error("test stories are rated blind; pass --allow-test only when both methods are ready")
    out = args.out or ROOT / "results" / f"stories_baseline_{args.split}.jsonl"

    prompts = [p for p in load_jsonl(args.prompts) if p["split"] == args.split]
    done = {s["prompt_id"] for s in load_jsonl(out)}
    todo = [p for p in prompts if p["id"] not in done][: args.limit]
    print(f"{len(prompts)} {args.split} prompts, {len(done)} already done, {len(todo)} to generate "
          f"with {args.model} -> {out}")

    if args.dry_run:
        print("\n--- system ---\n" + SYSTEM)
        for p in todo:
            print(f"\n--- {p['id']} ---\n{build_request(p)}")
        return 0

    from google import genai
    from google.genai import errors

    client = genai.Client()  # reads GEMINI_API_KEY (or GOOGLE_API_KEY)
    out.parent.mkdir(parents=True, exist_ok=True)
    failed = []
    with out.open("a", encoding="utf-8") as f:
        for i, p in enumerate(todo, 1):
            if i > 1:
                time.sleep(args.min_interval)
            try:
                story = generate(client, p, args.model, args.thinking)
            except DailyQuotaExceeded:
                print(f"daily quota reached after {i - 1} stories; run again tomorrow to continue",
                      file=sys.stderr)
                return 1
            except (errors.APIError, RuntimeError) as e:
                print(f"[{i}/{len(todo)}] {p['id']} FAILED: {e}", file=sys.stderr)
                failed.append(p["id"])
                continue
            f.write(json.dumps(story, ensure_ascii=False) + "\n")
            f.flush()
            print(f"[{i}/{len(todo)}] {p['id']} {p['age_group']}: {len(story['text'].split())} words")
    if failed:
        print(f"{len(failed)} failed ({', '.join(failed)}); run again to retry them", file=sys.stderr)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
