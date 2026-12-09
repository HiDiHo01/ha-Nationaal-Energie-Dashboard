#!/usr/bin/env bash
# Exercise the real publication gate with synthetic GitHub responses only.
set -euo pipefail

root="$(cd -- "$(dirname -- "$0")/.." && pwd)"
work="$(mktemp -d)"
trap 'rm -rf -- "$work"' EXIT
sha=aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa
other=bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb
digest=$(printf 'a%.0s' {1..64})
cat > "$work/gh" <<'SH'
#!/usr/bin/env bash
set -euo pipefail
case "$2" in
  */git/ref/heads/main) printf '%s\n' "$MOCK_MAIN" ;;
  */git/ref/tags/ned-api-pypi-approved)
    [[ "$MOCK_APPROVAL_REF" != missing ]] || exit 1
    printf '{"ref":"refs/tags/ned-api-pypi-approved","object":{"type":"%s","sha":"%s"}}\n' "$MOCK_TAG_TYPE" "$MOCK_APPROVAL_REF"
    ;;
  */actions/workflows/*)
    if [[ "$MOCK_CI" == missing ]]; then
        printf '{"total_count":0,"workflow_runs":[]}\n'
        exit 0
    fi
    if [[ "$MOCK_CI" == package-fail && "$2" != */pypi-publish.yaml/* ]]; then
        MOCK_CI=success
    fi
    if [[ "$MOCK_CI" == late-failure || "$MOCK_CI" == late-success ]]; then
        latest=failure
        [[ "$MOCK_CI" == late-failure ]] || latest=success
        printf '{"total_count":2,"workflow_runs":[{"id":11,"head_sha":"%s","head_branch":"main","event":"push","created_at":"2026-12-09T01:00:00Z","run_started_at":"2026-12-09T01:00:00Z","run_attempt":1,"status":"completed","conclusion":"success"},{"id":10,"head_sha":"%s","head_branch":"main","event":"push","created_at":"2026-12-09T00:00:00Z","run_started_at":"2026-12-09T02:00:00Z","run_attempt":2,"status":"completed","conclusion":"%s"}]}\n' "$MOCK_CI_SHA" "$MOCK_CI_SHA" "$latest"
        exit 0
    fi
    total=1
    status=completed
    conclusion=success
    started='"2026-12-09T00:00:00Z"'
    run_id=10
    event=push
    case "$MOCK_CI" in
        failure|package-fail) conclusion=failure ;;
        pending) status=in_progress; conclusion=null ;;
        truncated) total=101 ;;
        missing-time) started=null ;;
        current-run) run_id=99 ;;
        pr) event=pull_request ;;
    esac
    printf '{"total_count":%s,"workflow_runs":[{"id":%s,"head_sha":"%s","head_branch":"main","event":"%s","created_at":"2026-12-09T00:00:00Z","run_started_at":%s,"run_attempt":1,"status":"%s","conclusion":"%s"}]}\n' "$total" "$run_id" "$MOCK_CI_SHA" "$event" "$started" "$status" "$conclusion"
    ;;
  */environments/pypi)
    [[ "$MOCK_ENV" != missing ]] || exit 1
    printf '{"name":"pypi","protection_rules":[{"type":"required_reviewers","prevent_self_review":%s,"reviewers":[{"type":"User","reviewer":{"id":%s}}]}],"deployment_branch_policy":{"protected_branches":false,"custom_branch_policies":true}}\n' "$MOCK_SELF_REVIEW" "$MOCK_REVIEWER"
    ;;
  */environments/pypi/deployment-branch-policies)
    printf '{"total_count":1,"branch_policies":[{"name":"%s","type":"%s"}]}\n' "$MOCK_BRANCH" "$MOCK_BRANCH_TYPE"
    ;;
  */actions/runs/99/approvals)
    printf '[{"state":"%s","comment":"%s","user":{"id":%s},"environments":[{"name":"%s"}]}]\n' "$MOCK_REVIEW_STATE" "$MOCK_COMMENT" "$MOCK_APPROVER" "$MOCK_REVIEW_ENV"
    ;;
  *) exit 2 ;;
