# ADR 0136: generic landmark looks for the whole library

- **Status:** proposed. The owner asked for it on the agent hub (#41, 11:44 UTC 27 December 2026): "how are we places for a generic historical "castle" look, that could be used elsewhere? … To keep things simple, I'd propose a generic look for these types rather than by county or region."
- **Date:** 27 December 2026
- **Related:** ADR 0115 (building style packs), ADR 0131 (OpenStreetMap source), ADR 0133 (landmark looks by OpenStreetMap tag)

## Context
ADR 0133 lets a style pack give a building a look by its OpenStreetMap tags. The entries live in the pack: only `gbr-northern-england` has one, the red-sandstone castle for Carlisle. A castle in any other region gets an ordinary class look. Copying the entry into every pack would mean 214 copies of one look, and pack entries cannot reuse a shared look with `use`.

The owner wants one generic look per type of building, the same in every country, and asked which other kinds of building the styles miss. The eight classes every pack has (detached house, attached house, apartment block, low-rise shop or office, mid-rise commercial, tower, industrial shed, farm building) draw a church, a stadium or a glasshouse as the nearest class.

The workstream I agent proposed this file and writes its looks. The loader, schema and stage hook are the Phase 2 agent's, as in ADR 0133.

## Decision
- **Library file:** `buildings/library/landmarks.json`, checked by `landmarks.schema.json`:
  - `format` (1), `version`, and `looks`, a list of 1 to 32 entries.
  - Each entry has the same form as a pack's `landmark_looks` entry: `id`, `match`, optional `exclude`, and `look`. The schema reuses `pack.schema.json`'s `$defs` (`tag_match`, `look`, `parapet`) by `$ref` rather than copying them.
  - Each look is checked with the same rules as pack looks, against `materials.json`.
  - The file is in `LOCKED_GLOBS`, so `library.lock` covers it.
- **Order:** a footprint tries its pack's own `landmark_looks` first, then the generic list. The first match wins. A regional entry therefore replaces the generic one where a region has its own, as Carlisle's red sandstone does.
- **Only with a pack:** the generic list applies only when a style pack is chosen (`--style`). A build without a pack is unchanged, and so is the default output. The OSM tag lookup runs when the pack or the generic file has entries.
- **Record:** a matched building records `look_by = "landmark"`, `landmark_index`, `landmark_id`, and `landmark_source`, which is `"pack"` or `"generic"`. The index counts within its source.
- **Fingerprint:** the generic file's content hash joins the buildings fingerprint for builds that use a pack. Editing a generic look rebuilds those builds only.
- **What changes:** as in ADR 0133, only the look changes: palette, materials and the optional parapet. The geometry measured from LiDAR is never changed. A church keeps the height and roof the LiDAR measured. The look gives it stone and slate, not a spire.
- **One look per entry:** a generic entry gives one look, with no regional colour variation. That is the owner's "generic look for these types". Colours come from published sources and a Commons photo check under `refs/PHOTO.md`, recorded in the entry's evidence, as for packs.

### First entries
Matched on tags the OSM source keeps today (`building`, `historic`, `castle_type`, `ruins`):

| id | match | exclude |
|---|---|---|
| `castle` | `historic=castle`, `building=castle` | `ruins=yes`; `castle_type` in motte, earthworks, ringwork, stately, manor, palace |
| `church` | `building` in church, chapel, cathedral | `ruins=yes` |
| `mosque` | `building=mosque` | `ruins=yes` |
| `temple` | `building` in temple, shrine | `ruins=yes` |
| `stadium` | `building` in stadium, grandstand | |
| `glasshouse` | `building` in greenhouse, glasshouse | |
| `silo` | `building` in silo, storage_tank | |
| `hangar` | `building=hangar` | |

The castle look is masonry in greys and buffs with few windows and the ADR 0133 crenellated parapet. The parapet is drawn once the workstream H renderer lands, and until then it is recorded only.

### Later entries
- **Railway stations:** `building=train_station`, on the tags kept today.
- **Lighthouses, water towers, windmills:** these need `man_made` selected and kept by the OSM source. That is the workstream H agent's change, recorded in its own ADR. Their entries follow it.
- **The cap:** 32 entries cover one look for each of a few dozen types.

## Scope
- **Land use is not here.** Golf courses (`leisure=golf_course`), sports pitches, cemeteries, allotments and marinas are ground cover, not buildings. They belong with the ground materials (workstream H, `terrain/ground.py`), not with landmark looks. A golf clubhouse gets its class look, or a generic one if its tags match.
- **No models of single buildings:** entries name types, never one building, following the landmark policy (`docs/reference/landmark-policy.md`).

## Consequences
- **No change without the OSM source:** until a lock has the OSM tags source (ADR 0131, PR #234), no footprint has tags and nothing matches. The matching is unit-tested on synthetic tags.
- **Default output unchanged:** a build without a pack never reads the file, and the default output is unchanged. This is not an output contract change (plan §5.4 to §5.6).
- **Order of work:** the Phase 2 agent's loader and schema come first. The workstream I agent's looks and tests follow on that branch.
- **Testing:** a test lists the shipped generic entries, as `SHIPPED_LANDMARKS` does for packs.
