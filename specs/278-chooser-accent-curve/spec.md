# Feature Specification: The Generate chooser's chosen-option accent curves with the row

**Slice**: `specs/278-chooser-accent-curve`
**Branch**: `feat/278-chooser-accent-curve`
**Card**: ITEM-302
**Created**: 2026-12-12
**Status**: Accepted — gate 1 (preview baseline)
**Input**: "can you make the generate chooser options strip accent to have a curve like the notification"

The Generate chooser marks the already-chosen option with a 3px accent bar down the row's left
edge. Today that bar is a 3px slab clipped by the row's overflow, so it meets the row's 10px
corner as a straight edge. The notification toast marks itself with a 3px left border that
curves inside its 10px corner. This slice changes the chooser marker to the toast's
construction: the row's own left border on a full-size transparent layer, with
`border-radius: inherit`, so the accent follows the row's corner at the top and bottom. Row
geometry, content, states and chooser behaviour are unchanged; only the marker's shape
changes.

This modifies `reading/R82` (spec 266 FR-021, `specs/266-button-family-states/spec.md:156`)
and the `generate` capability. Spec 266's pack stays untouched as the record of what shipped
then. The two screenshots sent with the request did not reach the vision model; the reference
is read from `.edit-toast` in `static/styles/design/components.css:3410–3470`
(`border-left: 3px solid var(--toast-accent)`, 10px corner).

## User Scenarios & Testing

### US1 — The chosen option's accent curves with the row (P1)

**Why this priority**: the owner's request is the whole of it; today the marker reads as a
clipped slab, not as the notification's accent. The chosen option should carry the same
curved 3px accent as the toast.

**Independent Test**: open the Generate chooser, choose an option, confirm, reopen, and read
the chosen row's `::before` geometry plus its left-edge pixel profile. The before box must be
the row's box, the border must be 3px left only, the radius must equal the row's 10px, the
background must be transparent, and the profile must match the toast's within 1px at both
corners. Unchosen rows must draw nothing and the row boxes must not move.

**Acceptance scenarios**

1. **Given** the Generate chooser with a chosen option, **when** it opens, **then** the chosen
   row's left edge shows a 3px accent that follows the row's 10px corner at the top and
   bottom, and the row's box, content and position do not move.
2. **Given** an unchosen row, **when** the chooser opens, **then** no accent is painted; the
   row's 1px divider stays.
3. **Given** a merely selected row, **when** the chooser opens, **then** it keeps its own
   tint/border and draws no accent.
4. **Given** the notification toast, **when** its 3px left accent is compared with the chosen
   row, **then** both are 3px on a 10px corner and their left-edge profiles match within 1px.

### US2 — The marker is the row's border, not a clipped box (P2)

**Why this priority**: the shape must survive any row width or radius and must not depend on
`overflow: hidden` clipping; a 3px box cannot hold a 10px curve by itself.

**Independent Test**: a Playwright probe reads the chosen row's `::before` computed geometry
and compares it with the row's box; a second probe checks an unchosen row and a row with a
radius override.

**Acceptance scenarios**

1. **Given** any row size, **when** the marker is read, **then** the before border box equals
   the row's border box within 0.5px.
2. **Given** a row with a radius override, **when** the marker is read, **then** the before
   radius is the inherited value, not a hard-coded 10px.
3. **Given** unchosen rows, **when** the marker is read, **then** opacity is `0` and no
   accent is painted.

### Edge Cases

- **When** the viewport is narrow, **then** the marker scales with the row; there is no
  breakpoint-specific value.
- **When** the row's radius is overridden, **then** `border-radius: inherit` tracks it.
- **When** reduced motion is active, **then** the marker appears at its final opacity with no
  additional motion; the existing opacity transition is the only motion.

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | The already-chosen option SHALL be marked by a 3px `--active-bg` left border on a full-size transparent layer carrying the row's own corner radius, so the accent curves with the row at both corners. | `modified: generate` (spec 266 FR-021), `modified: reading` (R82) |
| FR-002 | Unchosen rows SHALL draw no accent; a merely selected row SHALL keep its own tint/border and draw no accent. | `modified: generate` (spec 266 FR-021), `modified: reading` (R82) |
| FR-003 | Row geometry, content, states and the 1px divider SHALL be unchanged; the marker SHALL NOT add a route, server view, colour literal, or layout shift. | `modified: generate`, `modified: reading` |
| FR-004 | The existing marker/opacity e2e SHALL stay green, and a new geometry test SHALL assert the full-size before box, 3px left border only, 10px radius, transparent background, and chosen/unchosen opacity. | `modified: generate` (test) |

