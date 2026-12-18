"""Lightweight Python HTTP server connecting UI/index.html to PlaceTrends backend."""

from __future__ import annotations

import json
import logging
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pandas as pd

from agents.router import route_query
from agents.tools import load_placements_df
from analytics import (
    branch_salary_summary,
    company_intelligence,
    company_salary_summary,
    compute_kpis,
    compute_salary_kpis,
    department_analytics,
    generate_auto_insights,
    year_over_year_growth,
    year_salary_trends,
)

BASE_DIR = Path(__file__).resolve().parent
INDEX_PATH = BASE_DIR / "UI" / "neon_dashboard.html"
UI_DIR = BASE_DIR / "UI"
DEMO_SALARY_PATH = BASE_DIR / "data" / "processed" / "processed_placements_with_demo_salary.csv"
logger = logging.getLogger("placetrends.server")


def _frame_records(frame) -> list[dict]:
    """Convert analytics rows to JSON-safe Python values."""
    return frame.astype(object).where(frame.notna(), None).to_dict(orient="records")


def load_demo_salary_df() -> pd.DataFrame:
    """Load only the separately labeled illustrative salary dataset."""
    if not DEMO_SALARY_PATH.is_file():
        raise FileNotFoundError(f"Synthetic salary demo dataset was not found: {DEMO_SALARY_PATH}")

    df = pd.read_csv(DEMO_SALARY_PATH)
    required = {
        "academic_year",
        "branch",
        "company_name",
        "synthetic_salary_lpa",
        "salary_source",
        "salary_type",
    }
    missing = required.difference(df.columns)
    if missing:
        raise ValueError(f"Synthetic salary dataset is missing columns: {', '.join(sorted(missing))}")

    has_salary = pd.to_numeric(df["synthetic_salary_lpa"], errors="coerce").notna()
    if not (df.loc[has_salary, "salary_source"] == "Synthetic Demo Data").all():
        raise ValueError("Salary demo values must retain their Synthetic Demo Data source label.")
    if not (df.loc[has_salary, "salary_type"] == "Illustrative / Not Actual").all():
        raise ValueError("Salary demo values must retain their Illustrative / Not Actual label.")
    return df


def build_salary_demo_payload(df: pd.DataFrame) -> dict:
    """Summarize synthetic salaries without mixing them into verified placement KPIs."""
    metrics = compute_salary_kpis(df)
    synthetic = metrics["synthetic"]
    values = pd.to_numeric(df["synthetic_salary_lpa"], errors="coerce").dropna()
    edges = [2.5, 5.0, 7.5, 10.0, 12.5, 15.0]
    distribution = []
    for index, lower in enumerate(edges[:-1]):
        upper = edges[index + 1]
        in_bucket = values.ge(lower) & (values.le(upper) if index == len(edges) - 2 else values.lt(upper))
        distribution.append(
            {
                "range": f"{lower:.1f}–{upper:.1f} LPA",
                "count": int(in_bucket.sum()),
            }
        )

    return {
        "available": bool(synthetic["count"]),
        "label": "Synthetic Demo Data · Illustrative / Not Actual",
        "notice": "Randomly generated demonstration values; not actual student offers or company salary data.",
        "kpis": synthetic,
        "distribution": distribution,
        "by_year": _frame_records(year_salary_trends(df, "Synthetic")),
        "by_branch": _frame_records(branch_salary_summary(df, "Synthetic")),
        "top_companies": _frame_records(company_salary_summary(df, "Synthetic").head(10)),
    }


def build_dashboard_payload() -> dict:
    """Return aggregate dashboard data without exposing student-level records."""
    df = load_placements_df()
    salary_demo = build_salary_demo_payload(load_demo_salary_df())
    kpis = compute_kpis(df, df)
    salary_columns = [column for column in ("verified_salary_lpa", "salary_lpa", "package_lpa") if column in df.columns]
    salary_available = any(df[column].notna().any() for column in salary_columns)
    annual = year_over_year_growth(df)
    branches = department_analytics(df)
    companies = company_intelligence(df)

    return {
        "kpis": {
            "placement_records": kpis["total_records"],
            "unique_students": kpis["unique_students"],
            "companies": kpis["unique_companies"],
            "branches": kpis["branches_count"],
            "average_package_lpa": None,
            "highest_package_lpa": None,
            "salary_available": salary_available,
            "placement_rate": None,
        },
        "annual": _frame_records(annual),
        "branches": _frame_records(branches),
        "companies": _frame_records(companies),
        "insights": generate_auto_insights(df),
        "salary_demo": salary_demo,
        "source": "data/processed/processed_placements.csv",
    }


class PlaceTrendsHandler(BaseHTTPRequestHandler):
    def _send_json(self, status: int, payload: dict) -> None:
        body = json.dumps(payload, ensure_ascii=False, allow_nan=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:  # noqa: N802
        if self.path == "/health":
            self._send_json(200, {"status": "ok"})
            return
        if self.path == "/api/dashboard":
            self._send_json(200, build_dashboard_payload())
            return
        if self.path in ("/", "/index.html"):
            html_bytes = INDEX_PATH.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(html_bytes)))
            self.end_headers()
            self.wfile.write(html_bytes)
            return
        static_files = {
            "/dashboard.css": (UI_DIR / "dashboard.css", "text/css; charset=utf-8"),
            "/dashboard.js": (UI_DIR / "dashboard.js", "text/javascript; charset=utf-8"),
        }
        static_file = static_files.get(self.path)
        if static_file:
            file_path, content_type = static_file
            file_bytes = file_path.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(file_bytes)))
            self.end_headers()
            self.wfile.write(file_bytes)
            return
        self._send_json(404, {"error": "Not found"})

    def do_POST(self) -> None:  # noqa: N802
        if self.path != "/api/ask":
            self._send_json(404, {"error": "Not found"})
            return
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length) if length > 0 else b"{}"
        try:
            data = json.loads(raw.decode("utf-8"))
        except json.JSONDecodeError:
            self._send_json(400, {"error": "Invalid JSON"})
            return
        query = str(data.get("query", "")).strip()
        if not query:
            self._send_json(400, {"error": "Query is required"})
            return
        try:
            res = route_query(query)
        except Exception:
            logger.exception("Placement assistant request failed")
            self._send_json(500, {"error": "The PlaceTrends AI backend is temporarily unavailable."})
            return
        retrieved = res.get("retrieved") or {}
        source_files = []
        for item in retrieved.get("results", []):
            metadata = item.get("metadata") or {}
            source = metadata.get("source_files") or metadata.get("source_file")
            if isinstance(source, str):
                source_files.extend(part.strip() for part in source.split(",") if part.strip())
            elif isinstance(source, list):
                source_files.extend(str(part).strip() for part in source if str(part).strip())
        source_files = list(dict.fromkeys(source_files))[:3]
        self._send_json(
            200,
            {
                "status": res.get("status"),
                "intent": res.get("intent"),
                "answer": res.get("answer"),
                "badge": res.get("badge"),
                "evidence": {
                    "matched": bool(retrieved.get("matched", res.get("status") not in {"no_match", "blocked_input"})),
                    "source_files": source_files,
                },
            },
        )


def main() -> None:
    port = int(os.environ.get("PORT", "8000"))
    server = ThreadingHTTPServer(("0.0.0.0", port), PlaceTrendsHandler)
    print(f"PlaceTrends UI server listening on http://0.0.0.0:{port}")
    server.serve_forever()


if __name__ == "__main__":
    main()
