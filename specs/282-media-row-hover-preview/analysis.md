# Analysis: Media Library file-row actions and click-to-preview (spec 282)

**Date**: 2026-12-12 · **Run**: 1
**Artifacts read** (SHA-1 of working-tree files at analysis time):

- `spec.md` `8fb25b44eaf32e9548572d47de143c0889d00010`
- `plan.md` `c671d6afab623c05c085641c4223174cfca465f1`
- `tasks.md` `476337dd5d22a29eb2069bd1991baf0fa6386e32`
- `checklists/requirements.md` `13c5bc85a3ecbbe1bd2b6efc5926522361482b23`
- candidate `static/web/media-library.js` `5bc35a3dad28452c6bad7ab587e2850697496a7f`,
  `static/styles/design/components.css` `55026cec4d18c9ce375dd4eaef49c3bb7de0cf6d`

**Metrics**: coverage 32/32 traced rows (10 FR · 6 SC · 16 story scenarios); verification
split 31 test · 1 inspection · 0 manual (per `plan.md`); CRITICAL 0 after mechanical fixes.

## Findings

| # | Severity | Finding | Disposition |
| --- | --- | --- | --- |
| A1 | MEDIUM | FR-008 supersedes spec 276's keyboard grouping for this list, whose requirement text also lives in `docs/spec/reading.md`. Folding only `media-library/R9` would leave the reading capability stating the old per-row stop. | Mechanical scope fix recorded: T012 folds R9 plus the reading.md keyboard note. Not a behaviour change beyond the accepted spec. |
| A2 | MEDIUM | Existing E2E click sites on resting buttons (`test_media_library.py`: share at two sites, remove at two) may fail hit-testing now that resting buttons take no pointer events. | Covered by T010: hover-first at those sites, suites run green before Fold. Verified empirically there, not assumed here. |
| A3 | LOW | Probe's first-context Enter sample raced the previous dialog's close (two runs, light-1440 only); isolated re-run and the other three contexts pass. | Accepted as measurement noise, recorded in `spec.md §UI/UX`; the E2E waits on dialog-open state instead of fixed sleeps. |
| A4 | LOW | Rows carry `tabindex` and keys with no ARIA role (research D4). A future a11y pass may want list semantics; nested links/buttons preclude listbox/button roles today. | Accepted, recorded in spec Assumptions and research D4. Raising it needs a spec amendment, not a silent add. |
| A5 | LOW | Spec introduction cited stylesheet line numbers that drift as the candidate edits land. | Mechanical fix applied in this run: citations now name the rules. |

No requirement lacks a task, no FR duplicates another, terminology follows
`docs/GLOSSARY.md` ("Media Library" as the surface name, "row" unnamed there and used as in
the ticket), and every path named in plan/tasks exists or is created by its task.

## History

- 2026-12-12 — Run 1: 0 CRITICAL, 100% coverage, findings A1–A5 above; mechanical fix A5
  applied and reported as this delta. Gate 2 may open.