### Key Entities

- **Generate chooser row** — an option row with `data-chosen` / `data-selected` / `data-choose-pick`.
- **Chosen marker layer** — the row's `::before`, full-size, transparent except a 3px left border, `border-radius: inherit`.
- **Notification toast** — `.edit-toast`, 3px left `--toast-accent` border, 10px corner; the reference construction.
- **Row radius** — 10px by default, inherited by the marker.

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | The chosen row's before box equals its row box within 0.5px, has a 3px left border only, 10px radius, transparent background, opacity 1. | Playwright computed style in the preview and the e2e. |
| SC-002 | Unchosen and merely selected rows have opacity 0 and no painted accent; the pending selection keeps its tint/border. | Playwright computed style; the preview's Ops B/C. |
| SC-003 | The chosen row's left-edge accent profile matches the notification's within 1px at both corners; both are 3px/10px. | Pixel profile of the preview screenshots at 1440×900. |
| SC-004 | The existing marker/opacity e2e stays green; the new geometry test passes on the slice and fails on the base; no new route/server/colour literal. | Targeted e2e on a throwaway DB; `git diff` inspection. |

## UI/UX

Preview: `specs/278-chooser-accent-curve/preview/index.html` (real modal markup from spec 266,
the slice's rule, 3 rows: Ops A chosen, Ops B pending, Ops C unchosen). The live
`/tatib/332/` in this database opens the service list, not the Generate modal, so the preview
is static; the e2e drives the real page.

- **Layout / position**: preview row `440 × 63.40625` at `(540, 191.3906)`; the live modal row
  is `531 × 80.2031`. The marker sits on the row's left border box; no shift.
- **Size / spacing**: accent `3px` wide; row radius `10px`; the before border box equals the
  row box within 0.5px (`440 × 63.4062` measured in the preview). The notification toast is
  `560 × 65.38` with the same 3px/10px construction.
- **Colour / typography**: chosen accent `rgb(28, 92, 60)` light / `rgb(124, 156, 240)` dark;
  the chosen name uses the same ink at weight 700. Unchosen row divider `rgb(217, 214, 205)`;
  no new colour literal.
- **States**: rest chosen (accent), hover (wash/focus border), press (deeper wash), selected
  (accent tint/border, no accent), chosen + selected (accent stays), unchosen (no accent).
- **Motion**: opacity `200ms var(--ease)` (`cubic-bezier(.32,.72,.28,1)`); no geometry motion;
  reduced motion shows the final state with no additional transition.
- **Responsive**: the marker uses the row's own box and `border-radius: inherit`, so it tracks
  any width/radius; no breakpoint-specific values.

## Assumptions

- The two screenshots did not reach the vision model; the reference is `.edit-toast`. If the
  intended strip is different, the slice reopens at Specify.
- The preview is static because the live `/tatib/332/` in this database opens the service list;
  the page uses the real modal markup from spec 266 and the slice's rule. The e2e covers the
  real page.
- The marker applies to `[data-chosen="true"]` only, not `[data-selected="true"]` (pending
  selection), per spec 266 FR-021's distinction.
- Bump `patch` 1.41.1 → 1.41.2: user-visible visual fix on an existing surface, no behaviour
  change.

## Clarifications

### Session 2026-12-12

- Q: Which notification did you mean? → SKIPPED, assumed: the two images did not reach the
  vision model; the target is `.edit-toast` (`components.css:3410–3470`). Default stands until
  the owner names another strip.
- Q: Should the pending selection carry the curve too? → SKIPPED, assumed: no; FR-021 keeps
  chosen and selected distinct, and the marker is chosen-only.
- Q: Is the static preview acceptable? → SKIPPED, assumed: yes for this component, with the
  e2e as the real-page evidence; the live route limitation is recorded in the preview README.
