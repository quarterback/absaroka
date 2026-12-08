"""Build absaroka.json: the fictional state's counties, cities, ZIP codes and agencies.

    python3 tools/build.py            # writes absaroka.json
    python3 tools/build.py --check    # exits 1 if absaroka.json is not what this script builds

The output is reproducible: the same script always builds the same file. Facts that
other projects already depend on are fixed below and never generated. Everything
else is drawn from a seeded generator, at roughly the scale of Kansas: 105 counties
and 625 incorporated cities, with many small cities sharing a ZIP code.

Names come from data/surnames.txt (the most common U.S. surnames in the 2010 Census) and the
word lists below. No name may match a
real place or county in the states listed in data/real-place-names.txt.
"""
import argparse
import json
import math
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "absaroka.json"
VERSION = "0.3.0"
SEED = "absaroka-geography-0.2"

ROWS, COLS = 7, 15                 # counties sit on a 7 x 15 grid, west to east
CELL_MILES = (27, 30)              # width and height of one county cell
COUNTY_COUNT = ROWS * COLS         # 105
CITY_COUNT = 625
UNINCORPORATED_COUNT = 140
# Kansas sorts cities into classes by population; Absaroka uses the same thresholds.
FIRST_CLASS_MIN, SECOND_CLASS_MIN = 15000, 2000
CLASS_COUNTS = {"first": 25, "second": 95, "third": CITY_COUNT - 25 - 95}

ZIP_PREFIXES = ("578", "579")
AREA_CODE = "238"

# --- Fixed facts. Project Six already uses these; do not change them. -------------
FIXED_COUNTIES = [
    {"id": "kettle-butte-county", "name": "Kettle Butte County", "seat": "kettle-butte", "grid": (3, 11),
     "zip_range": ("57801", "57806"),
     "snap_office": {"name": "Kettle Butte County Office", "town": "Kettle Butte", "zip": "57802", "phone": "(238) 642-1100"}},
    {"id": "halvorsen-county", "name": "Halvorsen County", "seat": "halvorsen", "grid": (1, 7),
     "zip_range": ("57813", "57815"),
     "snap_office": {"name": "Halvorsen County Office", "town": "Halvorsen", "zip": "57814", "phone": "(238) 718-2200"}},
    {"id": "sandcreek-county", "name": "Sandcreek County", "seat": "sandcreek", "grid": (5, 4),
     "zip_range": ("57905", "57907"),
     "snap_office": {"name": "Sandcreek County Office", "town": "Sandcreek", "zip": "57906", "phone": "(238) 455-3300"}},
    {"id": "coldwater-gap-county", "name": "Coldwater Gap County", "seat": "coldwater-gap", "grid": (2, 13),
     "zip_range": ("57930", "57932"),
     "snap_office": {"name": "Coldwater Gap County Office", "town": "Coldwater Gap", "zip": "57931", "phone": "(238) 829-4400"}},
]
FIXED_PLACES = [
    {"name": "Kettle Butte", "county": "kettle-butte-county", "type": "city", "zips": ["57801", "57802"], "phone_exchange": "642", "rank": 2},
    {"name": "Two Forks", "county": "kettle-butte-county", "type": "unincorporated", "zips": ["57805"], "phone_exchange": "644"},
    {"name": "Halvorsen", "county": "halvorsen-county", "type": "city", "zips": ["57814"], "phone_exchange": "718"},
    {"name": "Meridian Bench", "county": "halvorsen-county", "type": "city", "zips": ["57815"], "phone_exchange": "723"},
    {"name": "Sandcreek", "county": "sandcreek-county", "type": "city", "zips": ["57906"], "phone_exchange": "455"},
    {"name": "Cedar Draw", "county": "sandcreek-county", "type": "unincorporated", "zips": ["57907"], "phone_exchange": "461"},
    {"name": "Coldwater Gap", "county": "coldwater-gap-county", "type": "city", "zips": ["57931"], "phone_exchange": "829"},
    {"name": "Antler Ridge", "county": "coldwater-gap-county", "type": "unincorporated", "zips": ["57932"], "phone_exchange": "836"},
]
CAPITAL = "kettle-butte"
AGENCIES = [
    {"id": "dhs", "name": "Absaroka Department of Human Services", "short_name": "Absaroka DHS",
     "address": {"line1": "400 Granary Street", "place": "kettle-butte", "zip": "57801", "zip4": "0400"}, "phone": "(238) 642-5000"},
    {"id": "sos", "name": "Absaroka Secretary of State", "short_name": "Secretary of State",
     "address": {"line1": "State Capitol, 100 Capitol Avenue", "place": "kettle-butte", "zip": "57801", "zip4": "0100"}, "phone": "(238) 642-3000"},
    {"id": "dor", "name": "Absaroka Department of Revenue", "short_name": "Department of Revenue",
     "address": {"line1": "220 Railroad Avenue", "place": "kettle-butte", "zip": "57801", "zip4": "0220"}, "phone": "(238) 642-4000"},
]
STREETS = {
    "names": ["Juniper", "Coulee", "Railroad", "Sage", "Meadowlark", "Buffalo Grass", "Prairie", "Ash", "Butte View", "Granary"],
    "suffixes": ["Street", "Avenue", "Road", "Lane", "Drive"],
}

