"""Phase 1 (Step 1): Page-by-page, resumable PDF placement extractor using PyMuPDF + RapidOCR."""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FuturesTimeoutError
import gc
import json
import re
from pathlib import Path
import time
import numpy as np
import pandas as pd
import pymupdf
from rapidocr_onnxruntime import RapidOCR

PDF_YEAR_MAP = {
    "Placements-Summary-2022-23-Scanned.pdf": "2022–23",
    "Placements-2023-2024.pdf": "2023–24",
    "Placements-Summary-2024-25-Scanned.pdf": "2024–25",
    "Placements-Summary-2025-26-Scanned.pdf": "2025–26",
}

SKIP_PATTERNS = [
    r"MAHARA[JI]A\s+INSTITUTE",
    r"Belawadi",
    r"Mandya",
    r"Department\s+of\s+Training",
    r"Placements\s+Summary",
    r"^\s*MYSORE\s*$",
    r"^\s*AIYSORE\s*$",
    r"^\s*NOLOGY\s*$",
    r"^\s*Page\s+\d+",
]


def is_skip_text(text: str) -> bool:
    return any(re.search(pat, text, re.IGNORECASE) for pat in SKIP_PATTERNS)


def cluster_rows(items: list[tuple[float, float, str]], y_tol: float = 20.0) -> list[list[tuple[float, float, str]]]:
    """Cluster OCR boxes into horizontal rows based on y-center."""
    if not items:
        return []
    items_sorted = sorted(items, key=lambda x: x[1])
    rows: list[list[tuple[float, float, str]]] = [[items_sorted[0]]]
    row_sum = items_sorted[0][1]
    for item in items_sorted[1:]:
        row_y = row_sum / len(rows[-1])
        if abs(item[1] - row_y) <= y_tol:
            rows[-1].append(item)
            row_sum += item[1]
        else:
            rows.append([item])
            row_sum = item[1]
    return rows


def detect_column_bounds(rows: list[list[tuple[float, float, str]]], page_width: int) -> tuple[int, tuple[float, float, float]]:
    """Find header row index and X-split thresholds (sl_end, name_end, dept_end)."""
    for idx, row in enumerate(rows[:12]):
        row_text = " ".join(it[2] for it in row).lower()
        if ("student" in row_text or "name" in row_text) and "department" in row_text and "company" in row_text:
            xs = {}
            for x, _y, txt in sorted(row, key=lambda r: r[0]):
                t = txt.lower()
                if "si" in t or "sl" in t:
                    xs["sl"] = x
                elif "name" in t or "student" in t:
                    xs["name"] = x
                elif "department" in t:
                    xs["dept"] = x
                elif "company" in t:
                    xs["comp"] = x
            if "name" in xs and "dept" in xs and "comp" in xs:
                sl_end = (xs.get("sl", 0.0) + xs["name"]) / 2.0 if "sl" in xs else xs["name"] * 0.65
                name_end = xs["name"] + (xs["dept"] - xs["name"]) * 0.55
                dept_end = xs["dept"] + (xs["comp"] - xs["dept"]) * 0.44
                return idx, (sl_end, name_end, dept_end)
    return -1, (page_width * 0.14, page_width * 0.40, page_width * 0.66)


def parse_row_cells(row: list[tuple[float, float, str]], bounds: tuple[float, float, float]) -> dict:
    sl_end, name_end, dept_end = bounds
    row_sorted = sorted(row, key=lambda r: r[0])
    sl_parts, name_parts, dept_parts, comp_parts = [], [], [], []
    y_total = 0.0
    for x, y, txt in row_sorted:
        y_total += y
        if x < sl_end:
            sl_parts.append(txt)
        elif x < name_end:
            name_parts.append(txt)
        elif x < dept_end:
            dept_parts.append(txt)
        else:
            comp_parts.append(txt)
    return {
        "y": y_total / len(row_sorted),
        "sl_no": " ".join(sl_parts).strip(),
        "student_name": " ".join(name_parts).strip(),
        "department": " ".join(dept_parts).strip(),
        "company_name": " ".join(comp_parts).strip(),
    }


