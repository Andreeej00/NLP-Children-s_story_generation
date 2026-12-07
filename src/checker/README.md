# Element checker

Checks whether a generated story contains the characters, setting and moral from its prompt
(Elvir's part: element-coverage checker, RQ2 and RQ3).

## Use

```python
from checker import check_story
r = check_story(story_text, prompt)          # prompt = one row of data/prompts/prompts.jsonl
r["char_1"], r["setting"], r["moral"]        # 1 / 0, same columns as the rating sheet
r["details"]                                 # mention counts, matched words, moral score
```

Batch over a story file (`story_id`, `prompt_id`, `text`, optional `method` per line):

```bash
python -m checker --stories results/stories.jsonl --out results/checker.csv
python src/evaluation/checker_eval.py --annotations data/annotations/Andrej.csv data/annotations/Elvir.csv
```

Run from the repo root with `PYTHONPATH=src` (PowerShell: `$env:PYTHONPATH="src"`).

## How it works

| Element | Rule | Mirrors guideline |
|---|---|---|
| Character | Head-noun lemma + synonyms/diminutives (`lexicon.SYNONYMS`) or the name, stem-prefix matched; present if ≥ `MIN_MENTIONS` (2) mentions | inflected forms, diminutives, synonyms count; "only mentioned in passing" = missing |
| Setting | Share of the setting's content words found in the story ≥ `SETTING_SHARE` (0.5) | equivalent place counts |
| Moral | `lexical`: share of the moral's content words in the story; `embedding`: cosine similarity (sentence-transformers) between the moral and the story / its last sentences | lesson can be told from the events, not word for word |

Lemmatisation: CLASSLA when installed (`pip install classla`, then
`python -c "import classla; classla.download('hr')"`), otherwise a rule-based stemmer
(`lemmatize.StemLemmatizer`) so tests and quick runs work without it.

## Still to do

- Tune `MIN_MENTIONS`, `SETTING_SHARE` and the moral threshold on the dev-set annotations.
- Try the `embedding` moral backend (`--moral embedding`) and compare with `lexical` in `results/tables/checker_eval.md`.
- Extend `lexicon.SYNONYMS` when new characters are added to the prompts.
- Hook `check_story` into Selena's regeneration loop (regenerate while `coverage < 1`, max 3 attempts).
