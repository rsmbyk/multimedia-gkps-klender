# Requirements Checklist: a chooser text preview is read-only

**Spec**: `specs/279-chooser-preview-read-only/spec.md` · **Created**: 2026-12-12 · **Depth**: Standard

Reviewer-owned; the owner ticked all items on 2026-12-12. The agent does not tick.

- [x] CHK001 Are all five stories and their acceptance scenarios present, without a sixth story or a dropped one? [Completeness, Spec §User Scenarios]
- [x] CHK002 Is the ordinary single-screen read-only rule consistent across the intro, US5, FR-003 and SC-003, with no sentence saying it is editable? [Consistency, Spec §Requirements]
- [x] CHK003 Is the chooser option read-only rule stated for all three option shapes: default multi-line, single-screen and custom `[1]`? [Coverage, Gap]
- [x] CHK004 Are the editor and viewer ordinary-entry states separated, with viewer read-only for both multi-line and single-screen? [Coverage, Gap]
- [x] CHK005 Are the page-level source and the generate-modal source both covered, including the first-match anchor that could fall back to an editable ordinary source? [Coverage, Gap]
- [x] CHK006 Is Escape stated for the preview, the chooser and the generate modal, including Escape with unsaved modal changes? [Clarity, Spec §Edge Cases]
- [x] CHK007 Is the read-only footer label stated, with its 44.5px height measured against the editable 67px? [Ambiguity, Spec §UI/UX]
- [x] CHK008 Are gap rows, gap count, set count, control visibility and footer height quantified for every state? [Completeness, Spec §UI/UX]
- [x] CHK009 Is `saveBreaks` refusal stated as a behaviour, with the existing endpoint and payload untouched when the split is editable? [Completeness, Spec §Requirements]
- [x] CHK010 Are the SC-006 edge cases — viewer chooser, two saved breaks, Escape with unsaved modal changes, non-text option, long text/many gaps — stated and testable? [Coverage, Gap]
- [x] CHK011 Is every unresolved decision either a `[NEEDS CLARIFICATION]` marker or a recorded skipped assumption? [Clarity, Spec §Assumptions]
- [x] CHK012 Is the scope limited to the declared files, with no route, server view, model field, payload key or colour literal? [Completeness, Spec §Scope/Constraints]
- [x] CHK013 Does the preview page carry five panels, including the read-only ordinary single-screen panel with zero gap rows and the `Single-screen` footer? [Coverage, Preview]