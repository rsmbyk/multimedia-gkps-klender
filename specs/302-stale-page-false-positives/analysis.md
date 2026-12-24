# Analysis: Prevent false-positive stale-page invalidation

**Date**: 2026-12-16
**Artifacts**:
- `spec.md`: `sha256:532e11d3bbac5267aa4e8cd805511669258e805a8d678a7377b60a90e7dea0a6`
- `plan.md`: `sha256:99cfef7ed3c2bac19ce613b8b16cb3db60409d02b3bdc24db177fffbca17248a`
- `research.md`: `sha256:1dc1320e23a93d2d9071f76423814dcb4076bc56a59a473224e8fb22f2d91fc2`
- `data-model.md`: `sha256:8eac01d665bd47c79d1b02edebfd97ad4275fa923e9ce66c09fcb63221018d30`
- `contracts/README.md`: `sha256:814bd38ae0922e0b90785211a36fcc66e1f43463fced48adb5075b4ef7fb62d5`
- `quickstart.md`: `sha256:863067455c061563ea44fcad476fbe3bbbd763d621cc52946b98e5e29c4b22c6`
- `tasks.md`: `sha256:e82b73e628da9df958c992fb0abb25a2c7f14ebfff4e9f56b58996726301451`
- `checklists/requirements.md`: `sha256:e88c5c9002cd60d6f708ca53030d2639282414cf95e9a7ba63a516a093439273`

## Findings

| ID | Severity | Kind | Artifact | Finding | Disposition |
| --- | --- | --- | --- | --- | --- |
| A001 | LOW | Terminology | `spec.md` | §Key Entities listed `data-page-kind (tatib / template / song)` instead of `service / template / song` (with legacy `tatib` mapped to `service` and `data-kind` unchanged as `'tatib'`). | Applied mechanically |
| A002 | LOW | Identifier | `research.md` | `D006` referenced a generic `window.Reading.reload` helper name instead of the repository's actual `window.gkpsNavigate(..., { kind: 'refresh', quiet: true })` hook (`static/web/reading.js:2625`, `static/web/freshness.js:41`). | Applied mechanically |
| A003 | LOW | Command parity | `quickstart.md` | §Verify row 1 omitted `multimedia.web.tests.ReadingViewTests` referenced by `plan.md` Traceability and `tasks.md` `T003`/`T017`. | Applied mechanically |

Summary: **0 CRITICAL · 0 HIGH · 0 MEDIUM · 3 LOW** (all 3 LOW findings resolved before Gate 2).

## Coverage

