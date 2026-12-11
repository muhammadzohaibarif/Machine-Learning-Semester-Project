"""These tests check that the code works end to end. They do NOT measure model quality: the sample jobs are
generated from templates, so good rankings here prove the plumbing, not the method."""
from pathlib import Path

import pytest

from src.data.loader import SAMPLE, load_jobs
from src.matching.pipeline import JobMatcher, _role_name
from src.matching.skill_gap import coverage, split_skills
from src.resume_parser.pdf_reader import extract_text_from_pdf

RESUMES = Path(__file__).resolve().parents[1] / "data" / "sample" / "resumes"


@pytest.fixture(scope="module")
def matcher():
    return JobMatcher(load_jobs(SAMPLE))


def analyze(matcher, name, **kw):
    return matcher.analyze(extract_text_from_pdf(RESUMES / name), **kw)


def test_split_skills_and_coverage():
    matched, missing = split_skills(["Python", "sql"], ["python", "tableau", "sql"])
    assert matched == ["python", "sql"] and missing == ["tableau"]
    assert coverage(["python"], ["python", "sql"]) == 0.5
    assert coverage(["python"], []) is None


def test_response_has_the_shape_the_frontend_expects(matcher):
    r = analyze(matcher, "sample_resume_data_analyst.pdf", target_job="Data Scientist", top_k=7)
    assert r["status"] == "ok" and len(r["matches"]) == 7
    m = r["matches"][0]
    assert set(m) == {"job_id", "title", "company", "match_score", "matched_skills", "missing_skills", "description"}
    assert isinstance(m["description"], str) and m["description"]
    assert 0 <= m["match_score"] <= 1
    assert {"title", "required_skills", "missing_skills"} <= set(r["target_job"])
    assert all({"title", "match_score"} == set(a) for a in r["alternatives"])
    assert r["disclaimer"]


def test_scores_are_sorted_best_first(matcher):
    scores = [m["match_score"] for m in analyze(matcher, "sample_resume_ml_student.pdf")["matches"]]
    assert scores == sorted(scores, reverse=True)


def test_data_resume_ranks_data_roles_first(matcher):
    titles = [m["title"] for m in analyze(matcher, "sample_resume_data_analyst.pdf", top_k=5)["matches"]]
    assert all("Analyst" in t for t in titles)


def test_ml_resume_ranks_ml_roles_first(matcher):
    titles = [m["title"] for m in analyze(matcher, "sample_resume_ml_student.pdf", top_k=5)["matches"]]
    assert all(("Machine Learning" in t) or ("Data Scientist" in t) for t in titles)


def test_web_resume_ranks_web_roles_first(matcher):
    titles = [m["title"] for m in analyze(matcher, "sample_resume_web_developer.pdf", top_k=5)["matches"]]
    assert all(("Frontend" in t) or ("Full Stack" in t) for t in titles)


def test_missing_skills_are_not_on_the_resume(matcher):
    r = analyze(matcher, "sample_resume_data_analyst.pdf")
    have = set(r["resume_skills"])
    for m in r["matches"]:
        assert not (set(m["missing_skills"]) & have)
        assert not (set(m["matched_skills"]) - have)


def test_target_job_without_matching_titles_returns_empty_requirements(matcher):
    t = analyze(matcher, "sample_resume_data_analyst.pdf", target_job="Underwater Basket Weaver")["target_job"]
    assert t["required_skills"] == [] and t["missing_skills"] == []


def test_no_target_job_gives_none(matcher):
    assert analyze(matcher, "sample_resume_data_analyst.pdf")["target_job"] is None


def test_alternatives_skip_the_top_role_and_group_seniority(matcher):
    r = analyze(matcher, "sample_resume_data_analyst.pdf")
    titles = [a["title"] for a in r["alternatives"]]
    assert "Data Analyst" not in titles                      # that is the top match
    assert len(titles) == len(set(titles))                  # Junior/Senior versions are grouped
    assert not any(t.split()[0] in {"Junior", "Senior"} for t in titles)


def test_role_name_strips_levels():
    assert _role_name("Senior Data Analyst") == "Data Analyst"
    assert _role_name("Junior") == "Junior"


def test_unrelated_resume_scores_low(matcher):
    r = matcher.analyze("I enjoy hiking, cooking and painting landscapes in my free time. " * 3)
    assert r["matches"][0]["match_score"] < 0.4


def test_short_description_tidies_and_cuts():
    from src.matching.pipeline import _short_description
    assert _short_description("a   b\r\n\r\n\r\n c") == "a b\n\nc"
    long = " ".join(["word"] * 1000)
    out = _short_description(long, limit=100)
    assert out.endswith("...") and len(out) <= 104
    assert _short_description(None) == ""
