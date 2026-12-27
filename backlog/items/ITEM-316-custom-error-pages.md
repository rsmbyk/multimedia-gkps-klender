---
id: ITEM-316
status: done
title: 'Site-wide custom error pages'
type: feat
priority: P1
effort: S
created: 2026-12-14
updated: 2026-12-14
spec: specs/294-custom-error-pages
branch: feat/294-custom-error-pages
pr: 747
issue: 964
closed_at: 2026-12-14
closed_reason: merged into develop via #747
bump: minor
release_version: 1.52.0
---

# ITEM-316: Site-wide custom error pages

## Summary

An address that does not exist, or a request the server fails to handle,
currently answers with Django's default pages: the plain technical 404/500
in production and the debug pages locally. There is no custom error page
anywhere on the site (`handler404`/`handler500` are unset and no
`404.html`/`500.html` template exists), so a stale bookmark, a mistyped
link, or a server error shows the congregation and the operator a bare
framework page instead of one in the site's own design language.

## Notes

- Owner request 2026-12-14, verbatim: "can you add site-wide custom error
  page to handle errors?"
- Precedent: the maintenance notice (spec 003) is a standalone page in the
  design language (`reading/maintenance.html`, `.maintenance*` classes in
  `components.css`) — the error page reuses that card, outside the reading
  shell, so it cannot fail with the shell.
- Not every error is a browser navigation: `/api/` answers JSON via DRF,
  and reading-shell fetch endpoints raise `Http404` for JavaScript
  (`multimedia/web/reading/goto.py`, `verses.py`). Those keep a JSON
  `detail`, never an HTML page.
- Spec number 294: 293 is the latest folder in `specs/`.

## Acceptance sketch

- Given an unknown address opened in a browser (DEBUG off), then the answer
  is 404 in the site's design language, naming the problem in English,
  with a way back home — and no Django technical text.
- Given a view that raises, then the answer is 500 with the same calm page
  and no traceback, exception text or settings leaked; server-side logging
  is unchanged.
- Given a browser request the server refuses (403, 400, 410, and the CSRF
  failure Django answers on write posts), then the same page answers with
  its own copy at the honest status. Other 4xx/5xx stay as today: Django
  has no generic error handler, and the codebase's remaining error
  statuses are machine answers (JSON/DRF/method guards) by design.
- Given a machine request (no `text/html` Accept, including an unmatched
  `/api/` address), then the answer keeps the status and carries a JSON
  `detail` instead of HTML; matched API errors are unchanged.
- Given DEBUG on, then Django's technical pages answer exactly as today.

## Links

- Spec: [294](../../specs/294-custom-error-pages/spec.md)
- Related items: ITEM-004 (maintenance page, spec 003)
