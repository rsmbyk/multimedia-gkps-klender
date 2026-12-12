# Checklist: requirements quality

**Slice**: `specs/266-button-family-states`
**Scope**: One umbrella spec; five sequential previews; P1 primary filled actions ready
**Created**: 2026-11-30
**Status**: generated, reviewer-owned

| ID | Quality dimension | Question | Trace |
| --- | --- | --- | --- |
| CHK001 | Umbrella scope | Are all four reported areas and five queued previews listed? | Preview queue, US1–US5 |
| CHK002 | Gate protocol | Does the pack say a preview approval is not implementation permission? | Gate protocol, FR-008, Assumptions |
| CHK003 | Completeness | Are all four P1 controls covered by exact requirements? | US1, FR-001, FR-002 |
| CHK004 | Consistency | Do FR numbers match P1 preview readouts and Success Criteria? | FR-001, SC-002, preview |
| CHK005 | Measurability | Can each criterion be answered with Playwright/CDP? | SC-001–SC-005 |
| CHK006 | Stability | Are accepted 004/193 sizes preserved and only face/states changed? | FR-001, Assumptions, preview footer |
| CHK007 | Narrow scope | Are other families, modals, routes, views and scripts excluded from P1? | FR-007, P1 preview |
| CHK008 | Press semantics | Does the pack forbid scale/move, define press as a visible token tint, and exclude pressed-up? | US1, FR-002, Edge Cases |
| CHK011 | Hover weight | Are text/icon weight gains paint-only, box-stable, and reset on press? | UI/UX, preview |
| CHK012 | Weight contract | Are base font weights and SVG strokes consistent, with paint-only hover +.2px and press reset? | FR-010, UI/UX |
| CHK013 | Contextual class | Do Next, the three modal actions and Switch &amp; remove carry `.editor__save` while keeping their JS hooks? | FR-009, FR-011, FR-012, preview |
| CHK014 | Filled utility | Does Reload remain a counted icon-only filled-primary with its hook, accessible name and shared states? | FR-013, preview |
| CHK015 | Normal buttons | Do the three Generate actions use the 38px/r9 filled face without changing classes or JS hooks? | FR-014, preview |
| CHK016 | Placement rule | Are the five allowed placements listed, labelled on every card and enforced with a recorded-exception rule? | FR-015, preview |
| CHK017 | Danger scope | Are the 14 non-legacy danger controls shown in three categories, with legacy red buttons and non-buttons excluded? | FR-016, P2 preview |
| CHK018 | Danger categories | Do all final confirmations share the danger-filled face, the six row icons share one glyph, and the text trigger stay outlined and box-stable with the pinned verse exception? | FR-017, P2 preview |
| CHK019 | Confirmation labels | Does every final confirmation name its entity, with no bare `Delete` or `Remove` label? | FR-018, P2 preview |
| CHK020 | Generate rows and marks | Does the entry list span the modal width with no side/bottom padding while rows carry 12px inner side padding, with slot marks vertically centred and clearing text by 12px? | FR-020, live Generate modal |
| CHK021 | Chooser states | Are Chosen and Selected distinct, with only the selected option tinted? | FR-021, P3 Generate revision |
| CHK022 | Media play family | Do the reading audio and both video plays and the projector's audio and video plays share one state contract — same rest/hover/press ordering, no scale, stable box, disabled `.45` where a button — with the primary fill kept only on the light-canvas audio play? | FR-026, `test_media_play_states`, projector test in `test_video_display` |
| CHK009 | Assumptions | Is every unasked default recorded with its reason? | Assumptions, Clarifications |
| CHK010 | Boundaries | Does the preview say what it cannot exercise? | Preview README |
