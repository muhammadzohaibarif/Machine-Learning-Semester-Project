import pandas as pd
import pytest

from src.data.prepare import detect_columns, prepare_jobs

LONG = " with SQL, Excel and Python to build dashboards and weekly reports for the team every day"


def raw():
    return pd.DataFrame({
        "title": ["Data Analyst", "Data Analyst", "Registered Nurse", "Web Developer", "Sales Associate"],
        "company_name": ["A", "A", "B", "C", "D"],
        "description": ["Work" + LONG, "Work" + LONG, "Care for patients on the ward and keep careful records of treatment.",
                        "Build sites using JavaScript, React, HTML and CSS plus Git and REST APIs every single day",
                        "Help customers in our store and keep the shelves tidy and stocked at all times today"],
    })


def test_linkedin_style_columns_are_detected():
    cols = detect_columns(["job_id", "title", "company_name", "description", "location"])
    assert cols == {"title": "title", "description": "description", "company": "company_name"}


def test_duplicates_are_removed_and_ids_are_sequential():
    df = prepare_jobs(raw())
    assert len(df) == 4 and list(df["job_id"]) == [1, 2, 3, 4]


def test_title_filter_keeps_only_matching_titles():
    df = prepare_jobs(raw(), title_filter="data|developer")
    assert sorted(df["title"]) == ["Data Analyst", "Web Developer"]
    assert list(df["job_id"]) == [1, 2]


def test_min_skills_drops_jobs_without_known_skills():
    df = prepare_jobs(raw(), min_skills=2)
    assert sorted(df["title"]) == ["Data Analyst", "Web Developer"]


def test_invalid_filter_pattern_gives_clear_error():
    with pytest.raises(ValueError, match="not a valid pattern"):
        prepare_jobs(raw(), title_filter="data(")


def test_missing_columns_give_clear_error():
    with pytest.raises(ValueError, match="Could not find"):
        prepare_jobs(pd.DataFrame({"a": [1], "b": [2]}))


def test_empty_cells_do_not_crash_and_are_dropped():
    data = raw()
    data.loc[5] = [None, "E", "A title is missing here but this description is long enough to be kept as text"]
    data.loc[6] = ["Backend Developer", None, "Build services with Python, Flask and SQL, and write tests for them each day"]
    data.loc[7] = ["QA Engineer", "F", None]
    for kwargs in ({}, {"title_filter": "developer|engineer"}, {"min_skills": 1}):
        df = prepare_jobs(data, **kwargs)
        assert "Backend Developer" in set(df["title"])          # missing company is fine
        assert "QA Engineer" not in set(df["title"])            # missing description is dropped
        assert df["title"].notna().all() and (df["title"] != "").all()
    assert prepare_jobs(data).loc[lambda d: d["title"] == "Backend Developer", "company"].iloc[0] == ""
