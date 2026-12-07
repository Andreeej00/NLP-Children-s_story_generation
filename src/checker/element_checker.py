"""Element-coverage checker (RQ2, RQ3): which requested elements does a generated story contain?

    from checker import check_story
    prompt = {"id": "p003", "characters": ["djevojčica Lejla", "mali medvjed"],
              "setting": "šumski proplanak", "moral": "Kad pogriješiš, izvini se."}
    check_story(story_text, prompt)
    # -> {"char_1": 1, "char_2": 1, "char_3": None, "setting": 1, "moral": 1,
    #     "moral_score": 0.67, "details": {...}}

The output columns match the rating sheet in docs/ANNOTATION_GUIDELINES.md (char_1..char_3,
setting, moral), so the checker can be scored against the human labels (RQ3) and used by the
generation pipeline to decide whether to regenerate (RQ2).

How each element is checked (mirrors section 1 of the guidelines):
    character   head-noun lemma (+ synonyms and diminutives from lexicon.SYNONYMS) or the name,
                matched by stem prefix against every token of the story. Present if mentioned
                at least MIN_MENTIONS times ("appears and does something", not just named once).
    setting     share of the setting's content words (dvorište bakine kuće -> dvorište, bakine,
                kuće) found in the story. Present if the share >= SETTING_SHARE.
    moral       "lexical":   share of the moral's content words found in the story (cheap, weak).
                "embedding": cosine similarity between the moral and the story's last sentences,
                             with sentence-transformers (pip install sentence-transformers;
                             model paraphrase-multilingual-MiniLM-L12-v2 or LaBSE).
                Present if the score >= MORAL_THRESHOLD. Thresholds are tuned on the dev set
                against the annotations; the defaults are a starting point.
"""

import re
from collections import Counter

from checker.lemmatize import get_lemmatizer
from checker.lexicon import content_words, same_word, split_character, variants

MIN_MENTIONS = 2
SETTING_SHARE = 0.5
MORAL_THRESHOLD = {"lexical": 0.4, "embedding": 0.45}
MORAL_TAIL_SENTENCES = 3
EMBEDDING_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

SENT_SPLIT_RE = re.compile(r"(?<=[.!?…])\s+")


class ElementChecker:
    def __init__(self, lemmatizer: str = "auto", moral: str = "lexical", min_mentions: int = MIN_MENTIONS,
                 setting_share: float = SETTING_SHARE, moral_threshold: float | None = None):
        self.lem = get_lemmatizer(lemmatizer)
        self.moral_backend = moral
        self.min_mentions = min_mentions
        self.setting_share = setting_share
        self.moral_threshold = MORAL_THRESHOLD[moral] if moral_threshold is None else moral_threshold
        self._embedder = None

    # ---- helpers -----------------------------------------------------------------------------

    def _lemmas(self, text: str) -> list[str]:
        return [l for l in self.lem.lemmas(text) if l[0].isalpha()]

    def _count(self, targets: set[str], story_lemmas: list[str]) -> int:
        """How many story tokens match any of the target words (stem-prefix match)."""
        target_stems = {self.lem.lemmas(t)[0] for t in targets}
        return sum(any(same_word(ts, sl) for ts in target_stems) for sl in story_lemmas)

    # ---- elements ----------------------------------------------------------------------------

    def check_character(self, phrase: str, story_lemmas: list[str], story_text: str) -> dict:
        heads, name = split_character(phrase)
        name_hits = len(re.findall(rf"\b{re.escape(name)}\w*", story_text)) if name else 0
        head_hits = 0
        if heads:
            head_hits = self._count(variants(heads[0]), story_lemmas)
        mentions = name_hits + head_hits if name else head_hits
        # a named character counts if the name alone is used enough; a generic one needs the noun
        return {"mentions": mentions, "name_hits": name_hits, "head_hits": head_hits,
                "present": int(mentions >= self.min_mentions)}

    def check_setting(self, setting: str, story_lemmas: list[str]) -> dict:
        words = content_words(setting)
        found = [w for w in words if self._count(variants(w), story_lemmas) > 0]
        share = len(found) / len(words) if words else 0.0
        return {"words": words, "found": found, "share": round(share, 2),
                "present": int(share >= self.setting_share)}

    def check_moral(self, moral: str, story_text: str, story_lemmas: list[str]) -> dict:
        if self.moral_backend == "embedding":
            score = self._moral_embedding(moral, story_text)
        else:
            words = content_words(moral)
            found = [w for w in words if self._count({w}, story_lemmas) > 0]
            score = len(found) / len(words) if words else 0.0
        return {"score": round(score, 3), "present": int(score >= self.moral_threshold)}

    def _moral_embedding(self, moral: str, story_text: str) -> float:
        if self._embedder is None:
            from sentence_transformers import SentenceTransformer, util  # noqa: F401

            self._embedder = SentenceTransformer(EMBEDDING_MODEL)
        from sentence_transformers import util

        sents = [s for s in SENT_SPLIT_RE.split(story_text.strip()) if s]
        tail = " ".join(sents[-MORAL_TAIL_SENTENCES:])
        emb = self._embedder.encode([moral, tail, story_text], convert_to_tensor=True)
        return float(max(util.cos_sim(emb[0], emb[1]), util.cos_sim(emb[0], emb[2])))

    # ---- whole story ---------------------------------------------------------------------------

    def check(self, story_text: str, prompt: dict) -> dict:
        story_lemmas = self._lemmas(story_text)
        chars = [self.check_character(c, story_lemmas, story_text) for c in prompt["characters"]]
        setting = self.check_setting(prompt["setting"], story_lemmas)
        moral = self.check_moral(prompt["moral"], story_text, story_lemmas)
        out = {f"char_{i}": (chars[i - 1]["present"] if i <= len(chars) else None) for i in (1, 2, 3)}
        out.update({"setting": setting["present"], "moral": moral["present"], "moral_score": moral["score"],
                    "details": {"characters": chars, "setting": setting, "moral": moral}})
        return out

    def coverage(self, result: dict) -> float:
        """Share of requested elements present (RQ2 metric)."""
        vals = [v for k, v in result.items() if k.startswith("char_") and v is not None]
        vals += [result["setting"], result["moral"]]
        return sum(vals) / len(vals)


_DEFAULT: ElementChecker | None = None


def check_story(story_text: str, prompt: dict, **kwargs) -> dict:
    global _DEFAULT
    if _DEFAULT is None or kwargs:
        _DEFAULT = ElementChecker(**kwargs)
    return _DEFAULT.check(story_text, prompt)


if __name__ == "__main__":
    demo = ("Lejla je šetala šumskim proplankom. Na proplanku je srela malog medvjeda. "
            "Lejla je slučajno zgazila medvjedov cvijet. „Izvini“, rekla je Lejla. Medvjed se nasmijao "
            "i pogriješiti nije bilo strašno, jer se Lejla izvinila.")
    p = {"id": "p003", "characters": ["djevojčica Lejla", "mali medvjed"], "setting": "šumski proplanak",
         "moral": "Kad pogriješiš, izvini se."}
    r = check_story(demo, p, lemmatizer="stem")
    print({k: v for k, v in r.items() if k != "details"})
    print(r["details"])
