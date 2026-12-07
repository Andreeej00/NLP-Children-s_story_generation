# Pričaonica — Bosnian Children's Story Generation

**Course:** IT 3004 — Introduction to Natural Language Processing  
**Institution:** International Burch University  
**Academic Year:** 2026/2027

## Team
- Selena Huseinbašić — Generation pipeline and demo
- Elvir Pandur — Element checker and evaluation
- Andrej Mičić — Dataset and readability prediction

## Drive
https://drive.google.com/drive/folders/1n3Re7ywIVot3SaEs-qfP0O3DNISWpw6N

## Overview
Pričaonica generates short children's stories in ijekavian Bosnian based on specified characters, settings, morals, and age groups (3–5, 6–8, 9–11).

The pipeline verifies requested elements, regenerates stories when necessary, and predicts age suitability using Bosnian readability features.

## Method
- **Baseline:** One-shot LLM generation.
- **Main method:** Plan, generate, verify, regenerate (up to 3 attempts), and score readability.

## Research Questions
1. Can readability features predict story age suitability?
2. Does verification and regeneration improve element coverage?
3. How accurately does the element checker match human judgments?

## Evaluation
- Element coverage
- Checker precision, recall, and F1
- Age prediction performance
- Human-rated story quality
- Inter-annotator agreement

A held-out test set contains 30 prompts, with 10 per age group.

## Deliverables
- Story generation and verification pipeline
- Bosnian readability module and age predictor
- CLI or web demo
- Prompt dataset and annotated stories
- Final research report

## Repository layout
| Path | Contents |
|---|---|
| `data/` | Public-domain tale corpus (raw, cleaned, train/val/test splits) and the prompt set ([data/README.md](data/README.md), [data/prompts/README.md](data/prompts/README.md)) |
| `src/data/` | Tale download and cleaning, prompt validation |
| `src/analysis/` | Corpus analysis tables and charts |
| `src/readability/` | Bosnian readability features and the readability baseline |
| `src/checker/` | Element-coverage checker |
| `src/generation/` | Story generation: the one-shot baseline and the shared request template |
| `src/evaluation/` | Checker evaluation and the baseline report |
| `results/` | Tables, figures, generated stories and checker output ([results/README.md](results/README.md)) |
| `tests/` | Tests for the readability features and the checker |

## Quick start
```bash
pip install -r requirements.txt
python tests/test_features.py && python tests/test_checker.py
python src/data/check_prompts.py
```
Generation uses the free tier of the Gemini API: set `GEMINI_API_KEY` in your shell (never commit it) and see [results/README.md](results/README.md) for the full run. Optional checker backends: `classla` (lemmatisation) and `sentence-transformers` (moral similarity).

## Documentation
- [Pipeline diagram (draft)](docs/PIPELINE.md)
- [Annotation guidelines](docs/ANNOTATION_GUIDELINES.md)
- [Contributions](CONTRIBUTIONS.md)
- [AI Usage Log](docs/AI_LOG.md)

## License
Original project materials will be released under appropriate open licenses. Third-party resources remain subject to their respective licenses.
