# Quickstart: Day/night theme mode

**Spec**: `specs/267-daynight-theme/spec.md` · **Contracts**: `contracts/theme-api.md` · **Data model**: `data-model.md`

## Prerequisites

- Python 3.12 with `requirements-dev.txt` (which includes Playwright 1.47).
- Playwright's Chromium: `playwright install chromium`.
- Docker with the Compose plugin for the running app (the repo's documented local path).
- The project virtualenv used by the other specs in this checkout:
  `/home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python`.

## Setup

```sh
# Django wiring, with the development settings (sqlite, no DATABASE_URL needed):
DJANGO_DEVELOPMENT_MODE=True /home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python manage.py check

# Browser binary for the E2E lane (once per machine):
/home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/playwright install chromium
```

The template loads `static/web/theme.js` through `{% static %}`. During E2E the tests override
`STATICFILES_STORAGE` to the plain storage; in production `collectstatic` hashes the filename as it
does for `reading.js`.

## Run

```sh
docker compose up -d --build
```

Open <http://127.0.0.1:63404/>. The rail foot (desktop) or the topbar's right end (720 px and below)
holds the appearance control; the first click from the default shows Light, then Dark, then System,
then Day/night. With no Vercel headers locally, Day/night resolves from the device timezone baseline
(latitude 0°, the standard meridian); the browser's location prompt appears after load and, when
allowed, corrects the palette once.

Without Docker, `DJANGO_DEVELOPMENT_MODE=True <venv>/python manage.py runserver` serves the same pages
on <http://127.0.0.1:8000/>; adjust the `curl` check below to that port if you use it.

## Verify

| Check | Command | Expected |
| --- | --- | --- |
| Server context and cache header (post-Tasks) | `DJANGO_DEVELOPMENT_MODE=True /home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python manage.py test multimedia.web.test_reading_position --noinput -v 2` | All tests pass: payload, absence, range, cache header, no logging, dock isolation |
| New browser behaviour (post-Tasks) | `DJANGO_DEVELOPMENT_MODE=True /home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python manage.py test tests.e2e.test_daynight_theme --tag=e2e --noinput -v 2` | All tests pass |
| Existing reading theme tests (post-Tasks) | `DJANGO_DEVELOPMENT_MODE=True /home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python manage.py test tests.e2e.test_reading.ReadingE2ETests.test_dark_mode_toggles_and_persists tests.e2e.test_reading.ReadingE2ETests.test_system_theme_follows_os_changes_when_selected tests.e2e.test_reading.ReadingE2ETests.test_theme_button_cycles_modes_and_current_labels tests.e2e.test_reading.ReadingE2ETests.test_system_mode_can_be_restored_after_manual_override tests.e2e.test_reading.ReadingE2ETests.test_invalid_theme_storage_defaults_to_daynight tests.e2e.test_reading.ReadingE2ETests.test_unavailable_theme_storage_defaults_to_daynight --tag=e2e --noinput -v 2` | All six pass with the updated expectations; see the current names below |
| Full reading E2E module | `DJANGO_DEVELOPMENT_MODE=True /home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python manage.py test tests.e2e.test_reading --tag=e2e --noinput -v 1` | Passes; no unrelated E2E regression |
| Dock is unchanged | `DJANGO_DEVELOPMENT_MODE=True /home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python manage.py test tests.e2e.test_obs_dock --tag=e2e --noinput -v 1` | Passes without edits |
| Static asset and template wiring (post-Tasks) | `curl -s http://127.0.0.1:63404/ \| grep -o 'web/theme.js[^"]*'` | A `theme.js` URL before the stylesheet links |
| Preview numbers | `/home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python specs/267-daynight-theme/preview/probe.py` | `cycle`, `states`, `focus`, `tooltip`, and `responsive` match the spec's UI/UX values |
| Migrations | `DJANGO_DEVELOPMENT_MODE=True /home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python manage.py makemigrations --check --dry-run` | No changes |

## Not yet runnable

- The real Vercel edge headers: local requests do not carry `x-vercel-ip-latitude` or
  `x-vercel-ip-longitude`. The server tests send them as request headers, and the E2E module routes
  them onto the document request, but only a Vercel deployment exercises the edge itself.
- A real browser permission bubble: headless Chromium grants or denies through the context, and the
  call-count tests stub `navigator.geolocation`. The prompt's visual is the browser's own surface and
  is not drawn by the project.
- The `test_daynight_theme` and `test_reading_position` modules arrive with Tasks. Until then those
  two rows are the post-implementation acceptance runs, the same way spec 263 marks its new module.
- Three reading theme tests are renamed with Tasks: `test_system_theme_is_default_and_follows_os_changes`
  becomes `test_system_theme_follows_os_changes_when_selected`, and the two
  `*_defaults_to_system` tests become `*_defaults_to_daynight`. Until then run the current names; the
  six-test command above fails on the three new names.
- The `curl` wiring check needs the template change, so it finds no `theme.js` until Tasks.
