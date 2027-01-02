#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-or-later
# Local CI (ADR 0037): the steps of .github/workflows/ci.yml, run on the workstation
# while GitHub Actions minutes are exhausted. Prints a Markdown result block to paste
# into the PR before merging. Usage: scripts/ci_local.sh [--no-viewer]
set -uo pipefail
cd "$(git rev-parse --show-toplevel)"
viewer=1
[[ "${1:-}" == "--no-viewer" ]] && viewer=0
log_dir="${THREEDGEO_DATA_DIR:-$HOME/3dgeo-data}/logs/ci-local"
mkdir -p "$log_dir"
sha=$(git rev-parse HEAD)
dirty=$(git status --porcelain --untracked-files=no | wc -l)
start=$(date +%s)
rows=()
fail=0

step() {  # step <name> <pixi task...>
  local name=$1; shift
  local t0=$(date +%s) log="$log_dir/$name.log"
  pixi run "$@" >"$log" 2>&1
  local rc=$? secs=$(( $(date +%s) - t0 ))
  local summary
  summary=$(grep -E "^=+ .*(passed|failed|error).* =+$|[0-9]+ (passed|failed)" "$log" | tail -1 | sed -E 's/^=+ //; s/ =+$//')
  [[ -z "$summary" ]] && summary=$([[ $rc -eq 0 ]] && echo ok || echo "exit $rc")
  [[ $rc -ne 0 ]] && fail=1
  rows+=("| \`pixi run $*\` | $([[ $rc -eq 0 ]] && echo pass || echo FAIL) | $summary | ${secs} s |")
}

# Setup steps of ci.yml: pinned Node tools and the pinned roofer (ADR 0016).
t0=$(date +%s)
if pixi run node-install >"$log_dir/setup.log" 2>&1 && scripts/install_roofer.sh >>"$log_dir/setup.log" 2>&1; then
  rows+=("| \`pixi run node-install\`, \`scripts/install_roofer.sh\` | pass | ok | $(( $(date +%s) - t0 )) s |")
else
  fail=1
  rows+=("| \`pixi run node-install\`, \`scripts/install_roofer.sh\` | FAIL | see setup.log | $(( $(date +%s) - t0 )) s |")
fi
step lint lint
step test test
step integration test-integration
step doctor doctor
[[ $viewer -eq 1 ]] && step viewer test-viewer

total=$(( $(date +%s) - start ))
echo "### Local CI (ADR 0037)"
echo
echo "- **Commit:** \`$sha\`$([[ $dirty -gt 0 ]] && echo " (with $dirty uncommitted changes: not a valid gate)")"
echo "- **Result:** $([[ $fail -eq 0 ]] && echo "all steps pass" || echo "FAILED"); ${total} s in total"
echo
echo "| Command | Result | Summary | Time |"
echo "|---|---|---|---|"
printf '%s\n' "${rows[@]}"
exit $fail
