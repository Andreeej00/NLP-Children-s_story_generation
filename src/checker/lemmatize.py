"""Lemmatisation for the element checker.

    from checker.lemmatize import get_lemmatizer
    lem = get_lemmatizer()            # CLASSLA if installed, otherwise the rule-based stemmer
    lem.lemmas("Lisica je vidjela zečića.")   # -> ["lisica", "biti", "vidjeti", "zečić", "."]

Two backends:
    ClasslaLemmatizer   CLASSLA (hr/bs model), proper lemmas. Install: pip install classla, then
                        python -c "import classla; classla.download('hr')"  (bs model is smaller
                        but hr has better coverage; both are fine for ijekavian text).
    StemLemmatizer      fallback without any dependency: lowercases and strips common nominal
                        and adjectival endings. Not real lemmas, but prefix matching in
                        lexicon.same_word() makes it good enough for tests and quick runs.

Both return one string per token, in text order. Punctuation is kept so callers can count
sentences if they want to.
"""

import re

WORD_RE = re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)?|[.!?…,;:]")

# endings stripped by the fallback stemmer, longest first; the stem must keep >= MIN_STEM letters
_ENDINGS = sorted(
    {"ima", "ama", "om", "em", "og", "eg", "oj", "ih", "im", "iti", "ati", "eti", "iš", "aš", "eš",
     "la", "lo", "li", "le", "u", "a", "e", "i", "o"},
    key=len, reverse=True,
)
MIN_STEM = 3


class StemLemmatizer:
    """Rule-based fallback. stem('lisicom') -> 'lisic', stem('bakine') -> 'bakin'."""

    name = "stem"

    @staticmethod
    def stem(word: str) -> str:
        w = word.lower().replace("’", "").replace("'", "")
        for end in _ENDINGS:
            if w.endswith(end) and len(w) - len(end) >= MIN_STEM:
                return w[: -len(end)]
        return w

    def lemmas(self, text: str) -> list[str]:
        return [self.stem(t) if t[0].isalpha() else t for t in WORD_RE.findall(text)]


class ClasslaLemmatizer:
    name = "classla"

    def __init__(self, lang: str = "hr"):
        import classla  # noqa: F401  (import error -> caller falls back)

        self.nlp = classla.Pipeline(lang, processors="tokenize,pos,lemma", logging_level="ERROR")

    def lemmas(self, text: str) -> list[str]:
        doc = self.nlp(text)
        return [w.lemma.lower() for s in doc.sentences for w in s.words]


_CACHE: dict[str, object] = {}


def get_lemmatizer(backend: str = "auto"):
    """backend: 'auto' (CLASSLA if available), 'classla' or 'stem'. Instances are cached."""
    if backend not in _CACHE:
        if backend in ("auto", "classla"):
            try:
                _CACHE[backend] = ClasslaLemmatizer()
            except Exception as e:  # not installed / model not downloaded
                if backend == "classla":
                    raise
                print(f"[checker] CLASSLA unavailable ({type(e).__name__}), using stem fallback")
                _CACHE[backend] = StemLemmatizer()
        else:
            _CACHE[backend] = StemLemmatizer()
    return _CACHE[backend]


if __name__ == "__main__":
    print(get_lemmatizer("stem").lemmas("Lisica je vidjela zečića u šumi. Zec se uplašio!"))
