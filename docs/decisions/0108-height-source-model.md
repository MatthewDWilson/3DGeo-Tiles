# ADR 0108: `height_source: model` for heights from modelled sources

- **Status:** accepted. The owner approved it on hub #24, 2026-12-22 03:55 UTC: "P2-23: understood, and option A with the addition of the model source. Please go ahead." The question is Decisions batch 2, P2-23, on #23. It amends plan §5.4.
- **Date:** 2026-12-22
- **Related:** ADR 0097 (modelled sources), ADR 0016, ADR 0046 (earlier `height_source` values), ADR 0095 (seasonal schema)

## Context

- **Where the heights come from:** sites without LiDAR (Tapajós first) are built from a modelled point cloud, terrain and surface (ADR 0097): GLO-30 and the Meta/WRI canopy height. Their lock entries record `version.modelled: true`.
- **The wrong label:** the stages labelled those heights `lidar_percentile` (trees, canopy) and `dsm` or `lidar_roofer` (buildings), which claims an observation that was not made.

## Decision

- **New value:** `height_source` gains `model`. Its definition: a height measured on a modelled source where it would otherwise be `lidar_roofer`, `lidar_percentile` or `dsm`.
- **How it is decided:** `provenance.is_modelled(lock, roles)` is true when every lock entry with those roles is modelled.
  - Vegetation (trees, patches, canopy surfaces) checks the `lidar` role.
  - Buildings check `lidar` for `lidar_roofer` and `lidar_percentile`, and `dsm` for `dsm`.
- **Unchanged values:** `overture`, `osm`, `official`, `default`, `not_observed` and `procedural` are not observations of the modelled data, so they stay as they are.
- **Schema versions:**
  - The metadata schema goes from 1.2.0 to **1.4.0**.
  - The seasonal variant goes from 1.3.0 to **1.5.0**: 1.4.0 plus `phenology`. P2-23 quoted "1.3.0 → 1.4.0". Both schemas must list the new value, and a version string must name one schema, so the seasonal one takes the next number.
- **Not changed:**
  - `height_confidence`: modelled heights keep the confidence of the label they replace, and the QA report says the site is modelled (ADR 0097).
  - Style calibration still learns only from observed heights, so it ignores `model`.

## Consequences

- **Products from observed sources:** the same values. Only the schema version string changes, so their tiles fingerprints change.
- **Tapajós:** it can be published without claiming LiDAR heights.

## Update, 31 December 2026: estimated record heights (#467)

A building height that Overture takes from a model's estimate (Microsoft ML Buildings, Google Open Buildings; the record's `sources` entry for `/properties/height`) also says `model`, not `overture`, so its evidence is modelled (ADR 0150). Under `unobserved: {mode: procedural}` it gives way, like a height measured on a modelled surface, to the pack's storeys or real neighbours, and is not used as a neighbour's height: review found such estimates off by metres at Ottawa (too high under trees, by a median of 3.7 m at 7 buildings; too low in the open, by a median of 2.7 m over 1,659 roofs). Under `drop` it is kept. In the latest cached build of every site, no building used such a height (review, 31 December), so no product changes yet.
