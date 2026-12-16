# Analysis: mobile reading layout revamp (spec 296)

**Date**: 2026-12-15 · **Run**: 1
**Artifacts read** (SHA-1 of working-tree files at analysis time):

- `spec.md` `dcadc6ae2dfc5df84c14f887cad2e71a4424c61e`
- `plan.md` `c9cb177425bfe3b5709c1e6dc57b8018f5c7fb9f`
- `tasks.md` `eea1ece50c0d43453f53e5da27e3b87cb7707a5a`
- `checklists/requirements.md` `4a07e3fcd983512288028d6b8c17662ea7109256`
- `research.md` `c466eac0ab8d4067828e1e8b66b482d7b708453c`

**Metrics**: coverage 26/26 traced rows (18 FR · 8 SC); verification split
23 test · 1 inspection · 2 manual (per `plan.md`); CRITICAL 0; HIGH 0;
MEDIUM 2; LOW 3.

## Findings

| # | Severity | Finding | Disposition |
| --- | --- | --- | --- |
| A1 | MEDIUM | One pack carries nine stories (US1–US9) on one branch/one PR. The foundational pieces interlock (D3 scroller before toolbar work, D1 sheet reused by US3/US5/US6/US9), and SDD-26 forbids splitting by layer, but a by-story split (shell+chapters / sheets+stage / modals+pickers) is available before gate 1's accept is spent at gate 2. Precedent for one umbrella pack: spec 266 (UI consistency revamp) and spec 138 (drawer shell). | Escalated to Gate 2: accept as one slice (recommended — shared foundations would be built twice otherwise), or direct a split by user story with the remainder becoming cards. Cost of leaving as-is: one large PR to review; cost of splitting: sheet/scroller foundations land in the first slice and later slices re-open them. |
| A2 | LOW | `bump: minor` is arguable as `patch` (VER-10). The change adds no data/API surface; it is a presentation/gesture capability on existing surfaces, comparable to spec 138 (minor) rather than spec 295's placeholder fix (patch). | Shown at Gate 2 with the plan; owner may flip to patch there. Card `bump:` already records `minor`. |
| A3 | MEDIUM | FR-002 (stage-as-scroller, D3) is foundational and touches assumptions baked into other specs: search-home centring math (R15, `100svh` minus stage paddings), placeholder absolute offsets (specs 243/245), and `scrollbars.js` document-target handling. If the scroller move regresses any of them, US1's phase absorbs the fix before later stories build on the token. | Accepted as build order: US1 lands first with SC-002/SC-003 probes in T004; no later story starts on the old document-scroll assumption. Escalated only if the owner wants the scroller risk retired by a spike before Gate 2. |
| A4 | LOW | FR-013/FR-014 mechanisms are chosen by audit probe (D5), so exact CSS is not in the plan. This is deliberate: the owner reported breakage without symptoms, and prescribing fixes blind risks repairing the wrong thing. | Accepted: T016's failing probes are the evidence and select the mechanism per dialog family; Converge re-checks against the same probes. |
| A5 | LOW | The Media Library sheet changed shape during Clarify (cloud control stays on the row; sheet = Preview/Remove). Spec FR-011/US6 and preview frame 7 were updated to match. | Resolved mechanically before this run (spec + preview + README aligned); recorded here so the change is visible. |

No CRITICAL and no HIGH findings, so Gate 2 may open. 100% of FR/SC rows
trace to a component and a verification method; every `test` row has its
test-first task pair (T004/T005 … T022/T023 pattern); terminology matches
`docs/GLOSSARY.md` (Reading stage, Panel, Songbook, Service order/item);
capability citations were checked against `docs/spec/reading.md` headings
(R10, R13, R14, R15, R17, R19, R36, R40, R41, R44, R66 as named in the plan).

## Applied mechanically

- A5 alignment (spec US6/FR-011/assumptions + preview frame 7 + README row 7) — applied before run 1, listed here as the delta.
- Preview frame 4 topbar updated to the clarified two-line song identity (title header / songbook sub-header).

## Escalated

- A1 (umbrella vs split) and A2 (minor vs patch) — owner decisions at Gate 2.
- A4's exact repair mechanisms are evidence-selected during Implement (T016), not plan changes.

## History

- 2026-12-15 — Run 1: coverage 26/26, split 23 test · 1 inspection · 2 manual, CRITICAL 0, HIGH 0, MEDIUM 2, LOW 3. Gate 2 may open.
