"""Prepare a real job dataset for the matcher.

Usage (from the project root):
    python scripts/prepare_dataset.py --input data/raw/jobs.csv
    python scripts/prepare_dataset.py --input data/raw/jobs.csv --title-col "Job Title" --desc-col "Job Description" --max-rows 20000
    python scripts/prepare_dataset.py --input data/raw/job_postings.csv --title-filter "data|software|developer|engineer|analyst" --min-skills 3

Writes data/processed/jobs_clean.csv. The backend and run_prototype.py use that file automatically
once it exists. Write the dataset source and license in data/README.md.
"""
import argparse
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.data.prepare import detect_columns, prepare_jobs  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input", required=True, help="raw CSV file")
    ap.add_argument("--output", default=str(ROOT / "data" / "processed" / "jobs_clean.csv"))
    ap.add_argument("--title-col"), ap.add_argument("--desc-col"), ap.add_argument("--company-col")
    ap.add_argument("--title-filter", default=None,
                    help='keep only titles matching this regular expression, e.g. "data|software|developer|engineer|analyst"')
    ap.add_argument("--min-skills", type=int, default=0, help="drop jobs with fewer recognized skills than this")
    ap.add_argument("--max-rows", type=int, default=0, help="keep a random sample of this many rows (0 = all)")
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    raw = pd.read_csv(args.input, low_memory=False)
    print("Raw rows: %d, columns: %s" % (len(raw), list(raw.columns)))
    overrides = {"title": args.title_col, "description": args.desc_col, "company": args.company_col}
    print("Using columns:", detect_columns(raw.columns, overrides))

    if args.max_rows and len(raw) > args.max_rows:
        raw = raw.sample(args.max_rows, random_state=args.seed)
    df = prepare_jobs(raw, overrides, title_filter=args.title_filter, min_skills=args.min_skills)
    if df.empty:
        raise SystemExit("No jobs left after cleaning and filtering. Loosen --title-filter or lower --min-skills.")

    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(args.output, index=False)
    no_skills = int((df["skills"] == "").sum())
    print("Clean rows: %d (dropped %d: empty, too short, duplicate or filtered out)" % (len(df), len(raw) - len(df)))
    print("Jobs with no recognized skills: %d (%.0f%%). Add missing skills to src/preprocessing/skills_vocab.py."
          % (no_skills, 100 * no_skills / max(len(df), 1)))
    print("Top titles:\n%s" % df["title"].value_counts().head(8).to_string())
    print("Saved to", args.output)


if __name__ == "__main__":
    main()
