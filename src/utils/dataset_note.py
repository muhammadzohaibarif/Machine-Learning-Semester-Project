"""A short warning shown to the user when the app runs on the synthetic sample jobs instead of a real dataset."""
from pathlib import Path

from src.data.loader import is_sample

SAMPLE_NOTE = ("These results use a small made-up sample of jobs, not real job postings. "
               "Add a real dataset (see data/README.md) for meaningful results.")


def dataset_note_for(jobs_path: Path) -> str:
    return SAMPLE_NOTE if is_sample(jobs_path) else ""
