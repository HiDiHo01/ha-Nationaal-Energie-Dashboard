#!/usr/bin/env bash
# Exercise the real publication gate with synthetic GitHub responses only.
set -euo pipefail

root="$(cd -- "$(dirname -- "$0")/.." && pwd)"
work="$(mktemp -d)"
trap 'rm -rf -- "$work"' EXIT
sha=aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa
other=bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb
cat > "$work/gh" <<'SH'
#!/usr/bin/env bash
set -euo pipefail
case "$2" in
  */git/ref/heads/main)
    printf '%s\n' "$MOCK_MAIN"
    ;;
  */actions/workflows/*)
    printf '{"workflow_runs":[{"head_sha":"%s","head_branch":"main","event":"push","created_at":"2026-12-09T00:00:00Z","run_attempt":1,"status":"completed","conclusion":"%s"}]}\n' "$MOCK_MAIN" "$MOCK_CI"
    ;;
  */environments/pypi)
    [[ "$MOCK_ENV" != missing ]] || exit 1
    printf '{"name":"pypi","protection_rules":[{"type":"required_reviewers","reviewers":[{"type":"User","reviewer":{"login":"%s"}}]}],"deployment_branch_policy":{"protected_branches":false,"custom_branch_policies":true}}\n' "$MOCK_REVIEWER"
    ;;
  */environments/pypi/deployment-branch-policies)
    printf '{"total_count":1,"branch_policies":[{"name":"%s","type":"branch"}]}\n' "$MOCK_BRANCH"
    ;;
  *) exit 2 ;;
esac
SH
chmod +x "$work/gh"

run_gate() {
    env -i PATH="$work:/usr/bin:/bin" \
        GITHUB_EVENT_NAME=workflow_dispatch GITHUB_RUN_ATTEMPT=1 GITHUB_REF=refs/heads/main \
        GITHUB_REPOSITORY=HiDiHo01/ha-Nationaal-Energie-Dashboard \
        GITHUB_REPOSITORY_OWNER=HiDiHo01 GITHUB_ACTOR=HiDiHo01 \
        TRIGGERING_ACTOR=HiDiHo01 GITHUB_SHA="$sha" APPROVED_SHA="$sha" \
        EXPECTED_SHA="$sha" PACKAGE_VERSION=0.1.0a1 EXPECTED_VERSION=0.1.0a1 \
        NAME_STATUS=unregistered MOCK_MAIN="$sha" MOCK_CI=success \
        MOCK_ENV=present MOCK_BRANCH=main MOCK_REVIEWER=HiDiHo01 \
        "$@" bash "$root/scripts/check_pypi_gate.sh"
}
count=0
expect() {
    local expected="$1"
    shift
    local actual=0
    run_gate "$@" > "$work/result" 2>&1 || actual=$?
    if [[ "$expected" == pass ]]; then
        [[ "$actual" -eq 0 ]] || { cat "$work/result"; exit 1; }
    else
        [[ "$actual" -ne 0 ]] || { echo "Unexpected authorization: $*"; exit 1; }
    fi
    count=$((count + 1))
}
expect pass
expect pass NAME_STATUS=matching-project
expect deny GITHUB_EVENT_NAME=pull_request
expect deny GITHUB_REF=refs/heads/feature
expect deny GITHUB_REPOSITORY=other/fork
expect deny GITHUB_ACTOR=other
expect deny TRIGGERING_ACTOR=other
expect deny APPROVED_SHA=
expect deny EXPECTED_SHA="$other"
expect deny EXPECTED_VERSION=0.1.0
expect deny NAME_STATUS=unknown
expect deny NAME_STATUS=registered-conflict
expect deny MOCK_MAIN="$other"
expect deny MOCK_CI=failure
expect deny MOCK_ENV=missing
expect deny MOCK_REVIEWER=other
expect deny MOCK_BRANCH="*"
expect deny GITHUB_RUN_ATTEMPT=2
echo "All $count synthetic publication-gate scenarios passed; no publication attempted."
