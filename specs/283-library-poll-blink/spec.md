# Feature Specification: the Media Library list must not redraw on an unchanged poll

**Slice**: `specs/283-library-poll-blink`
**Branch**: `fix/283-library-poll-blink`
**Created**: 2026-12-13
**Status**: Accepted
**Input**: "the media library file list blinks every few seconds"
**Demand**: `ITEM-306` (new card)
**Capability**: `media-library/R10` (new)
**Preview**: live preview at `http://127.0.0.1:8767/media-library/` — the probe in
`specs/283-library-poll-blink/preview/probe.py` counts row-node replacements over 5 idle
seconds (before: the shipped page; after: this slice's candidate guard), with the companion
mocked at the route layer.

Root cause, traced before any fix was written: `media-handoff.js` polls the companion every
2 seconds (`setInterval(poll, 2000)`) and every poll ends in a `render()` that dispatches
`media:status`. The Media Library listener (`media-library.js`) answers every event with an
unconditional `render()`, whose first act is `list.replaceChildren()` — so every row is
destroyed and rebuilt twice a second even when the poll's payload is byte-identical to the
last one. Each rebuild repaints the list (the blink), drops `:hover`, and takes keyboard
focus with it — the last two are directly visible against spec 282's hover-reveal rows.
Spec 148 already removed the double-draw on refresh actions; this poll path was left
re-drawing on a timer. Reproduced by `tests/e2e/test_media_library_poll.py`: two identical
`media:status` dispatches replace the row nodes (red), a changed payload still redraws
(green control).

## User Scenarios & Testing

### US1 — An idle list holds still (P1)

**Why this priority**: this is the report. An idle list that rebuilds every 2 seconds reads
as broken, and steals hover/focus from the operator mid-work.

**Independent Test**: open the library, let several poll cycles pass, and count row-node
replacements (probe) or dispatch two identical `media:status` events and compare node
identity (E2E). Zero replacements idle; the list is visually still.

**Acceptance scenarios**

1. **Given** the Media Library connected and idle **When** poll cycles pass with an unchanged
   payload **Then** the row DOM nodes are the same nodes afterwards — no rebuild, no blink.
2. **Given** a row holding keyboard focus (or hover) **When** an unchanged poll arrives
   **Then** the focus (hover) is still on that row afterwards.
3. **Given** the list **When** an unchanged status is dispatched twice more **Then** it is
   still drawn exactly once — the guard never leaves it undrawn.

### US2 — A changed status still redraws (P1)

**Why this priority**: the guard must not become a stale list. Transfer progress and
come-online changes arrive on the same event and are the reason the listener re-renders.

**Independent Test**: dispatch a status whose `online` map gains an entry (and, in the
probe, one whose transfer progress advances); the row redraws with the new cloud glyph /
progress ring.

**Acceptance scenarios**

1. **Given** a file not yet shown available online **When** a status arrives with its
   `online` deadline **Then** the list redraws and the row shows the available-online glyph.
2. **Given** an active upload **When** the next poll's transfer bytes advance **Then** the
   list redraws so the cancel ring's progress moves.
3. **Given** the guard in place **When** Share, Remove or Save setting refreshes the list
   **Then** it still draws exactly once (spec 148), and a cancelled remove still settles
   without a move.

### Edge Cases

- The first status event after load: the list was already drawn by `refresh()`; an identical
  first payload skips the redraw without leaving anything undrawn, and a differing first
  payload (e.g. online entries already known) still redraws.
- Payload comparison is by serialized value, not reference: the handoff hands over a fresh
  object each poll. Key order comes from the same JSON sources each cycle, so equal states
  serialize equally; a reordered-but-equal payload would redraw once and then hold still.
- While a transfer progresses, payloads differ every cycle and the list redraws each cycle —
  the same cadence as today; only the idle case changes.
- If the companion drops (`connected` false), the listener already does not render; the
  guard does not change that path, and reconnecting with a changed payload redraws.

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | On a `media:status` event whose `online` and `transfers` payloads serialize identically to the ones the list currently shows, the Media Library SHALL NOT re-render the file list (no node replacement). | `media-library/R10` |
| FR-002 | On a `media:status` event whose payload differs, the list SHALL re-render with the new cloud state and transfer progress, exactly as today. | `media-library/R10` |
| FR-003 | The guard SHALL NOT change any other refresh path: initial load, Share, Remove, Save setting and filter/sort actions still draw the list exactly once (spec 148, `media-library/R8` context). | `media-library/R10` |
| FR-004 | No surface outside the Media Library's `media:status` listener SHALL change: the handoff poll, its 2-second cadence, the transfer rail and the service-media views keep their current behaviour. | `media-library/R10` |

### Key Entities

- **`media:status` event** — `{online, transfers, files}` dispatched by the handoff on every
  poll render. The library consumes `online` (cloud deadlines per SHA-256) and `transfers`
  (jobs, incl. upload progress); the guard compares exactly those two.
- **Current shown state** — the library's own `cloud` and `jobs` variables, i.e. the payload
  the on-screen rows were drawn from.

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | Idle list holds still across poll cycles | row-node replacements over 5 idle seconds in the live probe: before ≥2, after 0 |
| SC-002 | Identical dispatched statuses do not replace nodes; a changed one does | E2E node-identity assertions in `test_media_library_poll.py` |
| SC-003 | Focus/hover survive an unchanged poll | E2E: focused row is still `document.activeElement` after identical dispatches |
| SC-004 | Refresh actions still draw once | existing spec 148 E2E (`test_a_library_refresh_never_moves_a_row`, drawn-once cases) stays green |

## UI/UX

Live preview at `http://127.0.0.1:8767/media-library/`, 1440 × 900. Measured by
`specs/283-library-poll-blink/preview/probe.py` (mocked companion; the real handoff poll
runs on its 2-second timer): `#mediaFileList` child replacements, first-row node identity
and focus survival over 5 idle seconds, before (shipped) and after (candidate guard in the
worktree).

| Idle 5s window | Before | After |
| --- | --- | --- |
| List child replacements | 4 | 0 |
| Originally drawn first row still the live node | no | yes |
| Keyboard focus on the row survives | no (lost to `body`) | yes |

- **Layout / position**: unchanged — same rows, same grid (spec 282); the guard only stops
  rebuilding identical rows.
- **Size / spacing**: unchanged; no box is created, moved or resized by this slice.
- **Colour / typography**: unchanged. The visible difference is the absence of the repaint
  flash each rebuild caused.
- **States**: hover and `:focus-visible` focus now persist across idle polls (measured
  above); empty, error, loading and disabled states are untouched.
- **Motion**: none added; the fix removes a periodic repaint rather than animating one.
- **Responsive**: unchanged at 390px — the guard is data-keyed, not viewport-keyed.

## Assumptions

- The guard sits in the library's `media:status` listener, not in the handoff's poll:
  the poll's 2-second dispatch also drives the transfer rail and the service-media views,
  whose repaint cadence is their own business and out of this report's scope. Guarding the
  producer would change all three surfaces for a one-surface symptom.
- Serialized-value comparison (`JSON.stringify` of `online` + `transfers`) is the change
  test: both payloads arrive as fresh JSON-parsed objects each cycle from the same two
  sources, so equality is stable when nothing moved, and any real change (deadline added,
  bytes advanced) differs.
- During an active transfer the list still redraws per poll — progress must move — so the
  blink can still occur mid-upload; the report is the idle blink, and fixing the ring to a
  targeted update is a different slice if wanted.
- `bump: patch` is expected for a bugfix with no new capability surface; declared at Plan,
  reviewed at gate 2.
- The card is new (`ITEM-306`); the owner promotes it to `Ready` after gate 1.

## Clarifications

### Session 2026-12-13

No clarifying questions were needed; no `[NEEDS CLARIFICATION]` markers remain. The one
design fork (guard at the listener vs. guard at the poll producer) is recorded as an
assumption above with its reasoning, for the owner to strike at gate 1 if they prefer the
producer guard.
