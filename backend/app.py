"""Flask backend. Serves the frontend and the API the frontend calls.

    python -m backend.app            (from the project root)  ->  http://127.0.0.1:5000

API
    GET  /api/health   -> {"status": "ok", "jobs": <count>, "dataset": "sample" | "prepared"}
    POST /api/match    multipart form: resume (PDF), target_job (optional), top_k (optional)
                       -> JSON described in frontend/README.md

Privacy: the uploaded resume is read in memory, analyzed and discarded. It is never written to disk,
and resume text is never logged.
"""
import logging
import os
import sqlite3
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from flask import Flask, jsonify, request
import pandas as pd

from backend.live_jobs import fetch_live_jobs
from src.preprocessing.skill_extractor import extract_skills
from src.preprocessing.text_cleaner import clean_text

from src.data.loader import default_jobs_path, is_sample, load_jobs
from src.matching.pipeline import JobMatcher
from src.resume_parser.pdf_reader import PdfTextError, extract_text_from_pdf
from src.utils.dataset_note import dataset_note_for

ROOT = Path(__file__).resolve().parents[1]
MAX_UPLOAD_MB = 5          # keep in sync with frontend/js/config.js
MAX_TOP_K = 50

log = logging.getLogger("jobmatch")


def create_app(jobs_path: Optional[Path] = None) -> Flask:
    app = Flask(__name__, static_folder=str(ROOT / "frontend"), static_url_path="")
    app.config["MAX_CONTENT_LENGTH"] = MAX_UPLOAD_MB * 1024 * 1024
    db_path = ROOT / "data" / "career_tracker.sqlite3"
    db_path.parent.mkdir(parents=True, exist_ok=True)
    def db():
        conn = sqlite3.connect(str(db_path)); conn.row_factory = sqlite3.Row
        conn.execute("CREATE TABLE IF NOT EXISTS applications (id TEXT PRIMARY KEY, title TEXT NOT NULL, company TEXT, location TEXT, url TEXT, status TEXT NOT NULL DEFAULT 'Saved', notes TEXT DEFAULT '', created_at TEXT NOT NULL)")
        conn.execute("CREATE TABLE IF NOT EXISTS alerts (id TEXT PRIMARY KEY, keyword TEXT NOT NULL, region TEXT NOT NULL, created_at TEXT NOT NULL)")
        return conn

    path = Path(jobs_path) if jobs_path else default_jobs_path()
    matcher = JobMatcher(load_jobs(path), dataset_note=dataset_note_for(path))
    dataset_kind = "sample" if is_sample(path) else "prepared"

    @app.after_request
    def maybe_allow_cors(resp):
        # Only needed when frontend/index.html is opened straight from disk. Off by default.
        if os.environ.get("JM_ALLOW_CORS") == "1":
            resp.headers["Access-Control-Allow-Origin"] = "*"
        return resp

    @app.get("/")
    def index():
        return app.send_static_file("index.html")

    @app.get("/api/tracker")
    def tracker_list():
        with db() as conn:
            apps = [dict(x) for x in conn.execute("SELECT * FROM applications ORDER BY created_at DESC")]
            alerts = [dict(x) for x in conn.execute("SELECT * FROM alerts ORDER BY created_at DESC")]
        return jsonify(status="ok", applications=apps, alerts=alerts,
                       stats={"total": len(apps), "saved": sum(x["status"] == "Saved" for x in apps),
                              "applied": sum(x["status"] == "Applied" for x in apps),
                              "interviews": sum(x["status"] == "Interview" for x in apps),
                              "offers": sum(x["status"] == "Selected" for x in apps)})

    @app.post("/api/tracker")
    def tracker_add():
        body = request.get_json(silent=True) or {}
        title = str(body.get("title") or "").strip()[:180]
        if not title: return error("A job title is required.", 400)
        item = (str(uuid.uuid4()), title, str(body.get("company") or "")[:160],
                str(body.get("location") or "")[:160], str(body.get("url") or "")[:1000],
                "Saved", "", datetime.now(timezone.utc).isoformat())
        with db() as conn: conn.execute("INSERT INTO applications VALUES (?,?,?,?,?,?,?,?)", item)
        return jsonify(status="ok", id=item[0]), 201

    @app.patch("/api/tracker/<item_id>")
    def tracker_update(item_id):
        body = request.get_json(silent=True) or {}
        status = str(body.get("status") or "")
        notes = str(body.get("notes") or "")[:2000]
        if status not in {"Saved", "Applied", "Interview", "Rejected", "Selected"}:
            return error("Choose a valid application status.", 400)
        with db() as conn:
            cur = conn.execute("UPDATE applications SET status=?, notes=? WHERE id=?", (status, notes, item_id))
            if not cur.rowcount: return error("Application was not found.", 404)
        return jsonify(status="ok")

    @app.delete("/api/tracker/<item_id>")
    def tracker_delete(item_id):
        with db() as conn: conn.execute("DELETE FROM applications WHERE id=?", (item_id,))
        return jsonify(status="ok")

    @app.post("/api/alerts")
    def alert_add():
        body = request.get_json(silent=True) or {}
        keyword = str(body.get("keyword") or "").strip()[:100]
        region = str(body.get("region") or "worldwide").lower()
        if not keyword: return error("Enter an alert keyword.", 400)
        if region not in {"worldwide", "pakistan"}: region = "worldwide"
        with db() as conn:
            conn.execute("INSERT INTO alerts VALUES (?,?,?,?)", (str(uuid.uuid4()), keyword, region, datetime.now(timezone.utc).isoformat()))
        return jsonify(status="ok")

    @app.delete("/api/alerts/<alert_id>")
    def alert_delete(alert_id):
        with db() as conn: conn.execute("DELETE FROM alerts WHERE id=?", (alert_id,))
        return jsonify(status="ok")

    @app.get("/api/health")
    def health():
        return jsonify(status="ok", jobs=len(matcher.jobs), dataset=dataset_kind)

    @app.get("/api/titles")
    def titles():
        q = (request.args.get("q") or "")[:60]
        try:
            limit = int(request.args.get("limit", 8))
        except ValueError:
            limit = 8
        return jsonify(status="ok", titles=matcher.suggest_titles(q, limit))

    @app.post("/api/target")
    def target():
        """Check one job title against skills already extracted from a resume. No file, no resume text."""
        body = request.get_json(silent=True) or {}
        title = str(body.get("title") or "").strip()[:100]
        skills = body.get("skills")
        if not title:
            return error("Type a job title to check.", 400)
        if not isinstance(skills, list) or len(skills) > 300 or not all(isinstance(x, str) and len(x) <= 60 for x in skills):
            return error("skills must be a list of skill names.", 400)
        return jsonify(status="ok", target_job=matcher.target_job(title, skills))

    @app.post("/api/match")
    def match():
        upload = request.files.get("resume")
        if upload is None or not upload.filename:
            return error("Choose a PDF resume to analyze.", 400)
        data = upload.read()
        if not data:
            return error("This file is empty. Choose a different PDF.", 400)
        if not data.startswith(b"%PDF"):
            return error("Upload a PDF file. Other formats like Word documents are not supported.", 400)

        try:
            top_k = min(max(int(request.form.get("top_k", 10)), 1), MAX_TOP_K)
        except ValueError:
            return error("top_k must be a number.", 400)
        target = (request.form.get("target_job") or "").strip()[:100]

        try:
            text = extract_text_from_pdf(data)
        except PdfTextError as e:
            return error(str(e), 422)

        return jsonify(matcher.analyze(text, target_job=target or None, top_k=top_k))

    @app.post("/api/ats-check")
    def ats_check():
        """Return transparent, heuristic resume-readiness checks; not a vendor ATS score."""
        upload = request.files.get("resume")
        if upload is None or not upload.filename:
            return error("Choose a PDF resume to analyze.", 400)
        data = upload.read()
        if not data or not data.startswith(b"%PDF"):
            return error("Upload a valid PDF resume.", 400)
        try:
            text = extract_text_from_pdf(data)
        except PdfTextError as exc:
            return error(str(exc), 422)
        plain = " ".join(text.split())
        low = plain.lower()
        checks = [
            ("Contact information", bool(__import__("re").search(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}", plain)) or bool(__import__("re").search(r"(?:\+?\d[\d ()-]{7,}\d)", plain)), "Add a readable email address and phone number."),
            ("Experience section", any(x in low for x in ["experience", "employment", "work history"]), "Add a clearly labelled Experience section if relevant."),
            ("Education section", "education" in low or "qualification" in low, "Add an Education section with qualification and institution."),
            ("Skills section", "skills" in low or len(extract_skills(plain)) >= 4, "Add a Skills section using truthful role-related keywords."),
            ("Projects or achievements", any(x in low for x in ["projects", "achievement", "成果"]), "Include relevant projects or achievements with your contribution."),
            ("Readable content length", len(plain) >= 500, "Add enough relevant detail; avoid image-only or overly short resumes."),
            ("Action and impact language", any(x in low for x in ["developed", "managed", "created", "improved", "implemented", "led", "designed"]), "Start bullet points with clear action verbs and explain outcomes."),
            ("Quantified results", bool(__import__("re").search(r"\b\d+(?:%|\+|\s*(?:users|clients|projects|years|months))", low)), "Where accurate, quantify outcomes (for example, time saved or users supported)."),
        ]
        score = round(sum(1 for _, ok, _ in checks if ok) / len(checks) * 100)
        return jsonify(status="ok", score=score, checks=[{"name": n, "passed": ok, "tip": tip} for n, ok, tip in checks],
                       note="Heuristic guidance only. Different employers use different ATS systems; this is not an ATS certification.",
                       word_count=len(plain.split()), skills_found=len(extract_skills(plain)))

    @app.post("/api/live-match")
    def live_match():
        """Fetch current third-party job feeds, then rank them against the uploaded PDF."""
        upload = request.files.get("resume")
        if upload is None or not upload.filename:
            return error("Choose your PDF resume before searching live jobs.", 400)
        data = upload.read()
        if not data or not data.startswith(b"%PDF"):
            return error("Upload a valid PDF resume.", 400)
        try:
            text = extract_text_from_pdf(data)
        except PdfTextError as exc:
            return error(str(exc), 422)
        query = (request.form.get("q") or "").strip()[:80]
        region = (request.form.get("region") or "worldwide").strip().lower()
        location_filter = (request.form.get("location") or "").strip().lower()[:80]
        work_mode = (request.form.get("work_mode") or "any").strip().lower()
        if work_mode not in {"any", "remote", "onsite"}: work_mode = "any"
        if region not in {"worldwide", "pakistan"}:
            region = "worldwide"
        try:
            live_jobs, provider_notes = fetch_live_jobs(query=query, region=region, limit=80)
            if location_filter:
                live_jobs = [j for j in live_jobs if location_filter in str(j.get("location", "")).lower() or location_filter in str(j.get("description", "")).lower()]
            if work_mode == "remote": live_jobs = [j for j in live_jobs if j.get("remote")]
            elif work_mode == "onsite": live_jobs = [j for j in live_jobs if not j.get("remote")]
        except Exception as exc:
            log.warning("Live job providers failed: %s", exc)
            return error("Live job providers could not be reached. Check your internet connection and try again. Details: " + str(exc)[:500], 502)
        if not live_jobs:
            return jsonify(status="ok", source="live", matches=[], resume_skills=extract_skills(text),
                           provider_notes=provider_notes,
                           message="No live jobs matched this search. Try Worldwide or a broader keyword.")

        records = []
        for index, job in enumerate(live_jobs):
            full_text = " ".join([job.get("title", ""), job.get("company", ""), job.get("description", ""),
                                  job.get("location", ""), " ".join(str(tag) for tag in job.get("tags", []))])
            records.append({"job_id": index, "title": job["title"], "company": job["company"],
                            "description": full_text, "clean_text": clean_text(full_text),
                            "skills": extract_skills(full_text)})
        try:
            live_matcher = JobMatcher(pd.DataFrame(records), dataset_note="")
            result = live_matcher.analyze(text, top_k=min(len(records), 50))
            for match in result["matches"]:
                metadata = live_jobs[int(match["job_id"])]
                match.update({"location": metadata["location"], "apply_url": metadata["apply_url"],
                              "source": metadata["source"], "posted_at": metadata["posted_at"],
                              "remote": metadata["remote"]})
            result["source"] = "live"
            result["provider_notes"] = provider_notes
            result["region"] = region
            result["query"] = query
            result["location_filter"] = location_filter
            result["work_mode"] = work_mode
            result["disclaimer"] = "Jobs were fetched from external feeds at search time. Provider update schedules vary. Match scores are text/skill similarity estimates, not hiring probabilities. Open the source listing and follow its application instructions. Some provider links lead to a job-board page rather than a direct employer form."
            return jsonify(result)
        except Exception as exc:
            log.exception("Could not rank live jobs")
            return error("Live jobs were fetched but could not be ranked: " + str(exc)[:300], 500)

    @app.errorhandler(413)
    def too_big(_):
        return error("The file is larger than %d MB." % MAX_UPLOAD_MB, 413)

    @app.errorhandler(500)
    def server_error(e):
        log.exception("Unexpected error while handling a request")   # never includes resume text
        return error("Something went wrong on the server. Try again.", 500)

    return app


def error(message: str, status: int):
    return jsonify(status="error", message=message), status


app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
