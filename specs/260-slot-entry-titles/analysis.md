# Analysis: Generated entries carry the slot's title

**Date**: 2026-11-29
**Artifacts read** (first 16 hex of SHA-256): `spec.md` `4723dcfc83e02fb6`, `plan.md`
`91673dcafaa1e79b`, `tasks.md` `b957eef3d83351b8`, `research.md` `f05bae78f1f0feb2`,
`checklists/requirements.md` `712f68e8ec5498a9`.

**Metrics**: 5 FR · 5 SC · 3 stories · 8 scenarios · 18 traceability rows · 9 decisions ·
31 tasks · verification split 11 test · 6 inspection · 1 manual · 0 CRITICAL · 18/18 coverage.

| ID | Finding | Severity | Disposition |
| --- | --- | --- | --- |
| A1 | `tests.e2e.test_slot_title_field` named in Plan does not exist yet; browser suites are deferred to push by the owner's standing preference. | MEDIUM | **Open by design**: T013/T014 pair the failing test with its pass task, and the push step runs the module; nothing claims a green suite now. Cost until push: the clicked path rests on the live probe and the fast Django fragment tests. |
| A2 | Card `ITEM-280` sits in `Speccing` with `issue:` empty; gate 1 was accepted in chat but only the owner promotes a card to `Ready`. | LOW | **Open by design, resolved at delivery**: BRD-04 grants the promotion to the owner; the anchor is created once the card is past `Speccing` and cited as `Refs`, never `Closes`. Cost now: no tracker link in the pack. |
| A3 | The one Clarify question (song/passage scope) timed out with no answer. | MEDIUM | **Resolved**: SDD-08 closes a skipped question with its recommendation recorded as assumption 8; the gate-1 presentation named it and offered to reopen. Cost of leaving it: song/passage keep their source title; widening later is a new Specify pass. |
| A4 | The three behaviour-file edits precede the spec pack as the gate-1 live preview and remain uncommitted. | MEDIUM | **Resolved**: assumption 6 records the chronology; all `UI/UX` numbers were measured before acceptance from both worktrees and frozen in the spec. Cost paid: one probe pair and one generate comparison. |
| A5 | `origin/develop` could advance past `1.37.15` or take the next patch before the merge. | LOW | **Open by design, re-checked at delivery**: Plan declares `patch` without stamping `VERSION`; the number is read again immediately before the pre-merge commit and retaken in one pass if a sibling claimed it. Cost of ignoring: a duplicate patch number on `develop`. |
| A6 | Several slice sessions share this machine's Postgres; a test run can hit a kept database held by another session. | LOW | **Resolved**: `preview/db_url.py gkps260tests` overrides only the database name, giving Django `test_gkps260tests`; no credential is written to disk. |

**Mechanical check**: all FR-001…FR-005, SC-001…SC-005 and all eight story scenarios appear in
Plan's table; every `test` row has a paired red/green task; every `inspection` and `manual` row has
one task; spec/card IDs are 260 / ITEM-280 throughout; no stale paths or duplicate requirements.
No mechanical delta was needed.

**Coverage** reads Plan's table: 18/18 rows have a declared method and at least one task (11 test
rows → 22 tasks, 6 inspection → 6 tasks, 1 manual → 1 task; 2 setup/foundational + fold/delivery are
extra). Zero CRITICAL findings and full coverage; A1, A2 and A5 are timing findings owned by later
stages or by the owner, not gaps in the plan.

## History

- 2026-11-29 — first Analyze after gate 1; six findings recorded, zero CRITICAL, gate 2 ready to
  present.
