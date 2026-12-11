"""Step 1 of the evaluation: build the sheet where you mark which jobs are relevant for each CV.

    python scripts/make_label_sheet.py                       # CVs in resumes_private/, jobs in data/processed/jobs_clean.csv
    python scripts/make_label_sheet.py --resumes my_cvs --pool 8

For each CV it collects the top jobs of several ranking methods (a "pool"), shuffles them so you cannot tell
which method put a job high, and writes data/labels/label_sheet.csv. Open it in Excel and fill the `relevant`
column with 1 (this job fits this person) or 0 (it does not). Then run scripts/evaluate.py.

Rule of thumb for deciding: "Would this person reasonably apply for this job, given their studies, skills and
experience?" Use the job title and the description snippet, and judge every CV the same way.
"""
import argparse
import csv
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.data.loader import default_jobs_path, load_jobs  # noqa: E402
from src.evaluation.rankers import rank_all  # noqa: E402
from src.matching.pipeline import JobMatcher  # noqa: E402
from src.preprocessing.skill_extractor import extract_skills  # noqa: E402
from src.resume_parser.pdf_reader import PdfTextError, extract_text_from_pdf  # noqa: E402

FIELDS = ["resume", "job_id", "title", "company", "skills_matched", "description_snippet", "relevant"]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--resumes", default="resumes_private", help="folder with the CV PDFs")
    ap.add_argument("--jobs", default=None)
    ap.add_argument("--pool", type=int, default=7, help="top N jobs taken from each ranking method (default 7)")
    ap.add_argument("--only", default=None, help="only CVs whose file name contains this text (e.g. saad); "
                    "the result goes to label_sheet_<text>.csv so your existing sheet is not overwritten")
    ap.add_argument("--out", default=None)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    pdfs = sorted(Path(args.resumes).glob("*.pdf"))
    if args.only:
        pdfs = [p for p in pdfs if args.only.lower() in p.name.lower()]
    if args.out is None:
        args.out = "data/labels/label_sheet_%s.csv" % args.only.lower() if args.only else "data/labels/label_sheet.csv"
    if not pdfs:
        raise SystemExit("No PDF files found in %s. Put the CVs there first." % args.resumes)

    jobs_path = Path(args.jobs) if args.jobs else default_jobs_path()
    jobs = load_jobs(jobs_path)
    print("Jobs: %d (%s)" % (len(jobs), jobs_path.name))
    matcher = JobMatcher(jobs)
    by_id = jobs.set_index("job_id")
    rng = random.Random(args.seed)

    rows = []
    for pdf in pdfs:
        try:
            text = extract_text_from_pdf(pdf)
        except PdfTextError as e:
            print("Skipped %s: %s" % (pdf.name, e))
            continue
        skills = set(extract_skills(text))
        pool = []
        for name, ids in rank_all(matcher, text).items():
            for j in ids[:args.pool]:
                if j not in pool:
                    pool.append(j)
        rng.shuffle(pool)
        for j in pool:
            r = by_id.loc[j]
            have = [s for s in r["skills"] if s in skills]
            snippet = " ".join(str(r["description"]).split())[:300]
            rows.append({"resume": pdf.name, "job_id": j, "title": r["title"], "company": r["company"],
                         "skills_matched": ", ".join(have), "description_snippet": snippet, "relevant": ""})
        print("%-32s skills found: %-3d jobs to label: %d" % (pdf.name, len(skills), len(pool)))

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", newline="", encoding="utf-8-sig") as f:   # utf-8-sig so Excel reads it correctly
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    print("\nWrote %d rows to %s. Open it in Excel, fill the 'relevant' column with 1 or 0, save as CSV, then run:"
          "\n    python scripts\\evaluate.py" % (len(rows), out))


if __name__ == "__main__":
    main()
