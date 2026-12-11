"""Text cleaning for resumes and job descriptions.

Two levels of cleaning, because the two jobs need different things:

* normalize_for_skills(): keeps characters such as + # . / so that "C++", "C#", "Node.js" and "CI/CD" survive.
* clean_text(): aggressive cleaning for TF-IDF (lowercase words only).

Both remove personal details (emails, phone numbers, links) first, because resumes contain them
and they carry no matching signal.
"""
import re

_HTML = re.compile(r"<[^>]+>")
_URL = re.compile(r"(https?://\S+|www\.\S+)", re.IGNORECASE)
_EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b")
_PHONE = re.compile(r"(?<![\w])\+?\d[\d\s().-]{7,}\d(?![\w])")
_NON_TEXT = re.compile(r"[^a-z0-9+#\s]")
_SPACES = re.compile(r"\s+")


def _strip_phone(match: "re.Match") -> str:
    # Only treat long digit runs as phone numbers; "2019 - 2023" has 8 digits and is kept as a date range.
    digits = sum(ch.isdigit() for ch in match.group(0))
    return " " if digits >= 9 else match.group(0)


def remove_personal_info(text: str) -> str:
    """Replace emails, links and phone numbers with a space."""
    text = _URL.sub(" ", text or "")
    text = _EMAIL.sub(" ", text)
    return _PHONE.sub(_strip_phone, text)


def normalize_for_skills(text: str) -> str:
    """Lowercase, drop HTML and personal info, collapse spaces. Keeps + # . / - for skill names."""
    text = _HTML.sub(" ", text or "")
    text = remove_personal_info(text).lower()
    return _SPACES.sub(" ", text).strip()


def clean_text(text: str) -> str:
    """Aggressive cleaning used before TF-IDF: lowercase words and digits only."""
    text = normalize_for_skills(text)
    text = text.replace("-", " ").replace("/", " ").replace(".", " ")
    text = _NON_TEXT.sub(" ", text)
    return _SPACES.sub(" ", text).strip()
