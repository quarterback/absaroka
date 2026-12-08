# Absaroka

Absaroka is a fictional state. This repository is the one place its shared facts are defined: the state's ZIP prefixes and area code, its counties and their ZIP blocks, its towns, its state agencies and the street names used in synthetic addresses. Every project set in Absaroka reads these facts from here, so a county that appears in one demo is the same county in every other.

All records built from this data are synthetic. The naming rule, and why the ZIP prefixes and area code were chosen, is in [the naming decision](docs/decision-state-name-absaroka-2026-11-10.md).

## Projects that use it

| Project | What it takes from here |
| --- | --- |
| Project Six (SNAP error rates) | County SNAP offices, street names, area code |
| Absaroka Business Exchange | Counties, places, agencies, ZIP-to-jurisdiction lookup |

## The data

Everything is in [`absaroka.json`](absaroka.json).

- **state**: name, postal code `AB`, capital, ZIP prefixes `578` and `579`, area code `238`, the substitute area codes if 238 is ever assigned, and the `555-0100` to `555-0199` range kept for example numbers in documentation.
- **counties**: four counties. Each has a county seat, a block of ZIP codes that belongs to it alone, and its county SNAP office.
- **places**: the county seats plus one more place in each county. Each place is a `city`, `town` or `unincorporated` area, with its ZIP codes and a local phone exchange. A business address in an incorporated place falls under that city or town and under its county. An address in an unincorporated area falls under the county alone.
- **agencies**: the Department of Human Services, the Secretary of State and the Department of Revenue, all in the capital, Kettle Butte.
- **streets**: street names and suffixes for synthetic addresses.

A ZIP code identifies its county through the county blocks:

| County | Seat | ZIP block | Other place |
| --- | --- | --- | --- |
| Kettle Butte County | Kettle Butte (capital) | 57800–57809 | Two Forks (unincorporated) |
| Halvorsen County | Halvorsen | 57810–57899 | Meridian Bench (town) |
| Sandcreek County | Sandcreek | 57900–57929 | Cedar Draw (unincorporated) |
| Coldwater Gap County | Coldwater Gap | 57930–57999 | Antler Ridge (unincorporated) |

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

Add facts as projects need them; don't rename or renumber existing ones, because projects key records on these ids, ZIP codes and phone numbers. Raise `version` with each change and record it in [the changelog](CHANGELOG.md). Then run the checks:

```bash
python3 tools/validate.py
```

```bash
python3 tests/test_validate.py
```

The validator checks that every ZIP code uses a state prefix and falls in its county's block, that the blocks don't overlap, that every phone number uses area code 238, and that every reference resolves.
