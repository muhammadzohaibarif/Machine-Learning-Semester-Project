"""Extract text from a PDF resume. Works on a file path, raw bytes or a file-like object,
so an uploaded file can be read straight from memory without saving it to disk."""
import io
from pathlib import Path
from typing import Union

import pdfplumber
from pypdf import PdfReader

MIN_CHARS = 50   # less than this almost always means a scanned image or an empty file


class PdfTextError(ValueError):
    """The PDF could not be read, or it contains no selectable text. The message is safe to show to the user."""


def _open_stream(source: Union[str, Path, bytes, io.IOBase]):
    if isinstance(source, (str, Path)):
        return open(source, "rb")
    if isinstance(source, (bytes, bytearray)):
        return io.BytesIO(source)
    source.seek(0)
    return source


def _with_pdfplumber(stream) -> str:
    with pdfplumber.open(stream) as pdf:
        return "\n".join((page.extract_text() or "") for page in pdf.pages)


def _with_pypdf(stream) -> str:
    stream.seek(0)
    reader = PdfReader(stream)
    return "\n".join((page.extract_text() or "") for page in reader.pages)


def extract_text_from_pdf(source: Union[str, Path, bytes, io.IOBase]) -> str:
    stream = _open_stream(source)
    try:
        text, readable = "", False
        for reader in (_with_pdfplumber, _with_pypdf):   # second reader is a fallback for odd PDFs
            try:
                text = reader(stream).strip()
                readable = True
            except Exception:
                continue
            if len(text) >= MIN_CHARS:
                break
        if not readable:
            raise PdfTextError("This file could not be read as a PDF. It may be damaged or password protected.")
        if len(text) < MIN_CHARS:
            raise PdfTextError("No text could be found in this PDF. It may be a scanned image. "
                               "Upload a PDF where the text can be selected.")
        return text
    finally:
        if isinstance(source, (str, Path)):
            stream.close()
