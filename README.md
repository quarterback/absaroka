# Absaroka

Absaroka is a fictional state. This repository is the one place its shared facts are defined: the state's ZIP prefixes and area code, its counties and their ZIP blocks, its cities and unincorporated places, its state agencies and the street names used in synthetic addresses. Every project set in Absaroka reads these facts from here, so a county that appears in one demo is the same county in every other.

All records built from this data are synthetic. The naming rule, and why the ZIP prefixes and area code were chosen, is in [the naming decision](docs/decision-state-name-absaroka-2026-11-10.md).

## Projects that use it

| Project | What it takes from here |
| --- | --- |
| Project Six (SNAP error rates) | Four training counties and their SNAP offices, street names, area code |
| Absaroka Business Exchange | Counties, cities, agencies, ZIP and ZIP+4 to jurisdiction lookup |

## The state

Absaroka is about the size of Kansas, 405 by 210 miles, with 2.1 million people.

| | Count |
| --- | --- |
| Counties | 105 |
| Incorporated cities | 625 |
| First-class cities (15,000 people or more) | 25 |
| Second-class cities (2,000 to 14,999) | 95 |
| Third-class cities (under 2,000) | 505 |
| Unincorporated places | 140 |
| ZIP codes in use | 162 |

As in Kansas, every incorporated place is a city, and a city's class follows its population. Population leans east. The capital, Kettle Butte, has about 96,000 people, and its county is the state's largest.

There are far more places than ZIP codes. The state's two ZIP prefixes, 578 and 579, allow fewer than 200 ZIP codes, so most rural counties have one ZIP code and up to 11 places share it. A ZIP code always stays inside one county, so it identifies the county. It does not identify the city: two businesses with the same ZIP code can answer to different city governments, or to none if they sit in an unincorporated area. Finding the right local authority takes the place as well as the ZIP code.

ZIP+4 fixes that. Within every ZIP code it uses, each place has its own range of ZIP+4 add-on numbers, so a full ZIP+4 such as `57805-8812` names exactly one place. The ranges come in blocks of 100 within 0001–8999: every place gets at least one block, and the rest are shared out by population. Add-ons 9000–9999 are left for PO boxes and firms and name no place. A five-digit ZIP alone still needs the place to go with it.

## The data

Everything is in [`absaroka.json`](absaroka.json), one record per line.

- **state**: name, postal code `AB`, capital, population, size, ZIP prefixes, area code `238`, the substitute area codes if 238 is ever assigned, the `555-0100` to `555-0199` range kept for example numbers in documentation, and the city class thresholds.
- **counties**: id, name, county seat, position on a 7 by 15 grid (row 0 is the north edge, column 0 the west), ZIP block, population and county SNAP office.
- **places**: id, name, county, `city` or `unincorporated`, class for cities, population, ZIP codes, ZIP+4 add-on range within each ZIP (`zip4`), local phone exchange and position in miles from the state's northwest corner.
- **agencies**: the Department of Human Services, the Secretary of State and the Department of Revenue, all in Kettle Butte.
- **streets**: street names and suffixes for synthetic addresses.

## How it is built

[`tools/build.py`](tools/build.py) builds `absaroka.json` and always builds the same file. The facts other projects already depend on are written into the script and never generated: the four Project Six counties (Kettle Butte, Halvorsen, Sandcreek and Coldwater Gap), their county seats and SNAP offices, four other named places, the agencies and the street names. Everything else comes from a seeded generator.

Names are built from the most common U.S. surnames in the 2010 Census ([`data/surnames.txt`](data/surnames.txt)) and from word lists for plains landforms, plants and animals in the script. No county or place may share a name with a real county, city, town, township or Census-designated place in Kansas, Nebraska, the Dakotas, Wyoming, Montana, Colorado, Oklahoma, Iowa, Minnesota, Missouri, Idaho, Utah, Texas or New Mexico. Those names are in [`data/real-place-names.txt`](data/real-place-names.txt), taken from the Census Bureau's 2024 Gazetteer files.

## Using it in a project

Each project keeps a pinned copy of `absaroka.json` and reads only that copy, so a change here never breaks a project until that project takes it. Copy [`tools/absaroka_sync.py`](tools/absaroka_sync.py) into the project, then:

```bash
python3 tools/absaroka_sync.py --dest path/to/absaroka.json --ref main
```

To check whether a project's copy has fallen behind:

```bash
python3 tools/absaroka_sync.py --dest path/to/absaroka.json --ref main --check
```

## Changing it

Change `tools/build.py`, not `absaroka.json`, then rebuild. Add facts as projects need them. Don't rename or renumber what a project already uses, because projects key records on these ids, ZIP codes and phone numbers. Note that changing the generator can rename or move any generated county or place, so once a project depends on a generated fact, move it into the fixed facts first. Raise `version` with each change and record it in [the changelog](CHANGELOG.md).

```bash
python3 tools/build.py
```

```bash
python3 tools/validate.py
```

```bash
python3 tests/test_validate.py
```

The validator checks that every ZIP code uses a state prefix, falls in its county's block and serves at least one place; that the blocks don't overlap; that every place has a ZIP+4 range in each of its ZIP codes and no two places' ranges overlap; that every phone number uses area code 238 and every place has its own exchange; that each city's class fits its population; that no name matches a real place; and that every reference resolves. The tests also check that the file matches the build and that the facts Project Six uses haven't changed.