def merge_split_rows(parsed: list[dict]) -> list[dict]:
    """Merge tilt-split half-rows and wrapped company-name continuation lines."""
    merged: list[dict] = []
    for cur in parsed:
        if not cur["student_name"] and not cur["department"] and not cur["company_name"]:
            continue
        if re.fullmatch(r"\d{1,2}", cur["student_name"]) and not cur["department"] and not cur["company_name"]:
            continue

        if merged:
            prev = merged[-1]
            dy = abs(cur["y"] - prev["y"])
            if (
                dy <= 32.0
                and prev["student_name"]
                and not prev["department"]
                and not prev["company_name"]
                and not cur["student_name"]
                and (cur["department"] or cur["company_name"])
            ):
                prev["department"] = cur["department"]
                prev["company_name"] = cur["company_name"]
                if not prev["sl_no"] and cur["sl_no"]:
                    prev["sl_no"] = cur["sl_no"]
                continue

            if (
                dy <= 32.0
                and not prev["student_name"]
                and (prev["department"] or prev["company_name"])
                and cur["student_name"]
                and not cur["department"]
                and not cur["company_name"]
            ):
                prev["student_name"] = cur["student_name"]
                if not prev["sl_no"] and cur["sl_no"]:
                    prev["sl_no"] = cur["sl_no"]
                continue

            if not cur["student_name"] and not cur["department"] and cur["company_name"] and dy <= 35.0:
                prev["company_name"] = f"{prev['company_name']} {cur['company_name']}".strip()
                continue

        merged.append(cur)
    return merged


def page_cache_file(pages_dir: Path, pdf_name: str, page_num: int) -> Path:
    stem = Path(pdf_name).stem
    return pages_dir / f"{stem}_page_{page_num:03d}.csv"


def seed_cache_from_existing_raw(raw_csv: Path, pages_dir: Path) -> int:
    """Split an existing raw_extracted_placements.csv into per-page cache files so completed pages are not re-OCR'd."""
    if not raw_csv.exists():
        return 0
    df = pd.read_csv(raw_csv)
    if df.empty or "source_file" not in df.columns or "page_number" not in df.columns:
        return 0
    pages_dir.mkdir(parents=True, exist_ok=True)
    seeded = 0
    for (pdf_name, page_num), grp in df.groupby(["source_file", "page_number"], sort=False):
        cache_path = page_cache_file(pages_dir, str(pdf_name), int(page_num))
        if not cache_path.exists():
            grp.to_csv(cache_path, index=False, encoding="utf-8-sig")
            seeded += 1
    return seeded


def _run_ocr_with_timeout(ocr: RapidOCR, img: np.ndarray, timeout_sec: int) -> list:
    with ThreadPoolExecutor(max_workers=1) as pool:
        future = pool.submit(ocr, img)
        res, _ = future.result(timeout=timeout_sec)
        return res or []


