"""First working prototype: PDF resume in, ranked jobs out. No web server needed.

    python run_prototype.py                                      # uses a sample resume and the default dataset
    python run_prototype.py path/to/resume.pdf
    python run_prototype.py resume.pdf --top 5 --target "Data Scientist"
    python run_prototype.py resume.pdf --jobs data/processed/jobs_clean.csv
"""
import argparse
from pathlib import Path

from src.data.loader import default_jobs_path, is_sample, load_jobs
from src.matching.pipeline import JobMatcher
from src.resume_parser.pdf_reader import PdfTextError, extract_text_from_pdf
from src.utils.dataset_note import dataset_note_for

SAMPLE_RESUME = Path(__file__).parent / "data" / "sample" / "resumes" / "sample_resume_data_analyst.pdf"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("resume", nargs="?", default=str(SAMPLE_RESUME), help="path to a PDF resume")
    ap.add_argument("--jobs", default=None, help="prepared jobs CSV (default: data/processed/jobs_clean.csv, else the sample)")
    ap.add_argument("--top", type=int, default=10)
    ap.add_argument("--target", default=None, help="a target job title to analyze")
    args = ap.parse_args()

    jobs_path = Path(args.jobs) if args.jobs else default_jobs_path()
    jobs = load_jobs(jobs_path)
    matcher = JobMatcher(jobs, dataset_note=dataset_note_for(jobs_path))

    try:
        text = extract_text_from_pdf(args.resume)
    except PdfTextError as e:
        raise SystemExit("Error: %s" % e)

    result = matcher.analyze(text, target_job=args.target, top_k=args.top)

    print("\nResume: %s" % args.resume)
    print("Jobs compared: %d (from %s)" % (len(jobs), jobs_path.name))
    if is_sample(jobs_path):
        print("NOTE: %s" % result["dataset_note"])
    print("Skills found (%d): %s\n" % (len(result["resume_skills"]), ", ".join(result["resume_skills"])))

    print("%-3s %-34s %-22s %6s   %s" % ("#", "Job", "Company", "Score", "Skills on resume"))
    print("-" * 92)
    for i, m in enumerate(result["matches"], 1):
        total = len(m["matched_skills"]) + len(m["missing_skills"])
        print("%-3d %-34s %-22s %5.0f%%   %d of %d" % (i, m["title"][:34], m["company"][:22], m["match_score"] * 100,
                                                       len(m["matched_skills"]), total))

    top = result["matches"][0]
    print("\nTop match: %s. Missing skills: %s" % (top["title"], ", ".join(top["missing_skills"]) or "none"))
    if result["target_job"]:
        t = result["target_job"]
        print("\nTarget job: %s" % t["title"])
        print("  Required skills: %s" % (", ".join(t["required_skills"]) or "no jobs with this title in the dataset"))
        print("  Missing:         %s" % (", ".join(t["missing_skills"]) or "none"))
    print("\nOther roles: %s" % ", ".join("%s (%.0f%%)" % (a["title"], a["match_score"] * 100) for a in result["alternatives"]))
    print("\n%s" % result["disclaimer"])


if __name__ == "__main__":
    main()
