import json
from pathlib import Path
import subprocess
import sys
from io import StringIO
import unittest
from scripts.check_bars import inspect_bars

HEADER = "date,open,high,low,close,volume\n"
ROW = "2026-01-05,10,12,8,11,0\n"


class BarChecks(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(inspect_bars(StringIO(HEADER + ROW))["invalid_rows"], 0)

    def test_order_and_duplicates(self):
        report = inspect_bars(StringIO(HEADER + ROW * 2 + ROW.replace("05", "04")))
        self.assertEqual(report["issues"], [
            {"line": 3, "errors": ["duplicate date"]},
            {"line": 4, "errors": ["out of order"]}])

    def test_bad_values(self):
        for row in ["2026-02-30,1,2,1,2,0", "2026-02-01,2,3,1,4,-1",
                    "2026-02-01,NaN,3,2,3,0", "2026-02-01,2,3,1,2"]:
            with self.subTest(row=row):
                self.assertEqual(inspect_bars(StringIO(HEADER + row))["invalid_rows"], 1)

    def test_bad_files(self):
        for text in ["", HEADER, "date,price\n"]:
            with self.assertRaises(ValueError):
                inspect_bars(StringIO(text))

    def test_cli_counts_two_errors_on_one_line_once(self):
        root = Path(__file__).resolve().parents[1]
        result = subprocess.run(
            [sys.executable, "scripts/check_bars.py", "data/fixtures/invalid-bars.csv"],
            cwd=root, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(json.loads(result.stdout), {
            "rows": 3, "invalid_rows": 1,
            "issues": [{"line": 2, "errors": [
                "price outside low/high range", "negative volume"
            ]}],
        })
