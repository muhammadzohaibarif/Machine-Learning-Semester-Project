# Live job search and application links

## What is new

- `POST /api/live-match` accepts a PDF resume, optional keyword, and region (`worldwide` or `pakistan`).
- The backend fetches job feeds when the user clicks **Find live jobs**.
- Results are ranked with the project's existing TF-IDF + skill-coverage matcher.
- Live results include source, location, posting date when provided, and an external listing/application URL.
- The **View listing & apply** link opens the source listing in a new tab. The candidate must review the listing, complete any employer-specific questions, and submit on that site.

## Providers

1. Arbeitnow public Job Board API: `https://www.arbeitnow.com/api/job-board-api`
2. Remotive remote jobs API: `https://remotive.com/api/remote-jobs`

The app requests these feeds at search time and caches each query for five minutes. A provider may update its own feed on a schedule, so fetching at request time does not mean the employer posted the job at that exact second. Remotive listings may be delayed by the provider. The UI deliberately describes these as external live-feed results, not guaranteed instant postings.

## Important limitations

- Provider availability, country coverage, and fields vary. Pakistan-only mode filters the returned location and description text for the word `Pakistan`; it cannot guarantee that every Pakistan vacancy is represented.
- Some external URLs open a job-board listing rather than a direct company application form. Follow the instructions on the destination page.
- This project does not auto-submit third-party applications or bypass CAPTCHAs, logins, or employer controls. The applicant reviews and submits the application on the destination website.
- Similarity scores compare resume wording and detected skills. They are not hiring probabilities.
- The PDF is parsed in memory for the live search request and is not saved by this endpoint.

## Run on Windows

Double-click `run_windows.bat`, or from PowerShell in the project folder run:

```powershell
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe -m backend.app
```

Open `http://127.0.0.1:5000/`. This uses the venv Python executable directly and avoids PowerShell's script activation policy.

## Demo steps

1. Start the Flask server and open the local URL.
2. Upload a text-based PDF resume and click **Analyze resume**.
3. In the Best matches section choose Worldwide or Pakistan only.
4. Optionally enter a role keyword such as `Python`, `Data Analyst`, or `Frontend`.
5. Click **Find live jobs** and wait for the provider request.
6. Review the score, skills, location, source and listing date.
7. Click **View listing & apply**. Review the external page and complete its application process yourself.

If a provider is unavailable, the interface reports that live search failed; it does not silently substitute the sample CSV and call it live data.
