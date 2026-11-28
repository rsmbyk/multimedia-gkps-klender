# Requirements Checklist: live display transitions

**Spec**: `specs/259-live-display-transitions/spec.md` · **Created**: 2026-11-28 · **Depth**: Standard

- [X] CHK001 Are the payload fields in FR-001 and FR-002 named concretely enough to test? [Completeness, Spec §Requirements]
- [X] CHK002 Does FR-003 state both detection paths without implying a new push channel? [Clarity, Spec §Requirements]
- [X] CHK003 Is “updated entry list” defined for both projector and dock? [Consistency, Spec §Requirements]
- [X] CHK004 Does FR-006 distinguish a title-only edit from a content edit without a new heuristic? [Clarity, Spec §Requirements]
- [X] CHK005 Are the passage verse and song verse cases separately measurable? [Coverage, Spec §Requirements]
- [X] CHK006 Does FR-010 define the fallback entry when none qualifies? [Completeness, Spec §Requirements]
- [X] CHK007 Is the dock's mirroring in FR-011 testable without duplicating every projector case? [Measurability, Spec §Requirements]
- [X] CHK008 Are in-flight and failed-poll states covered by a scenario? [Coverage, Spec §Edge Cases]
- [X] CHK009 Does the Go To exception have a measurable assertion? [Measurability, Spec §Requirements]
- [X] CHK010 Does the preview name every transition state a reviewer must click through? [Completeness, Spec §UI/UX]
- [X] CHK011 Are per-frame readouts specified for the motion, not just screenshots? [Ambiguity, Spec §UI/UX]
- [X] CHK012 Is the stable-entry-key rule stated for legacy rows as well as modern entries? [Consistency, Spec §Requirements]
- [X] CHK013 Are SC-002 and SC-005 measured on both surfaces? [Coverage, Spec §Success Criteria]
- [X] CHK014 Is the two-cards-one-spec decision recorded? [Consistency, Spec §Clarifications]
- [X] CHK015 Does the spec say what happens when the service becomes empty? [Gap]
- [X] CHK016 Is the preview's control mapping explained for keyboard and deep links? [Gap]
