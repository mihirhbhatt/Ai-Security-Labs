import csv
import tempfile
import unittest
from pathlib import Path

import threat_model


class ThreatModelTests(unittest.TestCase):
    def test_stride_categories_are_normalized_and_deduplicated(self) -> None:
        self.assertEqual(threat_model.parse_stride("t, I, t"), "T/I")

    def test_stride_rejects_unknown_categories(self) -> None:
        with self.assertRaises(ValueError):
            threat_model.parse_stride("X")

    def test_build_row_generates_id_and_canonical_choices(self) -> None:
        row = threat_model.build_row(
            3,
            {
                "STRIDE Category": "e, i",
                "Risk (H/M/L)": "m",
                "Status": "in progress",
            },
        )
        self.assertEqual(row["ID"], "T-03")
        self.assertEqual(row["STRIDE Category"], "E/I")
        self.assertEqual(row["Risk (H/M/L)"], "M")
        self.assertEqual(row["Status"], "In progress")

    def test_write_worksheet_uses_template_headers_and_preserves_existing_file(self) -> None:
        row = threat_model.build_row(
            1,
            {
                "STRIDE Category": "T",
                "Risk (H/M/L)": "H",
                "Status": "Open",
            },
        )
        with threat_model.WORKSHEET.open(newline="", encoding="utf-8") as file:
            template_headers = tuple(csv.DictReader(file).fieldnames or ())
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "model.csv"
            threat_model.write_worksheet(output, [row])
            with output.open(newline="", encoding="utf-8") as file:
                reader = csv.DictReader(file)
                self.assertEqual(tuple(reader.fieldnames or ()), template_headers)
                self.assertEqual(next(reader)["ID"], "T-01")
            with self.assertRaises(FileExistsError):
                threat_model.write_worksheet(output, [row])

    def test_write_worksheet_refuses_to_replace_template(self) -> None:
        with self.assertRaises(ValueError):
            threat_model.write_worksheet(threat_model.WORKSHEET, [])


if __name__ == "__main__":
    unittest.main()
