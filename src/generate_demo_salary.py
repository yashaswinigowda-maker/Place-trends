"""Generate reproducible synthetic demo salary dataset without modifying processed_placements.csv."""

from __future__ import annotations

import random
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]
SOURCE_CSV = BASE_DIR / "data" / "processed" / "processed_placements.csv"
DEMO_CSV = BASE_DIR / "data" / "processed" / "processed_placements_with_demo_salary.csv"


def generate_demo_salary_dataset(
    source_path: Path = SOURCE_CSV,
    output_path: Path = DEMO_CSV,
    seed: int = 42,
    min_lpa: float = 2.5,
    max_lpa: float = 15.0,
) -> pd.DataFrame:
    """Create processed_placements_with_demo_salary.csv with reproducible synthetic salaries."""
    df = pd.read_csv(source_path).copy()
    rng = random.Random(seed)

    applicable = (
        df["company_name"].notna()
        & (df["company_name"].astype(str).str.strip() != "")
        & df["student_name"].notna()
        & (df["student_name"].astype(str).str.strip() != "")
    )

    df["synthetic_salary_lpa"] = [
        round(rng.uniform(min_lpa, max_lpa), 2) if ok else pd.NA for ok in applicable
    ]
    df["salary_source"] = ["Synthetic Demo Data" if ok else "" for ok in applicable]
    df["salary_type"] = ["Illustrative / Not Actual" if ok else "" for ok in applicable]

    df.to_csv(output_path, index=False)
    return df


if __name__ == "__main__":
    out = generate_demo_salary_dataset()
    valid = pd.to_numeric(out["synthetic_salary_lpa"], errors="coerce").dropna()
    print(f"Saved {len(out)} rows ({len(valid)} with synthetic_salary_lpa) to {DEMO_CSV}")
