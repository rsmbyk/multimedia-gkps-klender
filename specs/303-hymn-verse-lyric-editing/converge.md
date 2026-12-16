# Converge: Edit hymn-book verse lyrics for the signed-in owner

**Spec**: `specs/303-hymn-verse-lyric-editing/spec.md`
**Plan**: `specs/303-hymn-verse-lyric-editing/plan.md` (traceability table)
**Base**: `develop` at cut commit `2b5cf7c3` (spec 296 merge, #761); slice
branch `feat/303-hymn-verse-lyric-editing` in this worktree.

## Phase 1: Convergence (Pass 1, 2026-12-16)

Code assessed against Plan's traceability table, each row by its declared
method. Evidence is this slice's own test runs on the final tree:

- `multimedia.web.reading.test_verses` + `test_verse_add_gate`: **23 OK**
  (includes new `HymnOwnerVerseEditTests` ×6 and
  `HymnOwnerSongPageTests` ×4; red-first observed before implementation:
  owner save 403, modal 404, missing context flag).
- `multimedia.api.songs.tests`: 32/33 — the one failure is the recorded
  baseline (`test_current_song_endpoints_…`, stale `version` expectation,
  red on untouched develop before T001; analysis F1).
- Neighbours: `multimedia.app_settings.tests` + `multimedia.web.reading`
  **75 OK**; web classes `ReadingViewTests`, `EditorViewTests`,
  `SidebarRecordDeleteTests`, `DeleteReferenceGuardTests`,
  `EntityVersionGuardTests`, `ServiceVersionPropagationTests` **96 OK**.
- E2E: new `tests/e2e/test_hymn_verse_owner_edit.py` **2 OK** (desktop
  owner flow incl. sign-out relock; mobile tap). Neighbour E2E lane
  (`test_mobile_verses`, `test_app_settings`, `test_verse_modal_header`):
  mobile verses all green; the 6 modal-header failures + 1 app-settings
  error reproduce identically with this slice's source reverted to base
  (analysis F2) — pre-existing on this machine, not gaps in this slice.

| Row | Declared | Evidence | Finding |
| --- | --- | --- | --- |
| `FR-001` | test | `HymnOwnerSongPageTests` (context flag, pencil-only HTML, lyric-only modal) green; E2E desktop/mobile pencil presence | converged |
| `FR-002` | test | `test_owner_session_edits_hymn_lyric_keeping_number_and_order`, `…_ignores_number_and_song_payload`, `…_blank_lyric_refused_and_unchanged_is_noop` green; red-first 403 observed | converged |
| `FR-003` | test | `test_owner_still_refused_hymn_add_delete_reorder` green (also green on baseline — guard behaviour kept); modal fragment asserts no delete control | converged |
| `FR-004` | test | anon + Django-login + expired-owner cases green; E2E pre-sign-in and post-sign-out pencil counts 0 | converged |
| `FR-005` | test | `HymnApiWriteRefusalTests` verse cells green; red-first 201/200/204 observed | converged |
| `FR-006` | test | `HymnApiWriteRefusalTests` song/book cells green | converged |
| `FR-007` | test | ActivityLog count assertions in both new classes (real change +1, every refusal +0) | converged |
| `US1/AC1–3` | test + inspection | E2E owner flow (hover pencil, modal without delete, save → reloaded words); domain blank/no-op cases | converged |
| `US2/AC1–3` | test | Locked-page context/HTML tests; refusal suite; existing `VerseVerbTests` ordinary cases green in the 23-test lane | converged |
| `US3/AC1–3` | test | API refusal matrix + ordinary controls (201/200/204) green | converged |
| `SC-001` | test | Number/order/log assertions in `test_owner_session_edits_…` | converged |
| `SC-002` | test | Zero-change/zero-log assertions across refusal tests | converged |
| `SC-003` | test | Status + row/log counts across `HymnApiWriteRefusalTests` | converged |
| `SC-004` | test | Existing lanes above green, with the single named baseline exception (F1) | converged (accepted baseline gap, not slice-caused) |

**Outcome**: Converged, pass 1 — 14/14 rows checked by their declared
method; gaps: `missing` none · `partial` none · `contradicts` none ·
`unrequested` none. Two disclosed non-gaps: the F1 baseline test failure
(predates the slice, recorded) and the F2 neighbour E2E reds (identical
on base source, recorded).

Red-first record (TDD-01/02): new owner tests failed on the untouched
tree for the asserted reasons (403 where 200 belongs, 404 modal, missing
`can_edit_hymn_lyrics`); API tests failed with 201/200/204 where 403
belongs. Guard tests for pre-existing refusals (FR-003/FR-004 limbs) were
green on baseline by construction and stayed green — characterisation,
not new behaviour.
