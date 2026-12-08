# Changelog

## 0.1.0 — December 8, 2026

First shared version, taken from Project Six.

From Project Six, unchanged: the state name, ZIP prefixes 578 and 579, area code 238, the four counties and their seats, each county SNAP office's name, ZIP code and phone number, and the street names and suffixes used in synthetic addresses.

New in this version:

- A ZIP block for each county, so a ZIP code identifies its county. Each block contains the ZIP code Project Six already used for that county's office.
- Kettle Butte as the capital.
- One more place in each county, so the data covers incorporated and unincorporated areas: Two Forks, Meridian Bench, Cedar Draw and Antler Ridge. These names already appear in Project Six employer names.
- A place type (`city`, `town` or `unincorporated`) and a local phone exchange for each place.
- Three state agencies with addresses and phone numbers: the Department of Human Services, the Secretary of State and the Department of Revenue.
- A validator for the naming rules and a script that keeps each project's copy in step.
