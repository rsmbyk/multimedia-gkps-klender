# Reading Checklist: Preview the current value in a service entry's new/edit modal

**Spec**: `specs/281-entry-modal-preview/spec.md` · **Created**: 2026-12-13 · **Depth**: Standard

**Reviewer-owned** — not ticked by the implementing agent.

- [ ] CHK001 Is every entry kind (Text, Passage, Song, Media) and both Create and Edit covered by a
  user scenario and an acceptance scenario? [Completeness, Spec §User Scenarios/US1]
- [ ] CHK002 Is the read-only boundary stated for every control the preview offers (gaps, mode,
  media players, song tabs) and is no save or screen-break request possible from it?
  [Clarity, Spec §US5/FR-006]
- [ ] CHK003 Are the disabled conditions stated exactly, and do they mirror Save rather than invent
  a second set of rules? [Completeness, Spec §US3/FR-001]
- [ ] CHK004 Is the unsaved text case unambiguous: saved split when the line shape matches,
  reset split plus notice when it changes? [Clarity, Spec §FR-003/Edge Cases]
- [ ] CHK005 Is the unsaved-slides import described, and does it reconcile with the card's
  identity-plus-post-save-note sketch? [Consistency, Spec §Assumptions/analysis A2]
- [ ] CHK006 Are the layer/visibility fixes scoped to the preview dialog and its confirm layer, with
  no effect on other dialogs? [Scope, Spec §FR-008/plan Structure Decision]
- [ ] CHK007 Is the close-only-preview + focus-return behavior covered by a test, or explicitly
  declared inspection with the mechanism named? [Coverage, Spec §SC-007]
- [ ] CHK008 Does the contract expose only the read-only endpoint, with no save/model/media-write
  surface presented as a preview contract? [Interface, contracts/entry-preview.md]
- [ ] CHK009 Are the measured numbers (326px/1114px, dx=dy=0, uploaded/library 1/2) reproducible
  from the named probe and recorded with their environment? [Testability, Spec §SC-005/quickstart]