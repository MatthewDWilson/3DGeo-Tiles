# ADR 0051: The tiles stage fingerprints the lock entries it copies and the version

- **Status:** accepted (handover item from the methods review, 2026-12-15). Plan §5.8 is silent on stages that copy lock text or record the software version; this records the choice.

## Context
The tiles stage writes into every product:
- a copy of the source lock (`source_lock.json`) and the attribution (`attribution.json`, `ATTRIBUTION.md`), built from the lock entries of every layer's roles (`credited_roles()`);
- the manifest's `generator`, `3dgeo-tiles <version>`.

Its fingerprint had no lock roles and no version (`lock_roles = ()`, noted in `docs/METHODS.md`). It depended on the lock only through the upstream layers' fingerprints. So:
- a change to a source's title, licence or credit that no layer stage fingerprints left the cached tiles stage, and the product, with the old attribution;
- a build after a release reused the cached tiles stage, and the product's manifest still named the earlier version. Products could not be trusted to record the release that built them.

## Decisions
1. `TilesStage.lock_roles` is `credited_roles()`, sorted: the same entries its attribution reads. The runner already drops `retrieved_at` and asset paths from lock inputs (ADR 0028), so re-resolving the same versions changes nothing.
2. A stage with `records_version = True` adds `generator: <__version__>` to its fingerprint inputs. Only the tiles stage sets it. Other stages' fingerprints are unchanged, so a release re-runs only the tiles stage (seconds), then QA and publish.

## Consequences
- Product IDs change once with this change, and then with every release, because the manifest content changes. Layer content (GLBs, companion files) is unchanged and its stages stay cached.
- Tests: `test_version_recording_stages_fingerprint_the_version` (runner) and `test_tiles_stage_fingerprints_what_it_copies` (tiles stage).
