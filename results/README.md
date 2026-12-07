# Results

## Reproduce

```bash
python src/analysis/analyze_tales.py   # features.csv, tables/*.md, figures/*.png
python src/readability/baseline.py     # tables/baseline.md

# generation baseline (needs GEMINI_API_KEY, free tier)
python src/generation/baseline.py      # stories_baseline_dev.jsonl
PYTHONPATH=src python -m checker --stories results/stories_baseline_dev.jsonl --out results/checker_baseline_dev.csv
PYTHONPATH=src python src/evaluation/baseline_report.py   # tables/baseline_generation.md
```

## One-shot generation baseline: first results (M3)

- `stories_baseline_dev.jsonl`: 90 stories, one per dev prompt, generated with `gemini-3.5-flash-lite`. No outline, few-shot examples, verification or regeneration.
- `checker_baseline_dev.csv`: per-story element presence from `src/checker/`. It was run with the stem fallback because CLASSLA was not installed.
- `tables/baseline_generation.md`: coverage and readability per age group.

| | 3–5 | 6–8 | 9–11 | all |
|---|---|---|---|---|
| Element coverage (checker) | 0.94 | 0.93 | 0.95 | 0.94 |
| All elements present | 0.83 | 0.67 | 0.80 | 0.77 |
| Words per story | 192 | 371 | 608 | 390 |
| Words per sentence | 9.65 | 11.09 | 11.60 | 10.78 |
| LIX | 30.84 | 33.75 | 35.63 | 33.41 |

Takeaways:
- **Coverage is already high.** The one-shot baseline covers about 94% of the requested elements, which leaves little room for the main method on RQ2.
- **The checker's misses are mostly false negatives.** A story often introduces a character once by its noun and then only by an invented name (*žabica Kika*, *kornjača Hana*). The checker counts the noun, needs 2 mentions, and so marks the character missing. Real coverage is probably higher, and the 0.77 story-level rate is a lower bound. Counting the name after a "noun + name" introduction is the next checker fix (RQ3).
- **Readability rises with the age group,** in words per sentence, LIX and the share of long words (0.08 → 0.11). The model was told the age group, so this shows that it adapts its language. It is not yet evidence that the features predict human-rated age (RQ1).
- **Length:** 97% of the 3–5 and 6–8 stories are within the requested length, but only 80% of the 9–11 stories (mostly too long).

## Data analysis (Milestone 2)

- `tables/corpus_stats.md`: texts, words and sentences per source (150 texts, ~223k words). Word counts here count letters-only tokens, so they differ slightly from `n_words` in `data/processed/`.
- `tables/split_counts.md`: texts per label and split.
- `tables/feature_by_label.md`: mean (sd) of each readability feature per label.
- `figures/text_length.png`: text length per source.
- `figures/features_by_label.png`: readability features per label.

## Readability baseline: first results (M2)

Task: child-directed texts (folk + children) vs adult texts, using the Bosnian readability features in `src/readability/features.py`.

| Model | CV macro-F1 (train+val) | Test macro-F1 |
|---|---|---|
| Majority class | 0.43 ± 0.01 | 0.43 |
| LogReg: LIX only | 0.46 ± 0.06 | 0.42 |
| LogReg: all 5 features | 0.90 ± 0.04 | 0.77 |

Test set: 21 texts (16 child, 5 adult). `tables/baseline.md` also shows test accuracy per source and the coefficients.

Takeaways:
- Together, the features beat the majority baseline clearly. LIX alone does not: it mixes sentence length, which runs the wrong way here, with word length.
- Word length is the strongest signal: adult texts have about twice as many 4+ syllable words (0.09 vs 0.04 in folk tales).
- Sentence length runs *the wrong way*. Vuk's 19th-century tales have very long sentences (median about 24 words, chains of clauses joined by semicolons), while Ćorović's adult prose is dialogue-heavy with short ones.
- The one children's test text (Brlić-Mažuranić) is classified as adult. Literary children's prose has adult-like word length, so the features currently separate *oral folk style from literary style* at least as much as child from adult.
- Each label comes from one or two authors, and the test set is small (5 adult texts). With 21 test texts, one error moves macro-F1 by about 0.05–0.10. The CV figure (0.90 ± 0.04) is the steadier estimate. Treat all of this as a sanity check, not evidence for the main RQ. The real age-group predictor (3-5 / 6-8 / 9-11) will be trained on the team's rated stories.

Feature checks: `python tests/test_features.py` tests the syllable counter on ijekavian jat words (*mlijeko*, *vrijeme*, *prije*, *nije*), syllabic *r* (*prst*, *rđa*), and the sentence splitter.
