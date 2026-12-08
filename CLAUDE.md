# All Star Rising

<!-- TODO (CJ): one paragraph on what the app is, who it's for, and the core idea. -->

A single-page web app (PWA) hosted on GitHub Pages. There is no server and no account: every phone keeps its own data
in localStorage (TECH-01).

## Commands

```bash
python3 build.py                   # app/ -> dist/ (one self-contained index.html, TECH-03)
python3 tests/run_all.py           # all tests against dist/ (Playwright + Chromium)
python3 tests/run_all.py smoke     # one test
python3 tests/ledger.py            # DECISIONS.md check only (no browser)
python3 tools/changelog.py <PR>    # the PR check: CHANGELOG.md has an entry for that PR (REL-01)
PRIVATE_WORDS="$(cat list.txt)" python3 tools/word_check.py   # SEC-12: fails if a private word is in the repo (never prints it)
python3 -m http.server -d dist 8000   # preview at http://localhost:8000
bash tools/repo_settings.sh        # on CJ's computer: applies the GitHub settings in SECURITY.md (sessions can't)
```

Test setup, once: `pip install -r tests/requirements.txt && python -m playwright install chromium` (Playwright is pinned, SEC-07).
Tests write screenshots to `tests/out/`. **Look at them** after visual changes.

Deploying is automatic: `.github/workflows/pages.yml` builds, runs the tests, and publishes `dist/` to GitHub Pages
(https://tkd-dad.github.io/all-star-rising/) on every push to `main`. Pull requests run the build and tests as a check
without deploying. `dist/` stays out of git.

This repo is public: never commit real kids' data, names, schools, clubs or schedules (TECH-09). Tests and fixtures use
made-up people.

## How we work (CJ's standing instructions)

- **Branch and PR for every change.** Work on a `claude/<topic>` branch, open a PR into `main`, and **don't merge until CJ
  says so** ("merge it"). Merging to `main` deploys to the live site. After merging, wait for the Pages run and say it's live.
- **Mock up first for big visual changes** (new screens, layout reworks); for small fixes, build it and show screenshots.
  Look at the screenshots yourself before saying something works (phone 390px wide and computer 1280px).
- **Review before opening a PR:** run `/code-review` on the branch, fix what's real, and say in the PR what it found.
- **Run the full suite before opening a PR**, with `private/` moved out of the repo while it runs, then put it back:
  `mv private /tmp/private_hold && python3 tests/run_all.py; mv /tmp/private_hold private` (check `private/` is back,
  even if the run is interrupted). A test passes when its last line is `[]`. Add or update tests for what you change.
- `private/` holds real data: gitignored, never committed, published, uploaded or quoted.
- **Decisions live in [DECISIONS.md](DECISIONS.md)**, a ledger with an ID per decision (product and technical).
  Read the rows for the area you're touching before building; cite IDs (e.g. TECH-03) in commits, tests and code
  comments; don't undo a decision without asking. Any PR that changes behavior a row describes updates that row in
  the same PR, or stops and asks.
- **Spot decisions as you work and put them on the ledger.** A decision is anything that changes what the app does, how
  it looks or reads, or a technical choice someone could reasonably make differently that ripples through the app: calls
  CJ makes in chat and calls you make while building. Not decisions: bug fixes that restore intended behavior, refactors,
  test and tooling changes.
  - Rows go in the same PR as the code (format and ID rules at the top of DECISIONS.md). A real change gets a new ID and
    the old row moves to Replaced. Calls you made yourself still get rows, flagged in the PR as "decided while building,
    please confirm".
  - Every PR description has a **Decisions** section, even if it says "none": rows added, changed (old → new) and
    replaced, by ID. Say the same in a line when you report the PR.
  - Bigger or fuzzier questions (a new feature, a rework) go through `/think-tank` first.
- **Before merging, bring the branch up to date with `main`.** Merge main into the branch, fix any conflicts, and rerun
  the full suite. Ledger IDs collide when two PRs both took the "next free" ID: renumber the newer PR's rows and note it
  in the PR. `tests/ledger.py` fails on duplicate IDs, malformed rows, and citations of missing or replaced IDs.
- **Every PR adds a `CHANGELOG.md` entry** on top: `## <PR number> · <date> · <silent|normal|big>` (format at the top
  of the file). The PR number is the version (REL-01), so open the PR first, then add the entry. When opening a PR, show
  CJ the `App:` lines word for word and the level in the reply. Before merging: merge `main`, keep this PR's entry on
  top, set its date to the merge day. The PR check fails without an entry.
- Keep CLAUDE.md current with how-to knowledge (commands, build, files, gotchas) in the same PR as the change.
- **Security rules (SEC-14).** Never add a connection to another site, an outside script or library, loosen the
  page rule (SEC-08), or widen the deploy workflow's permissions without asking CJ first. `SECURITY.md` has the
  checklist of GitHub settings only CJ can change; tick items there when CJ says they're done.
- Plain, short replies; say what changed, what was checked, and what CJ needs to do.

## How the build works

`build.py` reads `app/index.html`, fills `__CSP__` with the page rule (SEC-08: the one inline `<script>` runs by its
sha256 hash; with no script, `script-src 'none'`), and writes `dist/index.html`. Everything else in `app/` is copied
as is. The build fails if any `__PLACEHOLDER__` is left, if there's more than one inline script, or a `<script src>`.

## Files

```
app/index.html       the page (placeholder for now)
build.py             app/ -> dist/
DECISIONS.md         decision ledger: what the app does and why (read before building)
CHANGELOG.md         one entry per PR; the PR number is the version (REL-01)
SECURITY.md          checklist of CJ's GitHub settings, how to report a problem
tests/run_all.py     runs every test; tests/smoke.py (page opens at 390px and 1280px, no errors, no outside requests),
                     tests/ledger.py (DECISIONS.md check)
tools/changelog.py   the CHANGELOG.md PR check
tools/word_check.py  SEC-12 word check (runs in pages.yml with the PRIVATE_WORDS secret)
tools/repo_settings.sh  the SECURITY.md settings as gh commands, for CJ to run
private/             real data (gitignored, never committed)
```

## Gotchas

- **The page rule (SEC-08).** Only the one inline `<script>` runs, by hash: no `onclick=`-style attributes (use
  addEventListener), no second `<script>`, no `eval`/`new Function`/string timers, no outside URLs in `src`/`url()`.
  Anything that rewrites the built page's script must recompute the hash, or the page silently does nothing.
- Claude sessions can't change repo settings (GitHub's proxy refuses them, even with admin rights): put the change in
  `tools/repo_settings.sh` / `SECURITY.md` for CJ.
