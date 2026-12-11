"""Find skills in text by matching the vocabulary in skills_vocab.py.

How it works: every skill name and spelling is turned into one regular expression, longest names first, so
"machine learning" is found before "learning" and "javascript" is never mistaken for "java".
Matching is on whole words only and ignores case. This is a dictionary approach: it finds the skills in
the list and misses the rest. That limit is by design for the baseline; see docs for improving it.
"""
import re
from typing import Dict, List

from src.preprocessing.skills_vocab import SKILLS
from src.preprocessing.text_cleaner import normalize_for_skills


def _build_lookup(vocab: Dict[str, List[str]]) -> Dict[str, str]:
    lookup = {}
    for canonical, aliases in vocab.items():
        for name in [canonical] + list(aliases):
            lookup[name.lower()] = canonical
    return lookup


_LOOKUP = _build_lookup(SKILLS)

# A skill name must not be glued to other letters, digits or + #  ("java" inside "javascript", "c" inside "c++").
_PATTERN = re.compile(
    r"(?<![a-z0-9+#])(" + "|".join(re.escape(n) for n in sorted(_LOOKUP, key=len, reverse=True)) + r")(?![a-z0-9+#])"
)


def extract_skills(text: str) -> List[str]:
    """Return the canonical skills found in text, in order of first appearance, without duplicates."""
    found, seen = [], set()
    for match in _PATTERN.finditer(normalize_for_skills(text)):
        skill = _LOOKUP[match.group(1)]
        if skill not in seen:
            seen.add(skill)
            found.append(skill)
    return found
