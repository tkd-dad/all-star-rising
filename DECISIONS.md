# All Star Rising decisions

Decision ledger for All Star Rising. Each row is one decision with a permanent ID. Before building, read the
rows for the area you're touching; cite IDs in plans, commits, tests and code comments ("per TECH-03").
Don't undo or change a decision without asking CJ. Any PR that changes behavior a row describes updates
that row in the same PR. How to build (commands, gotchas, file map, working rules) lives in CLAUDE.md.

IDs are permanent: never renumber or reuse one. A real change gets a new ID and the old row moves to
Replaced. Status: `live` (built), `to build` (decided, not built), `partly`. Since: date and the PR that
built it. Test: the test in `tests/` that covers the area (`—` if none yet).
`tests/ledger.py` checks this file on every PR: no duplicate IDs, well-formed rows, and no citations of missing or
replaced IDs. Add a new area to the Areas table before using its prefix.

## Areas

| Prefix | Area | Covers |
|---|---|---|
| TECH | How it's built | no server, single page, hosting, deploys, public repo |
| REL | Versions and release notes | version numbers, CHANGELOG.md |
| SEC | Security | who can change the live app, privacy, the page rule |

## TECH · How it's built

| ID | Decision | Why | Where | Test | Status | Since |
|---|---|---|---|---|---|---|
| TECH-01 | No server and no accounts. Each phone keeps its own data in the browser (localStorage). | Free, private, nothing to run or secure. | — | — | to build | 2026-12-08 |
| TECH-02 | A web app installed from the browser to the Home Screen, hosted on GitHub Pages. | Free to host, updates instantly, no App Store review. | `.github/workflows/pages.yml` | — | partly | 2026-12-08 |
| TECH-03 | The app ships as one self-contained `index.html` built from `app/` by `build.py`, with no frameworks and no runtime libraries. `dist/` stays out of git. | Fast, works offline, nothing to update or break. | `build.py` | `smoke.py` | live | 2026-12-08 |
| TECH-05 | Merging to `main` deploys to the live site; pull requests run the build and tests without deploying. | Every change is reviewed and tested before anyone sees it. | `.github/workflows/pages.yml` | — | live | 2026-12-08 |
| TECH-09 | The repo is public, so no real kids' data, names, schools, clubs or schedules are ever committed. Tests and screenshots use made-up people. Real data lives in `private/` (gitignored). | Privacy of real kids. | `.gitignore` (`private/`) | — | live | 2026-12-08 |

## REL · Versions and release notes

| ID | Decision | Why | Where | Test | Status | Since |
|---|---|---|---|---|---|---|
| REL-01 | Every PR adds a `CHANGELOG.md` entry on top, and the version is the PR number. The PR check fails without an entry for that PR (Dependabot's PRs excepted). | Known before merging, matches GitHub, never bumped by hand; a rule gets forgotten, a failed check doesn't. | `tools/changelog.py`, `.github/workflows/pages.yml` | — | live | 2026-12-08 |

## SEC · Security

| ID | Decision | Why | Where | Test | Status | Since |
|---|---|---|---|---|---|---|
| SEC-02 | `SECURITY.md` holds a click-by-click checklist of the GitHub settings only CJ can change, ticked off as done; `tools/repo_settings.sh` applies most of them in one go. | Settings are easy to forget; sessions read the repo but can't change settings. | `SECURITY.md`, `tools/repo_settings.sh` | — | live | 2026-12-08 |
| SEC-05 | `main` is protected by a GitHub ruleset: changes only through a PR whose `build` check and CodeQL pass, conversations resolved, no force-pushes, no deleting `main`, and no bypass for anyone, admin included. | Merging deploys; this makes "don't merge until CJ says so" enforced, for Claude sessions too. | repo ruleset | — | to build | 2026-12-08 |
| SEC-07 | The deploy's GitHub Actions are pinned to exact commits and Playwright to an exact version; Dependabot opens one grouped PR a month per kind (actions, pip). Checkout doesn't keep the repo token around. | A hijacked action or library could otherwise ship code on the next deploy. | `.github/workflows/pages.yml`, `.github/dependabot.yml`, `tests/requirements.txt` | — | live | 2026-12-08 |
| SEC-08 | The page carries a Content Security Policy: nothing loads from or is sent to another site, and only the page's one inline script runs (by its hash, filled in by `build.py`; no inline handlers, no eval). | Second line of defense if an escaping bug slips in. | `app/index.html`, `build.py` | `smoke.py` | live | 2026-12-08 |
| SEC-12 | Real names never reach the public repo: a private word list is kept as the `PRIVATE_WORDS` GitHub secret, and the check on every PR and deploy fails if a word appears anywhere in the repo, without printing it. With no list set it passes with a note. Secret scanning and push protection are on. | TECH-09 relies on care; a check doesn't forget. | `tools/word_check.py`, `.github/workflows/pages.yml`, repo secret | — | partly | 2026-12-08 |
| SEC-13 | GitHub private vulnerability reporting is on, and `SECURITY.md` says how to report a problem. | A public issue would tell everyone how to attack the app before it's fixed. | repo settings, `SECURITY.md` | — | to build | 2026-12-08 |
| SEC-14 | Claude sessions never add a connection to another site, an outside script or library, loosen the page rule (SEC-08) or widen the deploy's permissions without asking CJ first. | Keeps SEC-05–08 from being quietly undone by a "small fix". | CLAUDE.md | — | live | 2026-12-08 |

## Later

| ID | Idea | Call | Why / what would bring it back | Since |
|---|---|---|---|---|

## Open questions

| ID | Question | Raised |
|---|---|---|

## Replaced

| ID | Old decision | Replaced by | When |
|---|---|---|---|
