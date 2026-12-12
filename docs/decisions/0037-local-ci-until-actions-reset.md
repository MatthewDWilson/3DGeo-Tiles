# ADR 0037: Local CI until the GitHub Actions minutes reset

- **Status:** accepted (the human's decision, 2026-12-12: "local CI now, trim after the reset").
- **Date:** 2026-12-12
- **Context:** the repository is private, so its Actions runs are billed against the account's included minutes. By 12 December they were at 99%: about 1,700 billed minutes since 1 December, from 125 runs of about 14 minutes each (the viewer job about 8.4 minutes, lint and tests about 5.9). At 100%, CI on private repositories stops until the billing cycle resets. M10's stacked PRs, each merge of `main` down the stack, and frequent pushes caused most of the runs.

## Decision

1. **`ci.yml` runs only on `workflow_dispatch`.** Nothing runs on push or pull request. The agent does not start runs unless the human asks.
2. **The merge gate is local CI.** `scripts/ci_local.sh` runs the steps of `ci.yml` on the workstation:
   - `pixi run lint` (ruff, format check, mypy);
   - `pixi run test` and `pixi run test-integration`;
   - `pixi run doctor`;
   - `pixi run test-viewer` (Playwright).

   It prints a result block: commit SHA, commands, pass counts and durations. Before merging, the block is pasted into the PR. A PR is merged only if every step passes on a clean checkout whose SHA is the PR head. This replaces "the latest CI run is green" in CLAUDE.md until the reset.
3. **Pushes go to PR branches in batches,** not in many small steps.
4. **After the reset** (probably 1 January 2027; the human will confirm it from Settings → Billing), a trimmed workflow replaces this rule. It is prepared on branch `ci-trim-after-reset` and is not merged before then:
   - lint and tests on `pull_request`, with `paths-ignore` for documentation-only changes (`docs/**`, `**/*.md`);
   - the viewer job only on push to `main` and on `workflow_dispatch`;
   - `concurrency` per branch with `cancel-in-progress`.

## Consequences

- **CI on GitHub shows no checks** on PRs until the reset. The evidence of testing is the pasted local result block.
- **A local gate is weaker on environment drift:** the workstation's pixi environment is the same lock, but a fresh-runner problem (missing system libraries, cache misses) would go unseen until the reset. The first CI runs after the reset check for this.
