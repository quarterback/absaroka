# Name sources

These files feed `tools/build.py`. Both come from U.S. Census Bureau publications, which are in the public domain.

- `surnames.txt`: surnames ranked 1 to 4,000 in the [2010 Census surname list](https://www.census.gov/topics/population/genealogy/data/2010_surnames.html), title-cased. Kept: single words of 4 to 10 letters. Removed: names the Census lists without their apostrophe or inner capital (O'Leary, McManus, St. John), and a few that read badly as place names.
- `real-place-names.txt`: lowercased names of every county, incorporated place, Census-designated place and county subdivision (such as townships) in KS, NE, SD, ND, WY, MT, CO, OK, IA, MN, MO, ID, UT, TX and NM, from the Census Bureau's [2024 Gazetteer files](https://www.census.gov/geographies/reference-files/time-series/geo/gazetteer-files.html), with suffixes like "city", "town", "CDP", "County" and "township" removed. No Absaroka county or place may use one of these names.
