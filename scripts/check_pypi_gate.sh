#!/usr/bin/env bash
# Fail closed before any publishing job obtains an OIDC token.
set -euo pipefail

deny() {
    echo "::error::PyPI publication denied: $1" >&2
    exit 1
}

[[ "$GITHUB_EVENT_NAME" == workflow_dispatch ]] || deny "manual dispatch required"
[[ "$GITHUB_RUN_ATTEMPT" == 1 ]] || deny "new dispatch required after retry"
[[ "$GITHUB_REF" == refs/heads/main ]] || deny "main required"
[[ "$GITHUB_REPOSITORY" == HiDiHo01/ha-Nationaal-Energie-Dashboard ]] || deny "canonical repository required"
[[ "$GITHUB_ACTOR" == "$GITHUB_REPOSITORY_OWNER" && "$TRIGGERING_ACTOR" == "$GITHUB_REPOSITORY_OWNER" ]] || deny "owner dispatch required"
[[ "$GITHUB_SHA" =~ ^[0-9a-f]{40}$ && "$APPROVED_SHA" == "$GITHUB_SHA" && "$EXPECTED_SHA" == "$GITHUB_SHA" ]] || deny "exact SHA approval required"
[[ "$EXPECTED_VERSION" == "$PACKAGE_VERSION" && -n "$PACKAGE_VERSION" ]] || deny "exact version required"
[[ "$NAME_STATUS" == unregistered || "$NAME_STATUS" == matching-project ]] || deny "name or version not cleared"

main_sha=$(gh api "repos/$GITHUB_REPOSITORY/git/ref/heads/main" --jq .object.sha)
[[ "$main_sha" == "$GITHUB_SHA" ]] || deny "main advanced"
# Check exact main runs, not PR merge-ref results or old successful attempts.
for workflow in ci.yaml hassfest.yaml; do
    runs=$(gh api "repos/$GITHUB_REPOSITORY/actions/workflows/$workflow/runs?head_sha=$GITHUB_SHA&branch=main&per_page=100")
    jq -e --arg sha "$GITHUB_SHA" '
        [.workflow_runs[] | select(.head_sha == $sha and .head_branch == "main"
          and (.event == "push" or .event == "workflow_dispatch"))]
        | sort_by(.created_at, .run_attempt) | last
        | .status == "completed" and .conclusion == "success"
    ' <<< "$runs" >/dev/null || deny "$workflow exact-main check not successful"
done
# Missing environment, unavailable API, or absent owner approval must fail closed.
environment=$(gh api "repos/$GITHUB_REPOSITORY/environments/pypi")
jq -e --arg owner "$GITHUB_REPOSITORY_OWNER" '
    .name == "pypi"
    and any(.protection_rules[]?; .type == "required_reviewers"
      and any(.reviewers[]?; .type == "User"
        and ((.reviewer.login // "") | ascii_downcase) == ($owner | ascii_downcase)))
    and .deployment_branch_policy.custom_branch_policies == true
    and .deployment_branch_policy.protected_branches == false
' <<< "$environment" >/dev/null || deny "protected owner-reviewed environment required"
policies=$(gh api "repos/$GITHUB_REPOSITORY/environments/pypi/deployment-branch-policies")
jq -e '
    .total_count == 1
    and .branch_policies[0].name == "main"
    and .branch_policies[0].type == "branch"
' <<< "$policies" >/dev/null || deny "environment must allow only the main branch"

echo "Exact main CI and owner configuration verified; environment approval still required."
