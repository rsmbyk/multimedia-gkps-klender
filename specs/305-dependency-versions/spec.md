# Specification: dependency versions on supported releases

- **Slice**: 305-dependency-versions
- **Capability**: `deployment` — new requirement R2; R1 (forwarded HTTPS is secure) is untouched
- **Status**: Draft
- **Owner**: not yet accepted (gate 1 pending)

## Why

`requirements.txt` pins Django 4.0.1 (LTS support ended March 2023), djangorestframework 3.13.1, gunicorn 20.1.0, sqlparse 0.4.2, Pygments 2.11.2, Markdown 3.3.6 and pypdf 5.9.0. Dependabot reports 220 open alert records — 110 distinct advisories, each counted twice because `requirements-dev.txt` is `-r requirements.txt`: 5 critical, 38 high, 57 medium, 10 low. The criticals are Django SQL injection (`_connector` in `QuerySet`/`Q`, `Trunc()`/`Extract()`, column aliases, multi-file upload validation) and the Django 4.0 series is unsupported, so no future fix reaches it. `pypdf` alone accounts for 67 advisories, mostly parser hardening (RAM exhaustion / infinite loops on malformed input).

## User Scenarios

### US1 — The app runs on Django 5.2 LTS with every current feature working
As the operator, I want the web app on a Django release that still receives security fixes, so that future advisories are actually fixed for us.
Why: 4.0 is EOL; the critical SQLi advisories are unresolved on it.
Independent test: the unit suite plus the Playwright smoke set pass on the bumped tree.

### US2 — Every direct dependency clears its open advisories
As the operator, I want each advised package at a version Dependabot no longer flags, so the alert list reflects real exposure instead of a 2022 lockfile.
Why: the alerts are the tracking mechanism; a pinned 4.0.1 keeps them open by construction.
Independent test: the Dependabot alerts for the seven packages are closed after the bump.

### US3 — Future updates arrive as one grouped PR a week
As the operator, I want Dependabot to group pip updates into a single weekly PR, so the next batch does not become another 220 open records.
Why: alerts are on but no update config exists, which is why nothing has been opened in months.
Independent test: `.github/dependabot.yml` exists with a weekly `pip` ecosystem and grouping.

## Requirements

- **FR-001** Django 5.2.17 and asgiref 3.14.0 replace Django 4.0.1 and asgiref 3.4.1.
- **FR-002** djangorestframework 3.18.3, gunicorn 27.0.1, sqlparse 0.6.1, Pygments 2.21.0, Markdown 3.11.4 and pypdf 6.21.4 replace their 2021–23 pins. Each is the version Dependabot's advisories name as fixed, or the latest patch on that line.
- **FR-003** Any supporting pin that fails on Django 5.2 is raised to the oldest release that restores the suite; the change is recorded in `analysis.md` rather than left as a silent version shuffle.
- **FR-004** No user-visible behaviour is intended. Any observable change (template output, API shape, static file hash) is a finding, not an accepted side effect.
- **FR-005** `.github/dependabot.yml` covers `pip` on a weekly schedule, grouped so Django/DRF move together, pypdf together, and the rest together, opening at most one PR per group per week.

## Success Criteria

- **SC-001** `python manage.py check` is clean and the unit suite passes on the branch.
- **SC-002** The Playwright smoke set (home, reading, library, Tata Ibadah, media) passes on the bumped tree.
- **SC-003** After the bump, the Dependabot alerts for Django, DRF, gunicorn, sqlparse, Pygments, Markdown and pypdf are zero.
- **SC-004** `manage.py check --deploy` shows no new warning caused by the bump (existing warnings are listed, not attributed to it).
- **SC-005** No advisory of high or critical severity remains open for any package in `requirements.txt`.
- **SC-006** `.github/dependabot.yml` is valid YAML, schedules `pip` weekly, and groups the updates so one group opens at most one PR per week.

## Edge cases

- A package whose only fixed version is a major jump (pypdf 5 → 6) is taken at the fixed version, not the newest, to limit API change.
- A test that fails only because it asserted a 4.0-era behaviour is a finding to record, not a test to delete.
- If the suite cannot be made green without a supporting bump, that bump ships in the same PR and is declared in FR-003.

## Assumptions

- Django 5.2 LTS, not 6.1: 5.2 is the newest LTS and carries every fix named above; 6.1 is a further major jump and stays a separate slice.
- pypdf 6.21.4, not 7.x: 6.x is the line that clears all 67 advisories with the least API movement from 5.9.
- `requirements-dev.txt` inherits the bump through `-r requirements.txt`; no duplicate pins are added there.
- The app is the only consumer of these libraries; no external contract depends on Django 4.0 behaviour.
- Nothing here is visible to users, so the slice is `UI/UX: n/a — no user-visible surface; dependency versions only`.

## Clarifications

- None. The owner's instruction was to proceed with all of them; target levels are recorded above as decisions, not open questions.

## UI/UX

n/a — no user-visible surface; the change is dependency versions and a CI update policy.