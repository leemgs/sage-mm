"""Synthetic validator inputs; never write the evaluation bundle."""
import csv
import tempfile
import unittest
from pathlib import Path

from validate_bundle import validate

SCHEMA = {"required": {"data_status", "synthetic", "run_status", "condition", "run_id", "n_runs"},
          "condition": ("condition",)}
HEADER = ["data_status", "synthetic", "run_status", "condition", "run_id", "n_runs"]


class TestValidator(unittest.TestCase):
    def check_rows(self, ids):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "mock.csv"
            with path.open("w", newline="") as handle:
                writer = csv.writer(handle)
                writer.writerow(HEADER)
                writer.writerows([["measured", "false", "completed", "mock", *tail] for tail in ids])
            return validate(path, SCHEMA)[0]

    def test_contiguous_ids_pass(self):
        self.assertEqual(self.check_rows([["1", "2"], ["2", "2"]]), [])

    def test_run_status_optional_when_not_in_schema(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "mock.csv"
            path.write_text("data_status,synthetic,condition,run_id,n_runs\nmeasured,false,mock,1,1\n")
            schema = dict(SCHEMA, required=SCHEMA["required"] - {"run_status"})
            self.assertEqual(validate(path, schema)[0], [])

    def test_malformed_width(self):
        for rows in [[["1"]], [["1", "1", "extra"]]]:
            self.assertIn("CSV row width differs from header", self.check_rows(rows))

    def test_invalid_ids_and_counts(self):
        for rows in [[["1.5", "1"]], [["", "1"]], [["inf", "1"]], [["1", "0"]],
                     [["1", ""]], [["1", "1.5"]], [["1", "99999999999999999999999999999"]]]:
            with self.subTest(rows=rows):
                self.assertTrue(self.check_rows(rows))

    def test_duplicate_and_inconsistent(self):
        self.assertTrue(any("duplicate" in err for err in self.check_rows([["1", "1"], ["1", "1"]])))
        self.assertTrue(any("inconsistent" in err for err in self.check_rows([["1", "1"], ["2", "2"]])))


if __name__ == "__main__":
    unittest.main()
