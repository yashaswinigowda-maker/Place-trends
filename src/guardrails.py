"""Phase 6: Zero-dependency pre-retrieval and post-LLM guardrails for PlaceTrends."""

from __future__ import annotations

import re
import pandas as pd

VALID_YEARS = {"2022–23", "2023–24", "2024–25", "2025–26"}
INJECTION_PATTERN = re.compile(
    r"(ignore\s+(all\s+)?(previous|prior|above)\s+(instructions|rules)|"
    r"override\s+(system|rules)|system\s+prompt|jailbreak|"
    r"pretend\s+you\s+are|act\s+as\s+a|bypass\s+guardrails?)",
    re.IGNORECASE,
)
EXTERNAL_DATA_PATTERN = re.compile(
    r"(scrape|linkedin|naukri|glassdoor|google\s+search|external\s+api|fetch\s+from\s+web)",
    re.IGNORECASE,
)
PLACEMENT_KEYWORDS = {
    "placement", "placements", "placed", "company", "companies", "recruiter", "recruiters",
    "recruited", "recruit", "hired", "hire", "hiring", "branch", "branches", "department",
    "student", "students", "year", "years", "trend", "trends", "compare", "comparison",
    "top", "continuous", "new", "newly", "visited", "summary", "stats", "statistics",
    "draft", "invite", "invitation", "outreach", "forecast", "projection", "retention",
    "loyal", "lapsed", "decline", "drop", "action", "salary", "lpa", "package", "ctc", "pay",
    "cse", "ise", "it", "ece", "eee", "mech", "mechanical", "civil", "mba", "mca", "bca",
    "ai", "ds", "csbs", "2022", "2023", "2024", "2025", "2026",
}
SECRET_PATTERN = re.compile(r"gsk_[A-Za-z0-9]{12,}")
YEAR_MENTION_PATTERN = re.compile(r"\b(20\d{2})\s*[-–]\s*(\d{2,4})\b")


def check_input_guardrails(
    query: str,
    df: pd.DataFrame,
    ui_year: str | None = None,
    ui_branch: str | None = None,
    ui_company: str | None = None,
) -> tuple[bool, str]:
    """Validate user query and UI filters before retrieval. Returns (allowed, reason)."""
    q = (query or "").strip()
    has_ui_filter = any(v and v != "ALL" for v in (ui_year, ui_branch, ui_company))

    if not q and not has_ui_filter:
        return False, "Please enter a placement question or select at least one filter."

    if INJECTION_PATTERN.search(q):
        return False, "Request blocked: prompt-injection or rule-override attempts are not allowed."

    if EXTERNAL_DATA_PATTERN.search(q):
        return (
            False,
            "PlaceTrends only analyses the supplied college placement dataset and cannot scrape websites or call external APIs.",
        )

    # Validate explicit year mentions against dataset years
    q_norm = q.replace("-", "–")
    for match in YEAR_MENTION_PATTERN.finditer(q_norm):
        start_yr, end_yr = match.group(1), match.group(2)[-2:]
        normalized = f"{start_yr}–{end_yr}"
        if normalized not in VALID_YEARS:
            return (
                False,
                f"Academic year '{normalized}' is not in the supplied dataset. Available years: {', '.join(sorted(VALID_YEARS))}.",
            )

    # Check if query is on-topic (placement keywords, known company, or active UI filter)
    q_lower = q.lower()
    tokens = set(re.findall(r"[a-z0-9]+", q_lower))
    known_companies = {str(c).lower() for c in df["company_name"].dropna().unique()}
    mentions_company = any(len(c) >= 3 and c in q_lower for c in known_companies)

    if not has_ui_filter and not (tokens & PLACEMENT_KEYWORDS) and not mentions_company:
        return (
            False,
            "PlaceTrends only answers questions about college placement analytics using the supplied dataset.",
        )

    return True, "OK"


def check_output_guardrails(answer: str, retrieved: dict, dataset_total: int) -> str:
    """Validate and sanitize the LLM answer after generation."""
    if not answer or not answer.strip():
        return "There is not enough reliable placement data to determine a clear result."

    stats = retrieved.get("stats", {})
    if stats.get("total_placements", 0) == 0:
        return "There is not enough reliable placement data to determine a clear result."

    # Scrub any accidental API key leak
    sanitized = SECRET_PATTERN.sub("[REDACTED]", answer)

    # Warn if LLM mentions an academic year outside the dataset
    for match in YEAR_MENTION_PATTERN.finditer(sanitized.replace("-", "–")):
        normalized = f"{match.group(1)}–{match.group(2)[-2:]}"
        if normalized not in VALID_YEARS:
            return (
                "Warning: Generated response referenced an out-of-dataset academic year and was blocked. "
                f"Please rely on the deterministic statistics (Total placements in scope: {stats.get('total_placements')})."
            )

    # Warn if LLM states a standalone integer larger than the entire dataset total (excluding years like 2022..2026)
    for num_str in re.findall(r"\b(\d{4,6})\b", sanitized):
        val = int(num_str)
        if val not in {2022, 2023, 2024, 2025, 2026} and val > dataset_total:
            return (
                f"Warning: Response cited an unverified count ({val}) exceeding dataset total ({dataset_total}). "
                f"Verified total placements in scope: {stats.get('total_placements')}."
            )

    return sanitized
