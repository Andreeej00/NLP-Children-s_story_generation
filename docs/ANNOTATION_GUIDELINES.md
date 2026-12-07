# Annotation guidelines

How we rate generated stories. The test set has 30 prompts × 2 methods = 60 stories. These ratings are the gold labels for RQ2 and RQ3 and for the age predictor (main RQ).

**Who does what:**
- **Raters: Andrej and Elvir.** Each rates all 60 stories independently. Because the pair is fixed, Cohen's κ applies.
- **Selena** generates the stories, so she prepares the blind set but doesn't rate:
  - shuffle the 60 stories;
  - give them ids `s001`–`s060`;
  - share a sheet with each story and its prompt only;
  - keep the key file (story id → prompt id, method) to herself until both raters have finished.

Disagreements are resolved by discussion afterwards (see the proposal).

## Before you start

- **Rate blind.** You see the story and its prompt, never the method name. Don't try to guess which method produced a story.
- **Rate alone.** Don't discuss stories with the other rater until both have finished.
- **Read the prompt first,** then the whole story, then fill in every field.

## 1. Element presence (RQ2, RQ3)

For **each** requested element, mark `1` (present) or `0` (missing).

| Element | Present (1) if… | Missing (0) if… |
|---|---|---|
| Character | The character appears and does something in the story. Inflected forms (*vuka*, *vukom*), diminutives (*zečić* for *zec*), synonyms (*lija* for *lisica*) and pronouns referring to an already named character all count. | It's only mentioned in passing, or a different animal or person plays its role. |
| Setting | The story takes place there, or a clearly equivalent place (*proplanak u šumi* for *šumski proplanak*). | The place is only named once and the story happens elsewhere. |
| Moral | A reader can tell the lesson from the events or the ending. It doesn't have to be stated word for word. | The lesson is missing, the opposite of the requested one, or a different one. |

If you're unsure, mark `0` and add a short note.

## 2. Age suitability (main RQ)

Choose the **one** age group the story fits best: `3-5`, `6-8` or `9-11`. Judge the language and content, not the prompt's age group.

| Group | Typical signs |
|---|---|
| 3–5 | Very short sentences, everyday words, repetition, 1–2 characters, a simple and fully happy ending |
| 6–8 | Short paragraphs, some dialogue, a simple plot with a problem and a solution, a few less common words |
| 9–11 | Longer sentences, richer vocabulary, several events or characters, feelings and motives explained, an abstract moral |

## 3. Quality (1–5 each)

| Score | Fluency | Grammaticality (ijekavian Bosnian) | Moral clarity |
|---|---|---|---|
| 5 | Reads naturally, like a published story | No errors; consistent ijekavian | The lesson is clear and fits the events |
| 3 | Understandable, some awkward sentences | A few errors, or occasional ekavian/Croatian/Serbian words | The lesson is there but vague or only stated at the end |
| 1 | Hard to follow | Many errors, or mostly not Bosnian | No recognisable lesson |

Use 2 and 4 for in-between cases.

## Rating sheet

One row per story, saved as a CSV in `data/annotations/` (one file per rater):

```
story_id,rater,char_1,char_2,char_3,setting,moral,age_group,fluency,grammar,moral_clarity,note
s017,Andrej,1,1,,1,0,6-8,4,3,4,"moral only stated in the last line"
```

`char_1`–`char_3` follow the order of `characters` in the prompt. Leave `char_2`/`char_3` empty if the prompt has fewer characters.

## After rating

1. Compute agreement before discussing:
   - Cohen's κ for element presence;
   - quadratic-weighted κ for age group, since the groups are ordered and a 3-5 vs 9-11 disagreement is worse than 3-5 vs 6-8;
   - Spearman ρ for the quality scores.
2. Resolve disagreements together. Record the final label, but keep both original files, because κ is reported on the original ratings.
