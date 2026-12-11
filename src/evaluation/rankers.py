"""Different ways to rank jobs for one resume, so they can be compared on labeled data.

Methods:
    tfidf   : text similarity only
    skills  : skill coverage only (ties broken by how many skills matched)
    hybrid  : W_TEXT * scaled text similarity + (1 - W_TEXT) * skill coverage (the score the app uses)
Every function returns job_ids, best first.
"""
from typing import Dict, List

import numpy as np
import pandas as pd

from src.matching.pipeline import SIM_CAP
from src.matching.skill_gap import split_skills
from src.preprocessing.skill_extractor import extract_skills


def hybrid_score(scored: pd.DataFrame, w_text: float, sim_cap: float = SIM_CAP) -> pd.Series:
    """Same rule as JobMatcher.score_jobs, but with any weight. Jobs with no known skills use text similarity only."""
    scaled = np.minimum(1.0, scored["text_sim"] / sim_cap)
    cov = scored["coverage"]
    return pd.Series([t if pd.isna(c) else w_text * t + (1 - w_text) * c for t, c in zip(scaled, cov)], index=scored.index)


def _ids(matcher, order) -> List[int]:
    return [int(matcher.jobs.at[i, "job_id"]) for i in order]


# Skills that nearly every job and every resume mentions. They say little about fit, so the "hard" variants ignore them.
SOFT_SKILLS = {"communication", "teamwork", "problem solving", "leadership", "time management", "critical thinking",
               "public speaking", "presentation skills", "planning", "decision making", "attention to detail",
               "confidentiality", "documentation", "reporting", "report writing", "english", "urdu",
               "microsoft office", "project management", "stakeholder management", "process improvement"}


def hard_coverage(matcher, resume_skills) -> pd.Series:
    """Share of the job's non-generic skills found on the resume. NaN when a job lists none."""
    have = {s for s in resume_skills if s not in SOFT_SKILLS}
    out = []
    for sk in matcher.jobs["skills"]:
        hard = [x for x in sk if x not in SOFT_SKILLS]
        out.append(np.nan if not hard else sum(1 for x in hard if x in have) / len(hard))
    return pd.Series(out, index=matcher.jobs.index)


def rank_all(matcher, resume_text: str, weights=(0.25, 0.5, 0.75, 0.9)) -> Dict[str, List[int]]:
    """Full ranking (every job) for each method. Keys: tfidf, skills, hybrid_<weight>, hybrid_hard_<weight>."""
    skills = extract_skills(resume_text)
    scored = matcher.score_jobs(resume_text, skills)
    matched_n = pd.Series([len(split_skills(skills, s)[0]) for s in matcher.jobs["skills"]], index=matcher.jobs.index)
    cov = scored["coverage"].fillna(-1.0)

    out = {"tfidf": _ids(matcher, scored["text_sim"].sort_values(ascending=False, kind="stable").index)}
    skill_key = pd.DataFrame({"c": cov, "n": matched_n, "t": scored["text_sim"]})
    out["skills"] = _ids(matcher, skill_key.sort_values(["c", "n", "t"], ascending=False, kind="stable").index)
    for w in weights:
        out["hybrid_%.2f" % w] = _ids(matcher, hybrid_score(scored, w).sort_values(ascending=False, kind="stable").index)
    hard = scored.assign(coverage=hard_coverage(matcher, skills))
    for w in weights:
        out["hybrid_hard_%.2f" % w] = _ids(matcher, hybrid_score(hard, w).sort_values(ascending=False, kind="stable").index)
    return out
