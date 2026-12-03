"""Offline checks for the uptime SLI arithmetic (no network)."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import slo_report


def run(conclusion: str, status: str = "completed") -> dict:
    return {"status": status, "conclusion": conclusion}


class SloReportTests(unittest.TestCase):
    def test_ratio_counts_only_completed_samples_and_reports_gaps(self):
        samples = [run("success")] * 99 + [run("failure")] + [run("skipped")] + [run(None, "in_progress")]
        result = slo_report.report(samples, days=1, target=0.99)
        self.assertEqual(result["samples_completed"], 100)
        self.assertEqual(result["success_ratio"], 0.99)
        self.assertTrue(result["meets_target"])
        self.assertEqual(result["samples_expected"], 96)
        self.assertGreater(result["monitoring_coverage"], 1)

    def test_no_samples_is_unknown_not_up(self):
        result = slo_report.report([], days=30, target=0.99)
        self.assertIsNone(result["success_ratio"])
        self.assertIsNone(result["meets_target"])
        self.assertEqual(result["monitoring_coverage"], 0)


if __name__ == "__main__":
    unittest.main()
