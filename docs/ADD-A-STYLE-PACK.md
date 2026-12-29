# Add your own building style pack

A **style pack** says what the buildings of one region typically look like: wall and roof materials and colours, windows, doors, porches, balconies, sizes, and landmark looks for churches, castles and the like. The pipeline uses it to give each generated building a plausible look (ADR 0115). This guide is for anyone who wants a pack for their own region, or wants to improve one.

The library already holds regional packs for some countries and country-wide packs for many more (`packages/core/src/three_dgeo_tiles/buildings/library/packs/`). Start from the nearest one.

| Case | What you write | Effort |
|---|---|---|
| **A. Use an existing pack** | A style that names it | Minutes |
| **B. Improve an existing pack** | Changed colours, shares or looks, with sources | An hour to a day |
| **C. A new region in a country that has a pack** | A new pack, copied from the country pack | A day or two |
| **D. A new country** | A survey page and a pack | Several days |

A pack is a **prior**, not a measurement. Every building still gets a generated facade. Where the orthophoto shows a roof's colour, that colour wins over the pack's.

## A. Use an existing pack
Packs are opt-in (ADR 0079). There are two ways to use them.

**Let the build choose:** with `--style auto`, each building takes the pack for the place it stands in. Give the option to both `acquire` and `build`; see [ADD-A-LOCATION.md](ADD-A-LOCATION.md#choose-a-style).

**Name one pack for the whole site.** Copy a style from `styles/` and name the pack in its `building` section:

```json
"building": {
  "pack": {"id": "deu-southwest", "min_confidence": 0.5},
  ...
}
```

Then build with `--style path/to/my-style.json`. The pack id is the file name in `packs/`.

## Before you change anything
- Run `pixi install` once.
- Read the format: `packages/core/src/three_dgeo_tiles/buildings/library/README.md` and ADR 0115 (`docs/decisions/0115-building-style-packs.md`).
- `pack.schema.json`, in the same folder, lists every field and its allowed values. Editors that read JSON Schema will check your file as you type.

## B. Improve an existing pack
1. Edit `packs/<pack_id>.json`. Common changes:
   - **colours:** each look's `wall.palette`, `roof.fallback_palette` and `door.palette`. Each is a list of `{"colour": "#rrggbb", "weight": w}`, with weights summing to 1;
   - **shares:** a look's `weight` within its class;
   - **new looks**, up to 7 per class.
2. Bump the pack's `version`: patch for colour fixes, minor for new or removed looks.
3. Record what you based the change on in the pack's `evidence.note`, and add any new source to the country's survey page (`docs/reference/building-styles/<ISO3>.md` and `tables/<ISO3>-sources.csv`).
4. Follow **Checks** below.

## C. A new region
1. **Define the region** by ISO 3166-2 subdivision codes, for example `FR-IDF` for Île-de-France. Add a row to `docs/reference/building-styles/tables/<ISO3>-regions.csv`:
   - `region_id`: `<iso3>-<name>`, lower case;
   - `units`: the codes, separated by `;`;
   - `distinct_because`: what sets the region apart, in one sentence;
   - `source_ids`: the sources behind it.
2. **Describe its buildings:** one row for each building class in `<ISO3>-classes.csv`, in the same folder. Then bring the joined tables (`regions.csv`, `classes.csv` and `sources.csv`) up to date:
   ```bash
   pixi run python scripts/catalogue/building_styles_join.py
   ```
   It reports any row that is missing or wrong.
3. **Copy the country pack** (`<iso3>-country.json`) to `packs/<region_id>.json`. If the country has only regional packs, copy the nearest of those. Set `id`, `region`, `name` and `description`. **Give every look you copied a new id,** such as `fra-bre-…` for Brittany. The tests only check that ids are unique within a pack, but a building records its look by id, so a look that differs from the original should have its own.
4. **Change what differs** from the country: usually the wall and roof materials and colours of houses, the share of each look, and the `no_lidar` storeys and roof forms.
   - **Steep, deep roofs:** template roofs on buildings without LiDAR rise at most 6 m above the eaves before their pitch is lowered. Where your region's deep buildings really keep steep roofs, such as Black Forest farmhouses, set `no_lidar.<class>.max_ridge_rise_m` (2–25 m) and say why in `evidence.note`.
   - **Eaves:** give every look `roof.eaves_m`, the overhang in metres: 0 for flat roofs, about 1.2–1.4 m for Alpine chalets.
   - **Roof forms in `no_lidar`** can only be flat, shed, gable or hip. For a half-hipped look, use `hip` there.
5. **Keep the eight classes:**
   - `detached_house`, `attached_house`, `apartment_block`;
   - `shop_office_lowrise`, `commercial_midrise`, `tower`;
   - `industrial_shed`, `farm_building`.

   Each class needs five to seven looks, and towers three to seven. At least one look for a detached house needs a `plan` other than `rect`. The tests check both. Buildings that are the same everywhere, such as curtain-wall towers and steel sheds, can take a shared look: `{"use": "intl-steel-portal-shed", "weight": 0.3}` (see `shared.json`).
   In `no_lidar`, also keep the entry for `outbuilding`.
6. Add every look to `catalogue/<region_id>.json`: a sentence per look and what stands behind it. The file must list exactly the looks the pack defines itself, without those it takes with `use`.
7. Regenerate `geography.json`, which says where each pack applies: `pixi run python scripts/catalogue/building_geography.py`. The tests fail if two packs claim the same subdivision. A pack that follows climate and not boundaries goes in `NOT_AUTO` in that script, and England's regions use GSS codes (`REGIONS`).

## D. A new country
Write the survey page first: `docs/reference/building-styles/<ISO3>.md` and its tables (`<ISO3>-regions.csv`, `<ISO3>-classes.csv`, `<ISO3>-sources.csv`). The folder's `README.md` gives the method, and any existing country shows the form. Then write `<iso3>-country.json` as in C. If the country isn't in `ALPHA2` in `scripts/catalogue/building_geography.py`, add it there first, or the script stops with a `KeyError`.

## Landmark looks
A pack may give churches, castles, mosques and other landmarks their own look by OpenStreetMap tag, in `landmark_looks` (ADR 0133). A pack's entry overrides the library's generic one (`landmarks.json`, ADR 0136). For example, the Greece pack's `church-greek` overrides the generic church. Each entry has:
- `id`;
- `match`: OSM keys and the values that match;
- `exclude`, optional, in the same form;
- `look`.

Only the look changes. A building's shape always comes from the LiDAR or the official model.

## Checks
Run these from the repository root:

```bash
L=packages/core/src/three_dgeo_tiles/buildings/library
# 1. bump the library version and say what changed
$EDITOR $L/VERSION $L/CHANGELOG.md
# 2. validate every pack against the schema and the cross-checks, and rewrite the lock
pixi run python -m three_dgeo_tiles.buildings.packs --write-lock
# 3. the pack tests (several minutes)
T=packages/core/tests/unit
pixi run pytest -q -n 4 $T/test_building_packs.py $T/test_building_style_survey.py \
    $T/test_style_packs.py $T/test_landmarks.py $T/test_style_geography.py
```

Step 2 stops with a message naming the pack, look and field if something is wrong, for example a weight sum that isn't 1, an unknown material, or a duplicate look id. Step 3 checks more, such as the number of looks in each class and the survey tables. Write the lock again if you change anything after step 2.

## Look at the result
- **Palette sheet:** every colour of every look, one row per look:
  ```bash
  pixi run python scripts/catalogue/building_palettes.py --pack <pack_id> --out /tmp/sheets
  ```
- **Building gallery:** each look drawn as its typical building (`docs/catalogue/building-gallery.md`).
- **A real build:** build a small AOI in your region with your style (`docs/ADD-A-LOCATION.md`) and open it in the viewer. Pictures from the real viewer are the ones that count.

## Sources and licence
- **Licence:** packs are published under CC BY 4.0 ("3DGeo-Tiles building style library"; `LICENCE.md` in the library), and so are changes merged into them.
- **Never copy** text, tables or images from a source into a pack. Write what you learned in your own words and cite the source.
- **Photographs:** if you read colours from photographs, record each one (title, link, licence, author) in a CSV under `docs/reference/building-styles/photos/`, and never commit the images. Wikimedia Commons is a good source of openly licensed street photographs.
- **No single buildings:** a look describes a type of building, never one named building (`docs/reference/landmark-policy.md`).
- Say in `evidence` which values are measured, which come from statistics and which are your judgement.

## Send it as a pull request
1. Fork the repository and make a branch.
2. Commit the pack, its catalogue file, `geography.json`, the library `VERSION`, `CHANGELOG.md` and `library.lock`, and the survey page and tables, including the joined ones.
3. Open a pull request with:
   - which region and why;
   - what changed;
   - your sources;
   - the palette sheet, attached as an image;
   - a picture from a build, if you have one.
4. CI runs the checks above. A maintainer reviews the looks before merging.
