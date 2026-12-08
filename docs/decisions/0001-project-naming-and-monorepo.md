# ADR 0001: Project naming and monorepo layout

- **Status:** Accepted (2026-12-09, M1)
- **Plan:** D1, §9

## Decision
One monorepo `3dgeo-tiles`. Core distribution `3dgeo-tiles`, import package `three_dgeo_tiles` (a Python identifier cannot start with a digit), CLI `3dgeo-tiles`. The EDDIE plugin (M12) is the separate distribution `eddie-3dgeo-tiles`, module `eddie_3dgeo_tiles`, under `packages/eddie-plugin/`.

## Consequences
The layout follows plan §9. Folders that later milestones fill hold a one-line README naming the milestone.
