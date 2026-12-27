# Implementation Plan: Edit hymn-book verse lyrics for the signed-in owner

**Spec**: `specs/316-hymn-verse-lyric-editing/spec.md`
**Branch**: `feat/316-hymn-verse-lyric-editing`
**Bump**: `minor` — a new owner capability (hymn lyric correction) under
`reading/R40`, with the API hymn-write closure; applied pre-merge per
`VER-04` / `C-SDD-VER`, shown at gate 2.
**Preview**: live preview at the hymn song route on a dev server from this
worktree (see `preview/README.md`); the slice changes server-rendered
auth context and the API, so it is previewed live per `SDD-06`.

## Technical Context

| Field | Value |
| --- | --- |
| Language / version | Python 3.12, Django 4.0.1, DRF (project venv) |
| Primary dependencies | Zero new; `multimedia.app_settings.auth.get_owner_session` is the only new import edge (web reading ← app_settings.auth; no cycle — auth imports totp/activity/models only) |
| Storage | None — no models or migrations; `Verse.lyric` already exists |
| Testing | Django `TestCase` beside the code (`multimedia/web/reading/test_verses.py`, `multimedia/api/songs/tests.py`, `multimedia/web/tests.py` for the song page context) + Playwright E2E (`tests/e2e/`) for the visible owner flow, per repo TDD scope |
| Target platform | Server-rendered reading shell (`reading/song.html`, `_editor_form.html`) + DRF songs API |
| Project type | Server-rendered Django application, vanilla JS |
| Performance goals | One session-dict read + fingerprint check per hymn-relevant request (already paid by `get_owner_session` callers); no new queries on the song page beyond the existing verse rows |
| Constraints | Hymn refusals in `verse_new`/`verse_delete`/`verse_reorder` and ordinary-song behaviour stay byte-identical; API reads and ordinary writes stay identical; settings auth semantics (spec 298) untouched |
| Scale / scope | Six source files: `verses.py`, `editors.py`, `views.py` (fragment context + song page), `song.html`, `_editor_form.html`, `api/songs/views.py`; plus tests, this pack, board card, and the `reading/R40` fold |

## Constitution Check

No `CONSTITUTION.md` exists in this repository (`SDD-01`), so there are no
constitution principles to satisfy. Repository conventions
(`AGENTS.md`, `docs/PROCESS.md`: `sdd`, `tdd`, `git-flow`, `semver`,
`kanban`) apply with zero violations.

Re-checked after Phase 1: pass — no new interface beyond the §1/§2
contract changes in `contracts/endpoints.md`, no dependency or schema;
the owner-session edge is justified in research D002.

## Phase 0 — Research

See [`research.md`](research.md). **Unknowns remaining: 0.**

## Phase 1 — Design

- [`data-model.md`](data-model.md) — existing fields' re-partitioned
  mutability; the owner-session validity fact (no schema change).
- [`contracts/endpoints.md`](contracts/endpoints.md) — web verse verbs,
  modal fragment, and the songs API refusal matrix.
- [`quickstart.md`](quickstart.md) — lanes and the live preview.

## Traceability

