# Converge: the projector remembers where each PDF, deck, text, song, and passage entry was left

**Spec**: `specs/322-projector-entry-position-memory/spec.md` — **Plan**: `plan.md` — **Tasks**: `tasks.md`
**Pass 1** — 2026-12-31 — **Result**: converged, 0 requirement gaps

## Checks against the traceability table (61 rows: 59 test · 2 inspection · 0 manual)

| Requirement group | Rows | Check | Result |
| --- | --- | --- | --- |
| FR-001–FR-012 | 12 | `tests.e2e.test_projector_entry_position` (37 tests) and the focused guard suites | all test rows green; no missing/partial/contradicts row |
| SC-001–SC-010 | 10 | same; SC-008 by inspection of the focused suites and source diff | covered |
| US1/AC1–AC4 | 4 | E2E tests 1–3 | covered |
| US2/AC1–AC8 | 8 | E2E tests 4–11 | covered |
| US3/AC1–AC7 | 7 | E2E tests 12–17 plus single-verse/single-screen test | covered |
| US4/AC1–AC8 | 8 | E2E tests 18–29 | covered |
| US5/AC1–AC6 | 6 | E2E tests 30–33 | covered |
| US6/AC1–AC6 | 6 | E2E tests 34–37; AC6 by inspection | covered |

### Inspection rows (2)

- **SC-008** — ran the focused guard suites named in `quickstart.md`:
  `tests.e2e.test_pdf_display`, `test_powerpoint_display`, `test_projector_media_loading`,
  `test_image_display`, `test_live_display_transitions`, `test_display_session`,
  `test_display_session_refresh`, `test_goto_shared_state`, `test_text_screen_breaks`,
  `test_single_screen_text_breaks`, `test_unified_text_screen_mode` — **Ran 91 tests in 116.143s
  … OK**. The existing PDF/deck rest-then-back tests
  (`test_projector_steps_within_pdf_before_adjacent_entry`,
  `test_projector_steps_within_slides_before_adjacent_entry`) stayed unchanged and passed under
  the owner's trailing-rest rule.
- **US6/AC6** — read the source diff: `static/web/projector.js` is the only production file
  changed; `static/web/display-transitions.js`, templates, CSS, URLs, server code, storage schema
  and dependencies are untouched. Fit, pan, loading-ring, unavailable-mark, cue-wording, other
  entry-kind, selection and display-channel code paths are unchanged; the new code only reads
  positions on entry landings and writes them on content steps/bait jumps.

## Final suite runs (2026-12-31, local venv Python 3.14.6 / Django 6.1.4 / Playwright 1.66.1)

- `tests.e2e.test_projector_entry_position`: **37 tests OK** (`Ran 37 tests in 66.204s`).
- Focused guard suites (11 modules): **91 tests OK** (`Ran 91 tests in 116.143s`).
- Existing PDF targeted run before the new module: `test_projector_steps_within_pdf_before_adjacent_entry` OK.
- E2E lane: `scripts/run_e2e.py` with `--workers 1` (new module) and `--workers 2` (guards),
  SQLite test database via `--keepdb`. No lane is marked `manual`.

## Deviations recorded (no requirement changed)

1. **Internal position key for media entries.** The server's `entries[].key` for media entries is
   the screen payload name (`pdf_sha256`, `slides_sha256`), shared by every PDF or deck in one
   service; the screen DOM also carries that value in `data-entry-key`. The memory map therefore
   uses `entry.key + '#' + entry.pk` internally (`positionKey`), which keeps two PDF/deck entries
   apart while staying stable across reorder, title-only edits and service switch. The visible
   contract and FR-004 intent are unchanged; no server payload or template was changed.
2. **Red-first evidence was not observed.** The runner was interrupted while the E2E environment
   was being installed and the JS implementation and test module were completed in the same
   resumed run. The first run of the new module after implementation gave 35 passed / 2 errors,
   both test-harness issues (a hardcoded entry key in one wait, and the 260 ms entry-list closing
   class swallowing Escape in one Go To test); after fixing the harness, all 37 tests passed. No
   red-before-code run is claimed. TDD-01/02 process deviation recorded; no requirement or test
   was weakened.
3. **Local E2E environment.** `requirements-dev.txt` pins Playwright 1.47.0, whose greenlet
   dependency has no wheel for Python 3.14 and fails to build; the worktree venv was made with
   Python 3.14.6, `requirements.txt` (Django 6.1.4) and Playwright 1.66.1 using the already
   cached Chromium. CI's pinned `requirements-dev.txt` run remains the authority. `quickstart.md`
   now records this real run instead of "Not yet runnable".
4. **No test rewrites.** The existing two rest-then-back PDF/deck tests and the stored-rest reopen
   test were left unchanged and passed; no existing test was modified or skipped.

## Process notes

- All 14 tasks are marked `[X]` in `tasks.md` as they landed (SDD-20). Checklist items stay unticked (owner-owned).

## Pass result

**Converged** — 0 requirement gaps against the 61 traceability rows; 59 test rows exercised by
real Playwright/Django runs, 2 inspection rows checked and recorded; deviations 1–4 recorded,
none changing a requirement. Fold: `docs/spec/projector.md` gains `R24`; `fold.md` written.
