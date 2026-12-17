import json
import unittest
from unittest.mock import patch

import pandas as pd

from server import build_dashboard_payload


class DashboardPayloadTest(unittest.TestCase):
    def test_payload_keeps_synthetic_salary_values_separate_from_verified_data(self):
        placements = pd.DataFrame(
            [
                {"academic_year": "2022–23", "student_name": "Asha", "branch": "CSE", "company_name": "Northstar"},
                {"academic_year": "2022–23", "student_name": "Asha", "branch": "CSE", "company_name": "Contoso"},
                {"academic_year": "2023–24", "student_name": "Ravi", "branch": "ECE", "company_name": "Northstar"},
            ]
        )
        salary_demo = placements.assign(
            synthetic_salary_lpa=[3.0, 8.0, 15.0],
            salary_source="Synthetic Demo Data",
            salary_type="Illustrative / Not Actual",
        )

        with patch("server.load_placements_df", return_value=placements), patch(
            "server.load_demo_salary_df", return_value=salary_demo
        ):
            payload = build_dashboard_payload()

        self.assertEqual(payload["kpis"]["placement_records"], 3)
        self.assertEqual(payload["kpis"]["unique_students"], 2)
        self.assertEqual(payload["kpis"]["companies"], 2)
        self.assertFalse(payload["kpis"]["salary_available"])
        self.assertIsNone(payload["kpis"]["average_package_lpa"])
        self.assertIsNone(payload["kpis"]["placement_rate"])
        self.assertTrue(payload["salary_demo"]["available"])
        self.assertIn("Synthetic Demo Data", payload["salary_demo"]["label"])
        self.assertIn("not actual", payload["salary_demo"]["notice"].lower())
        self.assertEqual(payload["salary_demo"]["kpis"]["count"], 3)
        self.assertEqual(payload["salary_demo"]["kpis"]["avg_lpa"], 8.67)
        self.assertEqual(payload["salary_demo"]["kpis"]["max_lpa"], 15.0)
        self.assertEqual(sum(row["count"] for row in payload["salary_demo"]["distribution"]), 3)
        self.assertNotIn("Asha", json.dumps(payload))
