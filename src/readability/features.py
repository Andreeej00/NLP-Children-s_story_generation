"""Bosnian readability features.

    from readability.features import extract_features
    extract_features("Bio jednom jedan zec. Živio je u šumi.")

Features (from the proposal):
    avg_sentence_len   words per sentence
    avg_word_syll      syllables per word
    avg_word_chars     letters per word
    long_word_share    share of words with 4+ syllables
    lix                LIX = words/sentences + 100 * (words longer than 6 letters) / words
Planned (needs a frequency list, e.g. CLASSLA-web.hr / bsWaC):
    low_freq_share     share of low-frequency words
"""

import re

VOWELS = set("aeiou")
CONSONANTS = set("bcčćdđfghjklmnprsštvzž")
WORD_RE = re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)?")
# sentence end: . ! ? … (possibly repeated / followed by a closing quote) then whitespace
SENT_END_RE = re.compile(r"(?<=[.!?…])[\"“”»']?\s+(?=[\"„“«—–\-]?\s*[A-ZČĆĐŠŽ])")


# word-final "-ije" is usually NOT a jat diphthong (nije, zmije, pije, rakije); these are the common exceptions
JAT_FINAL = {"prije", "dvije", "obadvije", "poslije", "najprije", "najposlije", "drukčije", "uprije", "naprije"}


def count_syllables(word: str) -> int:
    """Count syllables in a Bosnian word.

    - each vowel is a syllable nucleus;
    - ijekavian long jat "ije" counts as one syllable, so "mlijeko" (2) matches ekavian "mleko" (2).
      Applied inside a word (lijep, vrijeme, dijete) and to the final-"ije" words in JAT_FINAL;
      other word-final "-ije" (nije, zmije, pije) keeps two syllables;
    - syllabic r: an "r" between two consonants (prst, vrt) or word-initially before a consonant (rđa).
    """
    w = word.lower().replace("’", "").replace("'", "")
    jat = re.sub(r"(?<=[^aeiou])ije(?=.)", "je", w)  # word-internal long jat -> one nucleus
    if w in JAT_FINAL:
        jat = jat[:-3] + "je"
    n = sum(ch in VOWELS for ch in jat)
    for i, ch in enumerate(w):
        if ch != "r":
            continue
        prev_ok = i == 0 or w[i - 1] in CONSONANTS
        next_ok = i + 1 < len(w) and w[i + 1] in CONSONANTS
        if prev_ok and next_ok:
            n += 1
    return max(n, 1)


def split_sentences(text: str) -> list[str]:
    sents = []
    for para in re.split(r"\n\s*\n", text):
        sents += [s for s in SENT_END_RE.split(para.strip()) if WORD_RE.search(s)]
    return sents


def words(text: str) -> list[str]:
    return WORD_RE.findall(text)


def extract_features(text: str) -> dict:
    ws = words(text)
    sents = split_sentences(text)
    n_w, n_s = max(len(ws), 1), max(len(sents), 1)
    syll = [count_syllables(w) for w in ws]
    return {
        "n_words": len(ws),
        "n_sentences": len(sents),
        "avg_sentence_len": len(ws) / n_s,
        "avg_word_syll": sum(syll) / n_w,
        "avg_word_chars": sum(len(w) for w in ws) / n_w,
        "long_word_share": sum(s >= 4 for s in syll) / n_w,
        "lix": len(ws) / n_s + 100 * sum(len(w) > 6 for w in ws) / n_w,
    }


FEATURES = ["avg_sentence_len", "avg_word_syll", "avg_word_chars", "long_word_share", "lix"]


if __name__ == "__main__":
    for w in ["mlijeko", "mleko", "prst", "vrt", "rđa", "umro", "djevojka", "lisica", "pijesak", "Brđani"]:
        print(w, count_syllables(w))
