# ADR 0011: Metadata schema id is `three_dgeo_tiles`, not `3dgeo_tiles`

- **Status:** Accepted (2026-12-09, M2)
- **Plan:** §5.4 (GLB content profile)

## Context
Plan §5.4 names the embedded `EXT_structural_metadata` schema id `3dgeo_tiles`. The 3D Tiles
metadata specification requires ids to match `^[a-zA-Z_][a-zA-Z0-9_]*$`, so an id may not start
with a digit. 3d-tiles-validator 0.6.1 reports this as an **error** (`STRING_PATTERN_MISMATCH`,
`schema/id`) on the first M2 GLB.

## Decision
Use `three_dgeo_tiles`, the same spelling as the Python import package (plan D1 had the same
problem with Python identifiers). The schema `version` stays `1.0.0`. Everything else in §5.4 is
unchanged. This is a correction made before M9, so it is not a post-M9 contract change.

## Consequences
GLBs and `tileset.json` carry `schema.id = "three_dgeo_tiles"`. Clients that key on the schema id
use this value.
