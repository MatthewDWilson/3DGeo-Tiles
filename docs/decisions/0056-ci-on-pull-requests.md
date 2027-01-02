# ADR 0056: CI on pull requests again

- **Status:** accepted. The human approved option (A) in Decisions batch 1 (#16, P2-11, 17 December 2026). Supersedes ADR 0037.

## Context
- **Why the local gate:** ADR 0037 made CI manual-only (`workflow_dispatch`) when the account's Actions minutes ran out in December 2026. Since then the merge gate has been `scripts/ci_local.sh` on the PR head.
- **What changed:** the repository is now public. GitHub's billing documentation says standard GitHub-hosted runners are free for public repositories and don't use the account's included minutes. Larger runners are still billed, and this workflow doesn't use them.

## Decisions
1. `ci.yml` runs on `pull_request`, on pushes to `main`, and on `workflow_dispatch`. Its jobs are unchanged: lint and tests, then the viewer suite.
2. **The merge gate** is the latest CI run on the PR head: every check green (`gh pr checks`), merged with `--match-head-commit`. A failure that looks flaky is re-run once (`gh run rerun --failed`), and the PR says so.
3. `scripts/ci_local.sh` stays for local checks. It is no longer the merge gate.
4. **A ruleset requiring the check** (option C) needs admin rights, so the human sets it up if they want GitHub to enforce the gate. Until then the agents enforce it (CLAUDE.md).

## Consequences
- CLAUDE.md's merge-gate rule is updated.
- Every push to a PR branch now runs CI, which costs nothing in a public repository.
- The PR that makes this change is itself the first test that the hosted workflow still passes.

## Amendment, 30 December 2026: the tests run in two jobs
- **Why:** lint, unit tests, integration tests and the doctor check ran one after the other in one job. It took 18 to 30 minutes, depending on the runner, and one run was cancelled at the 30-minute limit.
- **What:** `ci.yml` runs them side by side, as `lint + unit tests (ubuntu-latest)` and `integration tests + doctor (ubuntu-latest)`. Both have the same set-up steps and a 45-minute limit, and neither stops the other when it fails. No test is dropped.
- **The merge gate** is still every check green. On a pull request that is now three jobs: these two and the viewer suite.
