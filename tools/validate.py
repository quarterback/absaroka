"""Check absaroka.json against the state's naming rules.

    python3 tools/validate.py [path/to/absaroka.json]

Exits non-zero and lists every problem found. Checks that ids are unique and
references resolve, that every ZIP uses a state prefix and falls in its county's
block, that county ZIP blocks do not overlap, and that every phone number uses
the state's area code.
"""
import json
import re
import sys
from pathlib import Path

DEFAULT = Path(__file__).resolve().parent.parent / "absaroka.json"
PHONE = re.compile(r"^\((\d{3})\) (\d{3})-(\d{4})$")
PLACE_TYPES = {"city", "town", "unincorporated"}


def problems(data):
    out = []
    state = data["state"]
    prefixes = set(state["zip_prefixes"])
    area_codes = set(state["area_codes"])

    def check_zip(zip_code, where):
        if not re.fullmatch(r"\d{5}", zip_code) or zip_code[:3] not in prefixes:
            out.append(f"{where}: ZIP {zip_code} does not use a state prefix {sorted(prefixes)}")

    def check_phone(phone, where):
        m = PHONE.match(phone)
        if not m:
            out.append(f"{where}: phone {phone!r} is not formatted (NNN) NNN-NNNN")
        elif m.group(1) not in area_codes:
            out.append(f"{where}: phone {phone} does not use area code {sorted(area_codes)}")
        elif m.group(2) == "555" and not ("0100" <= m.group(3) <= "0199"):
            out.append(f"{where}: phone {phone} uses 555 outside the 555-0100 to 555-0199 example range")

    counties = {c["id"]: c for c in data["counties"]}
    places = {p["id"]: p for p in data["places"]}
    if len(counties) != len(data["counties"]):
        out.append("county ids are not unique")
    if len(places) != len(data["places"]):
        out.append("place ids are not unique")
    if state["capital"] not in places:
        out.append(f"capital {state['capital']} is not a place")

    blocks = []
    for c in data["counties"]:
        low, high = c["zip_range"]
        check_zip(low, c["id"])
        check_zip(high, c["id"])
        if low > high:
            out.append(f"{c['id']}: zip_range is reversed")
        blocks.append((low, high, c["id"]))
        seat = places.get(c["seat"])
        if not seat:
            out.append(f"{c['id']}: seat {c['seat']} is not a place")
        elif seat["county"] != c["id"]:
            out.append(f"{c['id']}: seat {c['seat']} lies in {seat['county']}")
        office = c["snap_office"]
        check_phone(office["phone"], c["id"] + " snap_office")
        if not (low <= office["zip"] <= high):
            out.append(f"{c['id']}: snap_office ZIP {office['zip']} is outside the county block")
        if seat and office["town"] != seat["name"]:
            out.append(f"{c['id']}: snap_office town {office['town']} is not the county seat")
    blocks.sort()
    for (_, high, a), (low, _, b) in zip(blocks, blocks[1:]):
        if low <= high:
            out.append(f"ZIP blocks of {a} and {b} overlap")

    seen_zips = {}
    for p in data["places"]:
        county = counties.get(p["county"])
        if not county:
            out.append(f"{p['id']}: county {p['county']} does not exist")
            continue
        if p["type"] not in PLACE_TYPES:
            out.append(f"{p['id']}: type {p['type']} is not one of {sorted(PLACE_TYPES)}")
        low, high = county["zip_range"]
        for z in p["zips"]:
            check_zip(z, p["id"])
            if not (low <= z <= high):
                out.append(f"{p['id']}: ZIP {z} is outside {county['id']} block {low}-{high}")
            if z in seen_zips:
                out.append(f"{p['id']}: ZIP {z} is already used by {seen_zips[z]}")
            seen_zips[z] = p["id"]

    agency_ids = set()
    for a in data["agencies"]:
        if a["id"] in agency_ids:
            out.append(f"agency id {a['id']} is not unique")
        agency_ids.add(a["id"])
        check_phone(a["phone"], a["id"])
        place = places.get(a["address"]["place"])
        if not place:
            out.append(f"{a['id']}: address place {a['address']['place']} does not exist")
        elif a["address"]["zip"] not in place["zips"]:
            out.append(f"{a['id']}: ZIP {a['address']['zip']} is not a ZIP of {place['id']}")
    return out


def main(argv):
    path = Path(argv[1]) if len(argv) > 1 else DEFAULT
    found = problems(json.loads(path.read_text()))
    for p in found:
        print(p)
    if found:
        return 1
    print(f"{path.name}: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
