"""Step 2 of the evaluation: compare the ranking methods on the labels you filled in.

    python scripts/evaluate.py                    # reads data/labels/label_sheet.csv and the CVs in resumes_private/

Prints Precision@K and Recall@K for text-only, skills-only and the hybrid score with several weights, and
saves them to data/labels/evaluation_results.csv.

How to read it: jobs that were never in the label sheet count as "not relevant" (the usual pooling assumption),
and recall is measured against the relevant jobs you found in the sheet, not against every job that exists.
Say both in the report. With only a handful of CVs the numbers are rough: write the number of CVs next to them.
"""
import argparse
import csv
import io
import sys
import xml.etree.ElementTree as ET
import zipfile
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.data.loader import default_jobs_path, load_jobs  # noqa: E402
from src.evaluation.metrics import evaluate_rankings  # noqa: E402
from src.evaluation.rankers import rank_all  # noqa: E402
from src.matching.pipeline import JobMatcher  # noqa: E402
from src.resume_parser.pdf_reader import extract_text_from_pdf  # noqa: E402


def _read_xlsx(path):
    """Read the first sheet of an .xlsx file into a list of dicts (header row = column names).
    Uses only the standard library, so no extra package is needed."""
    ns = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
          "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
          "p": "http://schemas.openxmlformats.org/package/2006/relationships"}
    with zipfile.ZipFile(path) as z:
        shared = []
        if "xl/sharedStrings.xml" in z.namelist():
            root = ET.fromstring(z.read("xl/sharedStrings.xml"))
            shared = ["".join(t.text or "" for t in si.iter("{%s}t" % ns["m"])) for si in root.findall("m:si", ns)]
        wb = ET.fromstring(z.read("xl/workbook.xml"))
        rid = wb.find("m:sheets/m:sheet", ns).get("{%s}id" % ns["r"])
        rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
        target = next(r.get("Target") for r in rels.findall("p:Relationship", ns) if r.get("Id") == rid)
        sheet = ET.fromstring(z.read("xl/" + target.lstrip("/").replace("xl/", "", 1)))

    def col(ref):
        n = 0
        for ch in ref:
            if not ch.isalpha():
                break
            n = n * 26 + ord(ch.upper()) - 64
        return n - 1

    table = []
    for row in sheet.iter("{%s}row" % ns["m"]):
        cells = {}
        for c in row.findall("m:c", ns):
            kind, v = c.get("t"), c.find("m:v", ns)
            if kind == "inlineStr":
                val = "".join(t.text or "" for t in c.iter("{%s}t" % ns["m"]))
            elif v is None or v.text is None:
                val = ""
            elif kind == "s":
                val = shared[int(v.text)]
            else:
                val = v.text
                if val.endswith(".0"):
                    val = val[:-2]
            cells[col(c.get("r"))] = val
        table.append([cells.get(i, "") for i in range(max(cells) + 1)] if cells else [])
    if not table:
        return []
    header = [h.strip() for h in table[0]]
    return [dict(zip(header, r + [""] * (len(header) - len(r)))) for r in table[1:] if any(r)]


def _read_rows(path):
    """Rows of the filled sheet as dicts, whatever Excel saved: .xlsx, or CSV/text in UTF-8, UTF-16 or Windows encoding."""
    raw = Path(path).read_bytes()
    if raw[:2] == b"PK":
        return _read_xlsx(path)
    if raw[:2] in (b"\xff\xfe", b"\xfe\xff"):
        text = raw.decode("utf-16")
    else:
        for enc in ("utf-8-sig", "cp1252"):
            try:
                text = raw.decode(enc)
                break
            except UnicodeDecodeError:
                continue
        else:
            text = raw.decode("latin-1")      # never fails; only odd characters in job text can look wrong
    head = text.splitlines()[0] if text.strip() else ""
    delim = max([",", ";", "\t"], key=head.count)
    return list(csv.DictReader(io.StringIO(text, newline=""), delimiter=delim))


def read_labels(path):
    """Read the filled sheet. Returns ({cv name: set of relevant job ids}, number of rows left blank)."""
    rows = _read_rows(path)
    need = {"resume", "job_id", "relevant"}
    if not rows or not need <= set(rows[0]):
        raise SystemExit("The sheet needs the columns resume, job_id and relevant. Found: %s" % (list(rows[0]) if rows else "nothing"))
    labels, unlabeled = defaultdict(set), 0
    for row in rows:
        v = str(row.get("relevant") or "").strip()
        if v == "":
            unlabeled += 1
        elif v in ("1", "1.0"):
            labels[row["resume"].strip()].add(int(float(row["job_id"])))
        elif v not in ("0", "0.0"):
            raise SystemExit("The 'relevant' column must hold 1 or 0. Found %r for %s." % (v, row["resume"]))
    return labels, unlabeled


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--labels", default="data/labels/label_sheet.csv")
    ap.add_argument("--resumes", default="resumes_private")
    ap.add_argument("--jobs", default=None)
    ap.add_argument("--ks", default="3,5,10")
    ap.add_argument("--out", default="data/labels/evaluation_results.csv")
    args = ap.parse_args()

    labels, unlabeled = read_labels(args.labels)
    if not labels:
        raise SystemExit("No row is marked 1 yet. Fill the 'relevant' column first.")
    all_cvs = {r["resume"].strip() for r in _read_rows(args.labels)}
    for cv in sorted(all_cvs - set(labels)):
        print("Note: %s has no row marked 1, so it is left out of the averages. Check its labels." % cv)
    if unlabeled:
        print("Note: %d rows have no 1 or 0 and are counted as not relevant." % unlabeled)

    jobs = load_jobs(Path(args.jobs) if args.jobs else default_jobs_path())
    matcher = JobMatcher(jobs)

    rankings = defaultdict(dict)     # method -> resume -> ranked job ids
    for resume in labels:
        pdf = Path(args.resumes) / resume
        if not pdf.exists():
            raise SystemExit("The sheet names the CV %r but %s does not exist. The 'resume' column must hold the "
                             "CV file name exactly as made by make_label_sheet.py." % (resume, pdf))
        text = extract_text_from_pdf(pdf)
        for method, ids in rank_all(matcher, text).items():
            rankings[method][resume] = ids

    ks = [int(k) for k in args.ks.split(",")]
    results = []
    for method in rankings:
        for k in ks:
            r = evaluate_rankings(rankings[method], labels, k=k)
            results.append({"method": method, "k": k, "resumes": r["resumes"],
                            "precision": round(r["precision_at_k"], 3), "recall": round(r["recall_at_k"], 3),
                            "f1": round(r["f1_at_k"], 3)})

    print("\nResumes with at least one relevant job: %d\n" % len(labels))
    print("%-14s %3s %10s %8s %6s" % ("method", "K", "precision", "recall", "f1"))
    print("-" * 46)
    for r in results:
        print("%-14s %3d %10.3f %8.3f %6.3f" % (r["method"], r["k"], r["precision"], r["recall"], r["f1"]))

    mid = ks[len(ks) // 2]
    best = max((r for r in results if r["k"] == mid), key=lambda r: r["f1"])
    print("\nBest at K=%d by F1: %s (precision %.3f, recall %.3f)" % (mid, best["method"], best["precision"], best["recall"]))

    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    with open(args.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(results[0]))
        w.writeheader()
        w.writerows(results)
    print("Saved to %s" % args.out)


if __name__ == "__main__":
    main()
