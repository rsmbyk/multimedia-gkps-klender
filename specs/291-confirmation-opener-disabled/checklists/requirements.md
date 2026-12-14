# Reading Checklist: confirmation buttons disabled (spec 291, revised)

**Spec**: `specs/291-confirmation-opener-disabled/spec.md` · **Created**: 2026-12-14 · **Depth**: Standard

- [ ] CHK001 Is the root cause named with its selectors and files for both named dialogs, and does the revision name the survey's finding that no opener already locks correctly? [Completeness, Spec §Introduction]
- [ ] CHK002 Is "disabled until the dialog closes" measurable per close route (Cancel, Escape, scrim/backdrop/layer, Leave, dialog close, invalid opening) rather than a visual claim? [Clarity, Spec §FR-001, §FR-002, §SC-001, §SC-002, §SC-005]
- [ ] CHK003 Are all six applicable surfaces covered as independent stories — copy, Generate, sidebar delete, preview mode switch, Media Library Remove, entry delete accept? [Coverage, Spec §US1–US6]
- [ ] CHK004 Are the blocked openings explicit — invalid Generate Create, protected Media Library file, sidebar delete blocked by `canOpen()`? [Coverage, Spec §FR-002]
- [ ] CHK005 Are the excluded controls explicit with reasons — verse delete, OBS media prompt, five legacy Fomantic modals — and is the survey count corrected? [Consistency, Spec §Edge Cases, §FR-005]
- [ ] CHK006 Is the unchanged scope explicit — endpoints, payloads, templates, other dialogs' buttons and focus per Clarify? [Consistency, Spec §FR-004, §Clarifications]
- [ ] CHK007 Is every functional requirement traced to at least one scenario and one success criterion? [Coverage, Spec §Requirements, §Success Criteria]
- [ ] CHK008 Does the preview show enabled and disabled specimens for all five openers and the failed accept on all six surfaces? [Clarity, Spec §UI/UX]
