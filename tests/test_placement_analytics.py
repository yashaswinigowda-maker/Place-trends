from __future__ import annotations

import unittest
from pathlib import Path

import pandas as pd

from src.retrieve import compute_pandas_stats, filter_placements, get_dataframe


class PlacementFilterTests(unittest.TestCase):
    def setUp(self) -> None:
        self.df = pd.DataFrame(
            {
                "academic_year": ["2024-25 ", "2024–25", "2023–24", "2024–25"],
                "student_name": ["A", "B", "C", "D"],
                "branch": [" CSE ", "cse", "ECE", None],
                "company_name": ["Acme ", "Other", "Acme", None],
            }
        )

    def test_all_filters_preserve_every_record(self) -> None:
        filtered, diagnostics = filter_placements(
            self.df,
            {"academic_year": "ALL", "branch": "ALL", "company_name": "ALL"},
        )

        self.assertEqual(len(filtered), 4)
        self.assertEqual(diagnostics["records_loaded"], 4)
        self.assertEqual(diagnostics["records_before_filtering"], 4)
        self.assertEqual(diagnostics["after_academic_year_filtering"], 4)
        self.assertEqual(diagnostics["after_branch_filtering"], 4)
        self.assertEqual(diagnostics["after_company_name_filtering"], 4)
        self.assertEqual(diagnostics["final_records"], 4)

    def test_filters_trim_and_match_year_and_categories_case_insensitively(self) -> None:
        filtered, diagnostics = filter_placements(
            self.df,
            {"academic_year": "2024–25", "branch": "CSE", "company_name": " ACME "},
        )

        self.assertEqual(filtered["student_name"].tolist(), ["A"])
        self.assertEqual(diagnostics["after_academic_year_filtering"], 3)
        self.assertEqual(diagnostics["after_branch_filtering"], 2)
        self.assertEqual(diagnostics["final_records"], 1)

    def test_missing_categories_are_kept_when_filter_is_all(self) -> None:
        filtered, _ = filter_placements(
            self.df,
            {"academic_year": None, "branch": None, "company_name": None},
        )

        self.assertEqual(len(filtered), 4)
        self.assertTrue(filtered["branch"].isna().any())
        self.assertTrue(filtered["company_name"].isna().any())


class ProcessedDatasetTests(unittest.TestCase):
    def test_all_filters_return_actual_processed_records(self) -> None:
        dataset_path = Path(__file__).resolve().parents[1] / "data" / "processed" / "processed_placements.csv"
        df = get_dataframe(dataset_path)
        stats = compute_pandas_stats(
            df,
            {"academic_year": "ALL", "branch": "ALL", "company_name": "ALL"},
        )

        self.assertEqual(len(df), 1561)
        self.assertEqual(stats["total_placements"], len(df))
        self.assertEqual(stats["unique_companies"], 257)
        self.assertEqual(set(stats["by_year"]), {"2022–23", "2023–24", "2024–25", "2025–26"})


if __name__ == "__main__":
    unittest.main()
