"""Turn a raw job dataset (any CSV with a title and a description) into the clean file the matcher uses.

Output columns: job_id, title, company, description, clean_text, skills   (skills joined with "|")
"""
import re
from typing import Dict, Optional

import pandas as pd

from src.preprocessing.skill_extractor import extract_skills
from src.preprocessing.text_cleaner import clean_text

# Common column names in public job datasets. The first one found is used.
CANDIDATES = {
    "title": ["title", "job_title", "jobtitle", "job title", "position", "role"],
    "description": ["description", "job_description", "jobdescription", "job description", "details", "text"],
    "company": ["company", "company_name", "employer", "organization", "organisation"],
}

MIN_DESCRIPTION_CHARS = 50


def detect_columns(columns, overrides: Optional[Dict[str, str]] = None) -> Dict[str, Optional[str]]:
    lowered = {c.lower().strip(): c for c in columns}
    chosen = {}
    for field, names in CANDIDATES.items():
        chosen[field] = next((lowered[n] for n in names if n in lowered), None)
    chosen.update({k: v for k, v in (overrides or {}).items() if v})
    return chosen


def prepare_jobs(raw: pd.DataFrame, overrides: Optional[Dict[str, str]] = None,
                 title_filter: Optional[str] = None, min_skills: int = 0) -> pd.DataFrame:
    """Clean a raw jobs table.

    title_filter: keep only jobs whose title matches this regular expression (ignoring case), for example
                  "data|software|developer|engineer|analyst". Applied before the slow steps.
    min_skills:   drop jobs with fewer than this many recognized skills. Jobs with no known skills cannot show
                  a skill gap, so a value of 2 or 3 is sensible for real datasets.
    """
    cols = detect_columns(raw.columns, overrides)
    if not cols["title"] or not cols["description"]:
        raise ValueError("Could not find the title and description columns. Found columns: %s. "
                         "Pass them explicitly with --title-col and --desc-col." % list(raw.columns))

    def text(column):
        # Real datasets have empty cells. Turn them into "" first so they are never mistaken for text.
        return raw[column].fillna("").astype(str).str.strip()

    df = pd.DataFrame({
        "title": text(cols["title"]),
        "company": text(cols["company"]) if cols["company"] else "",
        "description": text(cols["description"]),
    })
    df = df[df["description"].str.len() >= MIN_DESCRIPTION_CHARS]
    df = df[~df["title"].str.lower().isin(["", "nan", "none"])]
    df = df.drop_duplicates(subset=["title", "company", "description"])

    if title_filter:
        try:
            keep = df["title"].str.contains(title_filter, case=False, regex=True, na=False)
        except re.error as e:
            raise ValueError("The title filter is not a valid pattern: %s" % e)
        df = df[keep]
    df = df.reset_index(drop=True)

    df["clean_text"] = (df["title"] + " " + df["description"]).map(clean_text)
    df["skills"] = df["description"].map(lambda d: "|".join(extract_skills(d)))
    if min_skills > 0:
        df = df[df["skills"].map(lambda sk: len(sk.split("|")) if sk else 0) >= min_skills].reset_index(drop=True)
    df.insert(0, "job_id", range(1, len(df) + 1))
    return df
