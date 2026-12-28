"""Rows written by the collectors must have as many columns as the header,
including the rows recorded for failed runs (the shipped hooks always fail)."""
import csv
import os
import subprocess
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATES = os.path.join(HERE, "..", "..", "measured", "evaluation-data", "templates")
SCRIPTS = {
    "collect_heap_sweep.sh": "heap_sweep_template.csv",
    "collect_interop.sh": "interop_template.csv",
    "collect_endurance.sh": "endurance_adverse_template.csv",
}


class TestCollectors(unittest.TestCase):
    def test_failed_rows_match_header_and_template(self):
        for script, template in SCRIPTS.items():
            with self.subTest(script=script), tempfile.TemporaryDirectory() as tmp:
                out = os.path.join(tmp, "out.csv")
                env = dict(os.environ, PLATFORM="TEST", N_RUNS="1")
                subprocess.run(["bash", os.path.join(HERE, script), out], env=env,
                               check=True, capture_output=True)
                with open(out, newline="") as fh:
                    rows = list(csv.reader(fh))
                with open(os.path.join(TEMPLATES, template), newline="") as fh:
                    self.assertEqual(rows[0], next(csv.reader(fh)))
                self.assertGreater(len(rows), 1)
                for row in rows[1:]:
                    self.assertEqual(len(row), len(rows[0]), row)
                    self.assertEqual(row[-2:], ["true", "run_failed"])


if __name__ == "__main__":
    unittest.main()
