import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import validate  # noqa: E402

DATA = json.loads((ROOT / "absaroka.json").read_text())


class ValidateTest(unittest.TestCase):
    def test_published_data_is_valid(self):
        self.assertEqual(validate.problems(DATA), [])

    def test_rejects_zip_outside_state(self):
        data = copy.deepcopy(DATA)
        data["places"][0]["zips"] = ["57102"]
        self.assertTrue(any("state prefix" in p for p in validate.problems(data)))

    def test_rejects_zip_outside_county_block(self):
        data = copy.deepcopy(DATA)
        data["places"][1]["zips"] = ["57931"]
        self.assertTrue(any("outside" in p for p in validate.problems(data)))

    def test_rejects_other_area_code(self):
        data = copy.deepcopy(DATA)
        data["agencies"][0]["phone"] = "(406) 642-5000"
        self.assertTrue(any("area code" in p for p in validate.problems(data)))

    def test_rejects_overlapping_blocks(self):
        data = copy.deepcopy(DATA)
        data["counties"][1]["zip_range"] = ["57805", "57899"]
        self.assertTrue(any("overlap" in p for p in validate.problems(data)))


if __name__ == "__main__":
    unittest.main()
