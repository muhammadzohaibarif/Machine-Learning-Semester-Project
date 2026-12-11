# Data

| Folder | What it holds | In Git? |
|---|---|---|
| `sample/` | Made-up jobs and resumes, only for testing the code | yes |
| `raw/` | The real dataset you download, untouched | no |
| `processed/` | `jobs_clean.csv`, created by `scripts/prepare_dataset.py` | no |

## Why the sample data is not enough

`sample/jobs_sample.csv` is generated from templates by `scripts/make_sample_data.py`. A job of a given role
always uses that role's skills, so the system ranks it well by construction. Use the sample to check that the
code runs. Do not use it to report Precision@K, Recall@K or any other result.

## Dataset options (researched 14 Nov 2026)

"Checked" means I read it on the page. "Not checked" means the page was not reachable from my tools, so confirm it on the download page before you write it in your report.

| Dataset | Use | Size | License | Notes |
|---|---|---|---|---|
| **LinkedIn Job Postings 2023-2024** (Kaggle: `arshkon/linkedin-job-postings`, by Arsh Koneru and Zoey Yu Zou) | jobs | over 124,000 postings (checked) | Not stated on the page I could read. Check the Kaggle page | Scraped from LinkedIn, so say that in the report. Covers every industry, so filter to tech roles (see below). Columns include `job_id`, `title`, `company_name` (checked); a `description` column is expected, confirm after download |
| **Job descriptions** (Hugging Face: `jacob-hugging-face/job-descriptions`) | jobs | under 1,000 rows, 1.89 MB CSV (checked) | llama2 (checked) | Too small for a convincing evaluation; fine for a quick trial |
| **Data science job descriptions** (Hugging Face: `nathansutton/data-science-job-descriptions`) | jobs | about 3,000 descriptions, 14 MB JSON Lines (checked) | Not shown | Only data science roles. Convert the `.jsonl` to CSV first |
| **Resume Dataset** (Kaggle: `snehaanbhawal/resume-dataset`) | test resumes | Not checked | Not checked | Resume text with a job category label. The category could serve as a rough label for evaluation, but confirm size and license first |
| **CareerCorpus** (Mendeley Data, `wzzwn37gmd`) | test resumes | 302 resumes, 6 categories (checked) | CC BY 4.0 (checked) | Real resumes with names and contacts replaced. Categories are Teacher, Finance, Apparel, Accountant, Banking, Research Assistant, so it does not fit a tech skill list |

My suggestion: LinkedIn Job Postings for the jobs (the only option here with enough rows to matter), filtered to
tech roles. For labels and test resumes, plan to label about 10 resumes by hand (see the README, "What to do next").

Resumes contain personal details. Use only public or anonymized ones and never commit them to Git.

## Using LinkedIn Job Postings (or any large job file)

```bash
# 1. Download from the Kaggle page (free account needed), unzip, copy job_postings.csv to data/raw/
# 2. All fields: keep jobs whose descriptions contain at least 3 known skills
python scripts/prepare_dataset.py --input data/raw/job_postings.csv --min-skills 3
#    (optional) one field only, for example tech: add  --title-filter "data|software|developer|engineer"
#    Large file? add  --max-rows 30000  to keep a random sample
# 3. Check the printed summary, then:
python run_prototype.py
```

If too few jobs remain, lower `--min-skills` or add skills to `src/preprocessing/skills_vocab.py`.
The title filter runs before the slow cleaning step, so large files stay fast.

## Using any other real dataset

1. Find a job postings dataset with at least a job title and a job description. Check these before you use it:
   the license allows study use, the postings are in English, there are a few thousand rows or more, and the
   descriptions are real text (not only a few words).
2. Put the file in `data/raw/`.
3. Prepare it:

   ```bash
   python scripts/prepare_dataset.py --input data/raw/YOUR_FILE.csv
   # if the columns are not found automatically:
   python scripts/prepare_dataset.py --input data/raw/YOUR_FILE.csv --title-col "Job Title" --desc-col "Job Description"
   # large files: keep a random sample
   python scripts/prepare_dataset.py --input data/raw/YOUR_FILE.csv --max-rows 20000
   ```

4. Run `python run_prototype.py`. It uses `data/processed/jobs_clean.csv` automatically when it exists.
   The "made-up sample" warning disappears in the app.
5. Check the printed summary. If many jobs have "no recognized skills", add the missing skills to
   `src/preprocessing/skills_vocab.py` and prepare again.

## Dataset record (fill this in for the report)

- Name:
- Source link:
- License:
- Date downloaded:
- Rows before / after cleaning:
- Known problems (duplicates, missing text, one country only, and so on):
