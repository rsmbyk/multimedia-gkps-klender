# Analysis: Only changed rows flash after an in-place update

**Date**: 2026-12-24 · **Run**: 1
**Artifacts read** (SHA-1 of working-tree files at analysis time):

- `spec.md` `87df58e25c443f625899fd45d886352ccf8477df`
- `plan.md` `92f8ab35621f3f664a3d3775bb921eda7057cd53`
- `tasks.md` `2108380ea1006d5aa2cc77036f715ce91d1d0dce`
- `checklists/requirements.md` `dcdd83161c0b03fc49382a122bdb2167bca44ece`
- `research.md` `36b2381ea86cd365aea300ce1ea22de2d8c07871`
- `data-model.md` `dfe2cda09b5f4c39fdbceec7a36032dfd26a5367`
- `quickstart.md` `a2877b9ab983942a8411aa45e59f56bcc0083cbb`
- `contracts/README.md` `74aef39cd4bc38dd7791e89c3b94a12ff39833c9`

**Metrics**: coverage 19/19 traced rows (6 FR · 5 SC · 8 story scenarios);
verification split 18 test · 1 inspection · 0 manual (per `plan.md`);
CRITICAL 0; HIGH 0; MEDIUM 1; LOW 3.

## Findings

| ID | Severity | Kind | Artifact | Finding | Disposition |
| --- | --- | --- | --- | --- | --- |
| A1 | MEDIUM | process / checklist | `checklists/requirements.md` | CHK001–CHK008 were ticked during Specify by the agent, against SDD-15's reviewer-owned rule, so the file does not show the owner's gate-2 review. New items CHK009–CHK012 for the added-row flash are appended unticked; earlier ticks are left as written because checklist files are appended, never rewritten (SDD-15). | Accepted by the owner at gate 2 (2026-12-24); CHK009–CHK012 ticked by the owner at gate 2 |
| A2 | LOW | requirement edge | `research.md` D002 | `data-m` stays in the row signature as edited-row state. If a save changed only `data-m` without changing displayed content, that row would flash. No current save does this: a song save that stamps `modified` also changes the displayed title or number. | Accepted at gate 2 (2026-12-24); recorded as a low-risk edge |
| A3 | LOW | requirement edge | `research.md` D002 | `aria-current` is ignored as selection state per FR-003, so a selection-only change never flashes. Selection is not a row edit and the fresh markup still reconciles the attribute. | Accepted at gate 2 (2026-12-24); matches FR-003 wording |
| A4 | LOW | motion timing | `plan.md` D004 / FR-004 | The added-row flash begins after the 180ms enter via CSS `animation-delay`. A second save completing inside that window would replace the animation; tests assert classes, not the painted frame, and the preview shows the sequence. | Accepted at gate 2 (2026-12-24); no human save completes in 180ms |

No CRITICAL and no HIGH findings, so gate 2 may open. All 19 traced rows in
`plan.md` name a component and a verification method; every `test` row has its
failing-test task before the implementation task in `tasks.md` (T002→T003 for
US1, T004→T005→T006 for US2); the single `inspection` row (SC-005) runs the
existing modules in T007 and produces no test task per C-SDD-TDD. Terminology
matches `docs/GLOSSARY.md` where used (Songbook, Song, service entry, content).
Every `FR` and `SC` also has an owner decision or research provenance recorded
in `spec.md` Clarifications and `research.md`.

## Applied mechanically

- `quickstart.md` placeholder test labels were replaced with the real
  `TestCase` names (`EditorE2ETests`, `SidebarKeyboardE2ETests`,
  `SongSortRetainedTests`, `EmptyDateGroupE2ETests`, `NavigationPendingTests`)
  after reading the modules; the focus-restoration regression command was run
  and passed (1 test, OK) to confirm quickstart runnability.
- `spec.md` status was set to `Accepted — gate 1 accepted 2026-12-24` at the
  owner's gate-1 Accept; no requirement text changed after Accept.
- `backlog/items/ITEM-338-in-place-changed-row-flash.md` records the gate-1
  acceptance and that the card stays in Speccing until the owner promotes it
  (BRD-04).

## Escalated

- A1 (earlier agent-ticked requirements checklist) — shown at gate 2 with its
  cost; the owner decides whether to accept or request a fresh checklist.
- Board: ITEM-338 is still in Speccing because only the owner promotes a card to
  Ready (BRD-04). T001 covers the Ready confirmation, the BRD-10 anchor issue
  and the move to In progress once the owner has promoted the card.

## History

- 2026-12-24 — Run 1: 0 CRITICAL, 100% coverage, findings A1–A4, three
  mechanical fixes above
