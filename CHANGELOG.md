# Changelog

## 0.3.0 — December 8, 2026

ZIP+4, so an address names its place even where places share a ZIP code.

- Every place has a `zip4` map: for each of its ZIP codes, the range of ZIP+4 add-ons that belong to it. Ranges are blocks of 100 within 0001–8999, at least one block per place and the rest by population. No two places sharing a ZIP code overlap.
- Add-ons 9000–9999 are reserved for PO boxes and firms and name no place (`state.zip4.reserved`).
- The three agencies' addresses carry a ZIP+4.
- The validator checks the ranges; `tools/validate.py` has `place_for_zip4()` for lookups.

Unchanged: every other value in the file, byte for byte. Projects pinned to 0.2.0 can move to 0.3.0 without any change in what they generate.

## 0.2.0 — December 8, 2026

Absaroka at the scale of Kansas.

- 105 counties and 625 incorporated cities, plus 140 unincorporated places. Every incorporated place is a city, in first, second or third class by population, as in Kansas.
- Many places share a ZIP code. A ZIP code still identifies its county, but not its city.
- Populations, a county grid and positions in miles for every place.
- `tools/build.py` now builds `absaroka.json` from fixed facts and a seeded generator. Generated names are checked against real place names in 15 states, from the Census Bureau's 2024 Gazetteer files.
- Generated names draw on the most common surnames in the 2010 Census.

Changes to 0.1.0, which no project had taken from `main`:

- Smaller ZIP blocks for the four original counties, to make room: Kettle Butte County 57801–57806, Halvorsen County 57813–57815, Sandcreek County 57905–57907, Coldwater Gap County 57930–57932.
- New ZIP codes for places added in 0.1.0: Two Forks 57805, Meridian Bench 57815, Cedar Draw 57907, Antler Ridge 57932.
- Meridian Bench is a third-class city; the `town` type is gone.

Unchanged: everything Project Six uses (the four county SNAP offices, the four county seats, street names and the area code), and the three agencies.

## 0.1.0 — December 8, 2026

First shared version, taken from Project Six.

From Project Six, unchanged: the state name, ZIP prefixes 578 and 579, area code 238, the four counties and their seats, each county SNAP office's name, ZIP code and phone number, and the street names and suffixes used in synthetic addresses.

New in this version:

- A ZIP block for each county, so a ZIP code identifies its county.
- Kettle Butte as the capital.
- One more place in each county: Two Forks, Meridian Bench, Cedar Draw and Antler Ridge. These names already appear in Project Six employer names.
- A place type and a local phone exchange for each place.
- Three state agencies with addresses and phone numbers: the Department of Human Services, the Secretary of State and the Department of Revenue.
- A validator for the naming rules and a script that keeps each project's copy in step.
