# Converge: dock download state, in-place list updates and the stale-screen sweep

**Spec**: `specs/323-dock-download-progress/spec.md`
**Plan**: `specs/323-dock-download-progress/plan.md`
**Traceability**: `plan.md` § Traceability (66 test · 2 inspection · 1 manual)

## Pass 1 — 2026-12-31

Checked every row of the plan's traceability table against the code in the worktree
`feat/323-dock-download-progress`, by the method each row declares: `test` rows by running the
module named, `inspection` rows by reading the diff, the `manual` row recorded below.

### Test rows

| Module | Tests | Result |
| --- | --- | --- |
| `tests/test_display_transitions_js.py` (U) | 4 | OK |
| `tests/e2e/test_dock_download_state.py` (E1) | 15 | OK |
| `tests/e2e/test_dock_inplace_updates.py` (E2) | 11 | OK |
| `tests/e2e/test_dock_screen_breaks.py` (E3) | 8 | OK |
| `tests/e2e/test_stale_screen_sweep.py` (E4) | 4 | OK |

### Inspection rows

- **INSP-1 — pass**: `git diff --stat` shows no `.py` change (no endpoint, route or model);
  `static/styles/design/obs-dock.css` adds the `.entrydl*` block: 20×20 box, `margin-left: auto`,
  `.entrydl + .entryicon { margin-left: 0 }` (the 10 px row gap), 16 px glyph, `.entrydl__ring`
  14 px conic ring driven by `--progress`, `@keyframes targetFlash` and
  `.entryrow.entryflash { animation: targetFlash 1.8s var(--ease-timing) 1 }`.
- **INSP-2 — pass**: `static/web/display-transitions.js` adds `entryLines` / `layoutChanged` /
  `textLayoutLanding` and one text-layout branch ahead of the title-only rule; the passage,
  song and title-only branches are unchanged.

### Manual row

- **MAN-1 — not executed in this environment**: no live companion on this computer at test
  time; the companion's HTTP answers are fixtures in the E2E modules (quickstart). The
  behaviour it names — a non-local media entry shows downloading with progress and turns
  available; merging two screens drops the old row in the dock while the projector lands on an
  existing screen — is covered by E1 and E3 with the companion's answers as fixtures and
  remains a manual look on the projector computer.

### Findings

| # | Kind | Evidence | Disposition |
| --- | --- | --- | --- |
| G1 | deviation — recorded | FR-014's landing is the shipped spec 259 rule exactly (`decide`'s song branch keeps the same lyric's verse and the carried offset): removing verse 2 while on its screen (index 8) lands on screen 7 (verse 1's rest row), not on verse 1's first screen; a deleted last entry falls back to the previous projectable entry's first screen (4); a deleted middle entry lands on the new screen the index now holds. The tests pin those values. | Recorded, no gap: the requirement names the shared decision's landing, not a new rule. |
| G2 | deviation — recorded | To make US3/AC5 hold, `renderBlock` (`obs-dock.js`) skips its `offBody.replaceChildren()` redraw when the Go To block's label, rows and current position are unchanged; before, every `sync()` rebuilt the block's rows. | Recorded: behaviour the requirement demands, in the dock only. |
| G3 | deviation — recorded | The projector's write-back (FR-016) is skipped while a Go To detour is up: display-state R2 says `screen` SHALL NOT change while `goto` is not null. | Recorded: display-state's rule wins. |
| G4 | note | The mark reads `Download failed: <error>` only when the SHA is not in the companion's `retrying` list (a pending auto-download reads `Downloading (retrying)`), by research D002's precedence. | No gap. |
| G5 | note | The E2E fixtures' expectations were aligned to `decide`'s documented values (G1) after the first runs: the failures were the tests' expectations, not the code's behaviour. | Recorded. |
| G6 | note (not this slice) | On the merged tree (origin/develop incl. spec 322) spec 322's `tests/e2e/test_projector_entry_position.py::ProjectorEntryPositionE2ETests::test_pdf_entry_reorder_and_title_edit_keep_remembered_page` fails, and it fails with origin/develop's own `projector.js` and `display-transitions.js` alone: a reorder lands on the entry the raw screen index now names, not the remembered one (`decide` reads `fallen.entry_key` from the fresh screens). Spec 323 leaves `decide`'s passage/song/title rules untouched (FR-014); the finding is carded as ITEM-359 (Backlog). `test_a_go_to_detour_survives_a_service_change` passes alone (SQLite in-memory lock flake under batch load). | Recorded, follow-up card ITEM-359; not a gap of this slice. |

### Outcome

**Converged** — 0 missing, 0 partial, 0 contradicts, 0 unrequested. Guard run (SC-005):
Guard A 47 OK (`test_dock_goto`, `test_dock_open_reset`, `test_dock_item_click_keeps_hidden`,
`test_dock_keys`, `test_text_screen_breaks`); Guard B 74 OK (`test_dock_stuck_corner`,
`test_dock_top_pin`, `test_dock_entry_kind_icons`, `test_dock_bucket_head`, `test_dock_text_wrap`,
`test_media_play_states`, `test_live_display_transitions`, `test_display_session`,
`test_display_session_refresh`); unit `multimedia.web.test_obs_dock` + `tests.test_freshness_js`
25 OK.
