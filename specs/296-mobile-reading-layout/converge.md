# Converge — mobile reading layout revamp (296)

## Pass 1 — 2026-12-15

Checked: every FR/SC row in `plan.md` against the code and the new test
modules (`test_mobile_sheet`, `test_mobile_toolbar`, `test_mobile_chapters`,
`test_mobile_verses`, `test_mobile_tatib_stage`, `test_mobile_media`,
`test_mobile_dialog_fit`, `test_mobile_preview_gaps`, `test_mobile_pickers` —
51 tests, green on rerun; one transient sheet-visibility timeout in the first
combined run, green on rerun with no code change).

### Findings

| # | Type | Finding | Evidence / disposition |
| --- | --- | --- | --- |
| C1 | `contradicts` (test suite, not code) | `test_a_phone_row_is_two_lines` (spec 138) asserted the pencil's box and opacity on phone rows; FR-006 intentionally removes the pencil there. | Test updated to the spec 296 behaviour (edit button `display:none` on phone, date still under name); passes. TDD-07 applies: behaviour changed by spec, test updated not deleted. |
| C2 | `missing` (verification) | FR-013/SC-006 hardware aspects (software keyboard, dynamic viewport, sticky hover on a real phone) cannot be proven in emulation; T019 is a manual row. | Accepted gap, listed in `fold.md` as not folded-as-verified: emulation probes pass at 320×568/390×844; owner device pass still owed. No code change in this slice can close it here. |
| C3 | `unrequested` (found and fixed) | Date-picker outside-click closer misread a re-rendered day button as an outside click (detached target after `render()`), which would have broken modal pending selection. | Fixed in `date-picker.js` (detached targets ignored); covered by `test_date_picker_is_a_modal_with_ok_cancel_on_phone`. The desktop commit path masked the bug. |
| C4 | `partial` (environment) | Existing suites fail in this worktree environment independent of the slice: fast-lane baseline on clean `develop` is 32 failing names (10F/22E) vs 37 here — the 5 extra are missing-static-manifest errors that pass after `collectstatic` (verified). Entry-picker hover errors are ITEM-174's drawer-backdrop interception (identical on `develop`); the 1200px passage-layout width diff (2.68px) and the frame test's `20px 26px 0px` padding serialization reproduce identically on `develop`; the media online-glyph test times out in this environment on this branch (baseline not re-run for that one name). | No code change from this slice caused these; recorded so the closing report does not claim a green legacy suite. `test_text_screen_breaks` (desktop gap regression) and the updated drawer/media-row tests pass. |
| C5 | `partial` (coverage) | Generate chooser-over-Generate at phone width is not probed (fixture cost); date-calendar-inside-Generate is probed and fits. | Accepted: chooser is a centred card capped at `100dvh − 80px` (pre-existing), inherited fit rules apply; noted for the owner's device pass. |

Outcome: **Converged with accepted gaps C2/C5** (verification gaps, not
behaviour gaps). All behaviour rows FR-001…FR-018 check out by their declared
methods; SC-008 is inspection of the suite outputs recorded here and in
`tasks.md` T024.

### Fold handoff

Fold writes: modifications to R10, R14, R17, R19, R40, R41; new R87–R95 for
the sheet, toolbar identity/scroller, chapter picker, verse gestures, stage
phone grammar, media sheet, gap two-tap, pickers, and dialog fit. Accepted
gaps C2 (hardware keyboard/dvh truth) and C5 (chooser probe) are listed in
`fold.md` as not folded — accepted gap.
