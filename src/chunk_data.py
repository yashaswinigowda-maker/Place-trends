"""Phase 2: Hierarchical Entity-Grouped Chunking for PlaceTrends."""

from __future__ import annotations

import json
import re
from pathlib import Path
import pandas as pd

ALL_YEARS = ["2022–23", "2023–24", "2024–25", "2025–26"]
LATEST_YEAR = "2025–26"


def _slug(val: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", val.lower()).strip("_")[:48]


def _safe_str(val: object, fallback: str = "Unknown") -> str:
    if pd.isna(val) or not str(val).strip():
        return fallback
    return str(val).strip()


def build_cohort_chunks(df: pd.DataFrame) -> list[dict]:
    """One chunk per unique (academic_year, branch, company_name) cohort."""
    work = df.copy()
    work["branch_clean"] = work["branch"].apply(lambda x: _safe_str(x, "Unknown"))
    work["company_clean"] = work["company_name"].apply(lambda x: _safe_str(x, "Unknown"))

    chunks: list[dict] = []
    grouped = work.groupby(["academic_year", "branch_clean", "company_clean"], sort=True)
    for idx, ((year, branch, company), grp) in enumerate(grouped, start=1):
        students = grp["student_name"].dropna().astype(str).tolist()
        pages = sorted({int(p) for p in grp["page_number"].dropna().tolist()})
        sources = sorted({str(s) for s in grp["source_file"].dropna().tolist()})
        count = len(grp)

        text = (
            f"Placement Cohort Record | Academic Year: {year} | Branch: {branch} | "
            f"Company: {company} | Total Students Placed: {count}\n"
            f"Source: {', '.join(sources)} (Pages: {', '.join(map(str, pages))})\n"
            f"Placed Students ({count}): {', '.join(students)}"
        )

        chunks.append(
            {
                "chunk_id": f"cohort_{idx:04d}_{_slug(year)}_{_slug(branch)}_{_slug(company)}",
                "text": text,
                "metadata": {
                    "chunk_type": "cohort",
                    "academic_year": year,
                    "branch": branch,
                    "company_name": company,
                    "student_count": count,
                    "source_files": ", ".join(sources),
                    "pages": ", ".join(map(str, pages)),
                },
            }
        )
    return chunks


def build_year_summary_chunks(df: pd.DataFrame) -> list[dict]:
    """One summary chunk per academic year."""
    chunks: list[dict] = []
    for year, grp in df.groupby("academic_year", sort=True):
        total = len(grp)
        unique_companies = int(grp["company_name"].dropna().nunique())
        branch_counts = grp["branch"].fillna("Unknown").value_counts().to_dict()
        top_companies = grp["company_name"].dropna().value_counts().head(10).to_dict()
        note = " (In progress)" if year == LATEST_YEAR else ""

        branch_str = ", ".join(f"{b}: {c}" for b, c in branch_counts.items())
        comp_str = ", ".join(f"{co}: {c}" for co, c in top_companies.items())
        sources = ", ".join(sorted(grp["source_file"].dropna().astype(str).unique()))

        text = (
            f"Academic Year Placement Summary | Academic Year: {year}{note}\n"
            f"Total Placements: {total} | Unique Recruiting Companies: {unique_companies}\n"
            f"Branch-wise Placements: {branch_str}\n"
            f"Top Recruiting Companies in {year}: {comp_str}\n"
            f"Source: {sources}"
        )

        chunks.append(
            {
                "chunk_id": f"year_summary_{_slug(year)}",
                "text": text,
                "metadata": {
                    "chunk_type": "year_summary",
                    "academic_year": year,
                    "branch": "ALL",
                    "company_name": "ALL",
                    "student_count": total,
                    "source_files": sources,
                },
            }
        )
    return chunks


def build_company_summary_chunks(df: pd.DataFrame) -> list[dict]:
    """One summary chunk per recruiting company across all years and branches."""
    chunks: list[dict] = []
    valid = df[df["company_name"].notna()].copy()
    for idx, (company, grp) in enumerate(valid.groupby("company_name", sort=True), start=1):
        total = len(grp)
        years_present = sorted(grp["academic_year"].unique().tolist())
        year_counts = grp["academic_year"].value_counts().reindex(years_present, fill_value=0).to_dict()
        branch_counts = grp["branch"].fillna("Unknown").value_counts().to_dict()

        is_continuous = set(ALL_YEARS).issubset(set(years_present))
        is_new_latest = years_present == [LATEST_YEAR]
        status_tags = []
        if is_continuous:
            status_tags.append("Continuous Recruiter (all 4 years)")
        if is_new_latest:
            status_tags.append(f"New Recruiter ({LATEST_YEAR})")
        status_str = "; ".join(status_tags) if status_tags else "Periodic Recruiter"

        year_str = ", ".join(f"{y}: {c}" for y, c in year_counts.items())
        branch_str = ", ".join(f"{b}: {c}" for b, c in branch_counts.items())
        sources = ", ".join(sorted(grp["source_file"].dropna().astype(str).unique()))

        text = (
            f"Company Recruitment Summary | Company: {company} | Total Students Placed: {total}\n"
            f"Recruiter Status: {status_str} | Active Years: {', '.join(years_present)}\n"
            f"Year-wise Breakdown: {year_str}\n"
            f"Branch-wise Breakdown: {branch_str}\n"
            f"Source: {sources}"
        )

        chunks.append(
            {
                "chunk_id": f"company_summary_{idx:04d}_{_slug(company)}",
                "text": text,
                "metadata": {
                    "chunk_type": "company_summary",
                    "academic_year": ", ".join(years_present),
                    "branch": "ALL",
                    "company_name": str(company),
                    "student_count": total,
                    "is_continuous": is_continuous,
                    "is_new_latest": is_new_latest,
                    "source_files": sources,
                },
            }
        )
    return chunks


def build_branch_summary_chunks(df: pd.DataFrame) -> list[dict]:
    """One summary chunk per engineering/academic branch across all years."""
    chunks: list[dict] = []
    valid = df[df["branch"].notna()].copy()
    for idx, (branch, grp) in enumerate(valid.groupby("branch", sort=True), start=1):
        total = len(grp)
        years_present = sorted(grp["academic_year"].unique().tolist())
        year_counts = grp["academic_year"].value_counts().reindex(years_present, fill_value=0).to_dict()
        top_companies = grp["company_name"].dropna().value_counts().head(10).to_dict()

        year_str = ", ".join(f"{y}: {c}" for y, c in year_counts.items())
        comp_str = ", ".join(f"{co}: {c}" for co, c in top_companies.items())
        sources = ", ".join(sorted(grp["source_file"].dropna().astype(str).unique()))

        text = (
            f"Branch Placement Summary | Branch: {branch} | Total Students Placed: {total}\n"
            f"Year-wise Placements: {year_str}\n"
            f"Top Recruiting Companies for {branch}: {comp_str}\n"
            f"Source: {sources}"
        )

        chunks.append(
            {
                "chunk_id": f"branch_summary_{idx:03d}_{_slug(str(branch))}",
                "text": text,
                "metadata": {
                    "chunk_type": "branch_summary",
                    "academic_year": ", ".join(years_present),
                    "branch": str(branch),
                    "company_name": "ALL",
                    "student_count": total,
                    "source_files": sources,
                },
            }
        )
    return chunks


def generate_and_save_chunks(processed_csv: Path, out_jsonl: Path) -> list[dict]:
    df = pd.read_csv(processed_csv)
    cohort_chunks = build_cohort_chunks(df)
    year_chunks = build_year_summary_chunks(df)
    company_chunks = build_company_summary_chunks(df)
    branch_chunks = build_branch_summary_chunks(df)

    # Verify zero student loss in cohort chunks
    cohort_student_sum = sum(c["metadata"]["student_count"] for c in cohort_chunks)
    if cohort_student_sum != len(df):
        raise ValueError(f"Chunk count mismatch: cohort sum {cohort_student_sum} != cleaned rows {len(df)}")

    all_chunks = cohort_chunks + year_chunks + company_chunks + branch_chunks
    out_jsonl.parent.mkdir(parents=True, exist_ok=True)
    with out_jsonl.open("w", encoding="utf-8") as f:
        for ch in all_chunks:
            f.write(json.dumps(ch, ensure_ascii=False) + "\n")

    return all_chunks


if __name__ == "__main__":
    base = Path(__file__).resolve().parent.parent
    in_csv = base / "data" / "processed" / "processed_placements.csv"
    out_file = base / "data" / "processed" / "placement_chunks.jsonl"
    chunks = generate_and_save_chunks(in_csv, out_file)

    counts_by_type: dict[str, int] = {}
    for c in chunks:
        t = c["metadata"]["chunk_type"]
        counts_by_type[t] = counts_by_type.get(t, 0) + 1

    print(f"Total chunks saved to {out_file}: {len(chunks)}")
    print("Chunk counts by type:", counts_by_type)

    # Print 2 sample chunks (1 cohort + 1 company_summary)
    sample_cohort = next(c for c in chunks if c["metadata"]["chunk_type"] == "cohort" and c["metadata"]["student_count"] >= 5)
    sample_company = next(c for c in chunks if c["metadata"]["chunk_type"] == "company_summary" and c["metadata"].get("is_continuous"))

    print("\n--- SAMPLE CHUNK 1 (cohort) ---")
    print(json.dumps(sample_cohort, indent=2, ensure_ascii=False))
    print("\n--- SAMPLE CHUNK 2 (company_summary) ---")
    print(json.dumps(sample_company, indent=2, ensure_ascii=False))
