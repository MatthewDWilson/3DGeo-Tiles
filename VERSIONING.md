# 3DGeo-Tiles: versioning policy

Adopted for the first public release (0.1.0), following the policy of the sister project FloodA5 (the human, dev issue 62). It is recorded once here rather than argued again at each release.

## Scheme: Semantic Versioning, starting at 0.1.0

`MAJOR.MINOR.PATCH`, per [semver.org](https://semver.org):

- **PATCH:** any change that leaves **default output** unchanged:
  - a bug fix that does not alter default products;
  - a new *opt-in* option (for example `vegetation.mid_canopy` while it is off by default);
  - diagnostics, tests, documentation, or a performance change with identical products.
- **MINOR:** a change to default behaviour or products (geometry, colours, layer content, LOD rules), a change to the **output contract** (plan §5.4–5.6: tileset layout, GLB conventions, the metadata schema, feature IDs, the companion layer, the manifest), a new required input, or the removal of an option. Under semver's rule for `0.x`, a MINOR bump may break compatibility while the project is pre-1.0; that is expected.
- **MAJOR (1.0.0):** reserved for the point at which the products have been validated against independent reference data across several regions, and the CLI, API and output contract are stable enough that users should expect breaking changes only at major versions. **Not yet reached.**

### The metadata schema has its own version

The per-feature metadata schema (`EXT_structural_metadata`, `three_dgeo_tiles.gltf.metadata.SCHEMA_VERSION`) is versioned separately, because products and clients check it on its own. Any change to it is at least a MINOR release of the software.

## Where the version lives

- `VERSION` (repository root, one line) is the source of truth.
- `three_dgeo_tiles.__version__` and `version` in `packages/core/pyproject.toml` mirror it; `3dgeo-tiles --version` prints it, and every product's manifest and tilesets record it as `generator`.
- The EDDIE plugin has the same version: `packages/eddie-plugin/pyproject.toml` and `packages/eddie-plugin/src/eddie_3dgeo_tiles/__init__.py`.
- `README.md` shows it twice: in the badge, and in the line that gives the project's status.

`packages/core/tests/unit/test_version.py` checks that these agree and that `CHANGELOG.md` has an entry for the version.

## Why 0.x, not 1.0

Semver's `0.x` series means "anything may change at any time", which describes the project honestly:

- Default products still change with review feedback (styles, facades, vegetation, water).
- The output contract was amended several times during development (ADRs 0021, 0041, 0046).
- Heights and footprints are checked against the LiDAR and DSM they were built from, but not yet against independent survey data.

## Why start at 0.1.0

The pipeline already has a substantial, tested feature set built over milestones M0–M11. But a version number signals compatibility from a starting point; it does not measure the work done before it. 0.1.0 marks where formal versioning begins.

## No retrofitted versions

Earlier commits and milestone tags (`m1-done` … `m11-done`, `m10-exit`) are not given version numbers after the fact. `CHANGELOG.md` opens with a short prose summary of that history, and keeps the detailed milestone log below the versioned entries.

## Making a release

1. Decide PATCH or MINOR with the rules above. The test is whether default products or the output contract change; when in doubt, choose MINOR.
2. **Every merged PR bumps the version** (usually PATCH). Update all the places under "Where the version lives", and `CHANGELOG.md`, together in the PR's **final** commit, not when the branch starts, so parallel branches do not conflict.
3. Give the version its own `CHANGELOG.md` entry (`## [0.1.1] — 2026-12-20`); `## [Unreleased]` collects work on branches not yet merged.
4. Tag the merge commit (`git tag -a v0.1.1 -m ...`), so every version string can be traced to its code. Publish a GitHub release for every version, with notes from the CHANGELOG entry. [docs/RELEASING.md](docs/RELEASING.md) has the full checklist.
