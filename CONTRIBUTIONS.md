# Contributions

This document describes the initial division of responsibilities within the team.

| Member | Main Responsibility | Additional Contributions |
|---|---|---|
| Selena | Generation pipeline, prompting, LLM integration, regeneration loop, and demo | Repository setup and README |
| Elvir | Element-coverage checker, CLASSLA lemmatisation, synonym and diminutive matching, and moral similarity | Checker evaluation (RQ2, RQ3) |
| Andrej | Public-domain tale collection and cleaning, prompt set, and annotation guidelines | Readability features and age predictor (main RQ) |

### Andrej — done for M3 (mid-semester check-in)
- **Tale corpus** (`data/`, `src/data/download_tales.py`, `src/data/clean_tales.py`): downloaded 188 Wikisource pages from four sources. Cleaned them to plain Latin-script text (markup removal, Cyrillic transliteration, chapter joining, poem/play/duplicate filters, stereotype exclusions). Split the remaining 150 texts into train/val/test, and documented sources and licences in `data/README.md`.
- **Readability features** (`src/readability/features.py`, `tests/test_features.py`): syllable counter for ijekavian (long jat, syllabic *r*), sentence and word length, share of 4+ syllable words, and LIX, with tests.
- **Data analysis** (`src/analysis/analyze_tales.py`): corpus, split and feature tables, and text-length and feature-distribution charts in `results/`.
- **Readability baseline** (`src/readability/baseline.py`): child-directed vs adult texts. Logistic regression reaches CV macro-F1 0.90 vs 0.43 for the majority class, with the confounds analysed in `results/README.md`.
- **Prompt set v1** (`data/prompts/`, `src/data/check_prompts.py`): prompt format, frozen 30-prompt test set (10 per age group), first 15 dev prompts, and a validation script.
- **Annotation guidelines** (`docs/ANNOTATION_GUIDELINES.md`).
- **Paper:** draft of the Dataset section, plus a first draft of the Introduction and Literature Review.
- **One-shot generation baseline** (`src/generation/baseline.py`, `src/generation/prompt_template.py`): one call per dev prompt to Gemini 3.5 Flash Lite (free tier of the Gemini API), with a shared request template for the main method to reuse. Runs on the dev split so the test set stays blind for rating. Taken over from Selena's part for M3.
- **Baseline report** (`src/evaluation/baseline_report.py`): element coverage from Elvir's checker and readability features per age group, written to `results/tables/baseline_generation.md`.
- **Draft pipeline diagram** (`docs/PIPELINE.md`): baseline vs plan → write → verify → regenerate → score, with the M3 status of each step.

### Selena — done for M3 (mid-semester check-in)
- **Dev prompts** (`data/prompts/prompts.jsonl`, p046–p082): 37 dev prompts (12 / 12 / 13 per age group) following the rules in `data/prompts/README.md`.

### Elvir — done for M3 (mid-semester check-in)
- **Dev prompts** (`data/prompts/prompts.jsonl`, p083–p120): 38 dev prompts (13 / 13 / 12 per age group) following the rules in `data/prompts/README.md`; replaced a prompt that matched a known fable; `check_prompts.py` passes.
- **Element-coverage checker, first version** (`src/checker/`): checks whether a story contains the requested characters, setting and moral. Characters are matched by lemma or name, with synonyms and diminutives from a hand-made lexicon (`lexicon.py`), and count as present after at least 2 mentions. The setting is matched by the share of its content words found in the story. The moral is checked lexically for now, with an optional embedding-similarity backend. Lemmatisation uses CLASSLA when installed, with a rule-based stemmer as a fallback. The output uses the same columns as the rating sheet (`char_1`–`char_3`, `setting`, `moral`).
- **Batch run** (`python -m checker`): runs the checker over a file of generated stories and writes `results/checker.csv` with per-story element coverage.
- **Checker evaluation script** (`src/evaluation/checker_eval.py`): precision, recall and F1 per element against the human annotations (RQ3); ready to run once the stories are rated.
- **Tests** (`tests/test_checker.py`): matching of inflected forms, synonyms and the fleeting *a*, and present and missing elements.
- **Next:** tune the thresholds on dev-set annotations, test the CLASSLA and embedding backends, extend the lexicon, and connect the checker to the regeneration loop with Selena.

## Collaboration

All team members contribute to integration, testing, and project documentation. Responsibilities may be adjusted as the project progresses.

This document will be updated to reflect actual contributions.

