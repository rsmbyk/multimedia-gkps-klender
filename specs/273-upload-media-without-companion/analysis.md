# Analysis: upload a media entry file without the companion

**Spec**: `specs/273-upload-media-without-companion/spec.md`
**Plan**: `specs/273-upload-media-without-companion/plan.md`
**Tasks**: `specs/273-upload-media-without-companion/tasks.md`
**Read at**: 2026-12-11 · spec `8e3481a9e6e1013e…` · plan `44047674544740c3…` · tasks `680940fb0540b9ed…` · research `f1202f2755d50ad5…` (sha256 prefixes)

**Metrics**: FR 9/9 · SC 6/6 · story scenarios 7/7 · traceability rows 23/23 · verification 21 test · 1 inspection · 1 manual

## Findings

| ID | Severity | Kind | Artifact | Finding | Disposition |
| --- | --- | --- | --- | --- | --- |
| A1 | LOW | consistency | `spec.md`/`plan.md` | A title-only Edit (no file change) stays Save-disabled while the companion is down — pre-existing `sync()` behaviour, outside this spec's FRs (US2 covers replacement). An operator on a companion-less computer can create and replace, but not merely retitle. | Accepted and recorded (research §Open). Not silently widened into scope; the owner can raise it as a separate card if it matters. |
| A2 | MED | completeness | `research.md` D007, `quickstart.md` | Browser-direct PUTs need a bucket CORS rule that nothing in the repo configures; without it the fallback fails in real browsers while stubbed tests pass. | Owner action, flagged at gate 2: add the CORS rule (production + local origins) to the private bucket before relying on this path in production. Documented in quickstart Prerequisites; no code can substitute. Owner ruling 2026-12-11: permanent origins are the Compose port (63404 pair) and production/staging only; test-port origins are temporary and removed at slice close-out. |
| A3 | LOW | correctness | `contracts/http.md` | `complete_share` verifies stored size only; byte integrity rests on the browser's SHA-256 (D002) and the receiving companion's fingerprint verification before library admission. | Accepted. E2E asserts the captured PUT bytes hash to the entry sha with an independent computation, so a browser hashing bug fails loudly in tests rather than on a projector. |
| A4 | LOW | coverage | `plan.md` traceability | The E2E success case fakes the boto3 client (the same double level the existing cloud unit tests use); no automated test performs a real R2 round-trip. | Accepted. Real-round-trip confidence comes from the existing `check_media_r2 --smoke` operational check plus the A2 CORS configuration; server semantics are unit-covered with the same fakes spec 112 shipped. |

## Coverage

| Requirement | In plan | In tasks | Accounts for |
| --- | --- | --- | --- |
| FR-001 | ✅ | ✅ | T003 (red) → T006/T007 |
| FR-002 | ✅ | ✅ | T003 → T007; server semantics pre-existing unit tests |
| FR-003 | ✅ | ✅ | T005 (failed-transfer case) → T007 |
| FR-004 | ✅ | ✅ | T004 → T006 |
| FR-005 | ✅ | ✅ | T005 (empty/unsupported cases) → T006/T007 |
| FR-006 | ✅ | ✅ | T011 regression run + T001 baseline |
| FR-007 | ✅ | ✅ | T010 → T011 |
| FR-008 | ✅ | ✅ | T005 (unconfigured case) → T007 |
| FR-009 | ✅ | ✅ | T008 (red) → T009 |
| SC-001 | ✅ | ✅ | T003 |
| SC-002 | ✅ | ✅ | T003 (independent hash assertion) |
| SC-003 | ✅ | ✅ | T011/T013 |
| SC-004 | ✅ | ✅ | T005 |
| SC-005 | ✅ | ✅ | T005 |
| SC-006 | ✅ | ✅ | T013 |
| US1/AC1–AC2 | ✅ | ✅ | T003/T007 |
| US1/AC3 | ✅ | ✅ | Manual row — no test task by rule (SDD-16); steps in plan traceability |
| US2/AC1–AC2 | ✅ | ✅ | T008/T009 |
| US3/AC1–AC2 | ✅ | ✅ | T010/T011 |

**Coverage**: 100% · **CRITICAL**: 0 · **HIGH**: 0 · **MED**: 1 · **LOW**: 3

## Applied mechanically

- None required: requirement IDs are unique and complete in both artifacts (verified by count: 9 FR, 6 SC), every test named in the plan traceability appears in `tasks.md`, and every file path the plan touches was verified to exist (`static/web/media-entry.js`, `multimedia/web/templates/reading/base.html` script line, `tests/e2e/test_media_library.py` stub patterns).

## Escalated

- None. No intent-changing finding was raised; A1 and A2 are presented at gate 2 for owner awareness with their dispositions, and either can be reopened there as a change request.

## History

- **2026-12-11** — Run 1 (pre-gate-2): 0 CRITICAL, 100% coverage, 1 MED + 3 LOW, all dispositioned above; gate 2 may open on this report.
