"""The matching pipeline: resume text in, the JSON the frontend shows out.

Score for one job:
    match_score = W_TEXT * text_similarity + W_SKILL * skill_coverage

* text_similarity: TF-IDF cosine similarity between the resume and the job description, divided by SIM_CAP
  and limited to 1. Raw cosine values between a resume and a job post are small (a close match is often
  0.3 to 0.5), so without this step every score would look weak.
* skill_coverage: share of the skills the job asks for that are on the resume.

W_TEXT and W_SKILL were chosen with the evaluation (scripts/evaluate.py, 25 Nov 2026, hand-labeled CVs): ranking by
text similarity alone gave the best Precision@K, and giving skill coverage a large weight made it clearly worse.
So text similarity decides the order (0.9) and skill coverage is a small tie-breaker (0.1). Skill coverage is still
shown to the user as the skill gap. SIM_CAP (0.6) is still a starting value that has not been tuned.
The score is a similarity estimate. It is not an accuracy percentage and not a prediction of being hired.
"""
from collections import Counter
from typing import Dict, List, Optional

import numpy as np
import pandas as pd

from src.matching.skill_gap import coverage, split_skills
from src.matching.tfidf_matcher import TfidfMatcher
from src.preprocessing.skill_extractor import extract_skills
from src.preprocessing.text_cleaner import clean_text

SIM_CAP = 0.6
W_TEXT = 0.9
W_SKILL = 0.1
DISCLAIMER = "Scores are similarity estimates, not a guarantee of suitability."

_LEVEL_WORDS = {"junior", "senior", "lead", "principal", "staff", "associate", "intern", "jr", "sr", "jr.", "sr."}


def _role_name(title: str) -> str:
    """'Senior Data Analyst' -> 'Data Analyst', so seniority levels of one role are grouped together."""
    words = title.split()
    while len(words) > 1 and words[0].lower() in _LEVEL_WORDS:
        words = words[1:]
    return " ".join(words)


def _short_description(text, limit: int = 1800) -> str:
    """The job description for display: tidy line breaks, cut at a word boundary if it is long."""
    text = str(text or "").replace("\r", "\n")
    lines = [" ".join(line.split()) for line in text.split("\n")]
    out, blank = [], False
    for line in lines:
        if line:
            out.append(line)
            blank = False
        elif out and not blank:
            out.append("")
            blank = True
    text = "\n".join(out).strip()
    if len(text) <= limit:
        return text
    cut = text[:limit].rsplit(" ", 1)[0].rstrip(" ,;:-")
    return cut + "..."


