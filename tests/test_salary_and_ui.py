"""Automated tests for Demo Salary Dataset, Salary Analytics, and AI Salary Route."""

import unittest
from pathlib import Path

import pandas as pd

from agents.router import route_query
from src.analytics import (
    branch_salary_summary,
    company_salary_summary,
    compute_salary_kpis,
    year_salary_trends,
)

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
            "Compare salary across academic years.",
        ]
        for q in questions:
            res = route_query(q)
            self.assertEqual(res["intent"], "salary", f"Expected salary intent for: {q}")
            self.assertEqual(res["status"], "ok", f"Expected ok status for: {q}")
            self.assertIn("synthetic demonstration salary data", res["answer"].lower())


if __name__ == "__main__":
    unittest.main()
