"""Explain why a resume got few skills, without printing the resume itself.

Used by scripts/check_resume.py. It reports counts, the skills that were found, and the words in the resume
that the skill list does not know. Words that look like skills in that last list are the ones to add to
skills_vocab.py.
"""
import re
from collections import Counter
from typing import Dict, List

from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

from src.preprocessing.skill_extractor import extract_skills
from src.preprocessing.skills_vocab import SKILLS
from src.preprocessing.text_cleaner import normalize_for_skills

_WORD = re.compile(r"[a-z][a-z0-9+#.\-/]{1,}")

# Everyday resume words that are never skills.
_COMMON = {
    "experience", "education", "university", "college", "school", "project", "projects", "skills", "skill", "summary",
    "work", "worked", "working", "team", "company", "present", "year", "years", "month", "months", "bachelor",
    "master", "degree", "science", "computer", "engineer", "developer", "intern", "internship", "role", "using",
    "used", "built", "build", "developed", "developing", "created", "managed", "responsible", "including", "based",
    "email", "phone", "linkedin", "github", "profile", "contact", "references", "available", "request", "languages",
    "language", "english", "urdu", "certificates", "certification", "awards", "achievements", "interests", "hobbies",
}


def describe_text(text: str, top_unknown: int = 40) -> Dict:
    """Return counts, the skills found, and the most frequent words the skill list does not know."""
    norm = normalize_for_skills(text)
    words = norm.split()
    single = sum(1 for w in words if len(w) == 1 and w.isalpha())
    skills = extract_skills(text)

    known_parts = set()
    for canonical in skills:
        known_parts.update(canonical.split())
    known_names = {n.lower() for k, v in SKILLS.items() for n in [k] + v}

    counts: Counter = Counter()
    for w in _WORD.findall(norm):
        w = w.strip(".-/")
        if len(w) < 2 or w in ENGLISH_STOP_WORDS or w in _COMMON or w in known_parts or w in known_names:
            continue
        counts[w] += 1
    unknown: List = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[:top_unknown]

    return {
        "characters": len(text), "words": len(words),
        "single_letter_share": (single / len(words)) if words else 0.0,
        "skills": skills, "unknown_words": unknown,
    }
