# One-shot baseline: first results

90 stories from the dev prompts, one per prompt, generated with `gemini-3.5-flash-lite` (`src/generation/baseline.py`). No outline, few-shot examples, verification or regeneration.

## Element coverage (automatic checker)

Share of requested elements the checker finds (`python -m checker`). `all elements present` is the story-level rate. These are checker estimates, not human labels: the checker is not yet validated against annotations (RQ3), and the lexical moral check is weak.

|      |   stories |   characters |   setting |   moral |   element coverage |   all elements present |
|:-----|----------:|-------------:|----------:|--------:|-------------------:|-----------------------:|
| 3-5  |        30 |         0.93 |      1.00 |    0.90 |               0.94 |                   0.83 |
| 6-8  |        30 |         0.90 |      1.00 |    0.93 |               0.93 |                   0.67 |
| 9-11 |        30 |         0.91 |      1.00 |    1.00 |               0.95 |                   0.80 |
| all  |        90 |         0.91 |      1.00 |    0.94 |               0.94 |                   0.77 |

## Readability of the generated stories

Mean per story (`src/readability/features.py`). `in target length` is the share of stories within the requested word range (3-5: 150-250, 6-8: 300-450, 9-11: 500-700).

|      |   words |   in target length |   words per sentence |   syllables per word |   share 4+ syllables |   LIX |
|:-----|--------:|-------------------:|---------------------:|---------------------:|---------------------:|------:|
| 3-5  |  192.43 |               0.97 |                 9.65 |                 2.05 |                 0.08 | 30.84 |
| 6-8  |  370.67 |               0.97 |                11.09 |                 2.08 |                 0.09 | 33.75 |
| 9-11 |  607.83 |               0.80 |                11.60 |                 2.12 |                 0.11 | 35.63 |
| all  |  390.31 |               0.91 |                10.78 |                 2.08 |                 0.10 | 33.41 |
