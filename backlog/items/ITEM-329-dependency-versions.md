---
id: ITEM-329
status: done
title: 'Move the app to supported dependency versions'
type: chore
priority: P0
effort: L
created: 2026-12-16
updated: 2026-12-16
spec: 305-dependency-versions
branch: chore/305-dependency-versions
pr: 969
issue: 968
closed_at: 2026-12-16
closed_reason: merged into develop via #969
bump: major
release_version: 1.52.0
---

# ITEM-329: Move the app to supported dependency versions

## Summary

`requirements.txt` pins Django 4.0.1 (LTS ended March 2023), DRF 3.13.1, gunicorn 20.1.0, sqlparse 0.4.2, Pygments 2.11.2, Markdown 3.3.6 and pypdf 5.9.0. Those pins carry 110 distinct open Dependabot advisories — 5 critical, 38 high, 57 medium, 10 low — including current Django SQL injection and DRF auth/parser issues. The slice moves each package to the newest release that clears its advisories, bumps `asgiref` (required by Django 5.2), and adds a grouped Dependabot config so updates arrive as one weekly PR instead of 220 open alerts.

## Notes

- 220 alert records are 110 distinct advisories counted twice (`requirements-dev.txt` is `-r requirements.txt`).
- Django moves 4.0.1 → 5.2.17 (LTS). 6.1 is current but is a further major jump, deferred.
- pypdf moves 5.9.0 → 6.21.4 — the line that clears all 67 pypdf advisories; 7.x deferred for the same reason.
- The PDFs `pypdf` reads are LibreOffice-generated (`_valid_display_pdf`, `multimedia/local_media.py:567`), not user uploads; the risk is parser hardening, not a direct upload path.
- Supporting pins (`django-filter` 21.1, `django-guardian` 2.4.0, `drf-dynamic-fields` 0.3.1) are not themselves advised against but must be checked for Django 5.2 compatibility; bump them only if the suite forces it.

## Acceptance sketch

- `manage.py check` clean, the unit suite green, and the Playwright smoke set green on the branch.
- Every one of the seven packages reports zero open Dependabot advisories after the bump.
- `.github/dependabot.yml` groups pip updates weekly and opens one PR per week.

## Links

- Spec: [305-dependency-versions](../../specs/305-dependency-versions/spec.md)
- Related: [ITEM-324](../../items/ITEM-324-stale-page-false-positives.md)