# Requirements Checklist: Edit hymn-book verse lyrics for the signed-in owner

**Spec**: `specs/303-hymn-verse-lyric-editing/spec.md` · **Created**: 2026-12-16 · **Depth**: Lite

- [ ] CHK001 Is the owner gate defined by an existing, testable mechanism (valid `app_settings_owner` session via `get_owner_session`) rather than a new login concept, with TOTP-only owners included and ordinary Django logins excluded? [Clarity, Spec §FR-001, §FR-004, research D002]
- [ ] CHK002 Are the immutable-for-hymns fields (`Verse.song`, `Verse.number`) stated for every HTTP path — web verbs, modal form, and API — so "only edit the lyrics" is checkable? [Completeness, Spec §FR-002, §FR-005, data-model invariants]
- [ ] CHK003 Is the refusal matrix complete across verbs and viewsets (add/delete/reorder refused for owner too; API create/update/delete refused for everyone), with the stored-row and zero-activity-row consequences named? [Coverage, Spec §FR-003, §FR-005, §FR-006, §FR-007]
- [ ] CHK004 Are the two API circumventions (moving a hymn song to an ordinary book; flipping `is_hymn_book`) specified with the same refusal, rather than left as accepted gaps? [Consistency, Spec §FR-006, research D005]
- [ ] CHK005 Are the no-session and expired-session states specified as identical to today's behaviour (no controls, 403s), including the verse-less hymn empty state? [Consistency, Spec §FR-004, §Edge Cases]
- [ ] CHK006 Is every acceptance scenario and success criterion traceable to FR-001–FR-007, and is the one pre-existing baseline test failure named instead of silently absorbed? [Coverage, Spec §Success Criteria, §Assumptions]
