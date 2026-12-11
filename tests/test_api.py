import io
from pathlib import Path

import pytest

from backend.app import create_app
from src.data.loader import SAMPLE

RESUME = Path(__file__).resolve().parents[1] / "data" / "sample" / "resumes" / "sample_resume_ml_student.pdf"


@pytest.fixture(scope="module")
def client():
    return create_app(SAMPLE).test_client()


def post(client, data):
    return client.post("/api/match", data=data, content_type="multipart/form-data")


def test_health(client):
    r = client.get("/api/health")
    assert r.status_code == 200 and r.json["status"] == "ok" and r.json["jobs"] > 0


def test_serves_the_frontend(client):
    assert client.get("/").status_code == 200
    assert client.get("/js/app.js").status_code == 200


def test_match_returns_results(client):
    r = post(client, {"resume": (io.BytesIO(RESUME.read_bytes()), "cv.pdf"), "target_job": "Data scientist", "top_k": "5"})
    body = r.json
    assert r.status_code == 200 and body["status"] == "ok"
    assert len(body["matches"]) == 5
    assert body["target_job"]["title"] == "Data scientist"
    assert "made-up sample" in body["dataset_note"]


def test_top_k_is_limited(client):
    r = post(client, {"resume": (io.BytesIO(RESUME.read_bytes()), "cv.pdf"), "top_k": "9999"})
    assert len(r.json["matches"]) <= 50


@pytest.mark.parametrize("data, status, text", [
    ({}, 400, "Choose a PDF"),
    ({"resume": (io.BytesIO(b""), "cv.pdf")}, 400, "empty"),
    ({"resume": (io.BytesIO(b"hello"), "cv.docx")}, 400, "Upload a PDF"),
    ({"resume": (io.BytesIO(b"%PDF-1.4 garbage"), "cv.pdf")}, 422, "could not be read"),
])
def test_bad_uploads_give_clear_errors(client, data, status, text):
    r = post(client, data)
    assert r.status_code == status
    assert r.json["status"] == "error" and text in r.json["message"]


def test_bad_top_k(client):
    r = post(client, {"resume": (io.BytesIO(RESUME.read_bytes()), "cv.pdf"), "top_k": "many"})
    assert r.status_code == 400


def test_file_over_limit_is_rejected(client):
    big = b"%PDF-1.4" + b"0" * (6 * 1024 * 1024)
    r = post(client, {"resume": (io.BytesIO(big), "big.pdf")})
    assert r.status_code == 413 and "5 MB" in r.json["message"]


def test_titles_suggests_from_the_data(client):
    r = client.get("/api/titles?q=data&limit=5")
    assert r.status_code == 200 and r.json["status"] == "ok"
    ts = r.json["titles"]
    assert 0 < len(ts) <= 5 and all("data" in t["title"].lower() for t in ts)
    assert client.get("/api/titles").json["titles"]            # empty query: popular titles
    assert client.get("/api/titles?q=zzzzqq").json["titles"] == []
    assert client.get("/api/titles?limit=abc").status_code == 200


def test_target_checks_a_title_without_a_file(client):
    r = client.post("/api/target", json={"title": "Data analyst", "skills": ["python", "sql"]})
    t = r.json["target_job"]
    assert r.status_code == 200 and t["postings"] > 0
    assert set(t["matched_skills"]) <= {"python", "sql"} and 0 <= t["coverage"] <= 1
    assert set(t["matched_skills"]) | set(t["missing_skills"]) == set(t["required_skills"])


def test_target_rejects_bad_input(client):
    assert client.post("/api/target", json={"title": "", "skills": []}).status_code == 400
    assert client.post("/api/target", json={"title": "x", "skills": "python"}).status_code == 400
    assert client.post("/api/target", json={"title": "x", "skills": ["a" * 100]}).status_code == 400


def test_target_unknown_title_offers_suggestions(client):
    t = client.post("/api/target", json={"title": "Underwater Basket Weaver", "skills": []}).json["target_job"]
    assert t["postings"] == 0 and t["required_skills"] == [] and t["coverage"] is None and "suggestions" in t


def test_live_match_requires_pdf(client):
    response = client.post('/api/live-match', data={})
    assert response.status_code == 400
    assert response.get_json()['status'] == 'error'


def test_live_match_ranks_provider_jobs_and_returns_apply_link(client, monkeypatch):
    from backend import app as backend_module
    jobs = [{
        "title": "Junior Python Developer", "company": "Example Tech",
        "description": "Build Python APIs with Flask, SQL and Git.",
        "location": "Remote - Worldwide", "tags": ["Python", "Flask", "SQL"],
        "apply_url": "https://example.com/careers/python", "source": "TestFeed",
        "posted_at": "2026-12-09", "remote": True,
    }]
    monkeypatch.setattr(backend_module, "fetch_live_jobs", lambda **kwargs: (jobs, ["Test provider response"]))
    r = client.post("/api/live-match", data={
        "resume": (io.BytesIO(RESUME.read_bytes()), "resume.pdf"),
        "region": "worldwide", "q": "Python",
    }, content_type="multipart/form-data")
    assert r.status_code == 200
    body = r.get_json()
    assert body["source"] == "live"
    assert body["matches"][0]["apply_url"] == "https://example.com/careers/python"
    assert body["matches"][0]["source"] == "TestFeed"
