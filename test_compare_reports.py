import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from compare_reports import read_counts


SCRIPT = Path(__file__).resolve().with_name("compare_reports.py")


class CompareReports(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.baseline = Path(folder.name) / "baseline.json"
        self.candidate = Path(folder.name) / "candidate.json"
        self.report = {
            "demo": False, "result": "MIXED", "passed": 1, "failed": 1,
            "runs": [{"run": 1, "exit_code": 0}, {"run": 2, "exit_code": 7}],
        }
        self.baseline.write_text(json.dumps(self.report), encoding="utf-8")

    def compare(self, expected):
        result = subprocess.run([sys.executable, str(SCRIPT), str(self.baseline), str(self.candidate)],
                                capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        return result.stdout + result.stderr

    def test_compares_rates_across_different_run_counts(self):
        for codes, expected, change in [([1, 1, 0], 1, "higher"), ([0, 1, 0, 1], 0, "equal"),
                                        ([0, 1, 0, 1, 0], 0, "lower")]:
            with self.subTest(codes=codes):
                runs = [{"run": i, "exit_code": code, "seconds": 0.25}
                        for i, code in enumerate(codes, 1)]
                data = dict(self.report, runs=runs, passed=codes.count(0), failed=codes.count(1))
                self.candidate.write_text(json.dumps(data), encoding="utf-8")
                output = self.compare(expected)
                self.assertIn("1/2 failed (50.00%)", output)
                self.assertIn(change, output)

    def test_accepts_one_completed_failure(self):
        data = dict(self.report, runs=[{"run": 1, "exit_code": -9}], requested_runs=10,
                    passed=0, result="ALL FAIL")
        self.candidate.write_text(json.dumps(data), encoding="utf-8")
        self.assertIn("1/1 failed (100.00%)", self.compare(1))

    def test_rejects_demo_and_inconsistent_data(self):
        for change in ({"demo": True}, {"demo": 0}, {"failed": True}, {"passed": 2},
                       {"result": "ALL PASS"}, {"runs": []}, {"runs": [None]}, {"requested_runs": 1},
                       {"runs": [{"run": 1, "exit_code": 0}], "requested_runs": 5,
                        "failed": 0, "result": "ALL PASS"},
                       {"runs": [dict(self.report["runs"][0], seconds=-1), self.report["runs"][1]]},
                       {"runs": [{"run": 2, "exit_code": 0}, self.report["runs"][1]]},
                       {"runs": [{"run": 1, "exit_code": False}, self.report["runs"][1]]}):
            with self.subTest(change=change):
                self.candidate.write_text(json.dumps(dict(self.report, **change)), encoding="utf-8")
                with self.assertRaises(ValueError):
                    read_counts(self.candidate)

    def test_invalid_input_returns_two_without_leaking_details(self):
        self.assertNotIn("Traceback", self.compare(2))
        for content in ("private data", json.dumps(dict(self.report, demo=True, note="private data"))):
            self.candidate.write_text(content, encoding="utf-8")
            output = self.compare(2)
            self.assertNotIn("private data", output)
            self.assertNotIn(str(self.candidate), output)
            self.assertNotIn("Traceback", output)
