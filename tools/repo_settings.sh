#!/usr/bin/env bash
# The GitHub settings from SECURITY.md, applied in one go (SEC-02). Claude sessions can't change repo settings,
# so CJ runs this on a computer with the GitHub CLI logged in (gh auth login) as an owner of the repo.
#   bash tools/repo_settings.sh            general, security, Actions, Pages, CodeQL
#   bash tools/repo_settings.sh ruleset    the `main` protection (SEC-05): only after the first PR has merged and CodeQL
#                                          has run once, or it blocks the first PR
# Safe to run again. Check each setting on GitHub afterwards.
set -u
R=tkd-dad/all-star-rising
run(){ echo "== $1"; shift; "$@" >/dev/null && echo "   done" || echo "   FAILED: set this one by hand (SECURITY.md)"; }

if [ "${1:-}" = ruleset ]; then
  run "main ruleset (SEC-05)" gh api -X POST repos/$R/rulesets --input - <<'JSON'
{"name":"main","target":"branch","enforcement":"active","bypass_actors":[],
 "conditions":{"ref_name":{"include":["~DEFAULT_BRANCH"],"exclude":[]}},
 "rules":[{"type":"deletion"},{"type":"non_fast_forward"},
  {"type":"pull_request","parameters":{"required_approving_review_count":0,"dismiss_stale_reviews_on_push":false,
    "require_code_owner_review":false,"require_last_push_approval":false,"required_review_thread_resolution":true,
    "allowed_merge_methods":["squash"]}},
  {"type":"required_status_checks","parameters":{"strict_required_status_checks_policy":true,"do_not_enforce_on_create":false,
    "required_status_checks":[{"context":"build","integration_id":15368}]}},
  {"type":"code_scanning","parameters":{"code_scanning_tools":[{"tool":"CodeQL","alerts_threshold":"errors","security_alerts_threshold":"high_or_higher"}]}}]}
JSON
  exit
fi

run "squash merges only, delete branches after merge, wiki off" \
  gh api -X PATCH repos/$R -F allow_squash_merge=true -F allow_merge_commit=false -F allow_rebase_merge=false -F delete_branch_on_merge=true -F has_wiki=false
run "secret scanning + push protection (SEC-12)" sh -c "echo '{\"security_and_analysis\":{\"secret_scanning\":{\"status\":\"enabled\"},\"secret_scanning_push_protection\":{\"status\":\"enabled\"}}}' | gh api -X PATCH repos/$R --input -"
run "private vulnerability reporting (SEC-13)" gh api -X PUT repos/$R/private-vulnerability-reporting
run "Actions token read-only" gh api -X PUT repos/$R/actions/permissions/workflow -f default_workflow_permissions=read -F can_approve_pull_request_reviews=false
run "approval for all outside contributors' PRs" gh api -X PUT repos/$R/actions/permissions/fork-pr-contributor-approval -f approval_policy=all_external_contributors
run "Pages from GitHub Actions (TECH-02)" gh api -X POST repos/$R/pages -f build_type=workflow
run "CodeQL default setup, Extended queries" gh api -X PATCH repos/$R/code-scanning/default-setup -f state=configured -f query_suite=extended
echo; echo "Next: Settings → Secrets and variables → Actions → PRIVATE_WORDS (SEC-12). After the first PR merges: bash tools/repo_settings.sh ruleset"
