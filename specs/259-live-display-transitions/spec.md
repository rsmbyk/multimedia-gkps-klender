# Feature Specification: live display transitions

**Slice**: `specs/259-live-display-transitions`
**Branch**: `feat/259-live-display-transitions`
**Created**: 2026-11-28
**Status**: Draft
**Input**: ITEM-274 and ITEM-275 from the owner's nine-point change request — keep the projector and OBS dock in step with a changed service without losing the live place.

## User Scenarios & Testing

### US1 — Both surfaces notice a changed service (P1)

**Why this priority**: without detection, a display can keep showing words that no longer match the service.
**Independent Test**: a service version change made elsewhere reaches the projector and dock within 10 s; a same-browser change reaches them immediately.

**Acceptance scenarios**

1. **Given** a projector showing a service **When** the server's service version moves ahead **Then** it fetches fresh service data within 10 s.
2. **Given** a dock showing the same service **When** the same change happens **Then** it fetches fresh service data within 10 s.
3. **Given** a save made in a tab of the same browser **When** the existing `update` message arrives **Then** both surfaces refresh immediately without waiting for the poll.

### US2 — An unchanged current entry keeps its place (P1)

**Why this priority**: an add or reorder elsewhere must not jolt the live words.
**Independent Test**: after a reorder that leaves the current entry present, the projector stays on that entry and the same screen.

**Acceptance scenarios**

1. **Given** the current entry is still present **When** another entry is added or the list is reordered **Then** the projector and dock stay on that entry and the same screen, with updated lists.
2. **Given** that state **When** the operator advances **Then** the next entry is the new next entry in the updated order.

### US3 — A changed current entry resets only what changed (P1)

**Why this priority**: resetting everything on any edit is as disruptive as showing stale words.
**Independent Test**: a title-only edit keeps the screen; a content edit resets to the appropriate start.

**Acceptance scenarios**

1. **Given** the current entry is a text or media entry **When** only its title or header changes **Then** the screen position is kept.
2. **Given** the current entry's content changes **When** the fresh data arrives **Then** the display starts at the first screen of that entry.
3. **Given** a passage entry **When** the currently displayed verse is still inside the new passage range **Then** that verse screen is kept; otherwise the passage restarts at its beginning.
4. **Given** a song entry **When** the current verse survives unchanged **Then** the screen is kept; if that verse's lyric changed, the verse restarts at its first screen; if the verse was removed, the display moves to the previous verse in the new selection, or the first verse when no previous one remains.

### US4 — A missing current entry falls back (P1)

**Why this priority**: showing an entry that no longer exists cannot continue.
**Independent Test**: when the current entry is deleted or removed from the service, both surfaces move to the previous projectable entry at its first screen.

**Acceptance scenarios**

1. **Given** the current entry is deleted **When** fresh data arrives **Then** the list updates and the previous applicable entry starts at its first screen.
2. **Given** the previous candidate is a divider or an unfilled slot **When** falling back **Then** it is skipped.
3. **Given** another entry was deleted but the current one survives **When** fresh data arrives **Then** the current position is kept.

## Edge Cases

