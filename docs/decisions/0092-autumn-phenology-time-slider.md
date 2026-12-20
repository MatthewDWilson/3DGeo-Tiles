# ADR 0092: Autumn phenology and the seasons time slider

- **Status:** proposed: a spike. The owner approved the approach on hub #9 (2026-12-20 13:40 UTC: one tileset, leaves as a separate primitive, a per-instance phase, a CustomShader driven by the Cesium clock; fallback: separate seasonal tilesets), and the sites and rule on hub #24 (2026-12-20 15:26 UTC).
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

- A `phenology:` block goes in the source profile, with the region profile as a fallback.
- It holds `monthly_c` (twelve means, °C) and `source` (the citation).
- **Source:** ERA5 1991–2020 daily mean 2 m temperature from the Open-Meteo archive API. The licence was checked on 2026-12-21: "API data are offered under Attribution 4.0 International (CC BY 4.0)"; the reanalysis is credited to the Copernicus Climate Change Service. Only the twelve derived numbers are stored, not any grid.
- **Where the plan is silent:** the owner said "per region config". A region profile covers a whole country, so the site's source profile carries the values, and the region gives the fallback.

### 3. Per-genus profiles as data

- `vegetation/phenology_profiles.json` 1.0.0 is built from the M12 table by `scripts/phenology/build_profiles.py`.
- It holds 32 deciduous profiles (genus or species group), each with:
  - colours from first turning, through peak, to late;
  - day offsets: leaf-out from the spring base; colour start, peak and end of leaf fall from the site's peak.
- Colour words are sourced (NC State Extension Plant Toolbox). The hex colours and the offsets are estimates, marked in the notes.
- A tree's profile comes from its drawn taxon (ADR 0091). Deciduous trees without one use a generic profile; evergreen trees (0.30.0) never change.

### 4. One tileset, the season in the viewer (the spike)

- **Leaves:** already a separate primitive in every detail model (ADR 0086). In a seasonal build they are always written.
- **Per-instance phenology:** CesiumJS 1.148 passes only TRANSLATION, ROTATION, SCALE and `_FEATURE_ID_n` instance attributes to shaders; custom instance attributes are dropped (checked in `InstancingPipelineStage.js`). So the profile and a per-tree jitter go in a second feature-ID set, `_FEATURE_ID_1`, labelled `phenology`, with no property table. In a CustomShader it reads as `fsInput.featureIds.phenology` (the label alias, `FeatureIdPipelineStage.js`). **Verified on 2026-12-21** ([spike](../../reference/spikes/phenology-feature-id/README.md)): three instances with values 10, 20 and 30 render in three distinct reds in headless CesiumJS 1.148.1, and the validator reports 0 errors and 0 warnings.
- **Profiles and site dates:** the tileset carries them (`extras.phenology`). The viewer packs them into a texture uniform.
- **Viewer:** the shader takes the day of year from the Cesium clock (a slider) and does the same sum as `phenology.tree_state`. It colours the leaves and fades them by leaf cover (alpha; bare trees keep their triangles).
- **Build-time control:** a fixed date gives static tiles with the colours baked in, as `tree.season` does today.
- **Fallback, if the shader route fails:** separate seasonal tilesets (one per chosen date).

### 5. Contract

The `phenology` feature-ID set and `extras.phenology` add to the output contract (plan §5.4–5.5) when the option is on. They go to the owner in the decisions batch before the PR merges.

## Steps

1. Phenology core and tests (this PR, first commit).
2. Instancing: keep the leaves, write `_FEATURE_ID_1`, and add the tileset extras; a viewer CustomShader and slider. Proven on Christchurch, already built: a southern site, so the opposite-hemisphere case is real.
3. Ottawa Rockcliffe: a Canadian region (CRS and CGVD2013 heights [verify]), LiDAR (OGL-Canada), leaf-off orthophoto (OGL-Ontario), the city's tree inventory (OGL-Ottawa) as species points (ADR 0091 step 3).
4. Burlington: a US UTM 18 region. The city's tree layer states no licence, so it is for analysis only (the owner asks the city).
5. Catalogue: seasonal exemplars.

## Consequences

- Dates are climatology, not a particular year: year-to-year variation is about ±1–2 weeks.
- Bare trees in the viewer still cost their leaf triangles; the shader hides them.
- The offsets are estimates until checked against observations. A MODIS check could be done once, later, after the tiles exist.
