# Feature Specification: Cue the projector when the next screen has a line for the congregation

**Slice**: `specs/288-next-screen-cue`
**Branch**: `feat/288-next-screen-cue`
**Card**: ITEM-311
**Created**: 2026-12-13
**Status**: Accepted
**Input**: "add a mark/icon when the next screen in text entry has line that is supposed to be spoken by the congregations?" — clarified to a mark immediately left of the keyboard-shortcuts button, part of the right-edge shortcuts control, on the screen immediately before one that has such a line, looking at the next screen of the service even when it starts a new entry.

## User Scenarios & Testing

### US1 — The operator sees that the next screen belongs to the congregation (P1)

**Why this priority**: the corner cue is how the operator keeps their place while the service runs. A next screen that the congregation speaks is a different kind of moment from the next song or the next reading; without a mark, the operator has to read the words to know it.

**Independent Test**: with a text entry whose first screen has a leader line and whose second screen has a `J:` line, the cue shows the mark on the first screen and not on the second.

**Acceptance scenarios**

1. **Given** a service with a text entry whose screen 1 has a leader line and screen 2 has a line spoken by the congregation **When** screen 1 is showing **Then** the projector's right-edge shortcuts control shows the congregation mark.
2. **Given** the same service **When** screen 2 is showing **Then** the cue does not show the mark, because screen 2 is the congregational screen itself, not the screen before it.
3. **Given** a service where the immediate next screen is a song, a passage, a media entry or a blank rest **When** the current screen is showing **Then** the cue does not show the mark.

### US2 — The mark sits in the right-edge control without disturbing it (P2)

**Why this priority**: the cue is a small HUD; a mark that shifts the next-entry label or overflows the cue would cost more than it gives.

**Independent Test**: at the projector's four checked widths, the mark sits in the right-edge control immediately left of the keyboard-shortcuts button, the next-entry button remains visible, and the cue's existing ellipsis still applies.

**Acceptance scenarios**

1. **Given** the cue has room **When** the mark is shown **Then** it sits immediately left of the keyboard-shortcuts button as part of that right-edge control — same 34×24 box as that button, kept in bright `--on`, vertically centred in the 24px row.
2. **Given** the cue is narrow **When** the mark is shown **Then** the cue still ellipsizes the entry label and the next-entry button remains reachable; the mark itself is never truncated.
3. **Given** the mark is not applicable **When** the cue renders **Then** it takes no space (`display: none`), so the cue is exactly as it is today.

### Edge Cases

- **When** the current screen is the last screen of the service **Then** there is no next screen and no mark.
- **When** the immediate next screen is the built-in blank rest that ends an entry **Then** it has no lines and no mark.
- **When** the immediate next screen is a text screen with only leader or ordinary lines **Then** no mark.
- **When** the immediate next screen is a text screen with a `J:`, `K:`, `Jemaat:`, `Kuria:`, `Bapa:`, `Inang:` or `Namaposo:` line, or a joined `P+J:` line **Then** the mark shows.
- **When** the next screen starts a new text entry **Then** the mark still shows, because the cue looks at the next screen of the service, not only the current entry.
- **When** the service is refreshed or the current screen moves **Then** the mark is re-evaluated and follows the new current screen.

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | On the projector page, when the immediate next screen is a non-blank text screen containing at least one line with voice `join` or `assembly`, the projector's right-edge shortcuts control shows a congregation mark. | `projector` (new at Fold) |
| FR-002 | The mark is hidden when the immediate next screen is blank, is not a text screen, or has no `join`/`assembly` line. | `projector` (new at Fold) |
| FR-003 | The mark is part of the right-edge shortcuts control, immediately left of the `#keys` keyboard-shortcuts button (bottom right), outside the corner cue, in the same fixed 34×24px box with a 34×24px SVG (24-unit viewBox at 1:1, painted glyph 22×17px) as that button, vertically centred with the 24px button and kept in bright `var(--on)`, and does not change the cue's or button's behaviour. | `projector` (new at Fold) |
| FR-004 | The mark exposes `role="img"` and `aria-label="Next screen has a line for the congregation"`, and is hidden with `display: none` when not applicable. | `projector` (new at Fold) |
| FR-005 | The cue re-evaluates the mark on every screen move, service refresh and initial render, and the mark follows the new current screen. | `projector` (new at Fold) |
| FR-006 | When the mark is shown, the cue reserves 42px so the next-entry button's right edge clears the mark at 375×700; while a Go To fetch is active, the mark is hidden and the loading ring remains the only loading signal. | `projector` (new at Fold) |

### Key Entities

- **Projector screen** — one entry's one screen, with `entry_index`, `blank`, and (for text) `lines` carrying each line's `voice`. No new field; the mark is computed from the existing screen list.
- **Corner cue** — the projector's `#corner-cue` HUD, with `#cue-progress` and `.cue-separator` as its existing parts. The mark is part of the right-edge shortcuts control immediately left of the `#keys` keyboard-shortcuts button, not a child of the cue and not a child of the button (it stays non-interactive).

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | On the screen before a congregational text screen, the mark is visible; on the congregational screen itself, it is hidden. | Playwright: `#cue-congregation` visible on screen 1, `display: none` on screen 2. |
| SC-002 | With a next screen that is a song, passage, media entry or blank rest, the mark is hidden. | Playwright: same assertion for each next-screen kind. |
| SC-003 | With a next screen that is a text screen holding only leader/ordinary lines, the mark is hidden; with a `J:` or `P+J:` line, it is shown. | Playwright: two text entries, one unmarked, one marked. |
| SC-004 | With the next screen starting a new text entry that has a congregational line, the mark shows on the current screen. | Playwright: current entry ends, next entry's first screen has `J:`. |
| SC-005 | At 1440×700, 900×700, 600×700 and 375×700, the mark is left of the keyboard-shortcuts button with a clear gap, in the same 34×24px box as that button and kept bright `--on`, the next-entry button is visible, and the cue does not overflow its right constraint. | Playwright: bounding boxes, colours and `scrollWidth <= clientWidth` at each width. |
| SC-006 | At 375×700 with the mark shown, the next-entry button's right edge is left of the mark's left edge (no overlap) and the cue's right constraint includes the 42px reservation; while a Go To fetch is active, the mark is hidden and the ring is visible. | Playwright: bounding boxes at 375 and during a Go To fetch. |

