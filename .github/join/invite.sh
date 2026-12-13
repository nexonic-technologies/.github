#!/usr/bin/env bash
# Handles join requests: one issue (ISSUE set) or every request still waiting (scheduled run).
set -euo pipefail
REPO="${GITHUB_REPOSITORY}"
MIN_AGE_DAYS=14     # skip brand-new accounts (spam)
DAILY_LIMIT=20      # GitHub limits how many invites an organization may send per day

if [ -z "${ORG_TOKEN:-}" ]; then
  # No invite token yet: leave the requests open and skip quietly instead of failing every run.
  echo "::warning::ORG_INVITE_TOKEN is not set. Add it under Settings > Secrets and variables > Actions to send invites."
  exit 0
fi
org() { GH_TOKEN="$ORG_TOKEN" gh api "$@"; }

for l in "join-request:6366F1" "join-invited:22C55E" "join-waiting:F97316" "join-declined:9CA3AF"; do
  gh label create "${l%%:*}" --color "${l##*:}" --repo "$REPO" --force >/dev/null 2>&1 || true
done

reply() { gh issue comment "$1" --repo "$REPO" --body "$2" >/dev/null; }
finish() { gh issue edit "$1" --repo "$REPO" --add-label "$2" --remove-label join-waiting >/dev/null 2>&1 || true
           gh issue close "$1" --repo "$REPO" --reason "$3" >/dev/null; }

team_id=$(org "orgs/$ORG/teams/$TEAM" --jq .id)
sent_today=$(org "orgs/$ORG/invitations" --paginate --jq \
  "[.[] | select(.created_at > \"$(date -u -d '24 hours ago' +%Y-%m-%dT%H:%M:%SZ)\")] | length" | awk '{s+=$1} END {print s+0}')

handle() {
  local n="$1" login id created age
  login=$(gh issue view "$n" --repo "$REPO" --json author --jq .author.login)
  id=$(gh api "users/$login" --jq .id)
  created=$(gh api "users/$login" --jq .created_at)
  age=$(( ( $(date -u +%s) - $(date -u -d "$created" +%s) ) / 86400 ))

  if [ "$age" -lt "$MIN_AGE_DAYS" ]; then
    reply "$n" "Thanks @$login! Your GitHub account is quite new, so we can't send an invite yet. Please ask again once it is $MIN_AGE_DAYS days old."
    finish "$n" join-declined "not planned"; return
  fi
  if org "orgs/$ORG/members/$login" --silent >/dev/null 2>&1; then
    reply "$n" "@$login, you're already a member. Welcome back!"
    finish "$n" join-invited completed; return
  fi
  if org "orgs/$ORG/invitations" --paginate --jq '.[].login' | grep -qix "$login"; then
    reply "$n" "@$login, an invite is already waiting for you: accept it at https://github.com/orgs/$ORG/invitation"
    finish "$n" join-invited completed; return
  fi
  if [ "$sent_today" -ge "$DAILY_LIMIT" ]; then
    gh issue edit "$n" --repo "$REPO" --add-label join-waiting >/dev/null
    if [ "${GITHUB_EVENT_NAME}" = "issues" ]; then
      reply "$n" "Thanks @$login! We've reached today's invite limit, so yours goes out automatically within a day."
    fi
    return
  fi
  org -X POST "orgs/$ORG/invitations" -F invitee_id="$id" -f role=direct_member -F "team_ids[]=$team_id" >/dev/null
  sent_today=$((sent_today + 1))
  reply "$n" "Welcome @$login! 🎉 Your invite is on its way. Accept it from your email or at https://github.com/orgs/$ORG/invitation, then you can show the Nexonic badge on your profile under *Organizations*.

Tip: click **Follow** on https://github.com/$ORG so new releases show up in your GitHub feed."
  finish "$n" join-invited completed
}

if [ -n "${ISSUE:-}" ]; then
  handle "$ISSUE"
else
  for n in $(gh issue list --repo "$REPO" --state open --label join-waiting --json number --jq '.[].number'); do
    handle "$n"
  done
fi
