# Prompt set

Structured prompts for story generation. Both the baseline (one-shot) and the main method (plan → write → verify → score) generate one story per prompt.

**Status:** complete. 120 prompts, 40 per age group: 30 frozen test prompts (p001–p030, 10 per group) and 90 dev prompts (30 per group), written by Andrej (p001–p045), Selena (p046–p082) and Elvir (p083–p120).

## Format

One JSON object per line in `prompts.jsonl`:

```json
{"id": "p011", "age_group": "6-8", "characters": ["lisica", "jež", "vrana"],
 "setting": "šuma na planini Igman", "moral": "Laž se na kraju uvijek otkrije.",
 "split": "test", "author": "Andrej"}
```

| Field | Rule |
|---|---|
| `id` | `p` + 3 digits, unique. Continue from the last id. |
| `age_group` | `3-5`, `6-8` or `9-11` |
| `characters` | 1–3 short noun phrases in nominative singular, ijekavian (`zečić`, `djevojčica Lejla`). The element checker matches the head noun (by lemma, synonyms and diminutives) or the name. |
| `setting` | A short place description (`obala rijeke Une`) |
| `moral` | One sentence in ijekavian Bosnian |
| `split` | `test` (frozen) or `dev` |
| `author` | Who wrote the prompt |

## Rules for writing prompts

- **Match the age group.**
  - 3–5: 1–2 characters, a concrete everyday moral (sharing, saying sorry).
  - 6–8: 2–3 characters, simple social morals (honesty, keeping promises).
  - 9–11: 2–3 characters, more abstract morals (fair play, diversity, nature).
- **Vary the prompts.** Mix animals, children with Bosnian names, adults and objects, and mix nature, village and city settings. Don't reuse the same characters with the same setting; the checker script flags this.
- **Write in ijekavian Bosnian:** *lijep*, *djevojčica*, *mlijeko*, not *lep* or *devojčica*.
- **Avoid content unsuitable for children:** violence, fear as the point of the story, and stereotypes about ethnic or religious groups.

## Test set (frozen)

`p001`–`p030` are the test set: 10 per age group. **Do not edit them**, because both methods and all annotations depend on them. `check_prompts.py` stores a fingerprint of the test set and fails if any test prompt changes. If a test prompt has a real problem, agree on the change as a team, update `TEST_SHA256` with the value the script prints, and note it in the commit message.

The test prompts avoid character and moral combinations from famous fables (e.g. fox and crow, hare and tortoise), which an LLM could retell from memory.

## Adding prompts (dev)

Each member adds dev prompts until every age group has 40 (30 dev + 10 test). Then run:

```bash
python src/data/check_prompts.py
```

It checks the fields, unique ids, the 10-per-group test set and duplicate prompts, and prints the counts per group.
