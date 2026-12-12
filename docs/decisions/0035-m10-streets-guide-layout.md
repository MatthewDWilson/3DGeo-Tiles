# ADR 0035: Public streets guide the layout of buildings and trees

- **Status:** accepted (no §5.4–5.6 change: fewer buildings, and some trees placed differently).
- **Date:** 2026-12-12
- **Context:** dev issue 31. The human wrote: "for the Kaiapoi site, and possibly others, there are some layout issues which need investigation: buildings and vegetation appearing in roads. We should avoid that happening, taking the most recent source of data as the guide."

## Findings

- **Buildings.** Footprints with at least 25% of their area on a public street carriageway (residential class and above, at grade, at class width):
  - **Kaiapoi, 5 footprints:** Esri Community Maps footprints of houses that the 2025 aerial photo shows are gone, with a new street through where they stood. The LiDAR (2020) still has the houses, so roofer rebuilt them at 4–6 m. The streets (OSM) and the photo are the more recent sources.
  - **Christchurch, 0.**
  - **Auckland, 23:** mostly small structures: kiosks and shelters by junctions, strips on a motorway overbridge, a shed at a motorway edge.
- **Smaller overlaps,** where a road polygon clips the edge of a real building, are left alone: road widths are class defaults, and OSM service roads and driveways are drawn loosely (a warehouse and a house in Kaiapoi, city blocks in Christchurch and Auckland).
- **Trees.** Trunks stood on public streets because a tree is placed at its crown peak, and street trees overhang the road: 103 in Kaiapoi, 1,314 in Christchurch and 3,919 in Auckland. The median distance to the street edge is 0.9–1.4 m. A few are vegetation on a street built after the LiDAR (Kaiapoi's new subdivision).

## Decisions

1. **Street surfaces** (`three_dgeo_tiles.layout.street_surfaces`): the at-grade carriageways of public streets, built from the transport features like the transport stage (style class widths, flat caps).
   - **Left out:** level ≠ 0, bridge and tunnel ranges; rail; and the classes service, unknown, footway, path, cycleway, steps, pedestrian, track, bridleway, living_street, sidewalk and crosswalk.
2. **Buildings** (`buildings.street_conflict: {mode: drop, min_share: 0.25}`): a footprint with at least `min_share` of its area on a street is dropped before roofer runs. `buildings_qa.json` → `street_conflict` lists them; `mode: keep` restores the old behaviour and still lists them.
3. **Trees** (`vegetation.off_street: {max_move_m: 6.0}`): a trunk on a street moves to the nearest street edge plus 0.3 m, with its crown. If the edge is more than 6 m away, the tree is dropped. `vegetation_qa.json` → `off_street` counts both.
   - **IDs:** the tree's ID stays on its crown peak (`tree:<lidar>:<peak x>_<peak y>`), so it does not change when the trunk moves.
4. **Algorithms:** buildings 5, vegetation 4. Vegetation now depends on `features`.

## Limitations

- **Survey dates:** the rule encodes "the street is more recent" rather than reading survey dates. roofer records no point cloud year here (`rf_pc_year` is 0), and Overture's per-feature update times are edit dates, not survey dates.
- **Minor roads:** buildings on service roads, driveways and paths are not checked.
