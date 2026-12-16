# Requirements Checklist: Search results layout, right-side corpus filter, and top-bar placeholder

**Spec**: `specs/303-search-results-placeholder/spec.md` · **Created**: 2026-12-16 · **Depth**: Lite

- [x] CHK001 Are both the revamped `[data-home="results"]` two-region layout (left-shifted centred search/results + right-side control column) and the matching `#pvPh-results` placeholder traced cleanly across `US1`–`US4` and `FR-001`–`FR-011`? [Completeness, Spec §User Scenarios, §Requirements]
- [x] CHK002 Is the boundary between empty search landing (`/` / `data-home="landing"`, `reading/R15` full-stage centred with no right-side control) and search results (`[data-home="results"]`) unambiguous? [Clarity, Spec §Scope, §US1, §FR-010]
- [x] CHK003 Are all open choices for the right-side corpus filter (presentation/labels/counts, URL vs in-memory persistence + new-query reset, responsive placement, and pending-state appearance) cleanly isolated as `[NEEDS CLARIFICATION]` markers without silent contradictions? [Clarity, Spec §US1, §US2, §US3]
- [x] CHK004 Are all search-results entry paths (`#globalSearch` submit, `#railSearch` saved snapshot, in-place refresh, browser Back/Forward, and `"Show more"`) explicitly mapped to requirements and measurable success criteria? [Completeness, Spec §US4, §FR-007, §FR-009, §SC-004]
- [x] CHK005 Are layout parity and overflow tolerances (`≤1px` positional offset, `width` modulo the `3px` phone `.stage` scrollbar, open sidebars, and `≤720px` responsive bounds) specified without contradiction? [Consistency, Spec §Edge Cases, §FR-006, §SC-001, §SC-003]
- [x] CHK006 Are security, robustness, and preserved capability requirements (HTML character escaping, long queries, mid-load search-bar interactivity/supersede, reduced motion, and unchanged `search_page()` matching) explicitly covered? [Coverage, Spec §Edge Cases, §FR-008, §FR-010, §FR-011, §SC-005]
