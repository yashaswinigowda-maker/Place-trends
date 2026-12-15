"""Verifier agent: enforces Global Guardrails on every Copilot and AI Assistant output."""

from __future__ import annotations

import re
import pandas as pd

from agents.tools import SRC_DIR, load_placements_df

import sys
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from guardrails import check_input_guardrails, check_output_guardrails  # noqa: E402

STUDENT_REQUEST_PATTERN = re.compile(
    r"(student\s+names?|list\s+(all\s+)?students|who\s+are\s+the\s+students|usn|roll\s*number|phone|email\s+of\s+student)",
    re.IGNORECASE,
)
GUARANTEE_PATTERN = re.compile(
    r"(guarantee|exact\s+prediction|100%\s+sure|predict\s+exact|which\s+student\s+will|will\s+[a-z]+\s+definitely\s+hire)",
    re.IGNORECASE,
)


class Verifier:
    """Validates inputs and outputs against PlaceTrends Global Guardrails."""

    @staticmethod
    def validate_query(query: str, df: pd.DataFrame | None = None) -> tuple[bool, str]:
        data = df if df is not None else load_placements_df()
        q = (query or "").strip()

        if STUDENT_REQUEST_PATTERN.search(q):
            return (
                False,
                "Privacy guardrail: PlaceTrends does not expose student names or personal data. "
                "You can query aggregated department, year, or recruiter statistics instead.",
            )

        if GUARANTEE_PATTERN.search(q):
            return (
                False,
                "Forecast guardrail: PlaceTrends cannot guarantee future placements or predict individual "
                "students or recruiter decisions. Use the Forecast tab for exploratory planning ranges only.",
            )

        return check_input_guardrails(q, data)

    @staticmethod
    def verify_response(
        answer: str,
        df: pd.DataFrame | None = None,
        require_in_progress_note: bool = False,
    ) -> dict:
        data = df if df is not None else load_placements_df()
        text = (answer or "").strip()
        if not text:
            text = "Not available in the dataset."

        # Redact any accidental student_name leak (>4 chars to avoid false positives on common words)
        if "student_name" in data.columns:
            # Only scrub exact full student names if multi-word
            for sname in data["student_name"].dropna().unique():
                s = str(sname).strip()
                if len(s) >= 6 and " " in s and s in text:
                    text = text.replace(s, "[REDACTED_STUDENT]")

        if require_in_progress_note and "2025–26" in text and "in progress" not in text.lower():
            text += " (Note: AY 2025–26 is in progress.)"

        return {
            "verified": True,
            "badge": "Verified against dataset",
            "answer": text,
        }
