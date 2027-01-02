# Building style freeze record

The building style packs are frozen for v1.0 (V1 plan, approved by the owner on 29 December 2026). This folder records what is frozen and what has been checked against photographs.

## What the freeze means

- **No new packs or looks** until v1.0. New work, such as the Indonesian regional packs (draft PR 324), waits for a later 0.x release.
- **Allowed changes:**
  - colour and weight corrections from photo checks;
  - bug fixes;
  - corrections of survey errors.
- **Every change** bumps the pack's own version and the library version, refreshes `library.lock`, and regenerates [`packs.csv`](packs.csv) in the same pull request. A unit test (`test_building_freeze.py`) fails if the record does not match the library.

Regenerate the record with `pixi run python scripts/catalogue/building_freeze.py`.

## `packs.csv`

One row per pack:

| Column | Meaning |
|---|---|
| `pack` | the pack id |
| `kind` | `country` (one pack for a whole country) or `regional` |
| `name` | the pack name |
| `version` | the pack's version |
| `confidence` | the pack's own confidence |
| `looks` | the number of look entries |
| `own_looks` | the number of looks the pack defines itself; the rest refer to shared or national looks |
| `photo_check` | the notes in [`../photos/`](../photos/) that checked its colours, if any |
| `sha256` | the pack file's digest, as in `library.lock` |

## At the freeze (library 0.46.1, software 0.260.2)

- **Packs:** 262 in all, with 12,473 look entries, of which 6,514 are the packs' own looks.
  - 128 country packs: 25 medium confidence, 103 low.
  - 134 regional packs: 55 medium, 79 low.
- **Photo checks:**
  - **Country packs:** all 128 have been checked (photos/README.md).
  - **Regional packs:** 22 of the 134 have been checked: China's 7, India's 8, New Zealand's 6 and Greece's South Aegean. The other 112 have not:

| Country | Regional packs | Own looks | Medium confidence | Photo-checked |
|---|---:|---:|---:|---:|
| Australia (`aus-`) | 8 | 71 | 1 | 0 |
| Brazil (`bra-`) | 6 | 36 | 0 | 0 |
| Canada (`can-`) | 6 | 70 | 1 | 0 |
| Switzerland (`che-`) | 7 | 109 | 0 | 0 |
| Germany (`deu-`) | 7 | 93 | 0 | 0 |
| Spain (`esp-`) | 8 | 95 | 0 | 0 |
| France (`fra-`) | 9 | 225 | 9 | 0 |
| United Kingdom (`gbr-`) | 8 | 109 | 0 | 0 |
| Italy (`ita-`) | 14 | 439 | 14 | 0 |
| Japan (`jpn-`) | 8 | 258 | 8 | 0 |
| Luxembourg (`lux-`) | 3 | 25 | 0 | 0 |
| Mexico (`mex-`) | 7 | 223 | 7 | 0 |
| Türkiye (`tur-`) | 9 | 269 | 7 | 0 |
| United States (`usa-`) | 12 | 151 | 0 | 0 |

## Photo checks of the regional packs

The method is the one used for the country packs and for the China and India regional packs ([`../photos/README.md`](../photos/README.md)):

- Wikimedia Commons only;
- at most 40 photos a region, with one request every 5 seconds;
- colours measured in linear light;
- changes made only where the photos clearly differ, a change resting on one photo at half strength.

Each region gets a note and a provenance file in `../photos/`, and the record above is regenerated.

**Proposed order:** countries with a built or validation site first, one country a pull request:

1. Switzerland (Zurich and Basel; Zurich is the site of the v1.0 input-removal experiment)
2. Luxembourg
3. the United States
4. Canada
5. Brazil
6. then the others

**Done since the freeze** (`packs.csv` shows the current state):
- Switzerland (library 0.46.2): all 7 regional packs and the 25 national looks they share (`national/che.json`), 280 photos; notes `../photos/CHE-<REGION>.md` and `../photos/CHE-NATIONAL.md`.
- Luxembourg (library 0.46.3): all 3 regional packs and the national looks they share (`national/lux.json`), 120 photos; notes `../photos/LUX-<REGION>.md` and `../photos/LUX-NATIONAL.md`.
- United States, batch A (library 0.46.4): the 6 eastern and central regional packs (`usa-new-england`, `usa-mid-atlantic`, `usa-southeast`, `usa-florida`, `usa-midwest`, `usa-south-central`) and the national looks they share (`national/usa.json`), 240 photos; notes `../photos/USA-<REGION>.md` and `../photos/USA-NATIONAL.md`.
- United States, batch B (library 0.46.5): the 6 western regional packs (`usa-mountain-west`, `usa-southwest`, `usa-california`, `usa-pacific-northwest`, `usa-alaska`, `usa-hawaii`), 231 photos; notes `../photos/USA-<REGION>.md` and `../photos/USA-NATIONAL-WEST.md`, which finds the national looks agree with the West, so `national/usa.json` is unchanged.

**Limits:**
- Commons favours heritage and tourist buildings.
- Ordinary suburbs, offices and industry are thinly photographed, and are mostly left as they are.
- Lightness is uncertain by about ±10%.