def extract_all_pdfs(
    data_dir: Path,
    out_csv: Path,
    dpi: int = 200,
    page_timeout_sec: int = 45,
    force: bool = False,
) -> dict:
    """Extract placement records page-by-page with intermediate caching, resume, progress, and timeouts."""
    pages_dir = out_csv.parent / "pages"
    checkpoint_path = out_csv.parent / "extraction_checkpoint.json"
    pages_dir.mkdir(parents=True, exist_ok=True)

    if not force:
        seeded = seed_cache_from_existing_raw(out_csv, pages_dir)
        if seeded > 0:
            print(f"Seeded {seeded} already-extracted page caches from {out_csv.name}", flush=True)

    # Discover page counts per PDF without keeping all PDFs open simultaneously
    pdf_meta: list[tuple[str, str, int]] = []
    errors: list[dict] = []
    for pdf_name, academic_year in PDF_YEAR_MAP.items():
        pdf_path = data_dir / pdf_name
        if not pdf_path.exists():
            errors.append({"source_file": pdf_name, "page_number": None, "error": f"Missing file: {pdf_path}"})
            continue
        with pymupdf.open(pdf_path) as doc:
            pdf_meta.append((pdf_name, academic_year, len(doc)))

    total_pages = sum(m[2] for m in pdf_meta)
    processed_pages = 0
    newly_ocr_pages = 0
    cached_pages = 0
    ocr: RapidOCR | None = None

    for pdf_name, academic_year, n_pages in pdf_meta:
        pdf_path = data_dir / pdf_name
        last_bounds: tuple[float, float, float] | None = None

        with pymupdf.open(pdf_path) as doc:
            for page_num in range(1, n_pages + 1):
                processed_pages += 1
                pct = (processed_pages / total_pages) * 100.0 if total_pages else 100.0
                cache_path = page_cache_file(pages_dir, pdf_name, page_num)

                if not force and cache_path.exists():
                    cached_pages += 1
                    print(
                        f"[{processed_pages:02d}/{total_pages:02d} | {pct:5.1f}%] "
                        f"{pdf_name} - Page {page_num}/{n_pages} (resumed from cache)",
                        flush=True,
                    )
                    continue

                if ocr is None:
                    ocr = RapidOCR()

                t0 = time.perf_counter()
                try:
                    page = doc[page_num - 1]
                    pix = page.get_pixmap(dpi=dpi)
                    img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.h, pix.w, pix.n)
                    if pix.n == 4:
                        img = img[:, :, :3].copy()
                    else:
                        img = img.copy()
                    page_w = pix.w
                    del pix

                    res = _run_ocr_with_timeout(ocr, img, timeout_sec=page_timeout_sec)
                    del img

                    items: list[tuple[float, float, str]] = []
                    for box, text, _conf in res:
                        txt = text.strip()
                        if not txt or is_skip_text(txt):
                            continue
                        x_center = float(sum(pt[0] for pt in box) / 4.0)
                        y_center = float(sum(pt[1] for pt in box) / 4.0)
                        items.append((x_center, y_center, txt))

                    rows = cluster_rows(items, y_tol=20.0)
                    header_idx, bounds = detect_column_bounds(rows, page_w)
                    if header_idx != -1:
                        last_bounds = bounds
                        data_rows = rows[header_idx + 1 :]
                    else:
                        if last_bounds is not None:
                            bounds = last_bounds
                        data_rows = rows

                    parsed = [parse_row_cells(r, bounds) for r in data_rows]
                    merged = merge_split_rows(parsed)

                    page_records = [
                        {
                            "academic_year": academic_year,
                            "sl_no": rec["sl_no"],
                            "student_name": rec["student_name"],
                            "department": rec["department"],
                            "company_name": rec["company_name"],
                            "source_file": pdf_name,
                            "page_number": page_num,
                        }
                        for rec in merged
                    ]
                    pd.DataFrame(page_records).to_csv(cache_path, index=False, encoding="utf-8-sig")
                    newly_ocr_pages += 1
                    elapsed = time.perf_counter() - t0
                    print(
                        f"[{processed_pages:02d}/{total_pages:02d} | {pct:5.1f}%] "
                        f"{pdf_name} - Page {page_num}/{n_pages} (extracted {len(page_records)} rows in {elapsed:.1f}s)",
                        flush=True,
                    )
                except FuturesTimeoutError:
                    err_msg = f"OCR timed out after {page_timeout_sec}s"
                    errors.append({"source_file": pdf_name, "page_number": page_num, "error": err_msg})
                    print(
                        f"[{processed_pages:02d}/{total_pages:02d} | {pct:5.1f}%] "
                        f"ERROR {pdf_name} - Page {page_num}/{n_pages}: {err_msg}",
                        flush=True,
                    )
                except Exception as exc:
                    err_msg = f"{type(exc).__name__}: {exc}"
                    errors.append({"source_file": pdf_name, "page_number": page_num, "error": err_msg})
                    print(
                        f"[{processed_pages:02d}/{total_pages:02d} | {pct:5.1f}%] "
                        f"ERROR {pdf_name} - Page {page_num}/{n_pages}: {err_msg}",
                        flush=True,
                    )
                finally:
                    # Save checkpoint after every newly processed page
                    checkpoint_path.write_text(
                        json.dumps(
                            {
                                "last_pdf": pdf_name,
                                "last_page": page_num,
                                "processed_pages": processed_pages,
                                "total_pages": total_pages,
                                "errors": errors,
                            },
                            indent=2,
                        ),
                        encoding="utf-8",
                    )
                    gc.collect()

    # Combine all page caches in PDF order into raw_extracted_placements.csv
    frames: list[pd.DataFrame] = []
    for pdf_name, _year, n_pages in pdf_meta:
        for page_num in range(1, n_pages + 1):
            cfile = page_cache_file(pages_dir, pdf_name, page_num)
            if cfile.exists():
                page_df = pd.read_csv(cfile)
                if not page_df.empty:
                    frames.append(page_df)

    combined = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    combined.to_csv(out_csv, index=False, encoding="utf-8-sig")

    checkpoint_path.write_text(
        json.dumps(
            {
                "total_pdfs": len(pdf_meta),
                "total_pages": total_pages,
                "cached_pages": cached_pages,
                "newly_ocr_pages": newly_ocr_pages,
                "total_raw_rows": len(combined),
                "errors": errors,
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    return {
        "total_pdfs": len(pdf_meta),
        "total_pages": total_pages,
        "cached_pages": cached_pages,
        "newly_ocr_pages": newly_ocr_pages,
        "total_raw_rows": len(combined),
        "errors": errors,
        "raw_csv": str(out_csv),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Extract placement tables from PDFs page-by-page.")
    parser.add_argument("--force", action="store_true", help="Re-run OCR even if page caches exist.")
    parser.add_argument("--timeout", type=int, default=45, help="Per-page OCR timeout in seconds.")
    args = parser.parse_args()

    base = Path(__file__).resolve().parent.parent
    summary = extract_all_pdfs(
        base / "data",
        base / "data" / "processed" / "raw_extracted_placements.csv",
        page_timeout_sec=args.timeout,
        force=args.force,
    )
    print("\nExtraction summary:", json.dumps(summary, indent=2), flush=True)
