# Media Library Checklist: poll redraw guard

**Spec**: `specs/283-library-poll-blink/spec.md` · **Created**: 2026-12-13 · **Depth**: Lite

- [ ] CHK001 Is the blink's mechanism — 2s poll, unconditional dispatch, unconditional render/replaceChildren — traced to named lines before any fix? [Completeness, Spec §Introduction]
- [ ] CHK002 Is "does not redraw" measurable as row-node identity/replacement count, not as a visual adjective? [Clarity, Spec §US1, §SC-001]
- [ ] CHK003 Are before/after probe numbers given over the same idle window? [Completeness, Spec §UI/UX]
- [ ] CHK004 Is the changed-payload path (come-online, transfer progress) pinned so the guard cannot stale the list? [Coverage, Spec §US2, §FR-002]
- [ ] CHK005 Is focus/hover survival after an unchanged poll specified (the spec 282 interaction)? [Coverage, Spec §US1 AC2, §SC-003]
- [ ] CHK006 Is the first-event-after-load case covered so the guard never leaves the list undrawn? [Coverage, Spec §Edge Cases]
- [ ] CHK007 Is spec 148's draw-once-on-refresh protected explicitly? [Consistency, Spec §FR-003, §SC-004]
- [ ] CHK008 Is the listener-vs-producer placement fork recorded with its reasoning for gate 1? [Ambiguity, Spec §Assumptions]
- [ ] CHK009 Is the patch bump recorded as an expectation rather than a gate-1 decision? [Ambiguity, Spec §Assumptions]
- [ ] CHK010 Is every functional requirement traced to at least one scenario? [Coverage, Spec §Requirements]
