# All Star Rising changelog

Newest first: one entry per pull request, and the version is the PR number (REL-01).

Entry format:

```
## <PR number> · <YYYY-MM-DD merge date> · <silent|normal|big>[ · <screen to open>]
Title: <big updates only: the headline>
- App: <one plain line for the app, second person, what you can do now>
- <plain notes for the repo>
```

- **silent**: repo only (fixes nobody needs to read about). No `App:` lines.
- **normal**: 1–3 `App:` lines.
- **big**: `Title:` plus 2–4 `App:` lines.

The PR check fails without an entry for the PR's number (REL-01). Put the entry on top; when merging, keep it
on top of anything that merged meanwhile and set the date to the merge day.

## 1 · 2026-12-08 · silent
- Repo setup copied from shark-chase: build + test + deploy workflow, checks, decision ledger, security checklist, CLAUDE.md. The app is a "Coming soon" page.
