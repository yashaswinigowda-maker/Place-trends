"""Automated tests for Demo Salary Dataset, Salary Analytics, and AI Salary Route."""

import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import pandas as pd

from agents.router import route_query
from src.analytics import (
    branch_salary_summary,
    company_salary_summary,
    compute_salary_kpis,
    year_salary_trends,
)
from src.generate import deterministic_fallback_answer, generate_insights, requires_deterministic_table
from src.retrieve import compute_pandas_stats

BASE_DIR = Path(__file__).resolve().parents[1]
CSV_PATH = BASE_DIR / "data" / "processed" / "processed_placements.csv"
DEMO_CSV_PATH = BASE_DIR / "data" / "processed" / "processed_placements_with_demo_salary.csv"
BACKUP_PATH = BASE_DIR / "data" / "processed" / "processed_placements_backup.csv"


class SalaryDatasetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.df = pd.read_csv(CSV_PATH)
        cls.demo = pd.read_csv(DEMO_CSV_PATH)
        cls.bak = pd.read_csv(BACKUP_PATH)

    def test_original_dataset_unchanged_and_backup_exists(self):
        self.assertTrue(BACKUP_PATH.exists())
        self.assertEqual(len(self.df), 1561)
        self.assertEqual(len(self.bak), 1561)
        self.assertEqual(list(self.df.columns), list(self.bak.columns))

    def test_demo_salary_columns_and_bounds(self):
        for col in ("synthetic_salary_lpa", "salary_source", "salary_type"):
            self.assertIn(col, self.demo.columns)
        syn = pd.to_numeric(self.demo["synthetic_salary_lpa"], errors="coerce").dropna()
        self.assertEqual(len(syn), 1557)
        self.assertGreaterEqual(float(syn.min()), 2.5)
        self.assertLessEqual(float(syn.max()), 15.0)
        self.assertTrue((self.demo.loc[syn.index, "salary_source"] == "Synthetic Demo Data").all())
        self.assertTrue((self.demo.loc[syn.index, "salary_type"] == "Illustrative / Not Actual").all())


class SalaryAnalyticsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.demo = pd.read_csv(DEMO_CSV_PATH)

    def test_kpis_and_summaries_match_csv(self):
        kpis = compute_salary_kpis(self.demo)
        self.assertEqual(kpis["verified"]["count"], 0)
        self.assertEqual(kpis["synthetic"]["count"], 1557)
        self.assertGreaterEqual(kpis["synthetic"]["min_lpa"], 2.5)
        self.assertLessEqual(kpis["synthetic"]["max_lpa"], 15.0)
        self.assertFalse(branch_salary_summary(self.demo, "Synthetic").empty)
        self.assertFalse(company_salary_summary(self.demo, "Synthetic").empty)
        self.assertEqual(len(year_salary_trends(self.demo, "Synthetic")), 4)


class SalaryAIRouteTests(unittest.TestCase):
    def test_eight_salary_questions(self):
        questions = [
            "What is the average salary?",
            "What is the average salary for CSE?",
            "Which branch has the highest average salary?",
            "Which company has the highest salary?",
            "What is the lowest salary?",
            "What is the highest synthetic salary?",
            "Is verified salary information available?",
            "Is salary data available in the placement dataset?",
            "Compare salary across academic years.",
        ]
        for q in questions:
            res = route_query(q)
            self.assertEqual(res["intent"], "salary", f"Expected salary intent for: {q}")
            self.assertEqual(res["status"], "ok", f"Expected ok status for: {q}")
            if "available" in q.lower():
                self.assertIn("not available", res["answer"].lower())
                self.assertIn("0 verified salary entries", res["answer"].lower())
                self.assertIn("source:", res["answer"].lower())
                self.assertEqual(len(res["answer"].splitlines()), 3)
                self.assertNotIn("average", res["answer"].lower())
            else:
                self.assertIn("synthetic demonstration salary data", res["answer"].lower())


class DeterministicFallbackTests(unittest.TestCase):
    def test_company_and_department_comparisons_use_verified_statistics(self):
        retrieved = {
            "stats": {
                "top_10_recruiters": {"Northstar": 12, "Contoso": 9},
                "by_branch": {"CSE": 15, "ECE": 11},
            }
        }

        top_company = deterministic_fallback_answer("Which company has the most placement records?", retrieved)
        self.assertIn("Northstar has the most recorded placement entries.", top_company)
        self.assertIn("12 records", top_company)
        self.assertEqual(len(top_company.splitlines()), 3)

        comparison = deterministic_fallback_answer("Compare department placement records.", retrieved)
        self.assertTrue(requires_deterministic_table("Compare department placement records."))
        self.assertIn("| Department | Placement Records |", comparison)
        self.assertIn("| CSE | 15 |", comparison)
        self.assertIn("| ECE | 11 |", comparison)
        self.assertIn("Source:", comparison)

    def test_year_fallback_includes_in_progress_disclosure(self):
        answer = deterministic_fallback_answer(
            "Show placement trends by year.",
            {"stats": {"by_year": {"2024–25": 379, "2025–26": 605}}},
        )
        self.assertIn("| 2024–25 | 379 |", answer)
        self.assertIn("| 2025–26 | 605 |", answer)
        self.assertIn("AY 2025–26 is in progress.", answer)
        self.assertTrue(answer.rstrip().endswith("Source: verified PlaceTrends placement records."))
        self.assertTrue(requires_deterministic_table("Placement trends by year?"))
        self.assertTrue(requires_deterministic_table("Show the top five recruiting companies."))

    def test_comparison_format_is_grounded_even_if_llm_returns_a_list(self):
        placements = pd.read_csv(CSV_PATH)
        filters = {"academic_year": None, "branch": None, "company_name": None}
        retrieved = {
            "matched": True,
            "filters": filters,
            "stats": compute_pandas_stats(placements, filters),
            "results": [],
        }
        response = SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(content="1. ungrounded row\n2. another row"))]
        )
        fake_groq = SimpleNamespace(
            chat=SimpleNamespace(
                completions=SimpleNamespace(create=lambda **kwargs: response)
            )
        )
        with patch.dict("os.environ", {"GROQ_API_KEY": "unit-test-key"}), patch(
            "src.generate.get_dataframe", return_value=placements
        ), patch("src.generate.retrieve", return_value=retrieved), patch(
            "src.generate.Groq", return_value=fake_groq
        ):
            result = generate_insights("Compare department placement records.")

        self.assertIn("| Department | Placement Records |", result["answer"])
        self.assertNotIn("ungrounded row", result["answer"])
        self.assertIn("Source:", result["answer"])


if __name__ == "__main__":
    unittest.main()
