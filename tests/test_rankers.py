from src.data.loader import SAMPLE, load_jobs
from src.evaluation.rankers import hybrid_score, rank_all
from src.matching.pipeline import JobMatcher

TEXT = "Data analyst skilled in Python, SQL, Excel and Tableau. Built dashboards and reports with pandas."


def test_rank_all_returns_every_job_for_every_method():
    jobs = load_jobs(SAMPLE)
    ranks = rank_all(JobMatcher(jobs), TEXT)
    assert set(ranks) == {"tfidf", "skills", "hybrid_0.25", "hybrid_0.50", "hybrid_0.75", "hybrid_0.90",
                          "hybrid_hard_0.25", "hybrid_hard_0.50", "hybrid_hard_0.75", "hybrid_hard_0.90"}
    for ids in ranks.values():
        assert sorted(ids) == sorted(int(j) for j in jobs["job_id"])


def test_hybrid_at_the_app_weight_matches_the_app_ranking():
    jobs = load_jobs(SAMPLE)
    m = JobMatcher(jobs)
    app = [int(m.jobs.at[i, "job_id"]) for i in m.score_jobs(TEXT)["score"].sort_values(ascending=False, kind="stable").index]
    assert rank_all(m, TEXT)["hybrid_0.90"] == app


def test_weight_one_is_text_only_and_weight_zero_is_skills_only():
    m = JobMatcher(load_jobs(SAMPLE))
    s = m.score_jobs(TEXT)
    has = s["coverage"].notna()
    text_only = (s["text_sim"] / m.sim_cap).clip(upper=1.0)
    assert (hybrid_score(s, 1.0) - text_only).abs().max() < 1e-9
    assert (hybrid_score(s, 0.0)[s["coverage"].notna()] - s["coverage"].dropna()).abs().max() < 1e-9
