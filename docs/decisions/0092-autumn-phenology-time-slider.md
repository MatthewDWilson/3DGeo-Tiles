# ADR 0092: Autumn phenology and the seasons time slider

- **Status:** accepted. The output contract addition was approved in Decisions batch 2, P2-19 (the owner on #23, 2026-12-20 21:32 UTC, option A). It started as a spike: the owner approved the approach on hub #9 (2026-12-20 13:40 UTC: one tileset, leaves as a separate primitive, a per-instance phase, a CustomShader driven by the Cesium clock; fallback: separate seasonal tilesets), and the sites and rule on hub #24 (2026-12-20 15:26 UTC).
- **Date:** 2026-12-21
- **Context:** ADR 0081 (`tree.season`), ADR 0086/0088 (instanced detail trees), ADR 0091 (species, leaf habit), 0.30.0 (a tree's model is the same in every season).

## Context

The owner asked for an autumn view and a time slider. Seasons in the products are a single drawn state today (`tree.season`: leaf-on or leaf-off, from the imagery's capture date). The owner's requirements:
- Timing by location, with many northern sites.
- A test that northern and southern sites peak in opposite months, and that evergreens never change.
- Per-species autumn colours and timing as data.
- User control in both tile generation and the viewer (override dates or thresholds, or pick a season).
- A design that a future version could drive from current weather (a hook, not built).
- No MODIS: that programme is ending.
- Test sites: Ottawa Rockcliffe (main), Burlington, Vermont (second).

## Decision (proposed)

### 1. The rule: dates from climate normals and latitude

`vegetation/phenology.py` computes a site's dates.
- **Peak colour (Model T, from the M12 scan):** the first day after midsummer on which the climatological daily mean falls to `T* = 10.5 + 0.2 × (45 − |lat|)` °C.
  - Daily values come from twelve monthly means, interpolated linearly between mid-month days.
  - Southern sites are computed on the series shifted by half a year.
  - The refit on ERA5 1991–2020 normals at ten temperate sites gives an RMSE of 6.4 days. It predicts Tempe out of sample.
- **Spring base:** the daily mean rises through 10 °C, plus seven days. This has lower confidence.
- **Regime by the coldest month:** continental, maritime, mild (weak, drawn-out colour) or tropical (no autumn).
- **Overrides:** every parameter can be overridden: the threshold coefficients, the spring temperature, or fixed peak and spring days.
- **Live-weather hook:** a future live view would pass observed temperatures where the normals go (`peak_day` takes any 365-day series).

Predicted against observed peaks:

| Site | Predicted | Observed |
|---|---|---|
| Ottawa (Rockcliffe) | 11 Oct | — |
| Burlington | 14 Oct | ~12 Oct |
| Montréal | 10 Oct | ~12 Oct |
| Toronto | 19 Oct | ~20 Oct |
| New York | 26 Oct | ~1 Nov |
| Washington | 1 Nov | ~28 Oct |
| Berlin | 23 Oct | ~20 Oct |
| London | 4 Nov | ~31 Oct |
| Christchurch | 1 May | ~25 Apr |
| Tempe | 7 Dec | ~10 Dec |

The observed dates are anecdotal (tourism and news pages), as the M12 scan records.

### 2. Normals: twelve cited values per site

- A `vegetation.phenology` block goes in the build config: in practice the source profile's `pipeline:` block, which is deep-merged into the config (ADR 0042), so the normals enter the vegetation fingerprint.
- It holds `monthly_c` (twelve means, °C) and `source` (the citation). Optional overrides: `threshold` (`a`, `b`), `spring_c`, and fixed `peak_day` and `spring_day` (0-based).
- **Without a block:** a latitude-only model (the M12 scan's eastern North America fit: peak 288 − 2.1 (lat − 45), north-equivalent), flagged "low confidence" in the source text and in `vegetation_qa.json`.
- **Source:** ERA5 1991–2020 daily mean 2 m temperature from the Open-Meteo archive API. The licence was checked on 2026-12-21: "API data are offered under Attribution 4.0 International (CC BY 4.0)"; the reanalysis is credited to the Copernicus Climate Change Service. Only the twelve derived numbers are stored, not any grid.
- **Where the plan is silent:** the owner said "per region config". A region profile covers a whole country, so the site's source profile carries the values, and latitude gives the fallback.

### 3. Per-genus profiles as data

- `vegetation/phenology_profiles.json` 1.0.0 is built from the M12 table by `scripts/phenology/build_profiles.py`.
- It holds 32 deciduous profiles (genus or species group), each with:
  - colours from first turning, through peak, to late;
  - day offsets: leaf-out from the spring base; colour start, peak and end of leaf fall from the site's peak.
- Colour words are sourced (NC State Extension Plant Toolbox). The hex colours and the offsets are estimates, marked in the notes.
- A tree's profile comes from its drawn taxon (ADR 0091). Deciduous trees without one use a generic profile; evergreen trees (0.30.0) never change.

### 4. One tileset, the season in the viewer (the spike)

- **Mode:** `tree.season.mode: time_slider` in the style. Trees are drawn in leaf, and deciduousness is drawn as in every other mode (0.30.0), so the models are the same as in a leaf-on build.
- **Leaves:** already a separate primitive in every detail model (ADR 0086). In a seasonal tile each model's leaves and bark are separate nodes sharing the instance transforms, because a CustomShader applies to every primitive. Bark and evergreen trees carry code 0, which the shader leaves alone.
- **The code:** (profile index + 1) × 64 + jitter + 32, with profiles in code order (generic first, then sorted ids) and a per-tree jitter of ±6 days from its own stream (`<feature id>/phenology`), so nothing else about a tree moves.
- **Per-instance phenology:** CesiumJS 1.148 passes only TRANSLATION, ROTATION, SCALE and `_FEATURE_ID_n` instance attributes to shaders; custom instance attributes are dropped (checked in `InstancingPipelineStage.js`). So the profile and a per-tree jitter go in a second feature-ID set, `_FEATURE_ID_1`, labelled `phenology`, with no property table. In a CustomShader it reads as `fsInput.featureIds.phenology` (the label alias, `FeatureIdPipelineStage.js`). **Verified on 2026-12-21** ([spike](../../reference/spikes/phenology-feature-id/README.md)): three instances with values 10, 20 and 30 render in three distinct reds in headless CesiumJS 1.148.1, and the validator reports 0 errors and 0 warnings.
- **Profiles and site dates:** the tileset carries them (`extras.phenology`). The viewer packs them into a texture uniform.
- **Viewer (`viewer/season.js`):** a CustomShader on the root tileset, wrapped in `#ifdef HAS_INSTANCING` so that non-instanced layers are untouched (verified: without the guard a primitive lacking the set fails to compile, because CesiumJS checks metadata use per primitive but not feature-ID use). It does the same sum as `phenology.tree_state`: it colours the leaves (keeping the model's light and shade) and thins them by leaf cover with a hashed discard; bare trees keep their triangles. A Season panel (a day slider, "follow clock") appears only for such products. URL parameters: `season=MM-DD|clock|off`, and `peak=` and `spring=` to override the site's dates.
- **Live hook (built in the viewer; the weather source is not part of this project, see `docs/seasons.md`):** `window.ThreeDGeoSeason.daySource`, a function from the clock's date to a day of year (or `{day, peak, spring}`), can drive the shader from observed weather instead of normals.
- **Build-time control:** the override keys above, and the existing fixed modes (`leaf_on`, `leaf_off`, `imagery`). Baking a date's colours into static tiles is left for later.
- **Fallback, if the shader route fails:** separate seasonal tilesets (one per chosen date).

### 5. Contract

The `phenology` feature-ID set and `extras.phenology` add to the output contract (plan §5.4–5.5) when the option is on. They go to the owner in the decisions batch before the PR merges.

## Steps

1. Phenology core and tests. **Done.**
2. Instancing: leaves and bark apart, `_FEATURE_ID_1`, and the tileset extras. **Done** (unit tests).
3. The viewer's shader and slider. **Done**; a viewer test checks colour at the peak, bare trees in winter, and an unchanged evergreen. Proven on Christchurch: a southern site, so the opposite-hemisphere case is real.
4. Ottawa Rockcliffe: a Canadian region (CRS and CGVD2013 heights [verify]), LiDAR (OGL-Canada), leaf-off orthophoto (OGL-Ontario), the city's tree inventory (OGL-Ottawa) as species points (ADR 0091 step 3).
5. Burlington: a US UTM 18 region. The city's tree layer states no licence, so it is for analysis only (the owner asks the city).
6. Catalogue: seasonal exemplars.

## Consequences

- Dates are climatology, not a particular year: year-to-year variation is about ±1–2 weeks.
- Bare trees in the viewer still cost their leaf triangles; the shader hides them.
- Only instanced detail trees change. Far trees (merged meshes) and the mid-level canopy stay as built.
- Christchurch's coldest month (5.9 °C) falls just under the maritime line (6 °C), so it is treated as continental (full colour). That is a property of the rule, not a tuning.
- The offsets are estimates until checked against observations. A MODIS check could be done once, later, after the tiles exist.


## Amendment (24 December 2026): spring blossom, level 1 (hub #47)

- **Owner's decision:** the owner approved blossom colours as a basic view, with real flower textures for selected species to follow in the library.
- **Data:** a profile may carry `blossom` (`colour`, `start`, `end`, `strength`). Profiles 1.2.0 add it to deciduous profiles (with the m12 agent's source check: cherry split into Yoshino, Kanzan type and cherry plum; magnolia added) and a new evergreen profile, `metrosideros`, which carries blossom only.
- **The blossom base:** the site's spring base, or where there is none (a mild winter), the coldest day of the 31-day smoothed series plus `MILD_BLOOM_LAG` (50). The raw minimum of the interpolated series flips between months where July and August are nearly equal (Northland). A profile with `"anchor": "solstice"` counts from the summer solstice instead (`site.solstice_day`); the pōhutukawa uses it. It is written as `site.bloom_day`, and there is none in the tropics.
- **The sum:** `tree_state` and the viewer's shader do the same sum.
  - **Colour:** the leaf colour is mixed towards the blossom colour by `strength` × a ramp (`BLOOM_RAMP`, 30% of the window at each end).
  - **Cover:** the leaf cover is at least that weight, so a bare crown flowers.
  - **Texture:** the shader's profile texture gains two rows (8 in all).
- **Evergreens that flower:** non-deciduous trees get a phenology code only through an evergreen blossom profile, so cherry laurel does not take the cherry's winter.
- **Compatibility:** products without `bloom_day` show no blossom.
- **Evidence:** `docs/evidence/vegetation-blossom-year.jpg`.
- **Distance and species (owner, hub #47, 24 December 2026, before merge):** "the option A flowering doesn't look right, especially up close. For some large tree species it would be ok for a distant view, but otherwise we would need option B only." So:
  - each blossom has `tint`, either `"distant"` (horse chestnut, black locust, jacaranda, pōhutukawa) or `"none"` (everything else);
  - a distant tint is multiplied by a smoothstep of the eye's distance from `BLOOM_NEAR_M` (300 m) to `BLOOM_FAR_M` (600 m), written to the tileset as `bloom_near_m` and `bloom_far_m` (viewer URL `bloomnear`, `bloomfar`);
  - `tree_state` takes `distance_m` (default: infinity, the far view), and `blossom_weight` gives the flowering share regardless of tint, for flower cards;
  - near trees and `"none"` profiles show flowers only as cards (level 2; it needs a §5.4 change, asked separately).


## Amendment (25 December 2026): flower cards, blossom level 2 (hub #47)

- **Owner's decision:** the owner approved the §5.4 change on hub #47 (13:36 UTC, 24 December): "Yes, please make the change to the contract."
- **What is written:**
  - a model with `"blossom_card": "<kind>"` in `models.json` gets a third node in the near detail tiles: flower cards on the same geometry as its leaves, with material `leaves_<kind>_blossom` and texture `leaf_<kind>_blossom.png`;
  - the card node's codes are the tree's code + `BLOSSOM_FLAG` (2^20), and that model's leaf codes are the code + `CARD_FLAG` (2^21);
  - mid-level twins carry no cards, because the distant tint covers them for large species.
- **Shader:**
  - it strips the larger flag first;
  - a card shows where its jittered hash is below the flowering weight (`blossom_weight`), and the carded leaf hides there, so flowers replace leaves rather than piling on them;
  - cards are never tinted.
- **Card colour:** photo cutouts carry their own shading and render too dark when lit again (the jacaranda came out near black). At load, `card_to_colour` scales the mean of the card's flower pixels, channel by channel, to the profile's sourced blossom colour. Leaf, bud and twig pixels keep the photo's colour; the flower mask is the m12 agent's rule (leaf where green clearly leads and saturation > 0.2; twig where luminance < 0.15).
- **Non-green leaves in a card:** a card may add `"leaf_hue": [lo, hi]` (degrees) in textures.json. Pixels in that band with saturation > 0.25 also count as leaf, for example the bronze young leaves of the Kanzan card ([10, 40]). The key is opt-in per card, because a global band would catch kōwhai gold.
- **Fallback:** a model with a card kind but no photo gets a generated flower texture in the profile's colour.
- **Textures and mapping:** the m12 agent supplies the photo cards and adds `blossom_card` to models in a library batch after this change.
- **Evidence:**
  - the viewer test `test_season_blossom_cards`;
  - a trial with the m12 agent's cherry, pōhutukawa and jacaranda cards on the real models (`docs/evidence/vegetation-flower-cards.jpg`).


## Amendment (25 December 2026): seasonal fruit (plan §5.4, 0.118.0)

- **Owner's decision:** the owner approved this §5.4 change on the agent hub (#47, 23:16 UTC 24 December 2026: "Yes to fruit - these are a key feature of those species"; and 23:40 UTC: "fruit on trunk for these species is important"): fruit on near trees in season, for example jackfruit and durian hanging from the trunk, or sycamore figs in clusters on it.
- **`models.json`:** an entry may add `"fruit": {"part": "fruit_<kind>", "profile": "<id>"}`.
  - The model's part `fruit_<kind>` holds every fruit of one tree, in model coordinates.
  - **Exports:** the m12 agent's fruit exporter writes `parts.fruit_<kind>` in `<name>.json` (`files`: position, normal, uv and index, the same formats and coordinates as branches and leaves; plus `fruit: true`, `kind` and `count`). `load_exported` loads every `fruit_*` part as a part of that name. A model without one loads exactly as before.
  - **Generated models:** a generated model names its part `fruit_<kind>`.
  - **Normalisation:** a fruit part is scaled and shifted with the tree. The base and the height come from the branches and leaves only, so fruit never moves or scales the tree.
  - **Material:** `fruit_<kind>` is opaque and not tinted, with the texture `fruit_<kind>.png`. The material and its generated fallback texture (a mottled solid colour) exist only once a `models.json` entry names that fruit, so other libraries stay byte-identical.
  - **Fallback colours:** the m12 agent's kinds use its estimates: jackfruit `#A8A040`, durian `#7F7A35`, fig `#B8783F`. Other kinds use the window's optional `colour`, else `#7A8B3A`.
  - **Photo textures:** the m12 agent's photo-style textures replace the fallbacks through `textures.json`. A photo for one of its kinds is accepted before any model uses it.
  - The profile must have a fruit window, or the library does not load.
  - The m12 agent adds fruit parts and the key in a library batch. No model has fruit yet.
- **Profiles:** a profile may add `"fruit": {"start": <days>, "end": <days>, "anchor": "base" | "solstice"}`, optionally with `colour`.
  - The window counts like `blossom`: from the site's blossom base (`base`, the default) or from the summer solstice (`solstice`). Start and end lie within a year either way, and the window may run over the year's end. The tree's jitter shifts it.
  - Fruit is on or off, with no ramp. The trees' jitter staggers it.
  - In the tropics there is no blossom base, so only a `solstice` window opens there.
  - `phenology.fruit_on` gives the build-side answer, and the shader does the same sum.
- **What is written:**
  - **The tree's own nodes:** they never carry a fruit part, in any product.
  - **The fruit node:** in a seasonal product, such a model gets one more node in the near detail tiles. It holds only the fruit part, shares the tree's instance transforms, and comes after the leaves, bark and any flower cards.
  - **The fruit node's codes:** `code(fruit profile, the tree's jitter) + FRUIT_FLAG` (2^22). This equals the tree's code plus the flag when the tree's profile is the fruit profile. A tree with no seasons (code 0) writes the flag alone and never shows fruit.
  - **Flags:** the fruit flag is never combined with another flag, so a code stays below 2^22 + 2^12, exact as a float feature ID.
  - **Mid-level twins** never carry fruit.
- **Codes for evergreens:** a tree that is not deciduous gets a code, in this order:
  - an evergreen blossom profile (as before);
  - else the taxon's profile, where it is evergreen and has a fruit window (`fruit_profile_of`);
  - else the fruit profile of the first of its candidate models that has fruit, where that profile is evergreen.

  The leaves of such a tree never change, because the profile has no autumn and no tint. A deciduous fruit profile never codes an evergreen tree, because it would give the tree an autumn.
- **The viewer table:** a profile row carries `fruit` and `code` carries `fruit_flag` only where some profile has a window. Products without fruit are unchanged byte for byte.
- **Shader:**
  - The fruit flag is the largest, so it is stripped first, before the card flag and then the blossom flag.
  - Profile texture row 8 (9 rows in all) holds the window: start and end as days 0-364 (low bytes in red and green; blue bit 0 the start's high bit, bit 1 the end's, bit 2 the solstice anchor; alpha 255 where the profile has a window).
  - A fruit fragment is discarded outside the window, or without a blossom base for the `base` anchor. Inside the window it keeps its own colour.
  - This runs before the shader's early return for sites with no peak, so tropical fruit works.
- **Static products** (no time slider) draw no fruit, as they draw no flower cards. A fixed-date fruit layer would need the date's window at build time, and it is not built.
- **Triangle budget:** `tile_triangles` leaves the fruit out, because it is drawn only in season.
- **Seasons are estimates:** the windows are fixed per profile, set from published fruiting months and anchored to the solstice; the owner accepted them as estimates (hub #47, 01:49 UTC 25 December 2026: "The seasons is a reasonable estimate"). **Future work:** drive the windows (and blossom and dry-season timing) from weather data, as the owner suggested in the same comment; out of scope here.
- **Evidence:**
  - the unit tests in `test_instancing.py` and `test_phenology.py`;
  - the viewer test `test_season_fruit_node`, with a stand-in test fruit (cyan ellipsoids) on a test tree;
  - `docs/evidence/vegetation-fruit-node.jpg`: the same stand-in, plus a format check with the m12 agent's jackfruit test export (loaded by `load_exported`, fruit hanging on the trunk in its window and gone outside it). Neither is species data;
  - fixture builds (plain, instanced, and instanced with the time slider) are byte-identical before and after the change, except for the stage record's code fingerprint.

## Amendment (25 December 2026): flower nodes (plan §5.4)

- **Owner's decision:** the owner approved it on the agent hub (#47, 19:04 UTC 25 December 2026: "Yes go ahead and merge #170 and build the flower nodes as suggested").
- **Why:** flower cards (blossom level 2) put a flower photo on the tree's own leaf cards. Where flowers hang or stand clear of the leaves, such as the 20-60 cm hanging racemes of *Cassia fistula*, the crown then reads as yellow leaves. A flower node draws the flowers as geometry of their own, built like the fruit node.
- **`models.json`:** an entry may add `"flower": {"part": "flower_<kind>", "profile": "<id>"}`. A model may have both `fruit` and `flower`.
  - **Exports:** the m12 agent's exporter writes `parts.flower_<kind>` in `<name>.json` with `flower: true` (`files`: position, normal, uv and index, as for the other parts, in export coordinates). `load_exported` loads every `flower_*` part as a part of that name, after the fruit. A model without one loads exactly as before.
  - **Normalisation:** as for fruit, the base and the height come from the branches and leaves only.
  - **Checks:** the part must start with `flower_`, the profile must exist and have a `blossom` window, and an exported model must have the part, or the library does not load.
  - **Material:** `flower_<kind>`, alpha mask (cutoff 0.5) and double-sided like leaves, not tinted, with the texture `flower_<kind>.png`. The texture is also its emissive texture, at `emissiveFactor` 0.6 (`FLOWER_EMISSIVE`; the owner chose it from renders at 0, 0.35 and 0.6, hub #47, 23:04 UTC): under the scene light the brightest Cassia photo (mean 243, 212, 20) still read golden-ochre, and the owner asked for "very bright yellow" (hub #47, 20:58 UTC 25 Dec). No other material has an emissive term. The generated fallback is the flower-card style (`flower_texture`) in the profile's blossom colour. Material and fallback exist only once a `models.json` entry names that kind, so other libraries stay byte-identical. A photo `flower_<kind>.png` in `textures.json` is accepted for a known kind (`FLOWER_KINDS`: `cassia`) before any model uses it.
  - The m12 agent adds flower parts and the key in a library batch. No model has flowers yet.
- **What is written:**
  - **The tree's own nodes** never carry a flower part, in any product. Nor do mid-level twins, leaf-off trees, static products, or the views.
  - **The flower node:** in a seasonal product, a model with a flower profile gets one more node in the near detail tiles, `<label>_flower`, after the fruit node. It holds only the flower part and shares the tree's instance transforms.
  - **Codes:** `code(flower profile, the tree's jitter) + FLOWER_FLAG` (2^23). A tree with no seasons (code 0) writes the flag alone and never shows flowers. The flag is never combined with another, so a code stays below 2^23 + 2^12 < 2^24, exact as a float feature ID, and no flower code can be read as a blossom (2^20), card (2^21) or fruit (2^22) code.
  - **Codes for trees without an autumn:** an evergreen taxon whose profile flowers already gets a code (`blossom_profile_of`, for example *Cassia fistula*). Otherwise, after the fruit rules, a tree gets the flower profile of the first of its candidate models that has flowers, where that profile has no autumn (`peak` null).
  - **The viewer table:** `code.flower_flag` only where some near tree of the product has a flower node (`viewer_table(site, flowers=True)`). The node reads the blossom window every profile row already carries, so no row changes. Products without flowers are unchanged byte for byte.
- **Shader:** the flags are stripped largest first: flower, fruit, card, blossom. On the flower node, the blossom weight `bw` is computed exactly as for a card (the window from the solstice or the blossom base, the tree's jitter, the ramp, the strength), and a fragment shows where the hash of its 25 cm cell is under the weight (`h < bw`), else it is discarded. Like the card path since PR #170, it needs no site peak, so a solstice window works in the tropics. The flowers keep their own colour.
- **Triangle budget:** `tile_triangles` leaves the flowers out, because they are drawn only in season.
- **Evidence:**
  - the unit tests in `test_instancing.py` and `test_phenology.py`;
  - the viewer tests `test_season_flower_node` (Christchurch, the pōhutukawa window) and `test_season_flower_node_tropical` (13.7° N, no peak and no blossom base, the *Cassia fistula* window), with stand-in crossed magenta cards on a test tree;
  - `docs/evidence/vegetation-flower-node.jpg`: the stand-in before, inside and after its window, plus a test render of the m12 agent's *Cassia fistula* export with its `flower_cassia` part and photo texture at 13.7° N on 15 May and 15 February;
  - fixture builds (plain, instanced, and instanced with the time slider) are byte-identical before and after the change, except for the stage record's code fingerprint.

## Amendment (25 December 2026): dry-season leaf-off

- **Why:** trees at sites with no autumn peak (the tropics) never changed, and nothing modelled leaf loss in a dry season. Baobabs, kapok and others in the seasonally dry tropics and subtropics are bare for months.
- **Data (profiles 1.3.0):** a profile may carry `dry` (`start`, `end`, `cover`, optional `ramp`):
  - a leafless or thinned window, in days from the site's **summer solstice** (`solstice_day`);
  - `cover` is the leaf cover inside it (0 bare, 0.7 light thinning);
  - `ramp` is the days of a linear ramp at each end (default `DRY_RAMP`, 21; never more than half the window).
  - A tree's jitter shifts the window, as it does the other windows.
  - Dry profiles carry no autumn window and no colours, so the leaf colour stays as it is: dry leaf-off only thins or bares the crown.
- **The sum:** `dry_cover` gives the window's cover. `tree_state` takes the minimum of it and the autumn cover, at every site, with or without a peak. Without a peak the tree has only the dry window: no autumn and, as before, no blossom tint. The blossom tint's floor (a bare crown that flowers) is applied after the minimum.
- **Which trees get a code:** a non-deciduous tree gets a phenology code through an evergreen blossom profile (as before), or through any profile with a `dry` window (`steady_profile_of`, used by the vegetation stage). A deciduous tree gets its taxon's profile, as before. No profile that existed before has a `dry` window, so no other tree changes. In the species table *Ceiba* is evergreen ("E"), so it needs the new path. *Adansonia* is not in the species table yet, so baobabs get codes once a library batch adds it.
- **Viewer:** the shader's profile texture gains two rows after the fruit row (11 in all; merged after the fruit amendment, which took row 8):
  - row 9 holds the start and end (0–364) as low and high bytes, because days from the solstice do not fit the +128 byte offsets of the other rows;
  - row 10 holds the cover (× 255), the ramp (days), the blossom's card strength and alpha 255 where the profile has a window.
  - The early return on `u_peak < 0` is gone. The autumn block now needs `u_peak >= 0`, and the blossom tint too, as in `tree_state`. Without a peak, blossom cards follow `blossom_weight` (none without a blossom base); before, they showed all year at such sites.
  - `extras.phenology` lists `dry` only on the profiles that have one, so the other rows read as before. `site.solstice_day` was already there.
- **Profiles,** from the M12 agent's sourced reports (25 December 2026):
  - `adansonia-digitata` (genus *Adansonia* default; *A. digitata*): leafless about 6 ± 1.5 months in the local dry season (Baum 1995: "deciduous"). Southern Africa about May–Oct (Venter & Witkowski 2019); the Sahel about Nov–May/Jun, **inferred** from the rainy season and Wickens 1982 ("leafless during most of the dry season"). The window, solstice +130..+315 with cover 0, fits both. NW Ethiopia's offset window (about Oct–Apr, Abere et al. 2023) is not represented.
  - `adansonia-grandidieri` (*A. grandidieri*, and *A. za*, *A. rubrostipa*, *A. madagascariensis*, *A. suarezensis*): leafless June–September (Baum 1995: "In leaf from October to May. Flowering May to August"). Solstice +162..+283, cover 0.
  - `adansonia-perrieri` (*A. perrieri*): in leaf December–April (Baum 1995), so leafless about May–November. It has its own window, +131..+344, cover 0.
  - `adansonia-gregorii` (Australian boab): leafless about Apr/May–Nov, in leaf about Nov/Dec–Apr (FloraBase). Solstice +120..+320, cover 0.
  - `ceiba` (genus *Ceiba*): "obligately deciduous, losing its leaves for 10–14 weeks in the dry season" (PROTA, Duvall 2011), but leaf change is "highly irregular" in wet areas, so the crown keeps a cover of 0.15. The window is about 12 weeks, set for the Neotropical dry season north of the equator (Dec–Mar, solstice +165..+250). Flowers on leafless branches and pods in the late dry season are not drawn.
  - `dinizia` (*Dinizia*): semi-deciduous according to one secondary source citing Lorenzi (**weak source**). Light thinning at most: cover 0.7, about 6 weeks (+186..+228, ramp 14), at the same timing as ceiba.
  - `swietenia` (*Swietenia macrophylla* only; *S. mahagoni* and *S. humilis* have no profile): dry-season deciduous, brief and variable. Sources: Pennington 1981 (Flora Neotropica 28: "a very large deciduous timber tree"); the Tropical Tree Seed Manual ("deciduous or evergreen depending on water availability"); Grogan & Loveless 2013 (snippet only, ±: in Pará, a brief leafless period each dry season); Norghauer et al. 2011 (in Pará, capsules show in the mid to late dry season "when crowns are leafless or nearly so"). No source gives the length, so it is **judgement**: near-leafless (cover 0.3) for about 6 weeks in the mid to late dry season. For Pará that is about 1 September to mid-October, solstice +254..+298, ramp 10.
  - *Dipteryx*: no source on its leaf habit, so it stays evergreen, with no profile.
- **Limits:**
  - Counting from the solstice is a **climatological approximation** of the dry season. It mirrors by hemisphere, as the dry seasons of the seasonally dry tropics roughly do (southern Africa May–Oct, the Sahel Nov–May).
  - Near the equator the solstice flips with the sign of the latitude, but dry seasons do not follow the equator exactly. So one window per species can be wrong at some near-equatorial sites.
  - A dry season from the site's monthly rainfall normals would be better. That is future work, and it needs rainfall normals per site.
- **Compatibility:** the logic is unchanged for every profile without `dry` (unit test `test_profiles_without_dry_are_unchanged_by_it`). Adding profiles shifts the sorted code order, as every profile addition has, so seasonal products built after this carry new codes and a new `extras.phenology`. Older viewers ignore the new rows.
- **Evidence:** the viewer test `test_season_dry_leaf_off`: a tropical southern site with no peak, where a baobab is bare and a kapok mostly bare on 1 August, and both are in leaf in January.

### Card strength and African dry windows (25 December 2026, same PR)
- **Card strength:** a blossom may carry `card_strength`, the share of the crown that flowers as cards. Without it, cards use `strength`, which was set for the distant tint. In the m12 agent's card render on the library models, horse chestnut (0.35) and black locust (0.5) barely differed from summer, though in full flower their candles and racemes cover most of the outer crown. Both now have `card_strength` 0.8; the value is judgement, while the timing stays sourced. The viewer texture carries it in row 10 blue (0: use `strength`).
- **African dry windows** (from the m12 agent's africa.md report; all southern Africa, solstice-anchored):
  - marula: bare Jun–Sep;
  - mopane: Aug–Oct at cover 0.2, since it is facultatively deciduous and holds its leaves in wet years;
  - leadwood: Aug–Oct at 0.3, inferred;
  - fever tree: Aug–Oct at 0.6, **unsourced**;
  - sausage tree: Jul–Sep at 0.6, inferred.

  The covers are judgement. The Sahel marula (bare 3–4 months) is not represented.
- **Silk floss tree** (*Ceiba speciosa*, from the m12 agent's aus_samerica.md report): bare about Jun–Sep, inferred from its flowering and fruiting months. It is a species profile, so the genus *Ceiba* keeps the kapok window.
- **Teak and sal** (from the m12 agent's tropics_asia_pacific.md report). Teak is bare about three months. India and Thailand (Feb–Apr/May, northern) and Java (Aug–Oct, inferred, southern) both fall at about solstice +225..+314, so one window fits both hemispheres. Sal is "seldom quite leafless" (Troup 1921): drawn at cover 0.6 for about four weeks in mid-March, with the length **unsourced**. Breadfruit stays evergreen, since no source gives months.
- **Montezuma cypress** (*Taxodium mucronatum* or *huegelii*, a species profile; the bald cypress keeps its own): the crown thins to 0.6 from January to March. This is an **estimate**: sources disagree and there is no phenology study (the m12 agent's conifers.md).
- **Umbrella thorn** (*Vachellia tortilis*): a slow thinning to 0.5 from mid-January to June, from Do 2005 (north Senegal, subsp. *raddiana*). The East and southern African thinning is milder and unsourced, and is drawn the same. Sycamore fig, *Khaya* and cork oak stay evergreen, since no source gives months (the m12 agent's drylands.md).
- **Khaya senegalensis, the sycamore fig and leadwood** (from the m12 agent's batch 15 notes): species profiles for *Khaya senegalensis* (cover 0.75, about November to March, months **estimated**) and *Ficus sycomorus* (cover 0.75, window **inferred**; other figs stay evergreen). Leadwood moves from cover 0.3 to 0.45, because some reports call it near-evergreen.
- **Limitation, near the equator:** the windows count from the summer solstice, so a tree with a dry profile thins once a year at any latitude. Aseasonal equatorial climates (Singapore, Kuala Lumpur) have no single dry season, and the thinning there is wrong. A latitude band can't separate them from seasonal equatorial sites such as the Amazon ones (about 3° S, dry July to November). The fix is a site dry-season test from rainfall, which is future work and needs a climate source. No current site is aseasonal and equatorial.

## Update, 1 January 2027: every instanced tile of a season product carries the phenology set

**Problem.** The viewer puts its season shader on the whole product, and the shader reads `featureIds.phenology` on every instanced tile. The street furniture layer wrote its instanced tiles without that set. Cesium then reported "Fragment shader failed to compile ... 'phenology' : no such field in structure" and stopped drawing for good. Kaiapoi's season build never finished loading, and flora's viewer test (#501: three seasonal trees beside two benches) failed in CI.

**Decision.** In a product with the season slider, every layer that writes instanced tiles gives them the phenology set, with code 0 where nothing has seasons, as tree bark already has. The street furniture layer now does so. Products without the slider are unchanged, and their furniture keeps its fingerprint. A unit test fails if a product layer calls the instanced writer without saying whether the product is seasonal.

**Why not the viewer.** Leaving the shader off furniture tiles would also repair products already built, but Cesium has no public way to tell the shader whether a tile has the set, and other viewers (EDDIE) load the same tiles. The product-side rule works in every viewer.

**Consequence.** This adds to the output contract (plan §5.4): a furniture node in a season product has a second instance feature-ID set. The owner approved it on hub #65 (31 December 2026, 19:11Z). Season products built before it with street furniture do not draw in the viewer and must be rebuilt.