# --- Word lists for generated names. ------------------------------------------------
NATURE = ["Sand", "Cold", "Red", "Stone", "Elk", "Bear", "Willow", "Cedar", "Pine", "Clear", "Dry", "Salt", "Iron",
          "Black", "White", "Long", "Lone", "Twin", "High", "Bull", "Buffalo", "Antelope", "Badger", "Plum", "Ash",
          "Aspen", "Cottonwood", "Juniper", "Sage", "Bluestem", "Coyote", "Hawk", "Eagle", "Crow", "Owl", "Prairie",
          "Wind", "Thunder", "Flint", "Chalk", "Copper", "Silver", "Big", "Little", "Kettle", "Antler", "Meadowlark",
          "Bison", "Lark", "Wolf", "Fox", "Deer", "Rock", "Gravel", "Mill", "Wagon", "Saddle", "Lantern", "Anvil",
          "Plow", "Sickle", "Hay", "Wheat", "Oat", "Barley", "Sumac", "Chokecherry", "Thistle", "Yarrow", "Lupine",
          "Mink", "Otter", "Beaver", "Gopher", "Sparrow", "Heron", "Crane", "Pelican", "Shale", "Cinder", "Ember"]
COMPOUND_FIRST = ["Sand", "Cold", "Red", "Stone", "Elk", "Bear", "Clear", "Dry", "Salt", "Iron", "Black", "White",
                  "Long", "Lone", "High", "Bull", "Plum", "Ash", "Wind", "Flint", "Chalk", "Rock", "Mill", "Hay",
                  "Oat", "Fox", "Deer", "Wolf", "Lark", "Hawk", "Crow", "Owl", "Mink", "Shale", "Ember", "Sage"]
COMPOUND_LAST = ["creek", "water", "wood", "field", "ford", "dale", "ridge", "butte", "spring", "brook", "well",
                 "land", "mont", "view", "lake", "bank", "hurst"]
LANDFORM = ["Creek", "Butte", "Ridge", "Draw", "Coulee", "Bench", "Flats", "Fork", "Gap", "Hollow", "Springs", "Basin",
            "Bluff", "Crossing", "Valley", "Mesa", "Prairie", "Grove", "Lake", "Point", "Rock", "Hill", "Hills",
            "Park", "Plains", "Bend", "Ford", "Pass", "Table", "Wells", "Spur", "Junction", "Station", "Siding"]
NUMBERS = ["Two", "Three", "Four", "Five", "Seven", "Nine"]
PLURAL = ["Forks", "Buttes", "Springs", "Wells", "Points", "Creeks", "Ridges", "Hills", "Pines", "Willows"]


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


