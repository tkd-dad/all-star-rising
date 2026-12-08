# Security

All Star Rising has no server and no accounts: each phone keeps its own data (TECH-01). The real way in is whoever
can change the live app, because merging to `main` ships code to every phone. The decisions are the SEC rows in
[DECISIONS.md](DECISIONS.md).

## Found a problem?

Please don't open a public issue. Use **Report a vulnerability** on this repo's **Security** tab: only the maintainer
sees it (SEC-13).

## Settings only CJ can change (SEC-02)

Claude sessions can't change repo settings. Most of these are one command on a computer with the GitHub CLI logged in:
`bash tools/repo_settings.sh` (then `bash tools/repo_settings.sh ruleset` after the first PR merges).
Tick each box when it's done, so later sessions know what's in place.

### The `tkd-dad` organization
- [ ] Organization **Settings** → **Authentication security** → **Require two-factor authentication**.
- [x] The Claude GitHub App is installed on the organization, with access to `all-star-rising`.

### Repo settings (the script does these)
- [ ] **Settings** → **General** → Pull Requests: squash merging only, **Automatically delete head branches** on.
- [ ] **Settings** → **General** → Features: **Wiki** off.
- [ ] **Settings** → **Pages** → Source: **GitHub Actions** (TECH-02). Then check https://tkd-dad.github.io/all-star-rising/ loads.
- [ ] **Settings** → **Actions** → **General**: Workflow permissions **Read repository contents**; fork pull request
  workflows **Require approval for all external contributors**.
- [ ] **Settings** → **Code security** → **CodeQL analysis**: default setup, query suite **Extended**.
- [ ] Same page → **Secret scanning** and **Push protection** on (SEC-12).
- [ ] Same page → **Private vulnerability reporting** → **Enable** (SEC-13).

### Protect `main` (SEC-05)
- [ ] After the first PR has merged and CodeQL has run once: `bash tools/repo_settings.sh ruleset`. Or by hand:
  **Settings** → **Rules** → **Rulesets** → **New branch ruleset** (or **Import a ruleset** with the JSON exported from
  `swim-dad/shark-chase`): name `main`, Enforcement **Active**, target the default branch, **no bypass list**. Turn on
  **Restrict deletions**, **Block force pushes**, **Require a pull request before merging** (0 approvals, **Require
  conversation resolution**), **Require status checks to pass** → `build`, **Require code scanning results** (CodeQL,
  high or higher).
- In an emergency, set the ruleset to Disabled for a minute, then back to Active.

### Word list (SEC-12)
- [ ] Repo **Settings** → **Secrets and variables** → **Actions** → **New repository secret**, name `PRIVATE_WORDS`,
  one word or phrase per line (`#` lines are ignored): real names, school, club, town.
  - To test the list first: `PRIVATE_WORDS="$(cat words.txt)" python3 tools/word_check.py`. Keep the list out of the repo folder.