esac
SH
cat > "$work/curl" <<'SH'
#!/usr/bin/env bash
set -euo pipefail
output=
while [[ $# -gt 0 ]]; do
    if [[ "$1" == --output ]]; then output="$2"; shift; fi
    shift
done
[[ -n "$output" ]]
case "$MOCK_NAME" in
    unavailable) exit 28 ;;
    unregistered) printf '404';;
    malformed) printf 'not JSON' > "$output"; printf '200';;
    other) printf '{"info":{"name":"ned-api","project_urls":{"Repository":"https://example.invalid"}},"releases":{}}' > "$output"; printf '200';;
    existing) printf '{"info":{"name":"ned-api","project_urls":{"Repository":"https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard"}},"releases":{"0.1.0a1":[]}}' > "$output"; printf '200';;
    matching) printf '{"info":{"name":"ned-api","project_urls":{"Repository":"https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard"}},"releases":{}}' > "$output"; printf '200';;
    *) printf '503';;
esac
SH
chmod +x "$work/gh" "$work/curl"
mkdir "$work/fixture"
cd "$work/fixture"

run_check() {
    local check="$1"
    shift
    env -i PATH="$work:/usr/bin:/bin" RUNNER_TEMP="$work" \
        GITHUB_OUTPUT="$work/output" GITHUB_STEP_SUMMARY="$work/summary" \
        GITHUB_EVENT_NAME=workflow_dispatch GITHUB_RUN_ATTEMPT=1 GITHUB_RUN_ID=99 \
        GITHUB_REF=refs/heads/main GITHUB_REPOSITORY=HiDiHo01/ha-Nationaal-Energie-Dashboard \
        GITHUB_REPOSITORY_OWNER=HiDiHo01 GITHUB_REPOSITORY_OWNER_ID=123 \
        GITHUB_ACTOR_ID=123 GITHUB_TRIGGERING_ACTOR=HiDiHo01 \
        GITHUB_SHA="$sha" EXPECTED_SHA="$sha" PACKAGE_VERSION=0.1.0a1 \
        EXPECTED_VERSION=0.1.0a1 EXPECTED_MANIFEST_SHA="$digest" \
        NAME_STATUS=unregistered MOCK_MAIN="$sha" MOCK_APPROVAL_REF="$sha" MOCK_TAG_TYPE=commit \
        MOCK_CI=success MOCK_CI_SHA="$sha" MOCK_ENV=present MOCK_BRANCH=main \
        MOCK_BRANCH_TYPE=branch MOCK_REVIEWER=123 MOCK_SELF_REVIEW=false \
        MOCK_REVIEW_STATE=approved MOCK_COMMENT="Authorize ned-api 0.1.0a1 $sha $digest" \
        MOCK_APPROVER=123 MOCK_REVIEW_ENV=pypi MOCK_NAME=unregistered \
        "$@" bash "$root/scripts/check_pypi_gate.sh" "$check"
}
count=0
expect() {
    local expected="$1"
    local check="$2"
    shift 2
    local actual=0
    run_check "$check" "$@" > "$work/result" 2>&1 || actual=$?
    if [[ "$expected" == pass ]]; then
        [[ "$actual" -eq 0 ]] || { cat "$work/result"; exit 1; }
    else
        [[ "$actual" -ne 0 ]] || { echo "Unexpected authorization: $*"; exit 1; }
    fi
    count=$((count + 1))
}
expect pass release_gate
expect pass release_gate NAME_STATUS=matching-project
expect pass release_gate MOCK_CI=late-success
expect deny release_gate GITHUB_EVENT_NAME=pull_request
expect deny release_gate GITHUB_REF=refs/heads/feature
expect deny release_gate GITHUB_REPOSITORY=other/fork
expect deny release_gate GITHUB_ACTOR_ID=456
expect deny release_gate GITHUB_TRIGGERING_ACTOR=other
expect deny release_gate EXPECTED_SHA=
expect deny release_gate EXPECTED_SHA="$other"
expect deny release_gate EXPECTED_VERSION=0.1.0
expect deny release_gate NAME_STATUS=unknown
expect deny release_gate NAME_STATUS=registered-conflict
expect deny release_gate MOCK_MAIN="$other"
expect deny release_gate MOCK_APPROVAL_REF=missing
expect deny release_gate MOCK_APPROVAL_REF="$other"
expect deny release_gate MOCK_TAG_TYPE=tag
expect deny release_gate MOCK_CI=failure
expect deny release_gate MOCK_CI=package-fail
expect deny release_gate MOCK_CI=late-failure
expect deny release_gate MOCK_CI=pending
expect deny release_gate MOCK_CI=truncated
expect deny release_gate MOCK_CI=missing
expect deny release_gate MOCK_CI=missing-time
expect deny release_gate MOCK_CI=current-run
expect deny release_gate MOCK_CI=pr
expect deny release_gate MOCK_CI_SHA="$other"
expect deny release_gate MOCK_ENV=missing
expect deny release_gate MOCK_REVIEWER=456
expect deny release_gate MOCK_SELF_REVIEW=true
expect deny release_gate MOCK_BRANCH="*"
expect deny release_gate MOCK_BRANCH_TYPE=tag
expect deny release_gate GITHUB_RUN_ATTEMPT=2

