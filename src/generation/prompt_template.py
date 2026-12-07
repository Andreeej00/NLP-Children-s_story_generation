"""Shared story-request template.

The baseline and the main method use the same system prompt and request text, so any coverage or
readability difference comes from the method (plan, few-shot examples, verify, regenerate), not
from different wording.
"""

SYSTEM = (
    "Ti si autor kratkih priča za djecu. Pišeš na standardnom bosanskom jeziku, ijekavicom, "
    "latinicom (npr. lijep, djevojčica, mlijeko, vrijeme; ne lep, devojčica, mleko, vreme). "
    "Koristi bosanske riječi, a ne srpske ili hrvatske varijante. Priča je primjerena djeci: bez "
    "nasilja, bez straha kao svrhe priče i bez stereotipa. Napiši samo priču: naslov u prvom redu, "
    "zatim tekst priče, bez objašnjenja prije ili poslije."
)

# Target length per age group (words). Stated in the request so length tracks the age group.
LENGTH = {"3-5": "150 do 250", "6-8": "300 do 450", "9-11": "500 do 700"}


def build_request(prompt: dict) -> str:
    """User message for one prompt row of data/prompts/prompts.jsonl."""
    return (
        f"Napiši kratku priču za djecu uzrasta {prompt['age_group']} godina.\n"
        f"Likovi: {', '.join(prompt['characters'])}\n"
        f"Mjesto radnje: {prompt['setting']}\n"
        f"Pouka priče: {prompt['moral']}\n"
        f"Dužina: {LENGTH[prompt['age_group']]} riječi."
    )