| Requirement | Component / file | Verified by | Notes |
| --- | --- | --- | --- |
| FR-001 | `multimedia/web/reading/views.py` (`SongDetailView.can_edit_hymn_lyrics`), `templates/reading/song.html` | `test` → `HymnOwnerSongPageTests` (new, `multimedia/web/reading/test_verse_add_gate.py`); E2E pencil presence | HTML asserted at view level; pixel states by inspection of the reused `.v__edit` rules |
| FR-002 | `multimedia/web/reading/verses.py` (`verse_save` hymn branch) | `test` → `HymnOwnerVerseEditTests::test_owner_session_edits_hymn_lyric_keeping_number`, `…_blank_lyric_refused`, `…_unchanged_is_noop` | |
| FR-003 | `verses.py` (`verse_new`/`verse_delete`/`verse_reorder` untouched), `editors.py`/`views.py` modal create, `_editor_form.html` delete hiding | `test` → owner-refusal cases in `HymnOwnerVerseEditTests`; existing `test_hymn_song_refuses` | Guard behaviour: green baseline first, kept green |
| FR-004 | `get_owner_session` gate in all three seams | `test` → anon / Django-user / expired-owner cases in `HymnOwnerVerseEditTests` + context tests | |
| FR-005 | `multimedia/api/songs/views.py` (`VerseViewSet` guards) | `test` → `HymnApiWriteRefusalTests` (new, `multimedia/api/songs/tests.py`) | Ordinary controls in the same class |
| FR-006 | `multimedia/api/songs/views.py` (`SongViewSet`/`BookViewSet` guards) | `test` → same new class | |
| FR-007 | refusals raise before save/log; `verse_save` logs on real change | `test` → activity-row counts asserted in both new test classes | `app-settings/R5` 403 limbs |
| US1/AC1–3 | modal + save (§1 contract) | `test` (above) + `inspection` — E2E pencil/modal flow at desktop and phone widths | |
| US2/AC1–3 | locked page + refusals | `test` (FR-003/FR-004 rows) + E2E no-session flow | |
| US3/AC1–3 | API matrix (§2 contract) | `test` (FR-005/FR-006 rows) | |
| SC-001 | `verses.py` | `test` — number/order assertions + activity count | |
| SC-002 | all hymn seams | `test` — zero-count assertions | |
| SC-003 | `api/songs/views.py` | `test` — status + row/log counts | |
| SC-004 | untouched lanes | `test` → existing `VerseVerbTests` (non-hymn cases), `test_current_song_endpoints_…` | Baseline exception: that one test is red on untouched develop (stale `version` expectation) — recorded, not repaired here |

**Verification split**: 13 test · 1 inspection · 0 manual

## Complexity Tracking

| Violation | Why needed | Simpler alternative rejected because |
| --- | --- | --- |
| (none) | — | — |

## Project Structure

### Documentation

```text
specs/316-hymn-verse-lyric-editing/
  spec.md  plan.md  research.md  data-model.md  quickstart.md  tasks.md
  analysis.md  converge.md  fold.md
  contracts/endpoints.md
  checklists/requirements.md
  preview/README.md
```

### Source

```text
multimedia/web/reading/verses.py        # verse_save hymn+owner branch (FR-002)
multimedia/web/reading/editors.py       # build_form verse pk hymn+owner branch (FR-001)
multimedia/web/reading/views.py         # editor_form gate, fragment lyric_only ctx, SongDetailView flag (FR-001/FR-004)
multimedia/web/templates/reading/song.html          # pencil-only hymn branch (FR-001)
multimedia/web/templates/reading/_editor_form.html  # hide delete when lyric_only (FR-003)
multimedia/api/songs/views.py           # hymn write refusals x3 viewsets (FR-005/FR-006)
multimedia/web/reading/test_verses.py   # HymnOwnerVerseEditTests (FR-002/FR-003/FR-004)
multimedia/api/songs/tests.py           # HymnApiWriteRefusalTests (FR-005/FR-006)
multimedia/web/reading/test_verse_add_gate.py  # HymnOwnerSongPageTests (FR-001)
tests/e2e/test_hymn_verse_owner_edit.py # visible owner flow (FR-001, US1/US2)
docs/spec/reading.md                    # R40 modified block at Fold (FR-001..FR-006)
backlog/items/ITEM-347-*.md             # card; board row moves with delivery
```

### Structure Decision

The owner check lives in `multimedia.app_settings.auth` (one home, D002)
and is consulted at the three existing seams rather than a new endpoint;
the API guards live in the songs viewsets themselves, beside the activity
mixin, so refusal precedes both save and log in the same transaction
scope the mixin already opens.
