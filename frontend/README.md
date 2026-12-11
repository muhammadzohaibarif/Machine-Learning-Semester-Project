# JobMatch frontend

Plain HTML, CSS and JavaScript with Bootstrap 5 (layout and forms) and Plotly.js (charts).
No build step. Bootstrap, Plotly and the two Google fonts load from a CDN, so the page needs internet.

## Run it

**1. Look at it now, without the backend (demo mode)**

```bash
cd frontend
python -m http.server 8000
# open http://localhost:8000/?demo=1
```

Demo mode shows sample results from `js/mock.js`. It does not read your PDF, and the page says so.

**2. With the Flask backend**

The project backend serves this folder and the API from the same address, so no CORS setup is needed:

```bash
# from the project root
python -m backend.app
# open http://127.0.0.1:5000/
```

The pill in the top right turns to "Server connected" when `/api/health` answers. While the backend runs on the
made-up sample jobs, the results page shows a notice about it (`dataset_note` in the response).

If you open `index.html` straight from disk, the page calls `http://127.0.0.1:5000` and the browser blocks that
unless the backend allows it: start the backend with the environment variable `JM_ALLOW_CORS=1`.

Modes: `?demo=1` forces demo data, `?live=1` forces the backend. Default is automatic.

## What the backend must return

`POST /api/match`, multipart form: `resume` (PDF file), `target_job` (optional text), `top_k` (optional number).

```json
{
  "status": "ok",
  "resume_skills": ["python", "sql"],
  "matches": [
    { "job_id": 12, "title": "Data Analyst", "company": "Example Co", "match_score": 0.74,
      "matched_skills": ["sql"], "missing_skills": ["tableau"] }
  ],
  "target_job": { "title": "Data Scientist", "required_skills": ["python", "statistics"], "missing_skills": ["statistics"] },
  "alternatives": [ { "title": "BI Analyst", "match_score": 0.61 } ],
  "disclaimer": "Scores are similarity estimates, not a guarantee of suitability.",
  "dataset_note": "optional text shown above the results, for example a warning about sample data"
}
```

- `match_score` is a number from 0 to 1.
- `target_job` is `null` when no title was sent. An empty `required_skills` shows "No skill list is available".
- On failure return a non-200 status with `{"status": "error", "message": "..."}`. The message is shown to the user as written.
- Skills are lowercase strings. The page capitalizes them for display.
- "Skills to learn next" is calculated in the browser from the `missing_skills` of the returned jobs.

Extra endpoints used by the page:

- `GET /api/titles?q=nur&limit=8` returns `{"status":"ok","titles":[{"title":"Registered Nurse","postings":12}]}`. Titles come from the loaded postings, so suggestions fit every field. Empty `q` returns the most common titles.
- `POST /api/target` (JSON `{"title": "Accountant", "skills": ["excel"]}`) returns `{"status":"ok","target_job":{...}}` with `required_skills`, `matched_skills`, `missing_skills`, `coverage`, `postings`, `companies` (and `suggestions` when no posting has that title). Only skill names are sent, never the PDF.

## Your logo and names

Put your logo at `frontend/assets/logo.png` (square, about 256 px; replace the placeholder). Names for the top bar, footer and printed report are in `js/config.js` under `brand` (`name`, `owner`, `team`, `supervisor`). Empty values are hidden.

## Files

| File | Job |
|---|---|
| `index.html` | Page structure |
| `css/style.css` | All styling and colors (tokens at the top) |
| `js/config.js` | Backend address, mode, file size limit |
| `js/api.js` | Calls `/api/health`, `/api/match`, `/api/titles`, `/api/target` |
| `js/suggest.js` | Job title autocomplete |
| `js/hero.js` | Example cards (one field at a time) and your own top matches |
| `js/report.js` | Printed report |
| `js/mock.js` | Demo data in the same shape as the real response |
| `js/util.js` | Escaping, score bands, response cleanup |
| `js/charts.js` | The three Plotly charts |
| `js/render.js` | Draws the results |
| `js/app.js` | Upload form, errors, buttons |

## Notes

- Everything that comes from the backend is escaped before it is shown.
- Match score is a similarity estimate. The page never calls it accuracy.
- Accuracy numbers (Precision@K, Recall@K) belong in the evaluation report, not on this page.
