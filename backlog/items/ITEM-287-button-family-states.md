---
id: ITEM-287
status: done
title: 'UI consistency revamp — sequential preview approvals'
type: feat
priority: P1
effort: L
created: 2026-11-30
updated: 2026-12-10
spec: ../specs/266-button-family-states/spec.md
branch: feat/266-button-family-states
pr: #693
issue: 954
closed_at: 2026-12-10
closed_reason: merged into develop (PR #693)
bump: minor
release_version: 1.52.0
---

# ITEM-287: UI consistency revamp — sequential preview approvals

## Summary

One umbrella slice for the four areas the owner reported: button families, modals, list borders and
centring. The owner requires previews to be shown and approved one at a time. The spec carries five
queued previews: P1 primary filled actions (ready), P2 danger buttons (ready), P3 modal grammar,
P4 list borders, P5 centring. Gate 1 waits until all queued previews are approved; a single preview
approval does not authorize implementation.

## Notes

- Preview 1: `specs/266-button-family-states/preview/index.html` — Search, Project, Save, Next.
- The owner chose to keep one big spec after first narrowing the work; that decision is recorded in
  the spec's Clarifications.
- No product code is part of the preview pack.

## Acceptance sketch

- P1: all 26 non-legacy filled-primary occurrences keep their contextual boxes, with shared
  theme-derived face and rest/hover/press/disabled states; Next carries `.editor__save` for the face
  and keeps `.generate__next` as its JS hook; hover has subtle paint-only weight and press returns
  weight to normal; no resizing, no pressed-up state.
- P2: danger buttons — 14 controls in three categories in `preview/danger.html`; final confirmations
  danger-filled, six row icons sharing the Media Library glyph, regular text trigger outlined; legacy
  red buttons excluded.
- P3: modal frame tiers, header/footer rules, action order, overlay/nesting and motion.
- P4: list separators between visible rows only.
- P5: centring verified at 1920×1080 and 1920×1200.
- No new colours, routes or server views.

## Links

- Spec: [266](../specs/266-button-family-states/spec.md)
- Related items: ITEM-285 and ITEM-286 (stashed earlier attempts, not reused)