class Namer:
    """Draws unique names that match no real place in the blocklisted states."""

    def __init__(self, rng, taken):
        self.rng = rng
        self.surnames = (ROOT / "data" / "surnames.txt").read_text().split()
        self.real = set((ROOT / "data" / "real-place-names.txt").read_text().split("\n"))
        self.taken = {t.lower() for t in taken}

    def _ok(self, name):
        key = name.lower()
        return key not in self.real and key not in self.taken

    def _accept(self, name):
        self.taken.add(name.lower())
        return name

    def _nature(self):
        r = self.rng
        pick = r.random()
        if pick < 0.55:
            first, last = r.choice(NATURE), r.choice(LANDFORM)
            return f"{first} {last}" if first.lower() != last.lower() else None
        if pick < 0.9:
            first, last = r.choice(COMPOUND_FIRST), r.choice(COMPOUND_LAST)
            return first + last if not first.lower().endswith(last[0]) else None
        return f"{r.choice(NUMBERS)} {r.choice(PLURAL)}"

    def _surname_place(self):
        r = self.rng
        s = r.choice(self.surnames)
        pick = r.random()
        if pick < 0.45:
            return s
        options = [f"{s}ville", f"{s} City", f"Fort {s}", f"New {s}", f"{s} Springs", f"{s} Junction",
                   f"{s} Center", f"{s} Grove", f"{s} Station"]
        if s[-1] not in "aeiouy":
            options += [f"{s}ton", f"{s}burg"]
        return r.choice(options)

    def county(self):
        while True:
            name = self.rng.choice(self.surnames) if self.rng.random() < 0.75 else self._nature()
            if name and name.split()[-1] in ("Station", "Junction", "Siding", "Spur", "Crossing"):
                continue   # railroad stops name towns, not counties
            if name and self._ok(name) and self._ok(name + " County"):
                self._accept(name + " County")
                return self._accept(name)

    def place(self):
        while True:
            name = self._surname_place() if self.rng.random() < 0.55 else self._nature()
            if name and self._ok(name):
                return self._accept(name)


def log_uniform(rng, low, high):
    return round(math.exp(rng.uniform(math.log(low), math.log(high))))


def city_class(population):
    if population >= FIRST_CLASS_MIN:
        return "first"
    if population >= SECOND_CLASS_MIN:
        return "second"
    return "third"


def phone_exchanges():
    """Ordinary-looking central office codes: no N11, 555 or codes held for special use."""
    out = []
    for n in range(200, 1000):
        code = f"{n:03d}"
        if code[1:] == "11" or code in ("555", "950", "958", "959", "976"):
            continue
        out.append(code)
    return out


def free_zip_segments(fixed_ranges):
    """Contiguous runs of state ZIPs not held by a fixed county. ZIPs ending in 00 are left unused."""
    taken = set()
    for low, high in fixed_ranges:
        taken.update(range(int(low), int(high) + 1))
    segments, run = [], []
    for prefix in ZIP_PREFIXES:
        for n in range(int(prefix) * 100, int(prefix) * 100 + 100):
            if n in taken or n % 100 == 0:
                if run:
                    segments.append(run)
                run = []
            else:
                run.append(n)
        if run:
            segments.append(run)
        run = []
    return segments


ZIP4_BLOCK = 100
ZIP4_BLOCKS = 90            # 0001-8999
ZIP4_RESERVED = ("9000", "9999")


def assign_zip4(places):
    by_zip = {}
    for p in places:
        p["zip4"] = {}
        for z in p["zips"]:
            by_zip.setdefault(z, []).append(p)
    for z in sorted(by_zip):
        here = sorted(by_zip[z], key=lambda p: (-p["population"], p["id"]))
        spare = ZIP4_BLOCKS - len(here)
        total = sum(max(p["population"], 1) for p in here)
        shares = [spare * max(p["population"], 1) / total for p in here]
        blocks = [1 + int(x) for x in shares]
        # Largest remainder, so the blocks add up to exactly 90.
        order = sorted(range(len(here)), key=lambda i: (-(shares[i] - int(shares[i])), i))
        for i in order[:ZIP4_BLOCKS - sum(blocks)]:
            blocks[i] += 1
        start = 0
        for p, n in zip(here, blocks):
            low = max(1, start * ZIP4_BLOCK)
            high = (start + n) * ZIP4_BLOCK - 1
            p["zip4"][z] = [f"{low:04d}", f"{high:04d}"]
            start += n


