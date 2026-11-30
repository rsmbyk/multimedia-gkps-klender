# Feature Specification: Go To search button in the projector corner cue

**Slice**: `specs/263-cue-search-button`
**Branch**: `feat/263-cue-search-button`
**Created**: 2026-11-30
**Status**: Accepted (gate 1, 2026-11-30; the live preview was built and measured first)
**Input**: "can you add search button to projector corner cue?" · clarified as "Go To — passage or
song search (currently only the G key)"
**Demand**: `ITEM-285` (proposed at Specify; card opened before the first push)
**Capability**: `projector/R19` added (provisional number; re-check against unmerged slices at Fold)

## Scope

### In scope

- One pointer control in the corner cue, next to the service-list button, that opens the existing
  Go To panel.
- The button's rest, hover, active, open, focus and hidden states, and its `aria-expanded` mirror.
- Cue geometry: the separator, label, baits, progress, next button and shortcuts button after the
  added control.
- The existing empty-stage, audio-playback, fetch-lock, keys-open and corner-hidden gates as they
  apply to the new control.

### Out of scope

- The Go To panel's contents, index fetch, lookup grammar, results, detour painting or Back.
- The `G` shortcut, the service-list button and the shortcuts button's own behaviour.
- The OBS dock, overlay, reading page, server endpoints, schema and display-state keys.

## User Scenarios & Testing

### US1 — A pointer operator opens Go To from the cue (P1)

**Why this priority**: the request is a pointer affordance for a search that is otherwise
keyboard-only; opening it on click is the whole change.

**Independent Test**: open `/projector?service=312` at 1920×1080, click `#cue-find`, and read the
Go To panel and the search field's focus. The panel opens and the field takes focus without a key
press or a fullscreen transition.

**Acceptance scenarios**

1. **Given** a projector with a service showing **When** the operator clicks the magnifier button
   in the cue **Then** the existing Go To panel opens with its input focused and the button reads
   `aria-expanded="true"`.
2. **Given** the cue at rest **When** the button is hovered, pressed or opened **Then** it takes the
   same colour and background values the service-list button uses for those states.
3. **Given** the panel is open **When** a passage or song is typed and chosen **Then** the existing
   Go To flow paints it exactly as it does after `G`; the button adds no fetch and no second panel.
4. **Given** the button has keyboard focus **When** `:focus-visible` applies **Then** the same 1px
   outline and 3px offset as the service-list button are drawn.

### US2 — The button obeys the projector's existing gates (P2)

**Why this priority**: the cue is part of the locked surface during playback and fetches; a new
control that bypassed those gates would move the screen at the wrong moment.

**Independent Test**: open an empty projector, click the button; open Go To with `G` and then click
at the button's own coordinates; start a recording and click the button; hide the corner with `C`.
The button is present on an empty stage, the panel's own overlay consumes the second click, playback
ignores the button, and `C` hides the button with the cue.

**Acceptance scenarios**

1. **Given** no service or a service with no entries **When** the cue is looked at **Then** the
   button is still painted at its normal box and still opens Go To.
2. **Given** the Go To panel is open **When** the operator clicks where the button sits **Then**
   the panel's dismiss overlay closes the panel and `aria-expanded` returns to `false`; the button
   is not a second toggle.
3. **Given** a recording is playing **When** the button is clicked **Then** nothing opens, the
   screen stays on the recording and playback continues.
4. **Given** a chapter or song fetch is in flight **When** the button is clicked **Then** the
   existing loading lock still refuses input; no second fetch or panel state is introduced.
5. **Given** the keyboard opens Go To with `G` **When** it closes by `Escape` or the overlay
   **Then** the button's `aria-expanded` is `false` just as it is after a pointer opening.
6. **Given** `C` has hidden the corner **When** the pointer returns to the bottom-left **Then** the
   button is hidden with the cue and cannot be clicked; `C` restores it.

### Edge Cases

- **When** the shortcuts sheet or service list is open **Then** their own layers block the corner,
  so the button neither opens Go To nor steals focus.
- **When** the Go To index has not loaded **Then** the button opens the panel and the panel's
  existing "Loading search…" state applies; the button gains no new spinner.
- **When** the window is narrow enough to reflow the other HUD controls **Then** the button keeps
  its 24×24 box and its 2px gap from the service-list button.

