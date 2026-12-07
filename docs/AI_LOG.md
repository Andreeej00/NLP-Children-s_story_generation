# AI Usage Log

This file records the use of AI tools during the project.

| Date | Member | Tool | Where | How | Result |
|---|---|---|---|---|---|
| 25.10.2026 | Selena | ChatGPT | `CONTRIBUTIONS.md` | Asked for help structuring the initial division of team responsibilities. | Reviewed and adapted the proposed documentation. |
| 25.10.2026 | Selena | ChatGPT | `docs/AI_LOG.md` | Asked for help formatting the AI usage log in GitHub Markdown. | Prepared this log template and reviewed its format. |
| 08.11.2026 | Andrej | Claude Code | `src/data/`, `data/` | Asked for help finding public-domain tales on Wikisource and writing the download and cleaning scripts. | Scripts generated; I reviewed the sources, filters, and the dropped-texts log. |
| 08.11.2026 | Andrej | Claude Code | `src/readability/`, `src/analysis/`, `results/` | Asked for help writing the readability features (syllable counter with ijekavian jat and syllabic r), the analysis tables and charts, and the readability baseline. | Code generated; I checked the syllable counts on sample words, the charts, and the sentence-length outliers in Vuk's tales. |
| 08.11.2026 | Andrej | Claude Code | `src/`, `data/`, `results/` | Asked for a code review of the data and readability branches before merging. | Review found and fixed bugs in punctuation cleaning, chapter order, play/poem filters and the syllable counter; I decided to exclude three stereotype-based tales; baseline re-run (test macro-F1 0.94 → 0.77). |
| 08.11.2026 | Andrej | Claude Code | `data/prompts/`, `docs/ANNOTATION_GUIDELINES.md`, Dataset section draft | Asked for a prompt format, a first batch of prompts, annotation guidelines and a Dataset section draft. | I reviewed the prompts for ijekavian language and age fit, and edited the drafts before use. |
| 16.11.2026 | Elvir | Claude | data/prompts/prompts.jsonl (p083–p120) | Asked to write dev prompts following data/prompts/README.md | Checked them, replaced p114 (known fable), ran check_prompts.py |
| 16.11.2026 | Elvir | Claude | src/checker/, src/evaluation/checker_eval.py, tests/test_checker.py | Asked for a first version of the element checker and checker evaluation | Ran the tests, will tune thresholds and extend it myself |
| 01.12.2026 | Andrej | Claude Code | Introduction and Literature Review drafts | Asked for drafts of the Introduction and Literature Review from the repo contents, with sources checked online. | Sources were looked up online (authors, venue, pages, DOI); I review the drafts before adding them to the paper. |
| 01.12.2026 | Andrej | Claude Code | `src/generation/`, `src/evaluation/baseline_report.py`, `docs/PIPELINE.md` | Asked for the one-shot baseline script, a report of coverage and readability per age group, and a pipeline diagram; then to switch the script to a free model on the Gemini API free tier. Gemma 4 31B returned 503 errors, so I switched to Gemini 3.5 Flash Lite. | Tested with a dry run and a mocked API; I decided to run it on dev prompts only to keep the test set blind. |
