"""Check absaroka.json against the state's naming rules.

    python3 tools/validate.py [path/to/absaroka.json]

Exits non-zero and lists every problem found. Checks that ids are unique and
references resolve, that every ZIP uses a state prefix and falls in its county's
block, that county ZIP blocks do not overlap, that every ZIP in a block serves at
least one place, that every phone number uses the state's area code, that each
place has its own phone exchange, that each city's class fits its population, and
that no county or place shares a name with a real place in data/real-place-names.txt.
Many places may share a ZIP code; a ZIP code never crosses a county line.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT = ROOT / "absaroka.json"
REAL_NAMES = ROOT / "data" / "real-place-names.txt"
PHONE = re.compile(r"^\((\d{3})\) (\d{3})-(\d{4})$")
PLACE_TYPES = {"city", "unincorporated"}
CLASS_FLOORS = {"first": 15000, "second": 2000, "third": 0}


def place_for_zip4(data, zip_code, add_on):
    """The place a ZIP+4 names, or None (a reserved add-on, or one no place uses)."""
    for p in data["places"]:
        low, high = p.get("zip4", {}).get(zip_code, (None, None))
        if low and low <= add_on <= high:
            return p["id"]
    return None


def problems(data, real_names=None):
    out = []
    if real_names is None:
        real_names = set(REAL_NAMES.read_text().split("\n")) if REAL_NAMES.exists() else set()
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
        elif seat["type"] != "city":
            out.append(f"{c['id']}: seat {c['seat']} is not a city")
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

    used_zips, exchanges, names = set(), {}, {}
    for p in data["places"]:
        county = counties.get(p["county"])
        if not county:
            out.append(f"{p['id']}: county {p['county']} does not exist")
            continue
        if p["type"] not in PLACE_TYPES:
            out.append(f"{p['id']}: type {p['type']} is not one of {sorted(PLACE_TYPES)}")
        if p["type"] == "city":
            floors = sorted(CLASS_FLOORS.items(), key=lambda kv: -kv[1])
            expected = next(k for k, floor in floors if p["population"] >= floor)
            if p.get("class") != expected:
                out.append(f"{p['id']}: class {p.get('class')} does not fit population {p['population']}")
        if not p["zips"]:
            out.append(f"{p['id']}: has no ZIP code")
        low, high = county["zip_range"]
        for z in p["zips"]:
            check_zip(z, p["id"])
            if not (low <= z <= high):
                out.append(f"{p['id']}: ZIP {z} is outside {county['id']} block {low}-{high}")
            used_zips.add(z)
        ex = p.get("phone_exchange")
        if ex in exchanges:
            out.append(f"{p['id']}: phone exchange {ex} is already used by {exchanges[ex]}")
        exchanges[ex] = p["id"]
        if p["name"].lower() in names:
            out.append(f"{p['id']}: name {p['name']} is already used by {names[p['name'].lower()]}")
        names[p["name"].lower()] = p["id"]
        if p["name"].lower() in real_names:
            out.append(f"{p['id']}: {p['name']} is the name of a real place")
    for c in data["counties"]:
        base = c["name"].removesuffix(" County").lower()
        if base in real_names:
            out.append(f"{c['id']}: {c['name']} is the name of a real county or place")
        for n in range(int(c["zip_range"][0]), int(c["zip_range"][1]) + 1):
            if f"{n:05d}" not in used_zips:
                out.append(f"{c['id']}: ZIP {n:05d} serves no place")

    # ZIP+4: a range for every ZIP a place uses, inside 0001 to below the reserved block, and no two
    # places sharing a ZIP with overlapping ranges, so a ZIP+4 names one place.
    reserved = state.get("zip4", {}).get("reserved", ["9000", "9999"])
    ranges = {}
    for p in data["places"]:
        z4 = p.get("zip4", {})
        if set(z4) != set(p["zips"]):
            out.append(f"{p['id']}: ZIP+4 ranges {sorted(z4)} do not match its ZIPs {p['zips']}")
        for z, (low, high) in z4.items():
            if not (re.fullmatch(r"\d{4}", low) and re.fullmatch(r"\d{4}", high) and "0001" <= low <= high < reserved[0]):
                out.append(f"{p['id']}: ZIP+4 range {z}-{low} to {high} is not within 0001-{int(reserved[0]) - 1:04d}")
            ranges.setdefault(z, []).append((low, high, p["id"]))
    for z, rs in ranges.items():
        rs.sort()
        for (l1, h1, a), (l2, h2, b) in zip(rs, rs[1:]):
            if l2 <= h1:
                out.append(f"ZIP {z}: ZIP+4 ranges of {a} ({l1}-{h1}) and {b} ({l2}-{h2}) overlap")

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
        elif "zip4" in a["address"] and place_for_zip4(data, a["address"]["zip"], a["address"]["zip4"]) != place["id"]:
            out.append(f"{a['id']}: ZIP+4 {a['address']['zip']}-{a['address']['zip4']} is not in {place['id']}")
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