class JobMatcher:
    def __init__(self, jobs: pd.DataFrame, w_text: float = W_TEXT, w_skill: float = W_SKILL,
                 sim_cap: float = SIM_CAP, dataset_note: str = ""):
        if jobs.empty:
            raise ValueError("The jobs table is empty.")
        self.jobs = jobs.reset_index(drop=True)
        self.w_text, self.w_skill, self.sim_cap = w_text, w_skill, sim_cap
        self.dataset_note = dataset_note
        self.tfidf = TfidfMatcher().fit(self.jobs["clean_text"])
        self._roles = self._build_role_index()

    # ---------- scoring ----------

    def score_jobs(self, resume_text: str, resume_skills: Optional[List[str]] = None) -> pd.DataFrame:
        """One row per job with text_sim, coverage and the final score. Used by analyze() and by evaluation."""
        if resume_skills is None:
            resume_skills = extract_skills(resume_text)
        sims = self.tfidf.similarity(clean_text(resume_text))
        scaled = np.minimum(1.0, sims / self.sim_cap)
        covs = [coverage(resume_skills, s) for s in self.jobs["skills"]]
        scores = [t if c is None else self.w_text * t + self.w_skill * c for t, c in zip(scaled, covs)]
        return pd.DataFrame({"text_sim": sims, "coverage": covs, "score": scores}, index=self.jobs.index)

    # ---------- response parts ----------

    def _build_role_index(self) -> pd.DataFrame:
        """One row per distinct role name (Junior/Senior grouped) with its number of postings, most common first."""
        names = self.jobs["title"].astype(str).map(_role_name)
        counts = names.str.lower().value_counts()
        display = names.groupby(names.str.lower()).agg(lambda x: x.value_counts().index[0])
        idx = pd.DataFrame({"title": display.reindex(counts.index).values, "postings": counts.values})
        idx["key"] = idx["title"].str.lower()
        return idx.reset_index(drop=True)

    def suggest_titles(self, query: str = "", limit: int = 8) -> List[Dict]:
        """Job titles from the loaded postings, for the autocomplete boxes. Works for every field because
        the titles come from the data. Empty query: the most common roles. Otherwise: titles that start
        with the text first, then titles with a word that starts with it, then titles that contain it."""
        limit = max(1, min(int(limit), 20))
        q = " ".join(str(query or "").lower().split())[:60]
        roles = self._roles
        if not q:
            sel = roles.head(limit)
        else:
            key = roles["key"]
            starts = key.str.startswith(q)
            words = key.str.contains(" " + q, regex=False) & ~starts
            inside = key.str.contains(q, regex=False) & ~starts & ~words
            sel = pd.concat([roles[starts].head(limit), roles[words].head(limit), roles[inside].head(limit)]).head(limit)
        return [{"title": t, "postings": int(n)} for t, n in zip(sel["title"], sel["postings"])]

    def target_job(self, title: str, resume_skills: List[str]) -> Dict:
        """What a job title usually asks for and how much of it the resume already covers."""
        title = " ".join(str(title).split())[:100]
        t = title.lower()
        titles = self.jobs["title"].str.lower()
        rows = self.jobs[titles.str.contains(t, regex=False) | titles.map(lambda x: x in t)] if t else self.jobs.iloc[0:0]
        counts = Counter(s for skills in rows["skills"] for s in skills)
        required: List[str] = []
        if counts:
            common = [s for s, c in counts.most_common() if c >= max(1, 0.3 * len(rows))]
            required = (common if len(common) >= 3 else [s for s, _ in counts.most_common(8)])[:12]
        matched, missing = split_skills(resume_skills, required)
        result = {
            "title": title, "required_skills": required, "missing_skills": missing,
            "matched_skills": matched, "postings": int(len(rows)),
            "coverage": round(len(matched) / len(required), 3) if required else None,
            "companies": [str(c) for c in rows["company"].dropna().astype(str).value_counts().index[:3]],
        }
        if len(rows) == 0:
            result["suggestions"] = self.suggest_titles(title.split()[-1] if title.split() else "", 5)
        return result

    def _target_job(self, title: str, resume_skills: List[str]) -> Dict:
        return self.target_job(title, resume_skills)

    def _alternatives(self, scored: pd.DataFrame, best_title: str, limit: int = 5) -> List[Dict]:
        """Best score per distinct role (Junior/Senior versions count as one), skipping the top match's role."""
        by_role: Dict[str, Dict] = {}
        for idx in scored["score"].sort_values(ascending=False, kind="stable").index:
            role = _role_name(self.jobs.at[idx, "title"])
            if role.lower() not in by_role:
                by_role[role.lower()] = {"title": role, "match_score": round(float(scored.at[idx, "score"]), 3)}
        by_role.pop(_role_name(best_title).lower(), None)
        return list(by_role.values())[:limit]

    # ---------- main entry ----------

    def analyze(self, resume_text: str, target_job: Optional[str] = None, top_k: int = 10) -> Dict:
        resume_skills = extract_skills(resume_text)
        scored = self.score_jobs(resume_text, resume_skills)
        order = scored["score"].sort_values(ascending=False, kind="stable").index[:max(1, top_k)]

        matches = []
        for idx in order:
            job = self.jobs.loc[idx]
            matched, missing = split_skills(resume_skills, job["skills"])
            matches.append({
                "job_id": int(job["job_id"]), "title": job["title"], "company": job["company"],
                "match_score": round(float(scored.at[idx, "score"]), 3),
                "matched_skills": matched, "missing_skills": missing,
                "description": _short_description(job["description"]),
            })

        result = {
            "status": "ok",
            "resume_skills": resume_skills,
            "matches": matches,
            "target_job": self._target_job(target_job, resume_skills) if target_job and target_job.strip() else None,
            "alternatives": self._alternatives(scored, matches[0]["title"]) if matches else [],
            "disclaimer": DISCLAIMER,
        }
        if self.dataset_note:
            result["dataset_note"] = self.dataset_note
        return result
