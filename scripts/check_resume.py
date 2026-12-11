"""Check how well the system reads one resume. Prints counts, skills found and unknown words, never the resume text.

    python scripts/check_resume.py path/to/resume.pdf
    python scripts/check_resume.py path/to/resume.pdf --words 60

What to look at:
  * "words" is very small        -> the PDF has little selectable text (scanned image or text drawn as shapes).
  * "single-letter share" high   -> letters are spaced out ("P y t h o n"); the PDF text is garbled.
  * Skills are few but words are many -> the skill list is missing this resume's skills. Look at the unknown
    words below; real skills among them (tools, languages, frameworks) belong in src/preprocessing/skills_vocab.py.
The unknown-words list can contain names and other personal words from the resume. Share only the skills with others.
"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.preprocessing.diagnostics import describe_text  # noqa: E402
from src.resume_parser.pdf_reader import PdfTextError, extract_text_from_pdf  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("resume", help="path to a PDF resume")
    ap.add_argument("--words", type=int, default=40, help="how many unknown words to list")
    args = ap.parse_args()

    try:
        text = extract_text_from_pdf(args.resume)
    except PdfTextError as e:
        raise SystemExit("Error: %s" % e)
    except FileNotFoundError:
        raise SystemExit("Error: file not found: %s" % args.resume)

    d = describe_text(text, args.words)
    print("characters: %d, words: %d, single-letter share: %.0f%%" % (d["characters"], d["words"], 100 * d["single_letter_share"]))
    if d["single_letter_share"] > 0.25:
        print("WARNING: many single letters. The PDF text may be spaced out or garbled.")
    if d["words"] < 80:
        print("WARNING: very little text was found in this PDF.")
    print("\nskills found (%d): %s" % (len(d["skills"]), ", ".join(d["skills"]) or "none"))
    print("\nwords the skill list does not know (word: times used):")
    print("  " + ", ".join("%s: %d" % kv for kv in d["unknown_words"]) if d["unknown_words"] else "  none")


if __name__ == "__main__":
    main()
