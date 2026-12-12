# Analysis: Render Free hosting for production and staging

**Spec**: `specs/269-render-hosting/spec.md`
**Plan**: `specs/269-render-hosting/plan.md`
**Tasks**: `specs/269-render-hosting/tasks.md`

**Date**: 2026-12-10
**Artifact SHAs (sha256, first 16)**: spec `59471c7c29d16468` · plan `8f43f875bae63dde` · tasks `185d90d6da0bc6ba`
**Metrics**: 10 FR · 7 SC · 4 user stories with 9 acceptance scenarios · 5 edge cases · 22 tasks · 0 test / 13 inspection / 7 manual rows.

## Findings

| ID | Severity | Kind | Artifact | Finding | Disposition |
| --- | --- | --- | --- | --- | --- |
| A1 | MED | risk | `plan.md` / `spec.md` | Migrate-then-deploy means the old service can serve briefly against the new schema; acceptable for additive/backward-compatible migrations, but destructive migrations need the recorded Neon backup/restore and a compatibility review. | reported — the spec/plan require the backup/restore and compatibility record before destructive migrations; the default path is for compatible migrations. Cost of leaving it: a short window and a manual rollback decision for destructive changes. |
| A2 | MED | risk | `plan.md` / `research.md` | Two Render Free services plus builds may approach the free build-minute/usage limits; the plan has a registry fallback and a usage report. | reported — the workflow/usage report and the recorded registry fallback; the owner decides if the free limits are exceeded. Cost of leaving it: a possible build-minute exhaustion or paid-plan decision. |
| A3 | LOW | risk | `spec.md` / `plan.md` | The 10 s projector/dock polls keep production awake during a service, but the poll is not a guarantee; the public site can cold-start. Staging is allowed to cold-start. | reported — the spec records the mechanism and the accepted production-during-services/staging-cold-start split. Cost of leaving it: a cold start for public users outside a service. |
| A4 | LOW | risk | `plan.md` / `quickstart.md` | The old Cloud Run workflows/DuckDNS names are retired after the Render smoke; if the cutover is delayed, the old path remains suspended but visible. | reported — the cutover order retires them after smoke; the plan records the reason. Cost of leaving it: temporary confusion about the old path, not a live old deployment. |
| A5 | MED | risk | `quickstart.md` / `plan.md` | Render service creation and the API/CLI auth flow are not verified in this worktree; the live deploy is marked not-yet-runnable until the owner authorizes Render credentials. | reported — the quickstart marks the live steps not-yet-runnable; the owner supplies/authorizes the auth. Cost of leaving it: the live service/deploy cannot be completed in this worktree. |
| A6 | MED | risk | `quickstart.md` / `plan.md` | The Neon backup/restore procedure is not exact; the rollback plan records the path, not the platform-specific commands. | reported — the plan/quickstart require the backup/restore dry run before destructive migrations; the exact procedure is an implementation/Plan detail. Cost of leaving it: a rollback plan that needs a live dry run. |
| A7 | INFO | process | `checklists/requirements.md` | Owner instruction 2026-12-10 ticked the checklist on explicit owner word; SDD-15's reviewer-owned rule is waived for this slice, and the waiver is recorded in the checklist. A7 is resolved by the tick/waiver. | reported — no fix; the waiver is recorded, not in the spec. |
| A8 | INFO | process | `plan.md` / `tasks.md` | The app's product tests are unchanged; there is no app code change expected, and the full suite is deferred to the push step. | reported — the deployment evidence is live smoke/negative runs/inspection; the push step runs the repo suite if required. Cost of leaving it: no app-code regression expected; the full suite is deferred per the owner's standing preference. |
| A9 | LOW | risk | `plan.md` / `quickstart.md` | GitHub Actions account/billing-lock availability is not verified; a job can be blocked at the account before the workflow runs. | reported — the plan/quickstart mark the live run as owner/auth-dependent; the owner should check the Actions account before the first run. Cost of leaving it: a blocked account-level job, not a YAML defect. |
| A10 | INFO | risk | `research.md` / `plan.md` | Render Free's build/usage limits and the app's 512 Mi/1 CPU fit are assumptions pending the first live run; the registry fallback and usage report are recorded. | reported — the plan has the fallback/usage report; the first staging run is the evidence. Cost of leaving it: a plan adjustment if the free limits are exceeded. |

## Coverage

| Requirement | In plan | In tasks | Accounts for |
| --- | --- | --- | --- |
| FR-001 | ✅ | ✅ | T001/T002/T006 |
| FR-002 | ✅ | ✅ | T002/T005/T008/T011/T013 |
| FR-003 | ✅ | ✅ | T005/T012/T013 |
| FR-004 | ✅ | ✅ | T003/T006/T021 |
| FR-005 | ✅ | ✅ | T001/T002/T006 |
| FR-006 | ✅ | ✅ | T007/T008/T009 |
| FR-007 | ✅ | ✅ | T004/T015/T016 |
| FR-008 | ✅ | ✅ | T003/T020 |
| FR-009 | ✅ | ✅ | T003/T019 |
| FR-010 | ✅ | ✅ | T010/T017/T018 |
| SC-001 | ✅ | ✅ | T008/T009 |
| SC-002 | ✅ | ✅ | T011/T013 |
| SC-003 | ✅ | ✅ | T012/T013 |
| SC-004 | ✅ | ✅ | T014/T015 |
| SC-005 | ✅ | ✅ | T003/T021 |
| SC-006 | ✅ | ✅ | T010/T017/T018 |
| SC-007 | ✅ | ✅ | T019 |
| US1/AC1–AC2 | ✅ | ✅ | T008/T009/T010 |
| US2/AC1–AC3 | ✅ | ✅ | T011/T012/T013 |
| US3/AC1–AC2 | ✅ | ✅ | T014/T015/T016 |
| US4/AC1–AC2 | ✅ | ✅ | T017/T018 |
| Edge — destructive migration | ✅ | ✅ | T004/T016 |
| Edge — free-plan exhaustion | ✅ | ✅ | T019 |
| Edge — cold start | ✅ | ✅ | T007/T008 |
| Edge — missing secret | ✅ | ✅ | T003/T012 |

**Coverage**: 25/25 rows · 100% · **CRITICAL**: 0 · **HIGH/MED/LOW**: 0/4/3 (plus 3 INFO).

## Applied mechanically

- Corrected the coverage total from 24/24 to 25/25 to match the plan's traceability rows.
- No duplicate IDs, stale paths or terminology drift found in the spec/plan/tasks.
- The quickstart's live service-creation steps are marked not-yet-runnable; the workflow/order and smoke commands are the repo-reviewable parts.
- The plan's Bump is `patch` (`1.38.2` → `1.38.3`), with the pre-merge re-check recorded.

## Escalated

None. A1–A6 and A9 are MED/LOW risks reported with their cost; none changes the accepted spec or needs an owner decision to open gate 2. The owner ticks the checklist and accepts gate 2; A1/A2/A5/A6 remain implementation cautions.

## History

- **2026-12-10** — First run: zero CRITICAL, 100% coverage (25/25), four MED/three LOW risks reported and left for implementation caution; the coverage total was corrected to match the plan's traceability.