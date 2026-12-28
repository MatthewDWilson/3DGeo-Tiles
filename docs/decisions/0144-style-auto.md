# ADR 0144: `--style auto`, a building style pack per building by where it stands

- **Status:** proposed (Phase 2, P2-57; the owner's go for the Basel test, hub #41, 27 December 2026)
- **Date:** 28 December 2026

## Context

Styles are opt-in, and a build names one pack or none (ADR 0115). The owner asked (hub
#41, 27 December 2026) for the local building style to be chosen automatically, including
for an area that crosses a border:

> Default: OSM; where OSM is excluded: Natural Earth.

The style library now says where each pack applies (`geography.json`, workstream I, #262),
and the features stage can give the country, subdivision and region codes of each part of
the area from OpenStreetMap (ADR 0142, #261).

## Decision

1. **Two style names.** `--style auto` and `--style auto-naturalearth`, accepted by the
   CLI (`build` and `acquire`) and by the build API, are the default profile with
   `building.pack = {"id": "auto", "boundaries": "osm" | "naturalearth"}`. The style's id
   is the name, so the product's `style_profile` says `auto@<version>`. The schema
   allows `boundaries` only with id `auto`. (ADR 0142 wrote `--boundaries naturalearth`;
   a second style name does the same job without a new option.)
2. **The boundary source is added at acquire.** `acquire --style auto` adds
   `osm.boundaries` (ADR 0142) to the profile's sources, and `--style auto-naturalearth`
   adds `naturalearth.admin1_10m`; the API does the same from the request's style. No
   shipped profile lists either. Without the source in the lock, an auto build stops
   with a message saying how to add it.
3. **Natural Earth admin-1, 1:10m, version 5.1.1.** A new public-domain source on the
   `http_file` adapter (one 14.9 MB zip, replaced in place by the publisher, so the
   cached file and its sha256 are the replay record), role `admin_boundaries`, credited
   on the buildings layer. The stage reads only the areas that meet the AOI and its halo
   and clips them to that box. `iso_a2` gives the country (from the subdivision code
   where Natural Earth gives `-1`), `iso_3166_2` the subdivision. Its borders are
   generalised, good to a few hundred metres.
4. **Per building.** The building's representative point is looked up in the pieces
   (first piece holding it wins). Its codes choose the pack in this order:
   1. GSS code (England's counties, unitary authorities and districts);
   2. ISO 3166-2 subdivision;
   3. the local ISO 3166-2 code (a French department, an Italian province);
   4. the country's pack;
   5. none: no pack. The building keeps the style's own generic appearance, as without
      a pack, and records `pack_by: generic` with no `pack` or `look`. A landmark there
      gets no landmark look either, since those come from a pack.

   A pack with `auto: false` in `geography.json` is never chosen. Two packs claiming the
   same code is an error in the library.
5. **Every kind of building.** Roofer, official 3D (ADR 0076) and unobserved buildings
   (ADR 0115 step 3 templates) all draw with their own pack, and so do landmark looks
   (ADR 0133). Each records `pack`, `pack_by` (`gss`, `subdivision`, `local`, `country`,
   `generic` or `none`) and the codes it matched in `style_choices`. Road and door
   settings stay those of the default profile.
6. **Fingerprint.** Under auto, the buildings stage fingerprints the whole pack library
   (`library.lock`, which holds `geography.json`) and the boundary choice, since any pack
   may be chosen. Builds that name one pack are unchanged.

## Basel test site

`aois/basel-tripoint.geojson`, about 2.5 km² where Basel-Stadt, Weil am Rhein
(Baden-Württemberg) and Huningue (Haut-Rhin) meet, on global sources only: region
`ch-utm32` (WGS 84 / UTM 32N, EGM2008), modelled terrain from GLO-30 and Meta/WRI canopy
height (ADR 0097), Sentinel-2 32TLT of 30 May 2025, Overture. Profile
`ch-basel-tripoint`.

Expected choice from the library (0.36.0) and the codes checked live in ADR 0142:
CH-BS → `che-mittelland`, DE-BW → `deu-southwest`, FR-68 (no pack) → FR → `fra-country`.

**Built 28 December 2026** (`acquire --style auto`, then `build --style auto`; OSM
boundaries as at 2026-12-27T23:49Z, 3 cells): 2,013 buildings, every one with its pack.

| Pack | Chosen by | Buildings |
|---|---|---|
| `fra-country` | country (FR-68 has no pack) | 1,142 |
| `deu-southwest` | subdivision DE-BW | 615 |
| `che-mittelland` | subdivision CH-BS | 256 |

The modelled surface (GLO-30 and canopy height) does not show buildings, so with the
default `unobserved: drop` 1,546 of the footprints were left out. The profile sets
`unobserved: {mode: procedural}`, and 1,115 of them became their pack's typical building
(ADR 0115 step 3, LoD2), the rest blocks. One fault seen: a 1,666 m² shop footprint in
Weil took the pack's 38° gable over its whole depth (about 40 m), a roof far taller than
its walls. Limiting pitched templates by depth is a follow-up, not part of this ADR.

## Consequences

- An auto product mixes packs. Each building says which one it used.
- A building outside every piece (a cell left out under ADR 0142's limit) has no pack.
  It keeps the style's generic appearance and records `pack_by: generic` (clarified
  29 December 2026: "the generic looks" meant the style's own appearance, not the shared
  `intl-*` looks of `shared.json`, which packs reference).
- With Natural Earth, a building within a few hundred metres of a border can take the
  neighbour's pack.
