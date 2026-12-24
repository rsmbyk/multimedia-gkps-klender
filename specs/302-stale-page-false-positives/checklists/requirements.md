# Requirements Checklist: Prevent false-positive stale-page invalidation

**Spec**: `specs/302-stale-page-false-positives/spec.md` · **Created**: 2026-12-16 · **Depth**: Lite

- [x] CHK001 Are all five single-operator false-positive mechanisms (detached `#read` across navigation, sticky `data-page-stale` on non-refresh swaps, in-flight poll races and non-numeric payloads, unreflected entry/verse reorder bumps, and HTTP/bfcache staleness) traced cleanly to `US1`–`US4` and `FR-001`–`FR-008`? [Completeness, Spec §User Scenarios, §Requirements]
- [x] CHK002 Is the `shell:page` reset boundary unambiguous — listing every stage-swapping `kind` that resets stale state versus every list-only `kind` that preserves it? [Clarity, Spec §US1, §FR-002]
- [x] CHK003 Are the race-fencing rules (generation token advancement, suppression/deferral during `editor:saved` stage refresh, and live `(kind, id, baseline)` re-verification) specified without implementation ambiguity? [Clarity, Spec §US2, §FR-003]
- [x] CHK004 Does the spec clearly require preserving genuine external-edit invalidation (`reading/R72`, `reading/R74`) and existing `PrivateHtmlCacheMiddleware` behaviour on `/` (`ReadingPositionTests`)? [Consistency, Spec §Edge Cases, §FR-007, §Assumptions]
- [x] CHK005 Is every acceptance scenario and edge case measurable via concrete Playwright E2E assertions or Django endpoint response/header assertions in `SC-001`–`SC-005`? [Measurability, Spec §Success Criteria]
- [x] CHK006 Are `UI/UX: n/a` and scope boundaries (sidebar list reconciliation out of scope unless clarified) consistent with every requirement in `FR-001`–`FR-008`? [Coverage, Spec §UI/UX, §Assumptions]
- [x] CHK007 Are the three Clarify-resolved requirements — bfcache `pageshow` quiet refresh (`FR-008`), template freshness tracking via `kind=template` (`FR-009`), and cross-section same-tab song-edit stage refresh preserving the active sidebar (`FR-010`) — unambiguous and free of contradictions with `US1`–`US4`? [Completeness, Spec §FR-008, §FR-009, §FR-010, §Clarifications]
- [x] CHK008 Are template freshness polling (`SC-006`) and cross-section same-tab song-edit stage synchronization (`SC-007`) specified with measurable verification criteria alongside `SC-001`–`SC-005`? [Measurability, Spec §SC-006, §SC-007]
