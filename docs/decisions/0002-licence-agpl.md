# ADR 0002: Licence AGPL-3.0-or-later

- **Status:** Accepted (2026-12-09, M1)
- **Plan:** D2, C16, §8.4

## Decision
All project code is AGPL-3.0-or-later (SPDX in every `pyproject.toml` and in `pixi.toml`). GPL-3.0 tools such as roofer are used directly as subprocesses (AGPLv3 §13 compatibility).

## Consequences
- `triangle` (non-commercial Shewchuk core) must never be installed; `py3dtiles` and gltfpack are not used for output tiles. Enforced by a lock-file test and by `doctor`'s `licence` check.
- Any new dependency that is not AGPL-compatible is a stop-and-ask item.
