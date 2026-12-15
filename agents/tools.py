"""Shared deterministic data tools wrapping src/retrieve.py and src/analytics.py."""

from __future__ import annotations

from pathlib import Path
import sys
import pandas as pd

ROOT_DIR = Path(__file__).resolve().parent.parent
SRC_DIR = ROOT_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from analytics import ALL_YEARS, COMPLETED_YEARS, LATEST_YEAR, year_over_year_growth  # noqa: E402
from retrieve import get_dataframe  # noqa: E402

COMPLETE_YEARS = list(COMPLETED_YEARS)
IN_PROGRESS_YEAR = LATEST_YEAR


def load_placements_df(csv_path: Path | None = None) -> pd.DataFrame:
    """Load verified placement records from processed_placements.csv."""
    return get_dataframe(csv_path).copy()


def strip_pii_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Return DataFrame without student_name or personal identifiers."""
    return df.drop(columns=["student_name"], errors="ignore").copy()
