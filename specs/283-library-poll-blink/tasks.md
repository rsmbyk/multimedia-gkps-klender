# Tasks: idle-poll redraw guard (spec 283)

**Spec**: `specs/283-library-poll-blink/spec.md` · **Plan**: `plan.md` (Bump: patch)
**Order run**: sequential, one agent one thread. The failing test and the candidate guard
already exist in the tree from the gate-1 live preview (red proven, then green); T002/T003
record that proof properly — red by stashing the one JS file, green on restore.

## Setup

- [X] T001 Verify the harness: dev server on `127.0.0.1:8767`, `preview/probe.py` labelled
  `after` reproduces 0 replacements / focus survives over 5 idle seconds.

## US1 — An idle list holds still (P1)

- [X] T002 [US1] Failing test first: `test_an_unchanged_status_poll_does_not_redraw_the_rows`
  in `tests/e2e/test_media_library_poll.py` (node identity + focus across two identical
  `media:status` dispatches); confirm red against the shipped listener (stash
  `static/web/media-library.js`).
- [X] T003 [US1] Make T002 pass: serialized-equality guard on `online`+`transfers` in the
  `media:status` listener in `static/web/media-library.js`; confirm green.

## US2 — A changed status still redraws (P1)

- [X] T004 [US2] Control test `test_a_changed_status_still_redraws_the_rows` (new `online`
  entry draws the glyph) in the same module; confirm green with T003 in place (it was also
  green before — it guards against over-suppression, not a regression).
- [X] T005 [US2] Neighbours stay green: spec 148 drawn-once/never-moves cases,
  `test_media_row_actions` (282), stage-keyboard media case; `manage.py check`.

## Polish

- [X] T006 Converge pass against `plan.md`'s traceability table, written up in `converge.md`.
- [X] T007 Fold: new R10 in `docs/spec/media-library.md` + header, `fold.md`, board/card
  moves, first commit at Fold with the targeted suite green. No push without the owner's word.
