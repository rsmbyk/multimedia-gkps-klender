# Specification Checklist: Day/night theme mode

**Spec**: `specs/267-daynight-theme/spec.md` · **Created**: 2026-12-05 · **Depth**: Standard

- [x] CHK001 Is the four-mode cycle order and the "selected mode, not resolved palette" rule unambiguous? [Clarity, Spec §FR-001]
- [x] CHK002 Is "local sunrise and sunset" defined by one position-source chain, with the choice recorded rather than left open? [Ambiguity, Spec §FR-002 and §FR-009]
- [x] CHK003 Are first paint, open page, hidden tab, bfcache, and clock-change paths all covered? [Coverage, Spec §US2 and §Edge Cases]
- [x] CHK004 Is "every Monday at 00:00" testable for a closed page, an open page, and a reload later that day? [Measurability, Spec §FR-006 and §FR-007]
- [x] CHK005 Is the first-week migration rule (no immediate reset) stated as an assumption? [Consistency, Spec §Assumptions]
- [x] CHK006 Is the dock/projector scope explicit, including what happens when it reads `daynight`? [Coverage, Spec §FR-015]
- [x] CHK007 Are the glyph, label, hit area, and reduced-motion values numbers rather than adjectives? [Measurability, Spec §UI/UX]
- [x] CHK008 Are the existing System, Light, and Dark requirements cited rather than duplicated? [Consistency, Spec §FR-010 and §FR-011]
- [x] CHK009 Are the position sources, their precedence, validity bounds, and the synchronous pre-paint chain explicit? [Clarity, Spec §FR-004 and §FR-009]
- [x] CHK010 Is the permission prompt, each failure path, and the no-repaint-after-mode-change rule covered? [Coverage, Spec §FR-020 and §US4]
- [x] CHK011 Is the privacy boundary explicit — client-only rounded cache, no server storage, no third-party lookup? [Consistency, Spec §FR-021 and §FR-022]
