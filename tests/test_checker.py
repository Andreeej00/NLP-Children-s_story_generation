"""Checks for the element checker. Run: python tests/test_checker.py (or pytest).
Uses the stem fallback so the tests don't need CLASSLA."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from checker.element_checker import ElementChecker  # noqa: E402
from checker.lexicon import same_word, split_character, variants  # noqa: E402

CHECKER = ElementChecker(lemmatizer="stem", moral="lexical")

STORY = (
    "Lejla je šetala šumskim proplankom. Na proplanku je srela malog medvjeda. "
    "Lejla je slučajno zgazila medvjedov cvijet. „Izvini“, rekla je Lejla. "
    "Medvjed se nasmijao. Kad pogriješiš, treba se izviniti, naučila je Lejla."
)
PROMPT = {"id": "p003", "characters": ["djevojčica Lejla", "mali medvjed"],
          "setting": "šumski proplanak", "moral": "Kad pogriješiš, izvini se."}


def test_split_character():
    assert split_character("djevojčica Lejla") == (["djevojčica"], "Lejla")
    assert split_character("pas Žućko") == (["pas"], "Žućko")
    assert split_character("mali vuk") == (["vuk"], None)
    assert split_character("drug iz razreda") == (["drug", "razreda"], None)


def test_same_word():
    assert same_word("lisic", "lisicom")
    assert same_word("bak", "bakine")
    assert same_word("proplanak", "proplank")   
    assert not same_word("sova", "sok")
    assert not same_word("vuk", "vuna")


def test_variants():
    assert {"zeko", "zečić"} <= variants("zec")
    assert "lija" in variants("lisica")
    assert variants("robot") >= {"robot"}


def test_all_present():
    r = CHECKER.check(STORY, PROMPT)
    assert (r["char_1"], r["char_2"], r["char_3"]) == (1, 1, None)
    assert r["setting"] == 1 and r["moral"] == 1, r
    assert CHECKER.coverage(r) == 1.0


def test_missing_character_and_setting():
    story = "Zeko i vjeverica su se igrali u dvorištu. Zeko je podijelio mrkvu. Vjeverica se zahvalila zeki."
    p = {"characters": ["zec", "vjeverica", "lisica"], "setting": "šuma pod snijegom",
         "moral": "Dijeljenje čini igru ljepšom."}
    r = CHECKER.check(story, p)
    assert (r["char_1"], r["char_2"], r["char_3"]) == (1, 1, 0), r   # zeko = zec via synonyms
    assert r["setting"] == 0
    assert 0 < CHECKER.coverage(r) < 1


def test_one_mention_is_not_present():
    story = "Bio jednom jedan vuk. Zec je skakao po livadi cijeli dan. Zec je bio sretan."
    r = CHECKER.check(story, {"characters": ["vuk", "zec"], "setting": "livada", "moral": "Sreća je u igri."})
    assert r["char_1"] == 0 and r["char_2"] == 1


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
    print("all tests passed")
