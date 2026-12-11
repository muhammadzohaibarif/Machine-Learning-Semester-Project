from pathlib import Path

import pytest
from reportlab.pdfgen import canvas

from src.resume_parser.pdf_reader import PdfTextError, extract_text_from_pdf

SAMPLES = Path(__file__).resolve().parents[1] / "data" / "sample" / "resumes"


def test_reads_sample_resume_from_path():
    text = extract_text_from_pdf(SAMPLES / "sample_resume_data_analyst.pdf")
    assert "SQL" in text and "Excel" in text


def test_reads_from_bytes_like_an_upload():
    data = (SAMPLES / "sample_resume_ml_student.pdf").read_bytes()
    assert "TensorFlow" in extract_text_from_pdf(data)


def test_empty_pdf_gives_clear_error(tmp_path):
    path = tmp_path / "blank.pdf"
    c = canvas.Canvas(str(path))
    c.showPage()
    c.save()
    with pytest.raises(PdfTextError, match="No text"):
        extract_text_from_pdf(path)


def test_not_a_pdf_gives_clear_error():
    with pytest.raises(PdfTextError, match="could not be read"):
        extract_text_from_pdf(b"this is just text, not a pdf")