## UI/UX

Approved preview: the real projector page at `http://127.0.0.1:8766/projector?service=336` (slice worktree on port 8766, seeded preview service), with the mark implemented in the worktree. The static mock at `specs/288-next-screen-cue/preview/index.html` is a fallback only.

- **Layout / position**: part of the right-edge shortcuts control, outside `#corner-cue`, absolutely positioned at `right: 74px; bottom: 20px`, immediately left of the `#keys` keyboard-shortcuts button (34×24 at `right: 32px; bottom: 20px`), with an 8px gap; a 34×24px flex box, centred, with a 34×24px SVG. The cue itself is unchanged, and the mark is not inside the button — it stays non-interactive while the button keeps its shortcuts action.
- **Size / spacing**: 34×24px box, 34×24px SVG, 1.7 stroke on a 24-unit viewBox at 1:1 (painted glyph 22×17px, centred) — the same box, scale and effective stroke as the keyboard button's SVG; no padding, background or border.
- **Colour / typography**: `color: var(--on)` (#E8E4DC on the projector's #14130F canvas), kept bright as before even though the size now follows the keyboard button; no text, so no type size. Contrast is the off-white on the near-black canvas, well above 4.5:1.
- **States**: default only. The mark is not interactive; no hover, focus, active or disabled states. Not applicable is `display: none`, not opacity 0.
- **Motion**: none.
- **Responsive**: the same box at every width; the cue's existing ellipsis and right constraint still apply, and the mark is never shrunk. Measured at 1440, 900, 600 and 375px wide.
- **Reserved space**: when the mark is shown, the cue's right constraint becomes `calc(66px + 10vw + 42px)` (34px box + 8px gap), so the next-entry button's right edge clears the mark by 42px and the cue ellipsizes instead of overlapping.
- **Loading slot**: while a Go To fetch is active, the mark is `display: none` and the 14×14 `.cue-loading` ring is the only loading signal; when the load ends, the mark re-evaluates with the next screen.
- **Accessibility**: `role="img"` with the label above; hidden from assistive technology when not applicable.

## Assumptions

- "A line spoken by the congregation" means a line the spec 059 classifier voices `join` or `assembly`; leader and ordinary lines do not trigger. The classifier's `assembly` includes the known congregation labels `J`, `K`, `Jemaat`, `Kuria`, `Bapa`, `Inang` and `Namaposo`.
- The next screen is the immediate next screen in the projector's screen list, including the first screen of a new entry; a blank rest never qualifies because it has no lines.
- The mark is a speech-bubble glyph with two lines (talk), no visible text; the accessible label carries the congregation meaning.
- The mark is operator-facing bottom-right as part of the right-edge shortcuts control, immediately left of the keyboard-shortcuts button, only; the congregation-facing screen itself is unchanged.
- The 42px reservation is the mark's 34px box plus the 8px gap; the cue's right constraint includes it only while the mark is shown.
- The Go To loading ring occupies the same slot; the mark yields to it while `gotoBusy` and returns with the next screen when the load ends.

## Clarifications

### Session 2026-12-13

- Q: Where should the mark sit? → A: "in the corner cue in the projector"; later corrected: "put the mark/icon to the left of keyboard icon". The mark is bottom-right, immediately left of the `#keys` keyboard-shortcuts button, outside the cue; the corner cue keeps its current contents.
- Q: Which icon treatment should the mark follow — the corner cue's 19px glyphs or the keyboard button's? → A: "make it to be part of that right-edge control then"; then "keep the bright color". The mark takes the `#keys` control's size: same 34×24px box and SVG, 24-unit viewBox at 1:1 — but its colour stays bright `var(--on)`, not the button's muted resting colour.
- Q: Every screen that contains a congregational line, or only the one before? → A: "Only on the screen immediately before one that does".
- Q: Only the next screen of the same text entry, or the next screen of the service even when it starts a new entry? → A: "The next screen of the service, even when it starts a new entry".
- Q: Card number after `develop` advanced past the branch point? → A: retaken at Analyze (2026-12-13): ITEM-309 is taken on `develop` by spec 287 and ITEM-310 is claimed by the sibling spec 289 worktree, so this slice is ITEM-311; spec 288 is free (`develop` maximum 287, sibling claims 289) and the declared patch was 1.45.1 against `develop` 1.45.0 — retaken at delivery to **1.45.2**, because `develop` reached 1.45.1 (spec 289) while this branch was open. Capability anchors corrected mechanically to `projector` (new at Fold; `docs/spec/projector.md` carries R1–R21 on `develop`).
- Q: F1/F2 at gate 2? → A: "Accept at gate 2" with FR-006/SC-006 added; the spec reopens at Specify for those two rows. The 375 reservation and the `gotoBusy` hide are implemented as FR-006.