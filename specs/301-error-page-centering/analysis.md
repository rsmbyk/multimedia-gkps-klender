# Analysis: Centre the custom error card on the page

**Date**: 2026-12-16
**Spec**: `specs/301-error-page-centering/spec.md` (`sha256:c110bab41c4cd6fe22778de142becd4c5d3fd994fa2d877d02f206819e261cff`)
**Plan**: `specs/301-error-page-centering/plan.md` (`sha256:796fdde7864a7575d1450a35357267683ed44a25bcfe2c7d1802d3c2670bce63`)
**Tasks**: `specs/301-error-page-centering/tasks.md` (`sha256:d527aa99c8ba2bc3b49351cda7042d873d38755f99c042c0f3f52fd13c297447`)
**Research**: `specs/301-error-page-centering/research.md` (`sha256:66fff0ec7fbac7cac96f9bba8ca67d2b41df6c0904da2d53aed742a408167315`)
**Data model**: `specs/301-error-page-centering/data-model.md` (`sha256:59c4c57ca16b0153d20b4183b8c2c2fce57984c25b2237207752905d5a4bc260`)
**Contracts**: `specs/301-error-page-centering/contracts/README.md` (`sha256:a5d0121afc2c417c538b61e6c9d388e7f9c53c7e9dc7d61bbc98f5a2721037c5`)
**Quickstart**: `specs/301-error-page-centering/quickstart.md` (`sha256:b1c128339d46923b285d7aafa4b1d8ece01e8de0c8820d86e33231f2c994e152`)
**Checklist**: `specs/301-error-page-centering/checklists/requirements.md` (`sha256:26f60cafebb244f76d9ebeea5db15990175343ac2ca1b879062dcb6fa826020b`)

## Findings

| ID | Severity | Kind | Artifact | Finding | Disposition |
| --- | --- | --- | --- | --- | --- |
| — | — | — | — | None — zero constitution, ambiguity, contradiction, or coverage findings across `spec.md`, `plan.md`, `research.md`, `data-model.md`, `contracts/README.md`, `quickstart.md`, `tasks.md` and `checklists/requirements.md`. Plan exit gate: requirement/entity/interface coverage, decision provenance (research D001–D003, incl. the measured `default`-filter rejection and the CSRF alternative), constitution conformance, zero unknowns — all pass; verification split declared (5 test · 7 inspection · 0 manual); quickstart commands run during preview (test lane deferred to Implement per T001/T004, marked runnable). | — |

## Coverage

| Requirement | In plan | In tasks | Accounts for |
| --- | --- | --- | --- |
| `FR-001` | ✅ | ✅ | `T003`, `T005` (`.maintenance { flex: 1 }`, live centring probe) |
| `FR-002` | ✅ | ✅ | `T003`, `T005` (shared class; sign-in probe) |
| `FR-003` | ✅ | ✅ | `T004` (whole `ErrorPageTests` + `MaintenanceModeTests` green) |
| `FR-004` | ✅ | ✅ | `T002`, `T003` (`error_home` context + explicit-`False` render; at-home tests) |
| `US1/AC1` | ✅ | ✅ | `T005` (1440×900 probe) |
| `US1/AC2` | ✅ | ✅ | `T005` (390×844 probe) |
| `US1/AC3` | ✅ | ✅ | `T004` (existing JSON tests unchanged) |
| `US1/AC4` | ✅ | ✅ | `T002` (new at-home omission test) |
| `SC-001` | ✅ | ✅ | `T005` (probe offsets 0px/0px) |
| `SC-002` | ✅ | ✅ | `T003`, `T005` (card box before/after) |
| `SC-003` | ✅ | ✅ | `T005` (`/settings/` probe dx 0px, dy −28px) |
| `SC-004` | ✅ | ✅ | `T002`, `T005` (at-home tests + link-less card probe) |

**Coverage**: 100% (12/12) · **CRITICAL**: 0 · **HIGH/MED/LOW**: 0

## Applied mechanically

- None.

## Escalated

- None. One named item for the owner's gate-2 decision, already disclosed in the spec and research: the CSRF refusal keeps the home link at `/` (FR-004 boundary, research D003). Leaving it costs nothing reachable today (no HTML form posts to `/`); fixing it needs the `CSRF_FAILURE_VIEW` route re-entering at Specify.

## History

- **2026-12-16 (Pass 1)** — Read `spec.md`, `plan.md`, `tasks.md` (and `research.md`, `data-model.md`, `contracts/README.md`, `quickstart.md`, `checklists/requirements.md` at the hashes above); 100% traceability coverage (12/12), 0 CRITICAL, 0 findings; Gate 2 ready.

- **2026-12-16 (Pass 1, renumber)** — Claimed numbers retaken after a mid-slice collision: merged spec 300 / ITEM-322 / VERSION 1.48.2 landed on `origin/develop` (#758) while this slice was in flight, so the pack was renumbered in place before any commit — spec 300 → 301, card ITEM-322 → ITEM-323, bump target 1.48.2 → 1.48.3; hashes above refreshed over the renumbered artifacts. No finding changes.
