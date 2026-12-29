# Analysis: Escape minimizes the Bible book sidebar

**Date**: 2026-12-29
**Artifacts read** (working tree, uncommitted; base HEAD `f3b55d46`):

| Artifact | SHA-256 |
| --- | --- |
| `spec.md` | `459bfed37fb82f06371d20b88f1dcb1384052d5d28f7dd011cd3cc63574f4c22` |
| `plan.md` | `a04c2a7e0ac184a0dec6aaed14a37e2c0932e622cbe2fdaee9dba32caa897934` |
| `research.md` | `574dc042ee5e0b2a579c76217be3cd6733249b54754937a8b1ec26756b05f9bc` |
| `data-model.md` | `e1a1807a13de1632387619dc3e1e4d39e064c8a9e0315f5631fb1810f2d735f6` |
| `quickstart.md` | `53728aced9e709619a7d6fa3e71aa3f17c8e275c524727ac50585317e37f257d` |
| `contracts/README.md` | `a27d06abf50601ec6aa7eda69223cb32d8722baf54cee38c590e8086762cc828` |
| `checklists/requirements.md` | `69940889fb17c98b4114430d6899395944aa7751124138d2322b14cb3256010e` |
| `tasks.md` | `4c694516109c0dfa940da739eeb26877bf3c1ef250a61062b36b66275d03f4d6` |
| `preview/index.html` | `a5d9a5240c26a0973a6547208642039ea7f13e59f948a806044f6fdd0895c127` |
| `preview/preview.css` | `9912a21c53e67e17427a0afaed7d2a8fc12218cfdb1bff72684cfdf00bcc0c46` |
| `preview/preview.js` | `c00f24f0456f725509578ad19ddc297508df7adcb029ed9f17badcbbf346b259` |
| `preview/probe.py` | `6809122809310a2616774f6b24aca9650d591aad58a1fcbfa16a675b8abf666b` |
| `preview/README.md` | `ed7a362ef26543713b6cf6fbacea36720382371e008bd2ac254604050a7e15e9` |

**Metrics**: 12 traceability rows · 11 test · 1 inspection · 0 manual · 0 CRITICAL · 0 HIGH ·
0 LOW open · 4 INFO · 1 LOW resolved.

## Findings

| # | Finding | Severity | Disposition | Cost of leaving |
| --- | --- | --- | --- | --- |
| 1 | The Clarify question (from `mini`: close or stay) was skipped — no answer before the stage closed; the owner then confirmed 2026-12-29: close. The spec records the recommendation and the confirmation. | LOW (resolved) | Resolved by the owner's confirmation; no action | If the owner reverses it later, the no-op variant is a one-condition change |
| 2 | The search-rail test's expectation changes with the accepted ladder: the first Escape is `mini`, the second `closed`. The test is updated, not rewritten to hide a failure. | INFO | Applied as the accepted delta; the new E2E cases are red-first; the analysis reports the delta | None if the owner accepts the ladder; the expectation is the first thing to revisit |
| 3 | The earlier draft (spec 318 / ITEM-349, abandoned for not following the process) is noted in the card; no work is reused. | INFO | Recorded; no action | None; the old branch remains an undo trail (GIT-08) |
| 4 | The preview is a static specimen, not the app; the app states are covered by E2E and the preview by inspection. | INFO | No action | None |
| 5 | The below-1272 branch is covered only by the existing 1024px test, not a new one. | INFO | No action — the existing test is the guard and must stay green | A future narrow-layout change would need a new test |

Coverage reads the plan's traceability table, not the tasks: all 12 rows carry a method. The
11 `test` rows are split into write/make tasks (T003–T010, T017–T018); the five unchanged
regression rows are confirmation pairs (T011–T016); the one `inspection` row produces no
test task (T019 inspects the preview). Every FR-001…008 and SC-001…006 maps to a row.

## History

- **2026-12-28** — initial analyze (pre-implementation). Zero CRITICAL, full coverage; one LOW
  (the skipped Clarify) and three INFO reported; the owner decides at gate 2.
- **2026-12-28** — spec status set to Accepted at gate 1; the SHA above reflects the accepted
  content (no requirement changed).
- **2026-12-29** — owner confirmed from `mini`, Escape closes; the spec/card/checklist record
  was updated and finding 1 resolved; metrics are 0 open LOW and 4 INFO.
- **2026-12-29** — gate 2: owner ticked and accepted; the checklist is ticked; implementation
  starts.