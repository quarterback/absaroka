# Changelog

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
