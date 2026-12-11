import importlib.util
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location("evaluate_script", Path(__file__).parents[1] / "scripts" / "evaluate.py")
evaluate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(evaluate)

ROWS = [("cv_a.pdf", 5, "Biologist’s Aide", 1), ("cv_a.pdf", 6, "Driver", 0), ("cv_b.pdf", 7, "Analyst", 1)]


def write(tmp_path, delim, enc, header=("resume", "job_id", "title", "relevant")):
    f = tmp_path / "labels.csv"
    lines = [delim.join(header)] + [delim.join(str(x) for x in r) for r in ROWS]
    f.write_bytes("\r\n".join(lines).encode(enc))
    return f


@pytest.mark.parametrize("delim", [",", ";", "\t"])
@pytest.mark.parametrize("enc", ["utf-8-sig", "cp1252"])
def test_labels_are_read_in_any_excel_save_format(tmp_path, delim, enc):
    labels, unlabeled = evaluate.read_labels(write(tmp_path, delim, enc))
    assert labels == {"cv_a.pdf": {5}, "cv_b.pdf": {7}} and unlabeled == 0


def test_missing_columns_give_a_clear_message(tmp_path):
    with pytest.raises(SystemExit, match="needs the columns"):
        evaluate.read_labels(write(tmp_path, ",", "utf-8-sig", header=("name", "job_id", "title", "relevant")))


def test_utf16_and_odd_bytes_are_read(tmp_path):
    f = tmp_path / "u16.csv"
    f.write_bytes("resume\tjob_id\trelevant\ncv_a.pdf\t5\t1\n".encode("utf-16"))
    assert evaluate.read_labels(f)[0] == {"cv_a.pdf": {5}}
    g = tmp_path / "odd.csv"
    g.write_bytes(b"resume,job_id,note,relevant\r\ncv_a.pdf,5,\x81\x8d\x8f,1\r\n")
    assert evaluate.read_labels(g)[0] == {"cv_a.pdf": {5}}


def test_xlsx_is_read_even_when_named_csv(tmp_path):
    openpyxl = pytest.importorskip("openpyxl")
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(["resume", "job_id", "title", "relevant"])
    ws.append(["cv_a.pdf", 5, "Biologist\u2019s Aide", 1])
    ws.append(["cv_a.pdf", 6, "Driver", 0])
    ws.append(["cv_b.pdf", 7, "Analyst", 1])
    other = wb.create_sheet("How to")
    other.append(["ignored"])
    f = tmp_path / "labels.csv"
    wb.save(f)
    assert evaluate.read_labels(f) == ({"cv_a.pdf": {5}, "cv_b.pdf": {7}}, 0)
