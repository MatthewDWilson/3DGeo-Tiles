# ADR 0136: generic landmark looks for the whole library

- **Status:** proposed. The owner asked for it on the agent hub (#41, 11:44 UTC 27 December 2026): "how are we places for a generic historical "castle" look, that could be used elsewhere? … To keep things simple, I'd propose a generic look for these types rather than by county or region."
- **Date:** 27 December 2026
- **Related:** ADR 0115 (building style packs), ADR 0131 (OpenStreetMap source), ADR 0133 (landmark looks by OpenStreetMap tag)

## Context
ADR 0133 lets a style pack give a building a look by its OpenStreetMap tags. The entries live in the pack: only `gbr-northern-england` has one, the red-sandstone castle for Carlisle. A castle in any other region gets an ordinary class look. Copying the entry into every pack would mean a copy in each of the 214 packs, and pack entries cannot reuse a shared look with `use`.

The owner wants one generic look per type of building, the same in every country, and asked which other kinds of building the styles miss. The eight classes every pack has (detached house, attached house, apartment block, low-rise shop or office, mid-rise commercial, tower, industrial shed, farm building) draw a church, a stadium or a glasshouse as the nearest class.

The workstream I agent proposed this file and writes its looks. The loader, schema and stage hook are the Phase 2 agent's, as in ADR 0133.

## Decision
- **Library file:** `buildings/library/landmarks.json` (`packs.LANDMARKS_FILE`), read by `packs.load_landmarks()` and checked by `landmarks.schema.json`:
  - `format` (1), `version`, and `looks`, a list of 1 to 32 entries.
  - Each entry has the same form as a pack's `landmark_looks` entry: `id`, `match`, optional `exclude`, and `look`. The schema's `looks.items` is a `$ref` to `pack.schema.json#/properties/landmark_looks/items`, resolved through a registry of sibling schemas, so nothing is copied.
  - Each look is checked with the same rules as pack looks, against `materials.json`.
  - The file is in `LOCKED_GLOBS`, so `library.lock` covers it.
  - A loaded pack carries the list as `pack["generic_landmarks"]`.
- **Order:** a footprint tries its pack's own `landmark_looks` first, then the generic list. The first match wins. `Style.pack_landmark()` returns `(source, index, entry)`. A regional entry therefore replaces the generic one where a region has its own, as Carlisle's red sandstone does.
- **Only with a pack:** the generic list applies only when a style pack is chosen (`--style`). A build without a pack is unchanged, and so is the default output. The OSM tag lookup runs when the pack or the generic file has entries (`Style.pack_has_landmarks()`).
- **Record:** a matched building records `look_by = "landmark"`, `landmark_index`, `landmark_id`, and `landmark_source`, which is `"pack"` or `"generic"`. The index is counted within its source, so a generic match's `landmark_index` 0 is the generic list's first entry.
- **Fingerprint:** the generic file's content joins every pack's `pack_sha256`, which is in the buildings fingerprint. Editing a generic look rebuilds builds that use a pack, and only those. Adding or changing the file changes every pack's hash in `library.lock`, so it comes with a library version bump.
- **What changes:** as in ADR 0133, only the look changes: palette, materials and the optional parapet. The geometry measured from LiDAR is never changed. A church keeps the height and roof the LiDAR measured. The look gives it stone and slate, not a spire.
- **One look per entry:** a generic entry gives one look, with no regional colour variation. That is the owner's "generic look for these types". Colours come from published sources and a Commons photo check under `refs/PHOTO.md`, recorded in the entry's evidence, as for packs.

### First entries
Matched on tags the OSM source keeps today (`building`, `historic`, `castle_type`, `ruins`):

| id | match | exclude |
|---|---|---|
| `castle` | `historic` castle or city_gate, `building=castle` | `ruins=yes`; `castle_type` in motte, earthworks, ringwork, stately, manor, palace, chateau, mansion, shiro |
| `church` | `building` in church, chapel, cathedral | `ruins=yes` |
| `mosque` | `building=mosque` | `ruins=yes` |
| `temple` | `building` in temple, shrine | `ruins=yes` |
| `stadium` | `building` in stadium, grandstand | |
| `glasshouse` | `building` in greenhouse, glasshouse | |
| `silo` | `building` in silo, storage_tank | |
| `hangar` | `building=hangar` | |

Fortified gates (`historic=city_gate`) take the castle look too: Carlisle Castle's two gatehouses are tagged so, and a medieval town gate is the same masonry. The GBR pack's own castle entry matches them as well. The castle look is masonry in greys and buffs with few windows and the ADR 0133 crenellated parapet. The parapet is drawn once the workstream H renderer lands, and until then it is recorded only.

**How common they are** (counted on the public QLever copy of OpenStreetMap, a weekly snapshot, 27 December 2026; research, not a build input):
- `building=` values: greenhouse 864,759; church 444,070; chapel 124,312; mosque 111,054; storage_tank 109,682; hangar 97,960; silo 70,193; temple 34,273; grandstand 29,684; stadium 12,699; shrine 6,940; castle 4,008; cathedral 3,467.
- `historic=castle`: about 55,000 objects, of which about 45% carry no `building` tag. Those are mostly enclosures, which ADR 0133's inheritance rule covers. About 16,000 are country houses (`castle_type` stately, manor, palace), which are excluded.
- `castle_type=shiro` (Japanese castles, about 115) is excluded too: white plaster under tile is not the grey masonry look.
- `man_made=` values far outnumber the matching `building=` values: storage_tank 908,190; silo 378,354; water_tower 171,016; lighthouse 15,507; windmill 12,638. The silo entry and the later lighthouse, water tower and windmill entries therefore wait for `man_made` in the OSM source.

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

## Amendment, 28 December 2026: more generic looks, and regional looks in country packs
The owner, on the agent hub (#41, 16:40 UTC 27 December 2026): "I would include the Japanese castles, chateau and mansions … Yes, please split the temples and mosque roofs." On Greek churches: "if we add it to the Greece country pack, it would override the generic when used, correct?" Yes: a pack's own entry comes first.
- **New generic entries:**
  - `japanese-castle` (`castle_type=shiro`): white plaster and black boarding over a stone base, grey tile roofs in tiers.
  - `country-house` (`castle_type` chateau or mansion): pale stone, render and brick under slate or plain tile, often mansard.

  The `castle` entry keeps excluding these types, so they reach their own looks. Stately homes, manors and palaces stay excluded and take their class look.
- **Splits through country packs:** where a type's look depends on the region, the country and regional packs carry their own entry, which wins over the generic one. The generic entry stays as the fallback everywhere else.

| entry | packs |
|---|---|
| `temple-east-asia` | China (country and six regions), Japan, Korea, Taiwan, Viet Nam |
| `temple-theravada` | Thailand, Myanmar, Laos, Cambodia, Sri Lanka |
| `temple-south-asia` | India (country and seven regions), Nepal |
| `temple-himalayan` | `chn-tibet`, `ind-himalaya` |
| `mosque-ottoman` | Türkiye, Bosnia and Herzegovina, Albania, North Macedonia, Bulgaria |
| `mosque-tajug` | Indonesia, Malaysia |
| `mosque-sahel` | Mali, Burkina Faso |
| `church-greek` | Greece |

- **Colours:** the temple and mosque entries use the Commons readings of the generic photo check for their region (`docs/reference/building-styles/photos/LM-TEMPLE.md`, `LM-MOSQUE.md`). `temple-himalayan`, `japanese-castle`, `country-house` and `church-greek` are judgement.
- **Shapes:** domes, towers, gopurams and spikes come from the LiDAR shape or not at all. The looks give colours and materials only, as before.

