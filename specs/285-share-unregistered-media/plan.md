# Implementation Plan: Share a local file that has no server identity yet

**Spec**: `specs/285-share-unregistered-media/spec.md`
**Branch**: `fix/285-share-unregistered-media`
**Bump**: `patch` — a fix restoring spec 112's scoped behaviour; `VERSION` unchanged in this
slice's commit, applied with the changelog line in the pre-merge delivery commit (C-SDD-VER)
**Preview**: `specs/285-share-unregistered-media/preview/README.md` (live worktree page at
`127.0.0.1:8768`, gate 1 accepted)

## Technical Context

| Field | Value |
| --- | --- |
| Language / version | Python 3.12 + Django 4.0 server (`multimedia/web/reading/views.py`, `multimedia/media_handoff.py`); vanilla JS in `static/web` |
| Primary dependencies | none added; boto3 presigning unchanged; Playwright (Python) for user-visible E2E |
| Storage | existing `MediaIdentity`/`MediaShare` rows only; no migration, no companion change |
| Testing | Django runner; unit/endpoint cases in `multimedia/web/test_media.py`, browser acceptance in `tests/e2e/test_media_library.py` through `StaticLiveServerTestCase` with the companion mocked at the route layer (repo TDD deviation) |
| Target platform | Media Library Share action and the entry dialog's companion-free upload, same browser surfaces as today |
| Project type | Server-rendered Django page; behaviour in `static/web/media-handoff.js`, `media-library.js`, `media-entry.js` |
| Performance goals | none new; one extra validation pass only when metadata is supplied |
| Constraints | Registration validation/conflict semantics stay identical to `media_register` (one shared helper, D2); no-body begin keeps today's shape for spec 273's caller; download/complete server shapes unchanged (Clarify) |
| Scale / scope | One endpoint's contract amendment + two JS readers + one guard in `begin_share`; nothing outside the share/upload paths |

## Constitution Check

No `CONSTITUTION.md` exists at the base commit — the constitution is optional and never
auto-created (SDD-01), so the table is empty by absence, not by waiver.

Re-checked after Phase 1: pass — no new component, dependency or persisted shape; the one
shared surface (`_register_media`) narrows duplication between two endpoints instead of
adding a third path.

## Phase 0 — Research

See `research.md`. **Unknowns remaining: 0** (D1 seam and D3 scope decided by the owner at
Clarify, accepted at Gate 1).

## Phase 1 — Design

- `data-model.md` — `MediaIdentity`/`MediaShare` as read and written, the companion record
  fields newly read, invariants; no schema change.
- `contracts/` — `http.md`: the begin endpoint amended (optional metadata; JSON refusals
  400/403/404/405/409); neighbours unchanged.
- `quickstart.md` — live preview on 8768, targeted test commands, the manual repro loop,
  the stash-based red proof.

## Traceability

