# Quickstart: Show service media in the OBS media scenes

**Spec**: `specs/276-obs-media-source/spec.md`

## Prerequisites

- The slice worktree at `../multimedia-gkps-klender-276`, branch
  `feat/276-obs-media-source`.
- Local stack for companion-backed checks: Docker Compose `web` + `media`
  services (`docker compose up -d`), companion at
  `http://127.0.0.1:63174/` with this origin recorded on its own page.
- For the OBS spike: OBS Studio with obs-browser on the streaming computer,
  Studio Mode available.

## Setup

```sh
# from the slice worktree root
python manage.py check
python manage.py test multimedia.web.test_obs_media tests.e2e.test_obs_media_source tests.e2e.test_obs_dock --noinput -v 1
```

## Run

```sh
DJANGO_DEVELOPMENT_MODE=True python manage.py runserver
```

- Dock: `http://127.0.0.1:8000/obs/dock` — pick today's service; media
  entries gain the transport controls described in the spec.
- Media source: add a browser source in OBS (or open directly) at
  `http://127.0.0.1:8000/obs/source/media`, sized to the media scene's box;
  it paints whatever media entry the dock holds.

## OBS spike (owner machine, T003 — decides FR-008's legs)

1. Add any page as a browser source carrying a snippet that logs
   `obsSceneChanged` and `obsSourceActiveChanged` with timestamps, calls
   `window.obsstudio.getControlLevel(...)` and `pluginVersion`, plays a
   short sound-bearing clip via `video.play()`, and fetches
   `http://127.0.0.1:63174/v1/files/<known-sha>` from the production origin.
2. In Studio Mode: preview a scene containing the source, transition to
   program, transition away. Expected per research D001–D003/D010:
   control level ≥ ReadObs (default), events delivered, active on preview
   entry, `obsSceneChanged` at transition completion, unmuted playback
   without a gesture, loopback fetch 200 with the origin recorded.
3. Record the outcome in `research.md` (append under D010) and in the
   closing report. Any failed leg activates FR-008's pre-decided fallback;
   a failed loopback fetch blocks the slice's core (escalate, do not work
   around silently).

## Verify

| Check | Command | Expected |
| --- | --- | --- |
| Unit slice | `python manage.py test multimedia.web.test_obs_media --noinput -v 1` | green |
| Source + dock E2E | `python manage.py test tests.e2e.test_obs_media_source tests.e2e.test_obs_dock --noinput -v 1` | green (after `playwright install chromium` once) |
| Regression neighbours | `python manage.py test multimedia.web.test_media tests.e2e.test_projector tests.e2e.test_media_library --noinput -v 1` | green, or baseline-named failures only |
| Django checks | `python manage.py check && python manage.py makemigrations --check --dry-run` | clean |
| OBS behaviour | spike steps above, then SC-001 manual pass | preview shows the cued media; the cut reveals it instantly |

## Not yet runnable

- `/obs/source/media` and the dock media controls: not implemented until
  the Implement tasks land (T005/T008/T011); the route 404s and the dock
  transport is unchanged before then.
- The OBS spike: requires the owner's OBS computer; cannot run from this
  checkout.
