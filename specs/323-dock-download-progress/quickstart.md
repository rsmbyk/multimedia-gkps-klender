# Quickstart: dock download state, in-place list updates and the stale-screen sweep

**Spec**: `specs/323-dock-download-progress/spec.md` (Accepted — gate 1, 2026-12-31)

## Prerequisites

- The Playwright lane of `docs/e2e-testing.md`: Python 3.11+ with `requirements-dev.txt`
  (Playwright, `tblib`), `playwright install chromium`, `node` on PATH for the `decide()`
  unit check (`tests/test_freshness_js.py`'s seam).
- On this machine the working venv is `C:\Users\Javan\projects\multimedia-gkps-klender-306\.venv`
  (`python scripts/run_e2e.py …` runs from the worktree root; `DJANGO_DEVELOPMENT_MODE` is set by
  the runner).

## Setup

```sh
python scripts/run_e2e.py --help          # the runner is ready; no install step this slice
node --version                            # the decide() unit check needs node
```

## Run

```sh
# the new modules, one at a time
python scripts/run_e2e.py tests.e2e.test_dock_download_state -v 2
python scripts/run_e2e.py tests.e2e.test_dock_inplace_updates -v 2
python scripts/run_e2e.py tests.e2e.test_dock_screen_breaks -v 2
python scripts/run_e2e.py tests.e2e.test_stale_screen_sweep -v 2

# the decide() unit check (node seam of tests/test_freshness_js.py)
python manage.py test tests.test_display_transitions_js -v 2

# guards: the neighbour dock modules and the screen-break module
python scripts/run_e2e.py tests.e2e.test_dock_keys tests.e2e.test_dock_goto tests.e2e.test_dock_open_reset tests.e2e.test_text_screen_breaks -v 2
```

The four E2E modules intercept the companion origin with `page.route('http://127.0.0.1:63174/**')`
and answer `/v1/status`, `/v1/files`, `/v1/transfers`, `/v1/auto-downloads/sync` and
`POST /v1/transfers` from fixtures; `/media-library/cloud/manifest/` and
`/media-library/cloud/<sha>/download/` are served by the live server's real views with fixtures
in the database (a `MediaIdentity` + a shared `MediaShare`). No real companion is needed.

## Verify

| Check | Command | Expected |
| --- | --- | --- |
| Download-state mark and progress | `python scripts/run_e2e.py tests.e2e.test_dock_download_state` | all tests OK; red first (15+ failures before the change) |
| In-place list updates and browsing re-read | `python scripts/run_e2e.py tests.e2e.test_dock_inplace_updates` | OK |
| Screen-break sweep on the dock and projector | `python scripts/run_e2e.py tests.e2e.test_dock_screen_breaks` | OK |
| Overlay / media source / update broadcast / write-back | `python scripts/run_e2e.py tests.e2e.test_stale_screen_sweep` | OK |
| `decide()` text-layout landing | `python manage.py test tests.test_display_transitions_js` | OK |
| Neighbours stay green | the guard run above | OK |
| Static preview states | open `specs/323-dock-download-progress/preview/index.html` | every mark state, the merge/split, the edit flash and the add/remove work as the preview README lists |

## Manual look (real companion, projector computer)

Open `/obs/dock` in OBS on a service with a media entry whose bytes are not on this computer but
are shared online: the mark shows the download's progress and turns available. Open the same
service's text entry in Preview, merge two screens: the dock's screen rows drop the old second
row, and the projector never paints the removed screen.

## Not yet runnable

- A live companion E2E: no companion runs in CI, so companion answers are fixtures (the same
  limit as the spec 321 media-library E2E lane).
