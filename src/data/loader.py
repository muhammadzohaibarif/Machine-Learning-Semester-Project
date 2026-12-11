"""Load the prepared jobs file."""
from pathlib import Path
from typing import Optional

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
PROCESSED = ROOT / "data" / "processed" / "jobs_clean.csv"
SAMPLE = ROOT / "data" / "sample" / "jobs_sample.csv"


def default_jobs_path() -> Path:
    """Use the real prepared dataset when it exists, otherwise the small synthetic sample."""
    return PROCESSED if PROCESSED.exists() else SAMPLE


def is_sample(path: Path) -> bool:
    return Path(path).resolve() == SAMPLE.resolve()


def load_jobs(path: Optional[Path] = None) -> pd.DataFrame:
    """Return a DataFrame with job_id, title, company, description, clean_text and skills (a list of str)."""
    df = pd.read_csv(path or default_jobs_path(), keep_default_na=False)
    needed = {"job_id", "title", "description", "clean_text", "skills"}
    missing = needed - set(df.columns)
    if missing:
        raise ValueError("Jobs file is missing columns %s. Create it with scripts/prepare_dataset.py." % sorted(missing))
    if "company" not in df.columns:
        df["company"] = ""
    df["skills"] = df["skills"].map(lambda s: [x for x in str(s).split("|") if x])
    return df
