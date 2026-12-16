# Tasks: dependency versions on supported releases

Slice 305-dependency-versions · Ordered by user story · One agent, one thread, in the order written.

No new domain behaviour is introduced, so there is no red-before-green pair: the suite is the verification of existing behaviour and runs after the pins move. A row that turns red is a finding (FR-003), not a signal to rewrite a test.

## Setup

- [ ] T001 [P] Create the slice virtualenv with the target set and run the quickstart checks 1–3 — `specs/305-dependency-versions/quickstart.md`

## US1 — The app runs on Django 5.2 LTS

- [ ] T002 Edit `requirements.txt`: Django 5.2.17, asgiref 3.14.0, djangorestframework 3.18.3, gunicorn 27.0.1, sqlparse 0.6.1, Pygments 2.21.0, Markdown 3.11.4, pypdf 6.21.4
- [ ] T003 Run `manage.py check` and `makemigrations --dry-run --check` on the bumped set; record any new warning or migration
- [ ] T004 Run the unit suite (`manage.py test tests multimedia`) with a throwaway database; per FR-003, bump a supporting pin only when a test fails, to the oldest release that restores it, and record it
- [ ] T005 Run the Playwright smoke set (home, reading, library, Tata Ibadah, media) against the bumped tree
- [ ] T006 Boot probe: start gunicorn with the production command line and request `/`, `collectstatic --noinput`

## US2 — Every direct dependency clears its open advisories

- [ ] T007 Add `.github/dependabot.yml`: `pip`, weekly schedule, groups for Django/DRF, pypdf, and the rest
- [ ] T008 Query the Dependabot alerts per package and record the count before/after in `analysis.md`
- [ ] T009 Validate `.github/dependabot.yml` as YAML and check schedule/groups fields for SC-006

## US3 — Future updates arrive as one grouped PR a week

- [ ] T010 Re-run the unit suite, the smoke set and `manage.py check` after the config is in place; confirm the bump is the only requirements change

## Polish

- [ ] T011 Refresh `analysis.md` hashes and metrics with the final results, and write the closing report (verification split, branch, commit count, version and changelog line, PR title/body, nothing pushed)