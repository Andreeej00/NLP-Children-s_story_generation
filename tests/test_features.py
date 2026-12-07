"""Checks for the Bosnian readability features. Run: python tests/test_features.py (or pytest)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from readability.features import count_syllables, extract_features, split_sentences  # noqa: E402

SYLLABLES = {
    # ijekavian long jat = one syllable, so counts match ekavian
    "mlijeko": 2, "mleko": 2, "lijep": 1, "vrijeme": 2, "rijeka": 2, "dijete": 2, "uvijek": 2,
    "prije": 1, "dvije": 1, "smijeh": 1,
    # word-final -ije that is not jat
    "nije": 2, "zmije": 2, "pije": 2,
    # syllabic r
    "prst": 1, "vrt": 1, "rđa": 2, "srce": 2, "grmlje": 2, "Brđani": 3,
    # ordinary words
    "umro": 2, "djevojka": 3, "lisica": 3, "Petar": 2, "trči": 2, "Pjev'o": 2,
}


def test_syllables():
    wrong = {w: (count_syllables(w), n) for w, n in SYLLABLES.items() if count_syllables(w) != n}
    assert not wrong, f"(got, expected): {wrong}"


def test_sentences():
    text = "Bio jednom zec. Živio je u šumi!\n\n— Kud ćeš? — upita lisica.\n\n„Idem kući.“ Reče zec... I ode."
    assert len(split_sentences(text)) == 6, split_sentences(text)


def test_features():
    f = extract_features("Zec trči. Lisica spava u šumi.")
    assert f["n_words"] == 6 and f["n_sentences"] == 2
    assert f["avg_sentence_len"] == 3


if __name__ == "__main__":
    test_syllables(); test_sentences(); test_features()
    print("all tests passed")
