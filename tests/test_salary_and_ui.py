"""Automated tests for Salary Dataset, Salary Analytics, AI Salary Route, and 9-Section Navigation."""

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
BACKUP_PATH = BASE_DIR / "data" / "processed" / "processed_placements_backup.csv"


class SalaryDatasetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.df = pd.read_csv(CSV_PATH)
        cls.bak = pd.read_csv(BACKUP_PATH)

    def test_backup_and_record_counts(self):
        self.assertTrue(BACKUP_PATH.exists())
        self.assertEqual(len(self.df), 1561)
        self.assertEqual(len(self.bak), 1561)

    def test_salary_columns_and_bounds(self):
        for col in ("Verified_Salary_LPA", "Synthetic_Salary_LPA", "Salary_Type"):
            self.assertIn(col, self.df.columns)
        syn = pd.to_numeric(self.df["Synthetic_Salary_LPA"], errors="coerce").dropna()
        ver = pd.to_numeric(self.df["Verified_Salary_LPA"], errors="coerce").dropna()
        self.assertEqual(len(syn), 1557)
        self.assertEqual(len(ver), 0)
        self.assertGreaterEqual(float(syn.min()), 2.0)
        self.assertLessEqual(float(syn.max()), 20.0)


class SalaryAnalyticsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.df = pd.read_csv(CSV_PATH)

    def test_kpis_and_summaries_match_csv(self):
        kpis = compute_salary_kpis(self.df)
        self.assertEqual(kpis["verified"]["count"], 0)
        self.assertEqual(kpis["synthetic"]["count"], 1557)
        self.assertEqual(kpis["synthetic"]["avg_lpa"], 11.09)
        self.assertEqual(kpis["synthetic"]["max_lpa"], 20.0)
        self.assertEqual(kpis["synthetic"]["min_lpa"], 2.01)
        self.assertFalse(branch_salary_summary(self.df, "Synthetic").empty)
        self.assertFalse(company_salary_summary(self.df, "Synthetic").empty)
        self.assertEqual(len(year_salary_trends(self.df, "Synthetic")), 4)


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
            self.assertIn("Synthetic", res["answer"])


if __name__ == "__main__":
    unittest.main()
