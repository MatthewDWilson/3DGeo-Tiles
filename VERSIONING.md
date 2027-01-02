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

A version number signals compatibility from a starting point; it does not measure the work done before it. 0.1.0 is the first release: it brings together everything built between 8 December 2026 and the release.

During that time the software carried working version numbers up to 0.324.0, one for nearly every merge. They were never releases for others to use, and there were far too many. They end with 0.1.0, and the next version follows from it. Some decision records, evidence pages and older products still name them: [docs/history/development-versions.md](docs/history/development-versions.md) gives their dates.

## When there is a new version

**The owner decides, and releases are rare.** Merging a pull request doesn't make a version. Changes collect under `## [Unreleased]` in `CHANGELOG.md` until enough has come together for people to notice, which is usually weeks or months. A serious bug in a release can get a PATCH release of its own.

Between releases, `main` keeps the number of the last one. Every product also records the commit it was built from, so it can still be traced to its code.

## Making a release

1. The owner asks for it.
2. Choose PATCH or MINOR with the rules above, for all the changes together. When in doubt, choose MINOR.
3. Update all the places under "Where the version lives". In `CHANGELOG.md`, turn `## [Unreleased]` into the new version with its date (`## [0.2.0] — 2027-03-01`), and open a new empty `## [Unreleased]`.
4. After the merge, tag that commit (`git tag -a v0.2.0 -m ...`) and publish one GitHub release, with its notes from the changelog. [docs/RELEASING.md](docs/RELEASING.md) has the checklist.
