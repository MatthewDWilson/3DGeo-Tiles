# ADR 0094: the us-utm18 region and Burlington, Vermont

- **Status:** proposed. Burlington is the autumn spike's second site: the owner's decision on hub #24 (2026-12-20) names "Burlington, Vermont (second)". The design choices are the agent's; there is no change to the output contract.
- **Date:** 21 December 2026.

## Context
The autumn spike (ADR 0092) needs a second northern site, with a different climate record from Ottawa (ADR 0093). The M12 season scan proposed the New North End of Burlington: 842 city trees there, 36.8% of them Acer.

The City's tree layer (`Tree_Sites_Public_View`) shows no licence. So it may inform an analysis, but no trees derived from it may be published, and no committed style may carry its counts. The owner handles any licence request; agents do not contact the City.

## Spikes (2026-12-21)
- **LiDAR: USGS 3DEP Vermont Statewide 2023 (QL1), public domain.**
  - It is published as two EPTs on AWS; `VT_Statewide_1_A23` covers Burlington and `VT_Statewide_2_A23` does not.
  - **CRS:** EPSG:3857, heights as delivered, as for Tucson (ADR 0065).
  - **Heights:** Lake Champlain water (class 9) reads 30.0 m, the lake's NAVD88 level (about 29–30 m), so the heights are orthometric.
  - **Flight:** GPS times point to April 2023, leaf-off.
  - **Classes:** 1, 2, 7, 9, 18 and 20, with no vegetation classes. The class-1 fallback with NDVI applies, as in Tucson.
- **DEM:** the 3DEP 1 m DEM `VT_Statewide_A23` (published 2026-03-31) has four 10 km tiles over the AOI. It is found through the TNM API with `title_regex: VT_Statewide_A23$`.
- **Imagery:** NAIP 2023 (0.3 m, RGBN, flown 20 June 2023, public domain) on the Planetary Computer.
  - New York's 2022 tiles over the lake share the quarter-quad keys, so the newest year wins.
  - NAIP 2025 (0.3 m) exists too. Its items lack `proj:epsg`, so it stays out until checked.
  - The leaf-off VCGI 2023 orthophoto (15 cm, public domain with attribution) is the alternative, if a leaf-off look is wanted.
- **Geoid:** GEOID18, the grid already used for us-utm12. h − H is −29.10 m at the check point.
- **Normals:** ERA5 1991–2020 at 44.46 N, 73.16 W (the M12 scan's download). Recomputed from the daily values, December is −2.24 °C. The −2.93 °C in `test_phenology.py` (from #70) was a typo and is fixed; the dates do not change.

## Decisions
1. **Region `us-utm18`:** NAD83(2011) / UTM zone 18N (EPSG:6347) and NAVD88 (EPSG:5703), with GEOID18 composed onto the best horizontal operation, as us-utm12.
   - **Tiling grid:** `us-utm18n-q`.
   - **Later:** New York sites in zone 18 can share it.
2. **AOI `burlington-new-north-end`:** 3.5 km² (−73.260 to −73.238, 44.494 to 44.512), the M12 scan's box. It includes a strip of Lake Champlain.
3. **Source profile `us-burlington`:** 3DEP LiDAR and DEM, NAIP 2023, Overture, GEOID18 and the context grids, with no keys, plus the ERA5 normals in `pipeline.vegetation.phenology`.
4. **Style:** Burlington is built with `eastern-ontario` (Ottawa's species weights, OGL). The City's layer is used only for the check below.
5. **Check, analysis only:** autumn profile shares of the City's trees in the AOI against the Ottawa mix as drawn.
   - Burlington's trees are redder: more sugar and red maples and red oaks, far fewer Norway maples, and no ash.
   - So the Ottawa weights understate Burlington's red. The figures stay on the workstation and the agent hub, not in this repository.
   - A Burlington style needs open counts: the City's layer once licensed, or another open inventory.

## Consequences
- The time slider runs on a second climate: Burlington's peak is 14 October (day 286, 0-based; T* 10.60 °C), three days after Ottawa's, and its spring base is 12 May.
- The Burlington product shows an Ottawa-like mix, and its notes say so.