- **When** the fresh service has no projectable entries **Then** both surfaces go to the idle state with an empty list.
- **When** a title-only edit is indistinguishable from a content edit **Then** the display resets to the entry start, never keeps stale content.
- **When** a song's last selected verse is removed **Then** the entry's trailing rest screen is shown.
- **When** two version changes arrive in quick succession **Then** only one refresh is in flight and the latest data wins.
- **When** a poll fails **Then** the current display is kept and the next poll retries.
- **When** a Go To detour is active **Then** the detour is not interrupted by a service version change.

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | The projector data island SHALL carry a stable key for every entry, including legacy rows, and the entry's version. | `projector/R17` |
| FR-002 | The projector data island SHALL carry the fields needed to compare title against content and to identify the current passage verse and song verse. | `projector/R17` |
| FR-003 | The projector SHALL detect a behind service version by a 10 s poll and by the existing same-browser `update` message. | `projector/R17` |
| FR-004 | The projector SHALL refresh its entry list in place on a version change. | `projector/R17` |
| FR-005 | Add or reorder SHALL keep the current entry and screen; advancing SHALL use the new next entry. | `projector/R17` |
| FR-006 | A title-only edit of a text or media entry SHALL keep the current screen. | `projector/R17` |
| FR-007 | A content edit of the current entry SHALL reset to that entry's first screen, with the passage and song refinements in FR-008–FR-009. | `projector/R17` |
| FR-008 | A passage SHALL keep its screen when the displayed verse is still inside the new passage range, otherwise restart at the beginning. | `projector/R17` |
| FR-009 | A song SHALL keep the screen when the current verse survives unchanged, start that verse when its lyric changed, and fall back to the previous surviving verse — or the first — when it was removed. | `projector/R17` |
| FR-010 | A deleted or removed current entry SHALL move to the previous projectable entry at its first screen, skipping dividers and unfilled slots. | `projector/R17` |
| FR-011 | The dock SHALL apply FR-004–FR-010 to its active row and bait list. | `dock/R21` |
| FR-012 | Only one refresh per surface SHALL be in flight; the latest fresh data wins. | `projector/R17` |
| FR-013 | A failed poll SHALL keep the current display and retry at the next interval. | `projector/R17` |
| FR-014 | A Go To detour SHALL NOT be interrupted by a service version change. | `projector/R17` |

### Key Entities

- **Entry key** — a stable identifier for a service entry or legacy row, independent of list position.
- **Fresh payload** — the projector data island with entries, screens, per-entry version and comparison fields.
- **Live place** — the current entry key plus the screen index inside that entry, and for songs the current verse key.
- **Fallback entry** — the previous entry that can actually be projected, skipping dividers and unfilled slots.

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | A cross-surface version change reaches both displays within 10 s | Playwright observes a refresh after a second client writes |
| SC-002 | Add/reorder keeps the live words and screen | Entry key and screen index are unchanged after refresh |
| SC-003 | Content edits reset only the affected part | Title-only, passage, lyric and verse-deletion cases each measured |
| SC-004 | A missing current entry falls back correctly | Previous projectable entry starts at its first screen |
| SC-005 | The dock mirrors the projector's decision | Both surfaces report the same entry key and screen index |
| SC-006 | No duplicate refresh runs in flight | Request log shows at most one per surface |

## UI/UX

`preview/index.html` is a single navigable page with the real `.projector__screens` / `.screen.is-active` stage beside an OBS dock entry list and a decision readout. Nine buttons, `ArrowLeft`/`ArrowRight` and `#<state>` deep links step through base, add/reorder, title-only, content edit, passage keep/reset, lyric edit, verse deletion and entry deletion. Each step replaces the stage with a **180 ms** opacity/translate animation (`cubic-bezier(.2,.8,.2,1)`); the readout samples computed opacity and transform for 240 ms after every step. The probe measured all nine states with the expected current place, decision, dock order and live row, and confirmed keyboard and deep-link navigation. The stage header is 28 px sans and the words 52 px sans on the projector's own dark tokens.

## Assumptions

- The 10 s cadence matches slice 258; the same-browser `update` message stays for immediacy.
- Browser-side field comparison is the chosen way to distinguish title-only from content changes; the payload must carry the fields.
- The current entry is matched by stable key, never by screen index.
- Both cards land on this one spec: ITEM-274 is the delivery card and ITEM-275 is carried with it.

## Clarifications

### Session 2026-11-28

- Q: Combine the projector and dock cards? → A: Yes, one slice for both.
- Q: Which seams? → A: recommended default after the question timed out — payload test plus Playwright for both surfaces.
- Q: What counts as the previous applicable entry? → A: the previous projectable entry, skipping dividers and unfilled slots.
