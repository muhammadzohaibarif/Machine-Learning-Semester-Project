<<<<<<< HEAD
# AI-Based Job Matching System

Upload a PDF resume, see which jobs fit it best, which skills are missing, and which other roles match.
A university machine learning project: Python, scikit-learn, Flask, and a Bootstrap + Plotly.js frontend.

## Status

| Part | State |
|---|---|
| Frontend (upload, results, charts, demo mode) | done |
| Resume PDF reading, text cleaning | done |
| Skill extraction (dictionary based) | done, vocabulary should grow with the dataset |
| Matching: TF-IDF + skill overlap | done (baseline) |
| Skill gap, target job, alternative roles | done |
| Flask backend (`/api/match`) | done |
| Live job feeds + resume-ranked live listings (`/api/live-match`) | added: Arbeitnow + Remotive |
| External job/application links | added: opens source listing for candidate review and submission |
| Evaluation metrics code | done, needs labeled data |
| Real dataset | **not yet.** Runs on made-up sample jobs until you add one (`data/README.md`) |
| Embeddings / FAISS | next, needs `requirements-optional.txt` |
| Labeled evaluation set and results | next |
| PostgreSQL | not started, not needed for the first version |

## Set up (Windows)

The easiest option is to double-click `run_windows.bat`. It creates a virtual environment, installs packages, and starts Flask without requiring PowerShell script activation.

Or run these commands in PowerShell from the project root:

```powershell
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe -m backend.app
```

Open `http://127.0.0.1:5000/`. To run tests:

```powershell
.\venv\Scripts\python.exe -m pytest
```

## Run

```bash
python run_prototype.py                             # ranked jobs for a sample resume, in the terminal
python run_prototype.py path/to/resume.pdf --top 5 --target "Data Scientist"

python -m backend.app                               # the web app: http://127.0.0.1:5000
```

Real resumes: keep them out of the project folder tree that goes to Git (see `.gitignore`). The live endpoint reads the PDF in memory and does not save it.

## Live job search and applying

After uploading and analyzing a PDF, use **Find live jobs** in the Best matches section. The backend fetches public feeds from Arbeitnow and Remotive at search time, then ranks those listings using the existing TF-IDF + skill-coverage matcher. Choose Worldwide or Pakistan only and optionally enter a keyword. Results include the source and an external listing/application link.

The external link opens the source job listing in a new tab. Some provider links lead to a job-board detail page rather than a direct employer form; follow the listing's application instructions and submit on the destination website. The project does not automatically submit third-party applications. Provider refresh schedules and availability vary, and Remotive may delay listings. The endpoint caches each query for five minutes. See `LIVE_JOB_SEARCH_GUIDE.md` for provider and demo details.

## How matching works

```
resume PDF -> text -> clean (personal details removed) -> skills found
                                   |                          |
                    TF-IDF similarity with each job      skill coverage of each job
                                   \________  match score  ________/
                                                |
                      ranked jobs, matched / missing skills, other roles
```

`match_score = 0.9 * scaled text similarity + 0.1 * skill coverage`. The weights and the similarity scaling
(`SIM_CAP`) in `src/matching/pipeline.py` are starting values. Choose them with the evaluation, not by feeling,
and explain the choice in the report. The score is a similarity estimate, not an accuracy percentage.

## Folders

| Path | Job |
|---|---|
| `src/resume_parser/` | PDF to text |
| `src/preprocessing/` | text cleaning, skill vocabulary, skill extractor |
| `src/data/` | dataset preparation and loading |
| `src/matching/` | TF-IDF matcher, skill gap, the pipeline that builds the response |
| `src/evaluation/` | Precision@K, Recall@K, F1, confusion matrix |
| `backend/` | Flask app |
| `frontend/` | the web page (see `frontend/README.md`) |
| `scripts/` | `prepare_dataset.py` (real data), `make_sample_data.py` (test data) |
| `tests/` | pytest tests |
| `data/` | datasets (see `data/README.md`) |
| `reports/`, `docs/`, `notebooks/` | results, write-up, experiments |

## What to do next

1. **Dataset.** Pick one, record source and license in `data/README.md`, run `scripts/prepare_dataset.py`.
2. **Skills.** Look at jobs with "no recognized skills" and the most common words in descriptions; extend
   `src/preprocessing/skills_vocab.py`.
3. **Labels.** Build a small labeled set: about 10 resumes, each with 10 or more jobs marked relevant or not.
   Include some jobs that are not near the top, so the labels are not only about the system's own favorites.
4. **Evaluate.** Use `src/evaluation/metrics.py` to compare TF-IDF only, skill overlap only and the hybrid score,
   and pick the weights from the results.
5. **Embeddings.** Install `requirements-optional.txt`, add a sentence-embedding matcher next to
   `tfidf_matcher.py`, and compare it in the same evaluation. Add FAISS only if the number of jobs makes search slow.
6. Only then think about a learned model (Logistic Regression, Random Forest) and say why it helps.

## Limits to write in the report

- Skills are found with a dictionary, so skills outside the list are missed and show as "missing".
- Scanned (image) resumes have no text and are rejected.
- Similarity is not suitability. Neither the score nor the coverage predicts hiring.
- Quality depends on the dataset; one country or one industry gives biased recommendations.

## Career toolkit (extended build)

The results page includes a local career workspace:
- Save matching jobs to a SQLite application tracker and update their status (Saved, Applied, Interview, Rejected, Selected).
- ATS-style heuristic checklist and skill-gap roadmap based on detected resume skills and the current match set. This is guidance, not a certified ATS score.
- Editable cover-letter starter draft based on the selected role and matched skills; review and personalize it before use.
- Saved keyword/region alert criteria. This version stores alert preferences locally; it does not send background or email notifications.

Tracker data is stored in `data/career_tracker.sqlite3` on the computer running Flask. The resume PDF is not stored by these features. The live job search still depends on third-party feed availability and coverage. Applying remains a user action on the external employer/job-board site.

## Career Hub features

After analyzing a PDF resume, the Career Hub appears directly below the result summary. It includes:
- SQLite-backed saved jobs and an application tracker (Saved, Applied, Interview, Rejected, Selected).
- A transparent ATS-style resume readiness checklist at `/api/ats-check`. This is heuristic guidance, not a third-party ATS score or certification.
- An editable cover-letter template based on the selected role and detected matching skills; it does not call a paid generative-AI service.
- A skill-gap roadmap based on skills missing from the top matching jobs.
- A personal dashboard with saved/application/interview/offer counts.
- Saved keyword/region searches that can be manually checked against current providers. Alerts do not run in the background and do not send email/push notifications.
- Advanced live search filters for keyword, country/region, city/location and remote/on-site mode.

Tracker and alert records are stored locally in `data/career_tracker.sqlite3` on the machine running the Flask app. Job listings are fetched from the configured public providers; availability and geographic coverage depend on those providers.
=======

>>>>>>> origin/main
