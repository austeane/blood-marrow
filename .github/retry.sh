#!/bin/sh
# Starts the failed jobs of a run again if they failed only because GitHub had no machine free.
# usage: retry.sh RUN_ID (needs GH_TOKEN and GITHUB_REPOSITORY; with DRY_RUN=1 it only says what it would do)
set -eu
api=repos/$GITHUB_REPOSITORY/actions
run=$(gh api "$api/runs/$1" --jq '[.workflow_id, .head_branch, .run_attempt] | @tsv')
workflow=$(printf %s "$run" | cut -f1) branch=$(printf %s "$run" | cut -f2) attempt=$(printf %s "$run" | cut -f3)

if [ "$attempt" -ge 12 ]; then echo "tried $attempt times, giving up"; exit 0; fi
# A newer run on the branch makes this one pointless, and in a pull request this one would stop it.
newest=$(gh api -X GET "$api/workflows/$workflow/runs" -f branch="$branch" -F per_page=1 --jq '.workflow_runs[0].id')
if [ "$newest" != "$1" ]; then echo "run $newest is newer"; exit 0; fi

jobs=$(gh api --paginate "$api/runs/$1/jobs?per_page=100" --jq '.jobs[] | select(.conclusion != "success" and .conclusion != "skipped") | .id')
if [ -z "$jobs" ]; then echo "nothing failed"; exit 0; fi
for job in $jobs; do
  # Somebody who stops a job leaves it without a machine too. Only the note tells them apart.
  none=$(gh api "repos/$GITHUB_REPOSITORY/check-runs/$job/annotations" --jq 'any(.[]; .message | contains("was not acquired by Runner"))')
  if [ "$none" != true ]; then echo "job $job failed for another reason"; exit 0; fi
done

echo "no machine was free in attempt $attempt, starting again"
[ -n "${DRY_RUN:-}" ] || gh api -X POST "$api/runs/$1/rerun-failed-jobs"
