#!/usr/bin/env bash
# Applies the repository settings that policy/pull-request.md requires, then reads each setting
# back and compares it with the ruleset files. Safe to run again. Run it as a repository
# administrator, for example in a Codespace: it installs gh when gh is missing, signs in when no
# login exists, and ignores the token of the Codespace, which cannot change repository settings.
#
# Usage: scripts/protect-repository.sh [OWNER/NAME]
# Without an argument, the script takes OWNER/NAME from the origin remote.
set -euo pipefail

# gh without the integration token that Codespaces sets: the token overrides the login of gh and
# has no administration permission.
ghx() { env -u GITHUB_TOKEN -u GH_TOKEN gh "$@"; }

die() { printf 'error: %s\n' "$*" >&2; exit 1; }

ensure_gh() {
  command -v gh > /dev/null && return
  command -v apt-get > /dev/null || die "gh is missing. Install the GitHub CLI (https://cli.github.com) and run this script again."
  echo "gh is missing. Installing it with apt-get."
  local sudo=()
  if [ "$(id -u)" != 0 ]; then
    command -v sudo > /dev/null || die "installing gh needs root or sudo"
    sudo=(sudo)
  fi
  "${sudo[@]+"${sudo[@]}"}" apt-get update -qq
  "${sudo[@]+"${sudo[@]}"}" apt-get install -y -qq gh
}

ensure_login() {
  ghx auth status > /dev/null 2>&1 && return
  echo "No GitHub login found. Starting the browser login: open the link and enter the code."
  ghx auth login --hostname github.com --git-protocol https --web
}

repository_from_origin() {
  git remote get-url origin | sed -e 's#^.*github\.com[:/]##' -e 's#\.git$##'
}

ruleset_name() { sed -n '/"name"/{s/.*"name": *"\([^"]*\)".*/\1/p;q;}' "$1"; }

ruleset_id() { ghx api "repos/$repo/rulesets" --jq ".[] | select(.name == \"$1\") | .id"; }

apply_ruleset() {
  local file="$1" name id
  name="$(ruleset_name "$file")"
  [ -n "$name" ] || die "$file has no ruleset name"
  id="$(ruleset_id "$name")"
  if [ -n "$id" ]; then
    ghx api "repos/$repo/rulesets/$id" --method PUT --input "$file" > /dev/null
  else
    ghx api "repos/$repo/rulesets" --method POST --input "$file" > /dev/null
  fi
}

apply_settings() {
  local file reviewer
  for file in .github/rulesets/*.json; do
    apply_ruleset "$file"
  done
  reviewer="$(ghx api user --jq .id)"
  printf '{"reviewers":[{"type":"User","id":%s}],"prevent_self_review":false}' "$reviewer" \
    | ghx api "repos/$repo/environments/release" --method PUT --input - > /dev/null
  ghx api "repos/$repo/actions/permissions/workflow" --method PUT \
    -f default_workflow_permissions=read -F can_approve_pull_request_reviews=false > /dev/null
  printf '%s' '{"security_and_analysis":{"secret_scanning":{"status":"enabled"},"secret_scanning_push_protection":{"status":"enabled"}}}' \
    | ghx api "repos/$repo" --method PATCH --input - > /dev/null
  ghx api "repos/$repo/private-vulnerability-reporting" --method PUT > /dev/null
  # Security updates need the alerts.
  ghx api "repos/$repo/vulnerability-alerts" --method PUT > /dev/null
  ghx api "repos/$repo/automated-security-fixes" --method PUT > /dev/null
}

failed=0

# check LABEL FOUND EXPECTED: prints one result line and remembers a difference.
check() {
  if [ "$2" = "$3" ]; then
    echo "ok   $1"
  else
    echo "FAIL $1: found '$2', expected '$3'"
    failed=1
  fi
}

# read_setting PATH JQ: the value that GitHub holds now, or `unavailable`.
read_setting() { ghx api "$1" --jq "$2" 2> /dev/null || echo unavailable; }

check_ruleset() {
  local file="$1" name id live rule_types file_types file_count live_count
  name="$(ruleset_name "$file")"
  id="$(ruleset_id "$name")"
  if [ -z "$id" ]; then
    check "ruleset $name exists" missing present
    return
  fi
  live="repos/$repo/rulesets/$id"
  check "ruleset $name is active" "$(read_setting "$live" .enforcement)" active
  rule_types='[.rules[].type] | sort | join(",")'
  file_types="$(grep -o '"type": *"[a-z_]*"' "$file" | sed 's/.*"\([a-z_]*\)"$/\1/' | LC_ALL=C sort | paste -sd, -)"
  check "ruleset $name rules" "$(read_setting "$live" "$rule_types")" "$file_types"
  file_count="$(sed -n 's/.*"required_approving_review_count": *\([0-9][0-9]*\).*/\1/p' "$file")"
  if [ -n "$file_count" ]; then
    live_count='[.rules[] | select(.type == "pull_request") | .parameters.required_approving_review_count][0] // "none"'
    check "ruleset $name approvals" "$(read_setting "$live" "$live_count")" "$file_count"
  fi
}

check_settings() {
  local file reviewers
  for file in .github/rulesets/*.json; do
    check_ruleset "$file"
  done
  reviewers='[.protection_rules[] | select(.type == "required_reviewers")] | length'
  check "release environment has a required reviewer" \
    "$(read_setting "repos/$repo/environments/release" "$reviewers")" 1
  check "workflow token is read-only" \
    "$(read_setting "repos/$repo/actions/permissions/workflow" .default_workflow_permissions)" read
  check "secret scanning" \
    "$(read_setting "repos/$repo" .security_and_analysis.secret_scanning.status)" enabled
  check "secret scanning push protection" \
    "$(read_setting "repos/$repo" .security_and_analysis.secret_scanning_push_protection.status)" enabled
  check "private vulnerability reporting" \
    "$(read_setting "repos/$repo/private-vulnerability-reporting" .enabled)" true
  check "Dependabot security updates" \
    "$(read_setting "repos/$repo" .security_and_analysis.dependabot_security_updates.status)" enabled
}

cd "$(git -C "$(dirname "${BASH_SOURCE[0]}")" rev-parse --show-toplevel)"
ensure_gh
ensure_login
repo="${1:-$(repository_from_origin)}"
[ "$(ghx api "repos/$repo" --jq .permissions.admin)" = true ] \
  || die "this login has no administration rights on $repo"

echo "Applying the settings of $repo."
apply_settings
echo "Reading the settings back."
check_settings
if [ "$failed" = 0 ]; then
  echo "All settings are in place. To remove the stored GitHub login, run: gh auth logout"
else
  die "at least one setting differs from the repository files"
fi
