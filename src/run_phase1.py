"""Phase 1 Runner: Resumable PDF extraction + cleaning + verification report."""

from __future__ import annotations

import time
from pathlib import Path
from extract_pdfs import extract_all_pdfs
from clean_data import clean_placements


def main() -> None:
    t0 = time.perf_counter()
    base = Path(__file__).resolve().parent.parent
    data_dir = base / "data"
    raw_csv = data_dir / "processed" / "raw_extracted_placements.csv"
    clean_csv = data_dir / "processed" / "processed_placements.csv"

    summary = extract_all_pdfs(data_dir=data_dir, out_csv=raw_csv, page_timeout_sec=45, force=False)
    cleaned_df = clean_placements(raw_csv=raw_csv, out_csv=clean_csv)
    elapsed = time.perf_counter() - t0

    print("\n================ PHASE 1 VERIFICATION REPORT ================")
    print(f"Total PDFs processed   : {summary['total_pdfs']}")
    print(f"Total pages processed  : {summary['total_pages']} (cached: {summary['cached_pages']}, newly OCR'd: {summary['newly_ocr_pages']})")
    print(f"Total rows extracted   : {summary['total_raw_rows']}")
    print(f"Total cleaned rows     : {len(cleaned_df)}")
    print(f"Extraction errors      : {len(summary['errors']) if summary['errors'] else 'None'}")
    if summary["errors"]:
        for err in summary["errors"]:
            print(f"  - {err}")
    print(f"Elapsed time           : {elapsed:.2f}s")
    print(f"Saved cleaned dataset  : {clean_csv}")
    print("\nCounts by Academic Year:")
    print(cleaned_df["academic_year"].value_counts().sort_index().to_string())
    print("\nCounts by Standardized Branch:")
    print(cleaned_df["branch"].value_counts(dropna=False).to_string())
    print("\n5 Sample Rows from Final Cleaned Dataset:")
    print(cleaned_df.head(5).to_string(index=True))
    print("=============================================================")


if __name__ == "__main__":
    main()
