# Pipeline (draft)

How a story is produced and scored. The **baseline** is a single LLM call. The **main method** is
*plan → write → verify → regenerate → score*. Both share the same request template
(`src/generation/prompt_template.py`) and the same model, Gemini 3.5 Flash Lite (`gemini-3.5-flash-lite`)
through the free tier of the Gemini API. Differences therefore come from the method, not the wording or the model.

```mermaid
flowchart LR
    P["Structured prompt<br/>characters · setting · moral · age group<br/><i>data/prompts/prompts.jsonl</i>"]

    subgraph BASE["Baseline (one-shot)"]
        B["One LLM call<br/>Gemini 3.5 Flash Lite, free tier<br/><i>src/generation/baseline.py</i>"]
    end

    subgraph MAIN["Main method"]
        PL["1. Plan<br/>outline that names<br/>every requested element"]
        W["2. Write<br/>ijekavian Bosnian story<br/>+ 2–3 public-domain tales<br/>as few-shot style examples"]
        V{"3. Verify<br/>element checker<br/>lemma · synonyms · diminutives<br/>moral similarity<br/><i>src/checker/</i>"}
        R["Regenerate<br/>name the missing<br/>elements explicitly"]
        PL --> W --> V
        V -- "element missing<br/>and attempts < 3" --> R --> W
    end

    S["4. Score<br/>Bosnian readability features<br/>→ predicted age group<br/><i>src/readability/</i>"]
    O["Story + element coverage<br/>+ predicted age group"]

    P --> B --> S
    P --> PL
    V -- "all present<br/>or 3 attempts" --> S
    S --> O
```

## Status (M3)

| Step | Status | Where |
|---|---|---|
| Prompt set (120 prompts, 30 frozen test) | done | `data/prompts/` |
| Baseline (one-shot generation, Gemini 3.5 Flash Lite) | done: 90 dev stories, element coverage 0.94 (checker) | `src/generation/baseline.py`, `results/tables/baseline_generation.md` |
| 1–2. Plan and write with few-shot tales | to do | tales in `data/processed/` |
| 3. Element checker | first version | `src/checker/` |
| Regeneration loop (max 3 attempts) | to do | uses `checker.coverage(...) < 1` |
| 4. Readability features | done | `src/readability/features.py` |
| 4. Age-group predictor | to do (needs rated stories) | `src/readability/` |

## Evaluation

- **Test prompts:** both methods generate one story per test prompt (30 × 2 = 60 stories).
- **Blind rating:** the stories are shuffled and anonymised, then rated blind by two raters (`docs/ANNOTATION_GUIDELINES.md`).
- **RQ2:** element coverage, baseline vs main method.
- **RQ3:** checker precision, recall and F1 against the human labels.
- **RQ1:** readability features vs the human-rated age group.
