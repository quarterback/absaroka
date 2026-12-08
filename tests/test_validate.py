import copy
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import validate  # noqa: E402

DATA = json.loads((ROOT / "absaroka.json").read_text())

# What Project Six reads. Changing any of these changes its generated cases.
PROJECT_SIX_OFFICES = {
    "kettle-butte-county": {"name": "Kettle Butte County Office", "town": "Kettle Butte", "zip": "57802", "phone": "(238) 642-1100"},
    "halvorsen-county": {"name": "Halvorsen County Office", "town": "Halvorsen", "zip": "57814", "phone": "(238) 718-2200"},
    "sandcreek-county": {"name": "Sandcreek County Office", "town": "Sandcreek", "zip": "57906", "phone": "(238) 455-3300"},
    "coldwater-gap-county": {"name": "Coldwater Gap County Office", "town": "Coldwater Gap", "zip": "57931", "phone": "(238) 829-4400"},
}
PROJECT_SIX_STREETS = {
    "names": ["Juniper", "Coulee", "Railroad", "Sage", "Meadowlark", "Buffalo Grass", "Prairie", "Ash", "Butte View", "Granary"],
    "suffixes": ["Street", "Avenue", "Road", "Lane", "Drive"],
}


def place(data, place_id):
    return next(p for p in data["places"] if p["id"] == place_id)


class PublishedData(unittest.TestCase):
    def test_is_valid(self):
        self.assertEqual(validate.problems(DATA), [])

    def test_matches_build(self):
        result = subprocess.run([sys.executable, str(ROOT / "tools" / "build.py"), "--check"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_zip4_names_one_place(self):
        shared = {}
        for p in DATA["places"]:
            for z in p["zips"]:
                shared.setdefault(z, []).append(p["id"])
        z, ids = max(shared.items(), key=lambda kv: len(kv[1]))
        self.assertGreater(len(ids), 5)
        for pid in ids:          # every place in the busiest shared ZIP is found from its own add-on range
            low, high = place(DATA, pid)["zip4"][z]
            self.assertEqual(validate.place_for_zip4(DATA, z, low), pid)
            self.assertEqual(validate.place_for_zip4(DATA, z, high), pid)
        self.assertIsNone(validate.place_for_zip4(DATA, z, "9500"))     # reserved: PO boxes and firms

    def test_overlapping_zip4_is_caught(self):
        data = copy.deepcopy(DATA)
        z = place(data, "two-forks")["zips"][0]
        other = next(p for p in data["places"] if z in p["zips"] and p["id"] != "two-forks")
        place(data, "two-forks")["zip4"][z] = list(other["zip4"][z])
        self.assertTrue(any("overlap" in m for m in validate.problems(data)))

    def test_scale(self):
        cities = [p for p in DATA["places"] if p["type"] == "city"]
        self.assertEqual(len(DATA["counties"]), 105)
        self.assertEqual(len(cities), 625)

    def test_project_six_facts_are_unchanged(self):
        offices = {c["id"]: c["snap_office"] for c in DATA["counties"] if c["id"] in PROJECT_SIX_OFFICES}
        self.assertEqual(offices, PROJECT_SIX_OFFICES)
        self.assertEqual(DATA["streets"], PROJECT_SIX_STREETS)
        self.assertEqual(DATA["state"]["area_codes"], ["238"])
        for county_id, office in PROJECT_SIX_OFFICES.items():
            county = next(c for c in DATA["counties"] if c["id"] == county_id)
            self.assertEqual(place(DATA, county["seat"])["name"], office["town"])

    def test_zip_codes_are_shared(self):
        holders = {}
        for p in DATA["places"]:
            for z in p["zips"]:
                holders.setdefault(z, []).append(p["id"])
        self.assertTrue(any(len(ids) > 1 for ids in holders.values()))


class Rejections(unittest.TestCase):
    def found(self, data):
        return validate.problems(data)

    def test_zip_outside_state(self):
        data = copy.deepcopy(DATA)
        place(data, "two-forks")["zips"] = ["57102"]
        self.assertTrue(any("state prefix" in p for p in self.found(data)))

    def test_zip_outside_county_block(self):
        data = copy.deepcopy(DATA)
        place(data, "two-forks")["zips"] = ["57931"]
        self.assertTrue(any("outside" in p for p in self.found(data)))

    def test_other_area_code(self):
        data = copy.deepcopy(DATA)
        data["agencies"][0]["phone"] = "(406) 642-5000"
        self.assertTrue(any("area code" in p for p in self.found(data)))

    def test_overlapping_blocks(self):
        data = copy.deepcopy(DATA)
        county = next(c for c in data["counties"] if c["id"] == "halvorsen-county")
        county["zip_range"] = ["57805", "57815"]
        self.assertTrue(any("overlap" in p for p in self.found(data)))

    def test_real_place_name(self):
        data = copy.deepcopy(DATA)
        place(data, "two-forks")["name"] = "Wichita"
        self.assertTrue(any("real place" in p for p in self.found(data)))

    def test_class_must_fit_population(self):
        data = copy.deepcopy(DATA)
        place(data, "kettle-butte")["class"] = "third"
        self.assertTrue(any("does not fit" in p for p in self.found(data)))

    def test_duplicate_exchange(self):
        data = copy.deepcopy(DATA)
        place(data, "two-forks")["phone_exchange"] = "642"
        self.assertTrue(any("exchange" in p for p in self.found(data)))


if __name__ == "__main__":
    unittest.main()
