"""Check EXIF JSON in the example media CSV (Table Schema type is 'any')."""

import csv
import json
import unittest
from pathlib import Path


def _reject_constant(value):
    raise ValueError(f"{value} is not a JSON constant")


def _is_exif_object(value):
    if value == "":
        return True  # EXIF data is optional.
    try:
        return isinstance(json.loads(value, parse_constant=_reject_constant), dict)
    except ValueError:
        return False


class ExampleExifTest(unittest.TestCase):
    def test_optional_json_object(self):
        for value in (
            "",
            "{}",
            '{"EXIF": {"ISO": 200, "Note": "a, b; c"}}',
            '{"File": {"Name": "sample.jpg"}, "EXIF": null}',
        ):
            with self.subTest(value=value):
                self.assertTrue(_is_exif_object(value))

    def test_reject_non_object_or_invalid_json(self):
        for value in (
            '{"EXIF": {}},"File": {}}',
            "[]",
            '"metadata"',
            "42",
            "null",
            '{"value": NaN}',
            '{"value": Infinity}',
            '{"value": -Infinity}',
        ):
            with self.subTest(value=value):
                self.assertFalse(_is_exif_object(value))

    def test_example_media_exif(self):
        path = Path(__file__).resolve().parents[1] / "example" / "media.csv"
        with path.open(encoding="utf-8", newline="") as file:
            for row_number, row in enumerate(csv.DictReader(file), start=2):
                with self.subTest(row=row_number):
                    self.assertTrue(
                        _is_exif_object(row["exifData"]),
                        "exifData must be empty or a valid JSON object",
                    )


if __name__ == "__main__":
    unittest.main()
