# CLAUDE.md — instructions for agents working in this repository

## Source of truth
- **`docs/IMPLEMENTATION-PLAN.md` is the roadmap and the technical contract.** Read §0–§2 once in full. Treat §3 (verified source facts) and §5 (technical specification) as binding.
- `docs/DESIGN-ORIGINAL.md` is background. Where it conflicts with the plan, the plan wins. Where the plan is silent, follow the design and record the choice as an ADR in `docs/decisions/`.
- `docs/STATUS.md` is the live progress log. Update it at every milestone exit and whenever you are blocked.

## Where things run
- The build machine is Windows 11 with **WSL2 Ubuntu 24.04**. All development, builds and tests run **inside WSL**, in `~/src/3dgeo-tiles`. Never work from `/mnt/c`, `/mnt/d` or OneDrive paths.
- Sessions run in Claude Code **auto mode** (`claude --permission-mode auto`) with the allow and deny rules in `.claude/settings.json`. If auto mode blocks an action, do not work around it: record it under **Blocked** and open a `needs-human` issue.
- Run long work inside `tmux`. Runtime data goes under `$THREEDGEO_DATA_DIR` (default `~/3dgeo-data`), outside the repository.
- Environment: `pixi` (conda-forge) and `pixi.lock`. Node tools are pinned in `tools/node/package.json`.

## Working rules (summary of plan §8; the plan has the full version)
1. Work milestone by milestone (plan §7). Do not start a milestone before the previous one meets its **Exit** criteria.
2. **Review checkpoints:** stop and open a GitHub issue labelled `review-checkpoint`, then wait for human approval, after:
   - **R1:** M0+M1
   - **R2:** M2
   - **R3:** M6
   - **R4:** M9
   - **R5:** M12
3. Use one branch per milestone (`m05-terrain`). Open a PR with exit-criteria evidence. You may merge your own PR once CI is green and every exit criterion is evidenced.
4. Write tests with the code. Unit tests use synthetic data, integration tests use `packages/core/tests/fixtures/kaiapoi_small`, and network tests are opt-in (`-m network`) and never run in CI.
5. **Verify external behaviour with a spike before relying on it.** This covers CLI flags, file layouts and release names. The plan marks known-uncertain items **[verify]**.
6. At every milestone exit:
   1. Run the full test suite.
   2. Run the 3D Tiles validator (0 errors).
   3. Run the Playwright viewer tests.
   4. **Open and inspect the screenshots.**
   5. Record measured numbers in `docs/STATUS.md`.

   Do not relax a QA threshold without an ADR giving the evidence.
7. Determinism: sort before writing, no timestamps inside content files, seeds as in plan §5.10.
8. Licence: AGPL-3.0-or-later. Never add the `triangle` package. Do not use gltfpack, trimesh GLB export or py3dtiles for output tiles (plan §2.1, C13–C16).

## Secrets
- Keys live only in `.env` (git-ignored, mode 600), created by the human.
- **Never `cat`, `grep`, print, log, copy or summarise the contents of `.env` or any key file.** Code and checks may test only whether a variable is set.
- Never put keys into commits, issues, PR text, logs, manifests, cache keys, URLs that get saved, or chat.
- Builds must succeed with no keys set.

## Stop and ask the human (plan §8.4)
Stop and ask when any of these happens:
- An action needs Windows admin rights, a reboot, new credentials or paid services.
- A source in plan §3 is unavailable, has changed licence, or no longer covers the AOI.
- A licence question arises.
- A QA threshold still fails after two documented attempts.
- A change is needed to the output contract (plan §5.4–5.6) after M9, or to the scope.
- Disk use exceeds 80%.
- A destructive operation is needed outside `work/`, `build/` or the data cache.

To ask, write the question under **Blocked** in `docs/STATUS.md`, open an issue labelled `needs-human`, and continue with independent work.

## Data files
- `aoi.geojson` is the authoritative POC boundary. **Never modify it.** Its sha256 is recorded in `docs/STATUS.md`.
- Never commit downloaded source data or build outputs. The only exception is the small attributed fixtures, at most 15 MB in total.
