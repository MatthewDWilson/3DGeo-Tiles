# ADR 0046: Metadata schema 1.2.0, `official` and `procedural` height sources

- **Status:** accepted (the human, option A on dev PR 54, 2026-12-13)
- **Context:** dev PR 54 (ADR 0042) began writing two `height_source` values that the metadata schema `three_dgeo_tiles` 1.1.0 does not list:
  - `official`: buildings taken from an official 3D-building source (Luxembourg ACT; swissBUILDINGS3D in dev PR 57);
  - `procedural`: blocks added by the opt-in `buildings.unobserved.mode: procedural`.

  This changed the output contract (plan §5.4) after M9 without approval. Nothing validates the values, so the tests and the 3D Tiles validator passed. It was reported on dev PR 54 the same day.

## Decision
- Metadata schema **1.2.0**. `height_source` is one of `lidar_roofer|lidar_percentile|dsm|overture|osm|default|not_observed|official|procedural`. Plan §5.4 and the companion field description list the same values.
- Stages that write GLBs now include the schema version in their fingerprint, because every GLB embeds the schema. A schema change rebuilds those layers instead of mixing versions in one product. A unit test covers this.
- Option B (map official to `default` and procedural to `not_observed`, keeping 1.1.0) was rejected: an official building is not a default height.

## Consequences
- Readers that check `height_source` against a fixed list must accept the two new values. No column or type changes.
- Every product built after this change carries schema 1.2.0. Luxembourg, the only published product with `official`, is rebuilt and republished; its values do not change.
- **Roadmap** (the human, dev PR 54): procedural generation of building details that the sources cannot give is listed in M13 *for consideration*.
