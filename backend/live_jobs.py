"""Fetch public job-board listings at request time.

Providers are queried live by this backend. Provider refresh schedules and coverage vary;
"live" means fetched at request time, not guaranteed instant publication by employers.
"""
from __future__ import annotations

import json
import re
import time
from html import unescape
from typing import Any
from urllib.parse import urlencode
from urllib.request import Request, urlopen

_TIMEOUT = 12
_CACHE_SECONDS = 300
_cache: dict[str, tuple[float, list[dict[str, Any]]]] = {}


def _get_json(url: str) -> Any:
    req = Request(url, headers={"User-Agent": "AIJobMatchStudentProject/1.0 (job search demo)", "Accept": "application/json"})
    with urlopen(req, timeout=_TIMEOUT) as response:
        if response.status != 200:
            raise RuntimeError(f"Provider returned HTTP {response.status}")
        return json.loads(response.read().decode("utf-8", errors="replace"))


def _plain_html(value: str, limit: int = 5000) -> str:
    value = re.sub(r"(?is)<(script|style).*?>.*?</\1>", " ", value or "")
    value = re.sub(r"(?s)<[^>]+>", " ", value)
    return re.sub(r"\s+", " ", unescape(value)).strip()[:limit]


def _valid_url(value: str) -> str:
    value = str(value or "").strip()
    return value if value.startswith("https://") or value.startswith("http://") else ""


def fetch_live_jobs(query: str = "", region: str = "worldwide", limit: int = 60) -> tuple[list[dict[str, Any]], list[str]]:
    query = " ".join((query or "").split())[:80]
    region = (region or "worldwide").lower()
    key = f"{query.lower()}|{region}|{limit}"
    now = time.time()
    cached = _cache.get(key)
    if cached and now - cached[0] < _CACHE_SECONDS:
        return cached[1], ["Cached provider response (5-minute cache)."]

    jobs: list[dict[str, Any]] = []
    notes: list[str] = []
    errors: list[str] = []

    # Arbeitnow public job-board API. No API key is required for this public endpoint.
    try:
        payload = _get_json("https://www.arbeitnow.com/api/job-board-api")
        rows = payload.get("data", []) if isinstance(payload, dict) else []
        for row in rows:
            title = str(row.get("title") or "").strip()
            company = str(row.get("company_name") or "Unknown company").strip()
            desc = _plain_html(row.get("description", ""))
            location = str(row.get("location") or "Not specified")
            tags = row.get("tags") or []
            url = _valid_url(row.get("url"))
            if not title or not url:
                continue
            jobs.append({"title": title, "company": company, "description": desc,
                         "location": location, "tags": tags if isinstance(tags, list) else [],
                         "apply_url": url, "source": "Arbeitnow", "posted_at": row.get("created_at") or "",
                         "remote": bool(row.get("remote"))})
        notes.append(f"Arbeitnow: fetched {len(rows)} feed records.")
    except Exception as exc:
        errors.append(f"Arbeitnow unavailable: {type(exc).__name__}: {exc}")

    # Remotive remote-work API. Its publisher notes that listings may be delayed; do not claim instant posting.
    try:
        params = {"limit": 50}
        if query:
            params["search"] = query
        payload = _get_json("https://remotive.com/api/remote-jobs?" + urlencode(params))
        rows = payload.get("jobs", []) if isinstance(payload, dict) else []
        for row in rows:
            title = str(row.get("title") or "").strip()
            company = str(row.get("company_name") or "Unknown company").strip()
            desc = _plain_html(row.get("description", ""))
            url = _valid_url(row.get("url"))
            if not title or not url:
                continue
            tags = row.get("tags") or []
            jobs.append({"title": title, "company": company, "description": desc,
                         "location": str(row.get("candidate_required_location") or "Remote / location varies"),
                         "tags": tags if isinstance(tags, list) else [],
                         "apply_url": url, "source": "Remotive", "posted_at": row.get("publication_date") or "",
                         "remote": True})
        notes.append(f"Remotive: fetched {len(rows)} feed records (publisher may delay listings).")
    except Exception as exc:
        errors.append(f"Remotive unavailable: {type(exc).__name__}: {exc}")

    # De-duplicate by official application URL.
    seen = set()
    unique = []
    for job in jobs:
        marker = job["apply_url"].rstrip("/").lower()
        if marker in seen:
            continue
        seen.add(marker)
        unique.append(job)

    if query:
        q = query.lower()
        unique = [j for j in unique if q in (j["title"] + " " + j["company"] + " " + j["description"] + " " + " ".join(j["tags"])).lower()]
    if region == "pakistan":
        unique = [j for j in unique if "pakistan" in (j["location"] + " " + j["description"]).lower()]
    elif region == "worldwide":
        pass
    unique = unique[:max(1, min(int(limit), 100))]
    if not unique and errors:
        raise RuntimeError("No live provider could be reached. " + " | ".join(errors))
    if errors:
        notes.extend(errors)
    _cache[key] = (now, unique)
    return unique, notes
