#!/usr/bin/env bash
# Fleet-wide credit usage per user, for before/after rollout comparison.
#
#   ./fetch-usage.sh org  my-org      2026-08-01 2026-08-28  > before.csv
#   ./fetch-usage.sh ent  my-ent      2026-09-01 2026-09-28  > after.csv
#
# Requires: gh (authenticated), jq.
# Scopes:  org  -> read:org        + "View Organization Copilot Metrics"
#          ent  -> read:enterprise + "View Enterprise Copilot Metrics"
#                  (or manage_billing:copilot)
#
# ai_credits_used is an overall per-user total. It is NOT broken down by model,
# feature, or surface — so this shows fleet direction, not attribution.
set -euo pipefail

scope="${1:?usage: fetch-usage.sh <org|ent> <slug> <start YYYY-MM-DD> <end YYYY-MM-DD>}"
slug="${2:?missing org/enterprise slug}"
start="${3:?missing start date}"
end="${4:?missing end date}"

case "$scope" in
  org) base="/orgs/$slug/copilot/metrics/reports/users-1-day" ;;
  ent) base="/enterprises/$slug/copilot/metrics/reports/users-1-day" ;;
  *)   echo "scope must be 'org' or 'ent'" >&2; exit 2 ;;
esac

echo "date,user,ai_credits_used"

d="$start"
while [[ "$d" < "$end" || "$d" == "$end" ]]; do
  # Stage 1: ask for the report -> get signed download_links
  links=$(gh api -H "X-GitHub-Api-Version: 2026-03-10" \
            "$base?day=$d" 2>/dev/null | jq -r '.download_links[]?' || true)

  if [[ -z "$links" ]]; then
    echo "no report for $d (not yet generated, or no access)" >&2
  else
    # Stage 2: follow each signed URL and pull the per-user credit totals
    while IFS= read -r url; do
      [[ -z "$url" ]] && continue
      curl -sL --fail "$url" \
        | jq -r --arg d "$d" '
            (if type == "array" then .[] else (.users[]? // .) end)
            | select(.ai_credits_used != null)
            | [$d, (.login // .user_login // .user // "unknown"), .ai_credits_used]
            | @csv' || echo "failed to parse report for $d" >&2
    done <<< "$links"
  fi

  d=$(date -j -v+1d -f "%Y-%m-%d" "$d" "+%Y-%m-%d" 2>/dev/null \
      || date -d "$d + 1 day" "+%Y-%m-%d")
done