| Requirement | Component / file | Verified by | Notes |
| --- | --- | --- | --- |
| US1/AC1 | `_register_media` + `media_share` in `views.py`; `share()` metadata in `media-handoff.js` | `test` → `MediaHandoffTests::test_begin_registers_an_unregistered_local_file_from_metadata`, `test_share_online_registers_a_file_the_server_has_never_seen` (E2E) | identity created from metadata; 200 JSON; no alert |
| US1/AC2 | no-body begin unchanged; agreeing metadata accepted | `test` → existing `test_share_online_from_fresh_library_page_sends_csrf_token` (E2E), `test_share_is_offline_until_verified_and_expires_after_seven_days` | registered-file path byte-identical |
| US1/AC3 | conflict check in `_register_media` | `test` → `test_begin_with_conflicting_metadata_answers_json_409` | no upload starts |
| US2/AC1 | JSON answers in `media_share` | `test` → `test_begin_without_metadata_for_an_unknown_sha_answers_json_404`, `test_begin_with_invalid_metadata_answers_json_400_and_creates_nothing`, `test_unknown_share_operation_answers_json_404`, `test_begin_answers_json_405_to_a_get` | bodies are JSON `{"error": …}`, never `<!…` |
| US2/AC2 | tolerant readers in `media-handoff.js`, `media-entry.js` | `test` → `test_share_online_alert_names_the_status_when_the_server_answers_html` (E2E); `inspection` — both readers read as text→tolerant-parse→status-named error | HTML refusal below the view names its status |
| US2/AC3 | existing 503 path | `test` → `test_missing_configuration_fails_closed` | unchanged sentence and status |
| FR-001 | `media_share` registration branch | `test` → US1/AC1 rows | URL sha authoritative |
| FR-002 | `_register_media` validation/conflict | `test` → 400 and 409 cases above | invalid metadata creates nothing |
| FR-003 | `media_share` refusal answers | `test` → US2/AC1 rows | 403 editors-only shares the JSON shape |
| FR-004 | `media-library.js` passes the file; `share(sha, file)` sends it | `test` → E2E registers case asserts the sent body | no-metadata callers unchanged |
| FR-005 | `json()` / `responseJson()` tolerant readers | `test` → alert-status E2E (handoff); `inspection` — entry-dialog reader + its begin parse | download/complete covered client-side |
| FR-006 | `begin_share` null-expiry guard | `test` → `test_begin_share_treats_an_available_share_without_expiry_as_not_live` | parity with `live_share` |
| FR-007 | untouched complete/expiry/CSRF paths | `test` → `test_share_is_offline_until_verified_and_expires_after_seven_days`, `test_fresh_library_visit_supplies_csrf_token_for_share`, `test_share_still_rejects_requests_without_valid_csrf`, `MediaRegistrationTests` | live idempotence, verification, CSRF, registration reuse |
| SC-001 | US1 rows + live loop | `test` → E2E registers case; `manual` — repro loop in `quickstart.md` against the candidate server | 200 JSON for `sample.pptx`'s sha |
| SC-002 | US2 rows | `test` → JSON-body unit cases + alert-status E2E | no parse-error alert anywhere on the path |
| SC-003 | FR-007 rows | `test` → same existing cases | no behaviour change for registered files |

**Verification split**: 16 test · 1 inspection · 1 manual

## Plan exit gate (SDD-14)

| Check | Result |
| --- | --- |
| Requirement coverage — every FR/SC/story scenario traced | pass — 18 rows above |
| Entity coverage — identity, share, companion record named | pass — `data-model.md` |
| Interface coverage — begin amended, neighbours declared unchanged | pass — `contracts/http.md` |
| Decision provenance — every D has rationale, alternatives, provenance | pass — `research.md` D1–D4 |
| Constitution conformance — no constitution, no violations | pass — both checks above |
| Zero unknowns | pass — `research.md` ends at 0 |
| Verification declared — every row has a method and runnable path | pass — split 16/1/1; `quickstart.md` |

## Complexity Tracking

| Violation | Why needed | Simpler alternative rejected because |
| --- | --- | --- |
| | | |

No violations.

## Project Structure

### Documentation

```
specs/285-share-unregistered-media/
  spec.md plan.md research.md data-model.md quickstart.md
  contracts/README.md contracts/http.md checklists/requirements.md
  preview/README.md
  tasks.md analysis.md converge.md fold.md        (later stages)
```

### Source

```
multimedia/web/reading/views.py                    # _register_media helper; media_share registers + JSON refusals
multimedia/media_handoff.py                        # begin_share null-expiry guard
static/web/media-handoff.js                        # share(sha, file) sends metadata; tolerant json()
static/web/media-library.js                        # Share passes the companion file record
static/web/media-entry.js                          # tolerant responseJson() + begin parse
multimedia/web/test_media.py                       # new endpoint/handoff cases (+405)
tests/e2e/test_media_library.py                    # registers + alert-status E2E cases
docs/spec/media-library.md                         # R11 added at Fold
backlog/board.md, backlog/items/ITEM-307-*         # card moves with the slice
VERSION, CHANGELOG.md                              # patch bump + line at delivery (pre-merge)
```

### Structure Decision

The candidate already in the tree from the gate-1 preview follows this shape: the server
owns registration (one helper, shared with the register endpoint) because identity
validation is a server rule wherever the request starts; the browser owns only describing
the file it already lists. The readers absorb what no view controls. Tests prove red by
stashing the candidate source files, as spec 282's tasks record.