| Requirement | In plan | In tasks | Accounts for |
| --- | --- | --- | --- |
| `FR-001` | Traceability (`FR-001`) | `T005`, `T007` | Live connected `#read` lookup + unconditional 10 s interval |
| `FR-002` | Traceability (`FR-002`) | `T005`, `T007` | `STAGE_RESET_KINDS` reset vs list-only preservation |
| `FR-003` | Traceability (`FR-003`) | `T008`, `T010` | `pageGeneration`, `pendingRefreshes`, `pollInFlight`, `(kind, id, baseline)` fence |
| `FR-004` | Traceability (`FR-004`) | `T008`, `T010` | Finite numeric `version` + non-2xx / error immunity |
| `FR-005` | Traceability (`FR-005`) | `T011`, `T012`, `T013` | `entry_reorder` & `verse_reorder` `version` + `freshness:write`/`baseline` |
| `FR-006` | Traceability (`FR-006`) | `T014`, `T016` | `fromServer()` `cache: 'no-store'` |
| `FR-007` | Traceability (`FR-007`) | `T003`, `T004` | `_freshness_json()` `Cache-Control: no-store` on all 4 endpoints; middleware unchanged |
| `FR-008` | Traceability (`FR-008`) | `T014`, `T016` | `pageshow` (`event.persisted === true`) quiet refresh via `window.gkpsNavigate` |
| `FR-009` | Traceability (`FR-009`) | `T003`, `T004`, `T005`, `T006`, `T007` | `data-page-kind="template"` + `freshness_page(kind='template')` |
| `FR-010` | Traceability (`FR-010`) | `T014`, `T016` | Cross-section `editor:saved` `kind='song'` -> `refreshStageOnly()` preserving Kidung sidebar |
| `SC-001` | Traceability (`SC-001`) | `T005`, `T006`, `T007`, `T017` | Cross-section nav + Reload baseline verification |
| `SC-002` | Traceability (`SC-002`) | `T008`, `T009`, `T010`, `T017` | Delayed/malformed poll immunity |
| `SC-003` | Traceability (`SC-003`) | `T011`, `T012`, `T013`, `T017` | Reorder baseline parity across subsequent polls |
| `SC-004` | Traceability (`SC-004`) | `T003`, `T004`, `T014`, `T015`, `T016`, `T017` | `no-store` headers/fetch + `ReadingPositionTests` + `pageshow` restore |
| `SC-005` | Traceability (`SC-005`) | `T005`, `T006`, `T007`, `T017` | External edit invalidation preserved (`reading/R72`, `reading/R74`) |
| `SC-006` | Traceability (`SC-006`) | `T003`, `T004`, `T006`, `T017` | Template polling HTTP 200 & template invalidation |
| `SC-007` | Traceability (`SC-007`) | `T014`, `T015`, `T016`, `T017` | Same-tab Kidung song edit stage sync |
| `US1/AC1` | Traceability (`US1/AC1`) | `T005`, `T006`, `T007` | Boot on non-versioned page -> nav to versioned page |
| `US1/AC2` | Traceability (`US1/AC2`) | `T005`, `T006`, `T007` | Invalidate -> nav to another service/song/chapter/search/media-library |
| `US1/AC3` | Traceability (`US1/AC3`) | `T005`, `T006`, `T007` | Invalidate -> list-only swap keeps badge |
| `US1/AC4` | Traceability (`US1/AC4`) | `T005`, `T006`, `T007` | Opened from `/` -> Reload -> no repeat invalidation |
| `US2/AC1` | Traceability (`US2/AC1`) | `T008`, `T009`, `T010` | Delayed poll across nav/save discarded |
| `US2/AC2` | Traceability (`US2/AC2`) | `T008`, `T009`, `T010` | `editor:saved` `detail.viewUpdate` suppresses poll |
| `US2/AC3` | Traceability (`US2/AC3`) | `T008`, `T009`, `T010` | HTTP 200 `{}` / `{version: null}` ignored |
| `US3/AC1` | Traceability (`US3/AC1`) | `T011`, `T012`, `T013` | Service entry reorder baseline sync |
| `US3/AC2` | Traceability (`US3/AC2`) | `T011`, `T012`, `T013` | Song verse reorder baseline sync |
| `US4/AC1` | Traceability (`US4/AC1`) | `T014`, `T015`, `T016` | `fromServer()` `cache: 'no-store'` |
| `US4/AC2` | Traceability (`US4/AC2`) | `T003`, `T004`, `T017` | `/freshness/*` `Cache-Control: no-store`; `ReadingPositionTests` intact |
| `US4/AC3` | Traceability (`US4/AC3`) | `T014`, `T015`, `T016` | `pageshow` `event.persisted === true` quiet refresh |

**Coverage**: `29 / 29 (100%)` · **Verification split**: `29 test · 0 inspection · 0 manual` (exact match between `plan.md` and `tasks.md`).

## Applied mechanically

- `spec.md`: Clarified §Key Entities `data-page-kind` values as `service` / `template` / `song` (with legacy `tatib` mapped to `service`, while `data-kind` remains `'tatib'`).
- `research.md`: Updated `D006` to name `window.gkpsNavigate(window.location.pathname + window.location.search, { kind: 'refresh', quiet: true })`.
- `quickstart.md`: Added `multimedia.web.tests.ReadingViewTests` to §Verify row 1 for parity with `plan.md` and `tasks.md`.

## Escalated

None.

## History

- `2026-12-16`: Initial cross-artifact analysis — 0 CRITICAL/HIGH/MEDIUM, 3 LOW resolved mechanically, 29/29 coverage verified for Gate 2.