## Requirements

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | The corner cue SHALL contain a button carrying a magnifier SVG, a 24×24 hit box, a 19×19 icon, an accessible name of `Passage or song search`, `aria-controls="projectorFind"` and an `aria-expanded` state starting at `false`. | `projector/R19` |
| FR-002 | Clicking the button SHALL call the same `openFind('g')` path as the `G` key, opening the existing panel with an empty field and the input focused, and SHALL make no request beyond the index fetch `projector/R1` already declares. | `projector/R19`, `projector/R1` |
| FR-003 | `aria-expanded` SHALL be `true` for the whole time the Go To panel is open and `false` after every close path — `Escape`, the dismiss overlay, or `closeFind()` — whether the panel was opened by the button or by `G`. | `projector/R19` |
| FR-004 | While the panel is open, a click at the button's coordinates SHALL be consumed by the existing dismiss overlay and close the panel; the button SHALL NOT be a second toggle or raise the cue above that overlay. | `projector/R19` |
| FR-005 | The button SHALL be painted on an empty stage and SHALL be hidden with the cue by `C`. It SHALL be inert while a recording plays (`projector/R5`) and while the shortcuts sheet or service list owns the pointer. | `projector/R19`, `projector/R2`, `projector/R5` |
| FR-006 | The cue's existing separator, passage or song label, baits, progress, next button and shortcuts button SHALL keep their boxes and styling apart from the 26px right shift caused by the 24px button plus its 2px gap. | `projector/R19` |
| FR-007 | The `G`, `J`, `K`, `F`, `C`, `T`, arrows and `Escape` meanings, the Go To index, the detour and the display state SHALL be unchanged. | `projector/R19` |
| FR-008 | The slice SHALL add no server endpoint, schema field, migration or display-state key. | `projector/R19` |

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | One click opens Go To by pointer. | `body.find-open` is set, `#projectorFind` is visible, `document.activeElement.id` is `projectorFindInput`, and the button's `aria-expanded` is `true`. |
| SC-002 | The cue's geometry changes only by the new control's width. | Measured boxes: service button stays at x=32; new button x=58, 24×24; separator x 61.1→87.1; prefix x 73→99; next x 244.1→270.1; shortcuts x=1854 unchanged at 1920×1080. |
| SC-003 | The button's states match the service-list button's language. | Rest `rgb(81, 77, 71)` on transparent, hover `rgb(129, 125, 116)` on `rgb(42, 39, 34)`, active and open `rgb(232, 228, 220)` on `rgb(42, 39, 34)`, 5px radius, `pointer` cursor, 19×19 icon. |
| SC-004 | Open state is mirrored for pointer and keyboard. | `aria-expanded` is `true` after click and after `G`; `false` after `Escape` and after the overlay click at the button's coordinates. |
| SC-005 | Empty, locked and hidden states hold. | The button is visible on service 323 (no entries), ignored while a recording plays, and hidden with the cue after `C`. |

## UI/UX

Live preview: slice at `http://127.0.0.1:8787/projector?service=312`, base at
`http://127.0.0.1:8788/projector?service=312` (base commit `868832ce`). Measured in Chromium at
1920×1080, DPR 1, service 312, after the cue had settled; the probe is
`specs/263-cue-search-button/preview/probe.py`.

| State | New button | Separator x | Prefix x | Next x | Shortcuts x |
| --- | --- | --- | --- | --- | --- |
| Base | absent | 61.1 | 73 | 244.1 | 1854 |
| Slice, rest | x=58, y=1036, 24×24 | 87.1 | 99 | 270.1 | 1854 |
| Slice, open | same box | 87.1 | 99 | 270.1 | 1854 |

- **Layout / position**: the button sits immediately right of `#cue-service` (x=32, 24×24) with a
  2px gap; both share the cue's 24px alignment band at y=1036.
- **Size / spacing**: 24×24 hit box, 5px radius, 19×19 SVG, 2px `margin-left`; every following
  cue child moves right exactly 26px.
- **Colour / typography**: rest `rgb(81, 77, 71)` / transparent; hover `rgb(129, 125, 116)` /
  `rgb(42, 39, 34)`; active and open `rgb(232, 228, 220)` / `rgb(42, 39, 34)`; focus-visible
  outline 1px `var(--on)` at 3px offset, shared with the service-list button.
- **States**: rest · hover · active · open · focus-visible · empty stage · fetch loading · audio
  locked · corner hidden. Reach each through the live route in `preview/README.md`.
- **Motion**: shares the service-list button's 120ms colour/background transition; the panel keeps
  its existing 180ms `projectorListIn` / `projectorListOut` animations, and the Go To spinner keeps
  its existing 14px box at `right: 74px; bottom: 25px`.
- **Responsive**: measured at 1920×1080; at narrower windows the button keeps its 24×24 box and the
  2px gap, and the cue's own `overflow: hidden` / ellipsis rules are unchanged.

## Assumptions

- "Search" means the Go To passage-or-song panel, because that is the search the owner selected;
  the service-list button already carries entry search.
- Placement is immediately right of the service-list button, using that button's own box, colour
  and focus rules rather than a new visual language.
- The button opens the panel but does not add a second close control: while the panel is open the
  existing dismiss overlay is above the cue, so a click at those coordinates closes it, matching
  the service-list button's behaviour.
- The accessible name and tooltip come from the panel's own label, `Go To · Passage or Song`.
- `ITEM-285` and `projector/R19` were free when Specify ran; both are re-checked before the push
  and at Fold because sibling slices can take either number while this pack is open.

## Clarifications

### Session 2026-11-30

- Q: What should the new corner-cue search button open? → A: "Go To — passage or song search
  (currently only the G key)". FR-001 and FR-002 are written for that panel; no menu of search
  options was added.

No `[NEEDS CLARIFICATION: …]` markers remain (0).