expect pass owner_approval
expect deny owner_approval MOCK_REVIEW_STATE=rejected
expect deny owner_approval MOCK_APPROVER=456
expect deny owner_approval MOCK_REVIEW_ENV=other
expect deny owner_approval MOCK_COMMENT="Authorize ned-api 0.1.0a1 $sha"
expect deny owner_approval EXPECTED_MANIFEST_SHA="$(printf 'b%.0s' {1..64})"
expect deny owner_approval GITHUB_RUN_ATTEMPT=2

for pair in unregistered:unregistered matching:matching-project existing:registered-conflict other:registered-conflict malformed:registered-conflict unavailable:unknown outage:unknown; do
    : > "$work/output"
    expect pass name_check "MOCK_NAME=${pair%%:*}"
    grep -Fxq "status=${pair#*:}" "$work/output"
done

mkdir -p release/dist
wheel=release/dist/ned_api-0.1.0a1-py3-none-any.whl
sdist=release/dist/ned_api-0.1.0a1.tar.gz
printf 'wheel fixture\n' > "$wheel"
printf 'sdist fixture\n' > "$sdist"
(cd release && sha256sum dist/* > SHA256SUMS)
manifest_sha=$(sha256sum release/SHA256SUMS | cut -d " " -f 1)
expect pass artifact_check EXPECTED_MANIFEST_SHA="$manifest_sha"
expect deny artifact_check
printf 'tampered\n' >> "$wheel"
expect deny artifact_check EXPECTED_MANIFEST_SHA="$manifest_sha"
printf 'wheel fixture\n' > "$wheel"
mkdir release/dist/unexpected
expect deny artifact_check EXPECTED_MANIFEST_SHA="$manifest_sha"
rmdir release/dist/unexpected
mv "$wheel" "$work/wheel"
ln -s "$work/wheel" "$wheel"
expect deny artifact_check EXPECTED_MANIFEST_SHA="$manifest_sha"
rm "$wheel"
mv "$work/wheel" "$wheel"
printf 'extra\n' > release/dist/extra
expect deny artifact_check EXPECTED_MANIFEST_SHA="$manifest_sha"
rm release/dist/extra
(cd release && sha256sum dist/ned_api-0.1.0a1.tar.gz > SHA256SUMS && cp SHA256SUMS "$work/duplicate" && cat "$work/duplicate" >> SHA256SUMS)
bad_manifest_sha=$(sha256sum release/SHA256SUMS | cut -d " " -f 1)
expect deny artifact_check EXPECTED_MANIFEST_SHA="$bad_manifest_sha"
echo "All $count synthetic publication-gate, name, approval and artifact scenarios passed; no publication attempted."
