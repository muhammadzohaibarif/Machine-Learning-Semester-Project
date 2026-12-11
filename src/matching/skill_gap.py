"""Compare the skills on a resume with the skills a job asks for."""
from typing import Iterable, List, Optional, Tuple


def split_skills(resume_skills: Iterable[str], job_skills: Iterable[str]) -> Tuple[List[str], List[str]]:
    """Return (matched, missing) for one job, keeping the job's own order."""
    have = {s.lower() for s in resume_skills}
    matched, missing = [], []
    for skill in job_skills:
        (matched if skill.lower() in have else missing).append(skill)
    return matched, missing


def coverage(resume_skills: Iterable[str], job_skills: Iterable[str]) -> Optional[float]:
    """Share of the job's skills found on the resume (0 to 1). None if the job lists no known skills."""
    job_skills = list(job_skills)
    if not job_skills:
        return None
    matched, _ = split_skills(resume_skills, job_skills)
    return len(matched) / len(job_skills)