def build():
    rng = random.Random(SEED)
    fixed_names = [c["name"].removesuffix(" County") for c in FIXED_COUNTIES] + [p["name"] for p in FIXED_PLACES]
    namer = Namer(rng, fixed_names + [c["name"] for c in FIXED_COUNTIES])

    # Counties: fixed ones keep their cells; the rest fill the grid, west to east, row by row.
    fixed_cells = {c["grid"]: c for c in FIXED_COUNTIES}
    counties = []
    for row in range(ROWS):
        for col in range(COLS):
            if (row, col) in fixed_cells:
                c = fixed_cells[(row, col)]
                counties.append({"id": c["id"], "name": c["name"], "grid": {"row": row, "col": col}, "fixed": c})
            else:
                name = namer.county()
                counties.append({"id": slug(name) + "-county", "name": name + " County",
                                 "grid": {"row": row, "col": col}, "fixed": None})
    # Population leans east, as it does across the plains states, with a lot of county-to-county noise.
    for c in counties:
        c["weight"] = math.exp(c["grid"]["col"] / 4.0) * rng.lognormvariate(0, 0.6)
    by_id = {c["id"]: c for c in counties}
    by_id["kettle-butte-county"]["weight"] *= 3   # the capital's county

    # How many cities each county holds: at least two, the rest roughly by weight.
    fixed_cities = {}
    for p in FIXED_PLACES:
        if p["type"] == "city":
            fixed_cities.setdefault(p["county"], []).append(p)
    counts = {c["id"]: max(2, len(fixed_cities.get(c["id"], []))) for c in counties}
    total_weight = sum(math.sqrt(c["weight"]) for c in counties)
    remaining = CITY_COUNT - sum(counts.values())
    shares = [(c["id"], remaining * math.sqrt(c["weight"]) / total_weight) for c in counties]
    for cid, share in shares:
        counts[cid] += int(share)
    leftover = CITY_COUNT - sum(counts.values())
    for cid, share in sorted(shares, key=lambda s: s[1] - int(s[1]), reverse=True)[:leftover]:
        counts[cid] += 1

    # City slots. The first slot in each county is its seat.
    slots = []
    for c in counties:
        fixed = fixed_cities.get(c["id"], [])
        for i in range(counts[c["id"]]):
            spec = fixed[i] if i < len(fixed) else None
            seat = i == 0
            score = c["weight"] * (4 if seat else 1) * rng.lognormvariate(0, 0.9)
            slots.append({"county": c["id"], "seat": seat, "fixed": spec, "score": score})

    # Populations by class, largest first, handed to slots in order of score.
    pops = ([round(FIRST_CLASS_MIN * math.exp(rng.random() ** 1.8 * math.log(210000 / FIRST_CLASS_MIN)))
             for _ in range(CLASS_COUNTS["first"])]
            + [log_uniform(rng, SECOND_CLASS_MIN, FIRST_CLASS_MIN - 1) for _ in range(CLASS_COUNTS["second"])]
            + [min(SECOND_CLASS_MIN - 1, max(40, round(rng.lognormvariate(math.log(320), 0.8))))
               for _ in range(CLASS_COUNTS["third"])])
    pops.sort(reverse=True)
    ranked = [s for s in slots if s["fixed"] and s["fixed"].get("rank")]
    rest = sorted((s for s in slots if s not in ranked), key=lambda s: s["score"], reverse=True)
    for s in ranked:
        rest.insert(s["fixed"]["rank"] - 1, s)
    for s, pop in zip(rest, pops):
        s["population"] = pop

    # Unincorporated places: none to a few per county.
    fixed_uninc = [p for p in FIXED_PLACES if p["type"] == "unincorporated"]
    uninc_counts = {c["id"]: 0 for c in counties}
    for p in fixed_uninc:
        uninc_counts[p["county"]] += 1
    while sum(uninc_counts.values()) < UNINCORPORATED_COUNT:
        c = rng.choice(counties)
        if uninc_counts[c["id"]] < 3 and c["id"] not in {p["county"] for p in fixed_uninc}:
            uninc_counts[c["id"]] += 1

    # Places, county by county.
    places = []
    for c in counties:
        cslots = [s for s in slots if s["county"] == c["id"]]
        row, col = c["grid"]["row"], c["grid"]["col"]
        ox, oy = col * CELL_MILES[0], row * CELL_MILES[1]
        for s in cslots:
            spec = s["fixed"]
            name = spec["name"] if spec else namer.place()
            if s["seat"]:
                pos = (ox + CELL_MILES[0] / 2 + rng.uniform(-5, 5), oy + CELL_MILES[1] / 2 + rng.uniform(-5, 5))
            else:
                pos = (ox + rng.uniform(2, CELL_MILES[0] - 2), oy + rng.uniform(2, CELL_MILES[1] - 2))
            places.append({"id": slug(name), "name": name, "county": c["id"], "type": "city",
                           "class": city_class(s["population"]), "population": s["population"],
                           "zips": list(spec["zips"]) if spec else [],
                           "phone_exchange": spec["phone_exchange"] if spec else None,
                           "position_miles": [round(pos[0], 1), round(pos[1], 1)], "_seat": s["seat"]})
        fixed_here = [p for p in fixed_uninc if p["county"] == c["id"]]
        for i in range(uninc_counts[c["id"]]):
            spec = fixed_here[i] if i < len(fixed_here) else None
            name = spec["name"] if spec else namer.place()
            pos = (ox + rng.uniform(2, CELL_MILES[0] - 2), oy + rng.uniform(2, CELL_MILES[1] - 2))
            places.append({"id": slug(name), "name": name, "county": c["id"], "type": "unincorporated",
                           "population": max(10, round(rng.lognormvariate(math.log(90), 0.7))),
                           "zips": list(spec["zips"]) if spec else [],
                           "phone_exchange": spec["phone_exchange"] if spec else None,
                           "position_miles": [round(pos[0], 1), round(pos[1], 1)], "_seat": False})

    # ZIP blocks. Fixed counties keep theirs; the others take contiguous runs, nearest the capital first,
    # sized by the people they serve.
    capital_cell = (3, 11)
    for c in counties:
        c["population"] = sum(p["population"] for p in places if p["county"] == c["id"])
        c["population"] += round(c["population"] * rng.uniform(0.10, 0.35))   # rural residents outside any place
    segments = free_zip_segments([c["zip_range"] for c in FIXED_COUNTIES])
    free_total = sum(len(s) for s in segments)
    open_counties = sorted((c for c in counties if not c["fixed"]),
                           key=lambda c: (abs(c["grid"]["row"] - capital_cell[0]) + abs(c["grid"]["col"] - capital_cell[1]),
                                          c["grid"]["row"], c["grid"]["col"]))
    spare = free_total - len(open_counties) - 6   # keep a few ZIPs unassigned at the end
    pop_total = sum(c["population"] for c in open_counties)
    wanted = {c["id"]: 1 + int(spare * c["population"] / pop_total) for c in open_counties}
    seg_i, pos_i = 0, 0
    for c in open_counties:
        while pos_i >= len(segments[seg_i]):
            seg_i, pos_i = seg_i + 1, 0
        seg = segments[seg_i]
        take = min(wanted[c["id"]], len(seg) - pos_i)
        block = seg[pos_i:pos_i + take]
        pos_i += take
        c["zip_range"] = (f"{block[0]:05d}", f"{block[-1]:05d}")
    for c in counties:
        if c["fixed"]:
            c["zip_range"] = c["fixed"]["zip_range"]

    # ZIPs within each county: bigger cities get their own, often several; small places share.
    for c in counties:
        low, high = int(c["zip_range"][0]), int(c["zip_range"][1])
        zips = [f"{n:05d}" for n in range(low, high + 1)]
        here = sorted((p for p in places if p["county"] == c["id"]), key=lambda p: -p["population"])
        used = {z for p in here for z in p["zips"]}
        free = [z for z in zips if z not in used]
        for p in here:
            if p["zips"] or not free:
                continue
            n = max(1, min(len(free), p["population"] // 30000))
            p["zips"], free = free[:n], free[n:]
        for p in here:
            if not p["zips"]:
                # Share the ZIP of the nearest place that has one.
                holders = [q for q in here if q["zips"]]
                near = min(holders, key=lambda q: (q["position_miles"][0] - p["position_miles"][0]) ** 2
                                                   + (q["position_miles"][1] - p["position_miles"][1]) ** 2)
                p["zips"] = [near["zips"][0]]
        for z in free:   # every county ZIP serves at least one place
            p = rng.choice(here)
            p["zips"] = sorted(p["zips"] + [z])

    # Phone exchanges: one per place, unique statewide.
    pool = [e for e in phone_exchanges() if e not in {p["phone_exchange"] for p in places}]
    rng.shuffle(pool)
    for p in sorted(places, key=lambda p: -p["population"]):
        if not p["phone_exchange"]:
            p["phone_exchange"] = pool.pop()

    # ZIP+4: many places share a ZIP code, so each place gets its own add-on ranges inside every
    # ZIP it uses. An address's ZIP+4 then names exactly one place. 0001-8999 is divided in blocks of
    # 100, at least one block per place and the rest by population; 9000-9999 is left for PO boxes
    # and firm add-ons, which name no place. No randomness, so nothing else in the build changes.
    assign_zip4(places)

    # County records.
    place_by_id = {p["id"]: p for p in places}
    out_counties = []
    for c in counties:
        seat = next(p for p in places if p["county"] == c["id"] and p["_seat"])
        if c["fixed"]:
            office = dict(c["fixed"]["snap_office"])
        else:
            office = {"name": c["name"] + " Office", "town": seat["name"], "zip": seat["zips"][0],
                      "phone": f"({AREA_CODE}) {seat['phone_exchange']}-{rng.randrange(1, 10)}{rng.randrange(0, 10)}00"}
        out_counties.append({"id": c["id"], "name": c["name"], "seat": seat["id"], "grid": c["grid"],
                             "zip_range": list(c["zip_range"]), "population": c["population"], "snap_office": office})
    assert place_by_id[CAPITAL]["county"] == "kettle-butte-county"
    for p in places:
        del p["_seat"]

    return {
        "version": VERSION,
        "state": {
            "name": "Absaroka",
            "postal_code": "AB",
            "capital": CAPITAL,
            "population": sum(c["population"] for c in out_counties),
            "size_miles": [COLS * CELL_MILES[0], ROWS * CELL_MILES[1]],
            "zip_prefixes": list(ZIP_PREFIXES),
            "zip4": {"note": "Each place has its own ZIP+4 add-on ranges within every ZIP it uses, so a ZIP+4 names one place. "
                             "Add-ons 9000-9999 are reserved for PO boxes and firms and name no place.",
                     "reserved": list(ZIP4_RESERVED)},
            "area_codes": [AREA_CODE],
            "substitute_area_codes": ["258", "259"],
            "example_phone_range": ["555-0100", "555-0199"],
            "city_classes": {"first": f"population {FIRST_CLASS_MIN:,} or more",
                             "second": f"population {SECOND_CLASS_MIN:,} to {FIRST_CLASS_MIN - 1:,}",
                             "third": f"population under {SECOND_CLASS_MIN:,}"},
        },
        "counties": out_counties,
        "places": places,
        "agencies": AGENCIES,
        "streets": STREETS,
    }


def render(data):
    """One county, place or agency per line, so diffs stay readable."""
    lines = ["{"]
    lines.append(f'  "version": {json.dumps(data["version"])},')
    lines.append(f'  "state": {json.dumps(data["state"], ensure_ascii=False)},')
    for key in ("counties", "places", "agencies"):
        lines.append(f'  "{key}": [')
        items = [f"    {json.dumps(item, ensure_ascii=False)}" for item in data[key]]
        lines.append(",\n".join(items))
        lines.append("  ],")
    lines.append(f'  "streets": {json.dumps(data["streets"], ensure_ascii=False)}')
    lines.append("}")
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="compare with absaroka.json; do not write")
    args = parser.parse_args()
    text = render(build())
    if args.check:
        if OUT.read_text() == text:
            print("absaroka.json matches tools/build.py")
            return 0
        print("absaroka.json differs from what tools/build.py builds")
        return 1
    OUT.write_text(text)
    print(f"wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
