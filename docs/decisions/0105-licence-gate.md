# ADR 0105: The licence gate for restricted sources

- **Status:** accepted. The mechanism follows the owner's decision on hub #22 (2026-12-21); the output-contract fields were approved as P2-27 (Decisions batch 2, #23, 2026-12-21 21:59 UTC).
- **Date:** 2026-12-22
- **Context:** the owner, verbatim: "use GUTI only as a finding aid, but build the general mechanism for users to add NC data in themselves, with GUTI as an optional add in. We need to make it clear to users the change in output license - I would suggest asking for a confirmation on the command line or similar." Every source in the registry today is CC BY, CC0, ODbL, public domain or government open-data terms. None restricts the output.

## Decision

### 1. What counts as restricted (`three_dgeo_tiles/licences.py`)

- **Non-commercial, share-alike or no-derivatives terms.**
- **Creative Commons ids** are read from the id, so `CC-BY-NC-4.0`, `CC BY-NC-SA 4.0` and `CC-BY-ND-4.0` need nothing else.
- **ODbL** (OpenStreetMap, Overture) is share-alike for the database, not for produced works, and stays allowed.
- **Free-text licences** count as unrestricted unless the source declares what they restrict:
  - `licence_terms: {non_commercial, share_alike, no_derivatives}` on a source descriptor, copied into the lock only where declared, so existing locks are byte-identical;
  - or on a user file's config (`vegetation.species_areas.licence_terms`).

### 2. The gate

- **When it runs:** before the pipeline, over every lock entry and every user file the config names (species areas, ADR 0104).
- **Refusal:** a restricted licence the user hasn't accepted stops the build, before any stage runs. The message names the sources, the licence, what it restricts, and the option to accept it.
- **How a user accepts:**
  - **CLI:** `3dgeo-tiles build ... --accept-licence CC-BY-NC-4.0` (repeatable). On a terminal without the option, the build prints the notice and asks the user to type the licence id; Enter refuses (exit 2).
  - **Service:** `accept_licences: ["CC-BY-NC-4.0"]` in the build request. A missing one fails the job with the same message.
- **Matching:** ids are compared case-insensitively, with spaces and underscores as hyphens.

### 3. The marking (output contract, plan §5.6; approved as P2-27)

An accepted restriction puts `output_licence` into the tiles config, so the product's fingerprint changes. The marking is:

```json
{"restricted": true, "licences": ["CC-BY-NC-4.0"], "reasons": ["non-commercial"],
 "sources": ["user.species_areas.x"], "notice": "This product uses ... you may not use or share it on other terms."}
```

It appears in:
- `attribution.json` and `manifest.json` (`output_licence`);
- an "Output licence" section at the top of `ATTRIBUTION.md`;
- the QA report;
- the viewer's attribution panel, as a highlighted first line;
- the service's build result (`output_licence`).

Products with no restricted source are unchanged.

### 4. A QA backstop

QA lists the restricted sources in the product's lock and user files. Any that the marking doesn't name is a blocker, so a product built around the gate is not published.

### 5. GUTI (P2-28)

> **Amended 30 December 2026: the GUTI add-in is removed.** The owner, hub #65, 04:19Z: "Yes, remove it as recommended". The open species priors (ADR 0113) do the same job from the openly licensed inventories that GUTI's source lists led us to, so `scripts/guti_species_areas.py` and `vegetation/guti.py` and their test are gone. GUTI is now cited as a paper only: its source lists helped find the city inventories, and gave the 480 city names behind the GBIF, OSM and TreeGOER layers of `docs/reference/species-priors/` (coordinates from Natural Earth and GeoNames). No GUTI species records, counts or coordinates are used. The general mechanism of this ADR, a user's own non-commercial file accepted at the gate, is unchanged. The text below records the add-in as it was.

- **The data:** GUTI v1.0 (Ossola et al. 2020, *Global Ecology and Biogeography*, doi:10.1111/geb.13169; figshare doi:10.6084/m9.figshare.12062634.v1) is one spreadsheet of tree species recorded per city (473 cities, 4,734 species). It gives presence, not proportions.
- **Its licence:** CC BY-NC 4.0, which the owner confirmed in the Wiley published version (hub #22, 2026-12-21). The figshare record's licence field is empty (API checked 2026-12-22), so the add-in states the licence itself and cites the paper.
- **The add-in** (`scripts/guti_species_areas.py`, `vegetation/guti.py`): it writes a species-area file covering the AOI from the nearest GUTI city's list (within 50 km, or a city named with `--city`).
  - **Weights:** each species is weighted by the number of GUTI cities it is recorded in, a proxy for how commonly it is planted. GUTI gives presence, not counts.
  - **Species kept:** only those the taxa table knows; the rest are listed.
  - **Reading the file:** it uses the standard library (no new dependency) and checks the file's md5 against figshare's.
  - **The config:** it prints the snippet, with `CC-BY-NC-4.0` and the citation, so the gate asks the user to accept the licence.
  - **Availability:** off by default, never in a registered profile, and the user downloads GUTI.
  - **Tried 2026-12-22:** Christchurch is 1.6 km from its GUTI city, and 415 of its 420 species resolve. Porirua is refused: the nearest GUTI city, Christchurch, is 322 km away. Without acceptance, the Christchurch build stops before any stage with exit 2. Typing the licence id on a terminal accepts it, and Enter refuses.

## Consequences

- A user can bring any restricted data in (as a source or a user file) and cannot publish it unknowingly. The licence is on the product wherever a reader looks.
- Builds of the existing registry are unchanged: same fingerprints, and no prompt.
