# Career Toolkit Upgrade

This build extends the supplied Live Apply project while retaining the original resume matching and live job feed flow.

## Added features
- SQLite-backed application tracker: save jobs, update status (Saved, Applied, Interview, Rejected, Selected), and remove entries.
- Dashboard counts for saved, applied, interview and selected jobs.
- ATS-style resume readiness estimate and practical checklist. This is a transparent heuristic based on detected skills, not a real commercial ATS score or hiring prediction.
- Editable cover-letter starter draft based on the selected job and detected/matched skills. It is a local template, not a generative AI service; review and personalize it.
- Career skill roadmap based on skills frequently missing from the top matching jobs.
- Saved keyword/region alerts and a manual "Check saved alerts" action that checks current job feeds using the uploaded resume.
- Live search filters for keyword, region, city/location and remote/on-site work mode.

## Important limitations
- Job feed coverage and refresh schedules depend on Arbeitnow and Remotive. Not every country or employer is represented.
- Saved alerts are checked when the user clicks the check button; there are no background or email notifications.
- The project does not automatically submit applications. The user opens the external listing and completes the employer's application process.
- Salary and experience filters are not provided because the connected feeds do not reliably expose normalized salary/experience data.
- The existing matching score is TF-IDF text similarity plus skill coverage, not a trained supervised model and not a probability of being hired.

## Local data and privacy
- Application tracker and saved alert criteria are stored in `data/career_tracker.sqlite3` on the computer running Flask.
- Uploaded PDF resumes are processed in memory by the existing analysis endpoints and are not saved by these additions.
