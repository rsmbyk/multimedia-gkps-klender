# Quickstart: the projector remembers where each PDF, deck, text, song, and passage entry was left

**Spec**: `specs/322-projector-entry-position-memory/spec.md` (Accepted — gate 1, 2026-12-31)
**Contracts**: none — no external interface (`contracts/README.md`)
**Data model**: n/a for persistence; page-only view state and invariants I1–I13 (`data-model.md`)

## Prerequisites

- Static preview: any desktop browser; nothing to install.
- E2E lane (after Implement): the repo venv with Django and Playwright (Python) plus Chromium
  (`pip install -r requirements-dev.txt && playwright install chromium`). The new module drives
  its own inline three-page PDF fixture and route stubs (`/v1/files/<sha>`,
  `/v1/slides/<sha>`) like `tests/e2e/test_pdf_display.py`; no live companion and no database
  service are needed — `scripts/run_e2e.py` uses SQLite when `DATABASE_URL` is unset.

## Setup

```sh
git worktree list   # this slice lives in the fix/322-projector-entry-position-memory worktree
```

## Run

```sh
# static preview (no server): open the file directly
#   specs/322-projector-entry-position-memory/preview/index.html
#
# targeted E2E after Implement adds the module (from the slice worktree):
.venv/bin/python scripts/run_e2e.py tests.e2e.test_projector_entry_position -v 2
```

## Verify

| Check | Command | Expected |
| --- | --- | --- |
| Preview states (`## UI/UX`) | open `preview/index.html`, use `After fix` checked | text/song/passage/PDF restore last position on in-window leave/return; PDF at 3/3 + Next shows rest, Prev returns 3/3; Next from rest moves to Penutup and completes PDF (entry list back shows 1/3); same for text/song/passage; Close window then Reopen window resets each entry to first; unchecked `After fix` shows today's reset |
| US1 display off/on (SC-001, SC-002) | `scripts/run_e2e.py tests.e2e.test_projector_entry_position -k "display_off_and_on or unavailable_pdf"` | green after the entry tasks; red before (PDF/deck return to page 1) |
| US2 PDF/deck in-window paths (SC-003) | `scripts/run_e2e.py tests.e2e.test_projector_entry_position -k "pdf_ or slides_"` | green after the entry tasks; red before (entry jumps, Go To Back, service switch, reflow restart page 1) |
| US3 multi-screen text (SC-004) | `scripts/run_e2e.py tests.e2e.test_projector_entry_position -k "text_"` | green after the text tasks; red before (entry jumps restart 1/3) |
| US4 song/passage (SC-005) | `scripts/run_e2e.py tests.e2e.test_projector_entry_position -k "song_ or passage_"` | green after the song/passage tasks; red before (restart at first screen/verse) |
| US5 window close/reload reset (SC-010) | `scripts/run_e2e.py tests.e2e.test_projector_entry_position -k "window_ or reload_ or stored_rest"` | green after the boot tasks; red before for text/song/passage (keeps stored mid screen), PDF already resets |
| US6 guards and completion (SC-006–SC-009) | `scripts/run_e2e.py tests.e2e.test_projector_entry_position -k "first_visit or single_verse or other_entry or memory_is_page_only"` | green after the guard tasks; memory test reads no new storage keys |
| Existing focused guards (SC-008, US6/AC6) | `.venv/bin/python scripts/run_e2e.py tests.e2e.test_pdf_display tests.e2e.test_powerpoint_display tests.e2e.test_projector_media_loading tests.e2e.test_image_display tests.e2e.test_live_display_transitions tests.e2e.test_display_session tests.e2e.test_display_session_refresh tests.e2e.test_goto_shared_state tests.e2e.test_text_screen_breaks tests.e2e.test_single_screen_text_breaks tests.e2e.test_unified_text_screen_mode -v 1` | green; existing PDF/deck rest-then-back tests (`test_projector_steps_within_pdf_before_adjacent_entry`, `test_projector_steps_within_slides_before_adjacent_entry`) stay unchanged and pass under the trailing-rest rule |
| Manual look | on a stack with `/projector`: show PDF page 2, blank/unblank; jump away/back; close/reopen tab | page 2 returns in-window; closing and reopening shows page 1 |

## Run on this machine (2026-12-31)

- A local worktree `.venv` was created with Python 3.14.6, `requirements.txt` (Django 6.1.4) and
  Playwright 1.66.1 using the cached Chromium: `requirements-dev.txt` pins Playwright 1.47.0,
  whose greenlet dependency has no Python 3.14 wheel and failed to build. CI's pinned
  `requirements-dev.txt` environment remains the authority.
- Ran with the repo runner: `tests.e2e.test_projector_entry_position` — **37 tests OK**
  (`Ran 37 tests in 66.204s`); focused guard suites (11 modules) — **91 tests OK**
  (`Ran 91 tests in 116.143s`). `--workers 1`/`2`, `--keepdb`, SQLite test database.
- The static preview opens in any browser/Preview panel; its states were checked at gate 1 and
  the implementation carries that corrected trailing-rest behaviour.
- Remaining not-run lane: none inside this worktree. A manual look on the develop stack with a
  real companion/PDF.js and CI's pinned dependency set is still a delivery-time check.
