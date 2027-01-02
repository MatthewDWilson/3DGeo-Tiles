# ADR 0133: landmark looks by OpenStreetMap tag

- **Status:** accepted (owner on the agent hub, #24, 02:03 UTC 27 December 2026: "Go with A and B for now")
- **Date:** 27 December 2026
- **Related:** ADR 0115 (building style packs), ADR 0131 (OpenStreetMap source), `docs/reference/landmark-policy.md` (Carlisle Castle row)

## Context
The owner chose how to draw Carlisle Castle for the planned Carlisle test site:
- **A:** plain LoD2 reconstructed from the Environment Agency LiDAR;
- **B:** an opt-in, generic "fortified masonry" look with battlements, from the country pack.

A pack chooses a building's look by its class list and a weighted draw (ADR 0115). Nothing could give one building a look by what it is. The workstream I agent proposed the pack format, and the workstream H agent proposed the parapet rendering and the OSM areas fetch. This ADR records the schema and the matching, which are the Phase 2 agent's.

## Decision
- **Pack block:** a pack may list `landmark_looks` (1–8 entries). Each entry is:
  - `id`;
  - `match`, which maps an OSM tag key to the values that match;
  - `exclude`, optional, in the same form;
  - `look`, a normal pack look. Its `weight` is unused.
- **Matching:**
  - An entry matches when any `match` key has one of its listed values, and no `exclude` key does. The first matching entry wins.
  - It is checked before the class list and with no random draw: the `pack-look` stream is not used.
  - It applies whatever the building's class list, so a building whose class has no list still gets the look, and it applies to template buildings too (ADR 0115 step 3).
  - The look's colours are drawn as for any look, from the `pack-wall`, `pack-door` and `pack-roof` streams.
- **What changes:** only the look: palette, materials and the optional parapet. The geometry measured from LiDAR is never changed.
- **Record:** a matched building records `style_choices.look_by = "landmark"`, `landmark_index` and `landmark_id`, plus `parapet` when the look has one. The pack's content hash is already in the buildings fingerprint (ADR 0115 section 6), so adding or changing an entry rebuilds the stage.
- **Parapet** (a new optional look field; the facade rendering is workstream H's, in its own ADR):
  - `form`: `crenellated` only, for now;
  - `height_m` 0.5–3.0 (default 1.2) and `thickness_m` 0.2–2.0 (default 0.4);
  - `merlon_m` and `gap_m` 0.3–5.0 (defaults 1.5 and 0.8). These are targets fitted to each edge, so every edge gets whole merlons.
  - `max_roof_slope_deg` 0–20 (default 10): only the outer edges of roof parts this flat or flatter get it. An edge too short for one merlon and one gap gets a plain upstand. Party and inner walls get none.
  - **Triangle cap:** at most 4,000 extra triangles per building, about 330 merlons. The workstream H agent's estimate is about 12 triangles a merlon, roughly 1,100 for a keep with 200 m of wall top. Beyond the cap, the renderer draws plain upstands.
  - The colour comes from the wall palette, with no new material. With the field absent, nothing is drawn.
- **Where the tags come from:** the features stage's optional output `osm_areas`, a GeoParquet table with these columns:
  - `osm_type` (`w` or `r`);
  - `osm_id`;
  - `tags`, a JSON object;
  - the outline `geometry`.

  It holds OSM ways and multipolygons with `building`, `historic`, `barrier` or `castle_type` tags, from the OSM source (ADR 0131, extended by the workstream H agent, with the pinned date and ODbL credit as for roads). A footprint takes the tags:
  - first, of the area its sources name: an Overture footprint drawn from OSM names its way or relation as `w<id>@<version>`;
  - failing that, of the smallest area containing its representative point. Lines, such as city walls, never count as areas.

  Without the table, or when the pack lists no entries, nothing is looked up and nothing changes.
- **Ruins and stately homes:** `historic=castle` also tags ruins, earthworks and country houses, so entries use `exclude`. The GBR fortified-masonry entry is to exclude `ruins=yes` and `castle_type` in {motte, earthworks, ringwork, stately, manor, palace}. A mound has no building footprint in any case.

## Consequences
- No shipped pack lists `landmark_looks` yet (a test checks this), so every product is unchanged. The workstream I agent writes the GBR entry once this is merged.
- **Tags:** until the OSM areas table exists, no footprint has tags. The matching is unit-tested on synthetic areas.
- **City walls:** they are usually OSM lines, not footprints, so they get no look here. A crenellated wall profile in `barriers/` would be a later step, sharing one merlon helper with the parapet.
- **Generality:** the look is generic: fortified masonry for any castle the tags name, never a model of one building. This follows the owner's preference.

## Amendment (28 December 2026): landmark keys from the enclosure
- **Problem:** at Carlisle, the castle is mapped as its curtain-wall ring (`historic=castle`, `castle_type=defensive`, no `building`). The keep, the gatehouses and the barracks are `building=yes` ways of their own. Each footprint names its own way, so it took only `building=yes`, and none got the castle look. The workstream I agent found this after the OSM tags source merged (#234).
- **Rule:** a footprint matched by its own OSM way, whose `building` is generic (`yes`, or none), also takes the keys `historic`, `castle_type` and `ruins` that it lacks from the smallest other area containing it that has any of them.
  - Its own tags win, and `building` is never inherited.
  - A building of a named kind (`house`, `church` and so on) keeps only its own tags.
  - A building inside a ruined castle inherits `ruins=yes`, so the castle entry's `exclude` still drops it.
- **Unchanged:** this applies only to builds with a style pack, like every landmark look.
