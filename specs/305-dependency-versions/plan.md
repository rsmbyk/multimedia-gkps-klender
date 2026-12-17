# Plan: dependency versions on supported releases

Slice 305-dependency-versions · Base `04b70c9d` (origin/develop) · Date 2026-12-16

## Technical Context

- Python 3.12 (`.python-version`), PostgreSQL in the compose stack, Django 5.2.17, asgiref 3.14.0, djangorestframework 3.18.3, gunicorn 27.0.1, sqlparse 0.6.1, Pygments 2.21.0, Markdown 3.11.4, pypdf 6.21.4.
- **Files**: `requirements.txt` is the source of truth; `requirements-dev.txt` inherits through `-r requirements.txt`. `.github/dependabot.yml` is new. No application file is planned to change.
- **Supporting pins**: `django-filter` 21.1, `django-guardian` 2.4.0 and `drf-dynamic-fields` 0.3.1 are not advised against and are left untouched unless the suite fails (FR-003). An environment probe with the target set and those three unchanged reports `System check identified no issues (0 silenced)`.
- **No schema, model, view, template or migration change** is planned; `makemigrations --dry-run --check` must stay clean.
- Runtime probe: `DJANGO_SECRET_KEY=probe DATABASE_URL=sqlite:////tmp/probe.db DJANGO_DEBUG=False .venv/bin/python manage.py check` → clean.

## Constitution Check

No `CONSTITUTION.md` exists; SDD-01 makes it optional and it is never auto-created. The repo's operating bar is therefore the suite plus the no-behaviour-change rule in FR-004. No violation is claimed.

## Bump

`bump: minor` — Django 4.0 → 5.2 is a compatible framework move for this app; no public API or behaviour changes, so the level is minor, not major. Corrected 2026-12-17 from the original `major` declaration: the 2.0.0 bump on the spec 305 commit was wrong. This is the most consequential line in the pack and is stated before code.

## Research

See `research.md` — five decisions (target 5.2 not 6.1; pypdf 6.21.4 not 7.x; latest patch on the other lines; asgiref as a direct pin; supporting pins only if the suite forces it), each with rationale, alternatives and provenance. Zero unknowns.

## Data model

None — see `data-model.md`.

## Contracts

none — see `contracts/none.md`.

## Quickstart

See `quickstart.md`; steps 1–3 were probed, steps 4–5 run during implementation.

## Traceability table

| Story | Requirement | Scenario / criterion | Component | Verified by |
| --- | --- | --- | --- | --- |
| US1 | FR-001 | The app boots and serves its current pages on Django 5.2.17 | `requirements.txt`, `multimedia/settings.py` (unchanged) | test — `manage.py check` + unit suite |
| US1 | FR-001 | Current features still work after the bump | whole app | test — Playwright smoke set |
| US1 | FR-004 | No user-visible behaviour change | app | test — smoke set; inspection — diff of app files (empty) |
| US2 | FR-002 | Each package is at or above its advisory's fixed version | `requirements.txt` | inspection — `gh api .../dependabot/alerts` per package |
| US2 | FR-002 | No high/critical advisory remains open | `requirements.txt` | inspection — Dependabot alert query |
| US2 | FR-003 | Any supporting-pin bump is the oldest that restores the suite, recorded | `analysis.md` | inspection |
| US3 | FR-005 | Weekly pip schedule with groups | `.github/dependabot.yml` | inspection — YAML parse + field check |
| US3 | FR-005 | One group opens at most one PR per week | `.github/dependabot.yml` | inspection — `groups:` block |
| — | SC-001 | `manage.py check` clean, unit suite green | repo | test |
| — | SC-002 | Playwright smoke set green | repo | test |
| — | SC-003 | Alerts for the seven packages are zero | Dependabot | inspection — API query |
| — | SC-004 | `check --deploy` has no new warning from the bump | `requirements.txt` | inspection — compare warning list before/after |
| — | SC-005 | No high/critical advisory open for any pinned package | `requirements.txt` | inspection — Dependabot query |
| — | SC-006 | `dependabot.yml` valid, weekly, grouped | `.github/dependabot.yml` | inspection — YAML + schema fields |

Verification split: **4 test · 10 inspection · 0 manual**.

## Plan exit gate (seven checks)

1. **Requirement coverage** — US1–US3 → FR-001–FR-005 → SC-001–SC-006, every row above. Pass.
2. **Entity coverage** — no entities, models or tables; `data-model.md` says none. Pass.
3. **Interface coverage** — no external interface; `contracts/none.md`. Pass.
4. **Decision provenance** — `research.md` gives rationale, alternatives and provenance for all five decisions. Pass.
5. **Constitution conformance** — no constitution; no violation claimed. Pass.
6. **Zero unknowns** — `research.md` lists none; the suite outcome is a task, not a research unknown. Pass.
7. **Verification declared** — every row carries `test` or `inspection`; quickstart commands are run or marked not-yet-runnable with the reason. Pass.

`quickstart.md` runnability: steps 1–3 probed and passing; steps 4–5 runnable once the pins are edited, executed in Implement.

## Risks

- `django-filter` 21.1 may lack a Django 5.2-compatible filter path even though the system check passes; the suite decides, and FR-003 bumps it to the oldest restoring release.
- pypdf 6 changes internals around `strict=` and page access; the PDF validation path is exercised by the suite and by a smoke request.
- gunicorn 27 drops or renames nothing used by the Dockerfile's `gunicorn multimedia.wsgi:application --bind 0.0.0.0:8000 --workers 2`; the startup path is checked by a boot probe.
- A green unit suite can miss a template-only regression; the Playwright smoke set is the guard, and it is executed at the push step, not assumed.