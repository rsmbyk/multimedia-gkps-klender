# Data Model: Show service media in the OBS media scenes

**Spec**: `specs/276-obs-media-source/spec.md`

No server-side entity changes: the projector islands already carry each
media screen's family key + SHA and the entry boundaries. Everything below
is browser-profile state on the OBS computer (research D004).

## Entities

### Media command record — `gkps-media` (dock-owned)

| Field | Type | Constraints | From |
| --- | --- | --- | --- |
| `entry_key` | string | the island's entry key (`entry-<pk>`) of the live media entry, or `null` | FR-002 |
| `page` | int ≥ 1 | clamped to the count in `gkps-media-info` once known | FR-012 |
| `fit` | `contain` \| `width` \| `height` | images/PDFs only; decks/video ignore | FR-013 |
| `intent` | `play` \| `pause` \| `stop` | last transport press for the held entry | FR-009 |
| `seek_s` | number \| null | committed slider position in seconds | FR-009 |
| `seek_seq` | int | incremented per seek commit; seeks are edges like intents | FR-009 |
| `seq` | int | incremented on every transport press; intents are edges, so a repeated play after a scene-exit stop still acts | FR-009 |
| `pan_rate` | `{x, y}` in −1..1 | dominant-axis only, transient while held (D004) | FR-014 |

**Relationships**: points at one **Held entry**; read by the source on
`storage` + channel messages.
**Validation**: unknown `fit`/`intent` values are ignored (treated as
contain/no-op), as the display-state reader already tolerates foreign
shapes.
**State transitions**: written on every dock pointer move and transport
press; `pan_rate` returns to `{0,0}` on release (stop dead).

### Media info record — `gkps-media-info` (source-owned)

| Field | Type | Constraints | From |
| --- | --- | --- | --- |
| `entry_key` | string \| null | the entry actually held/painted | FR-002 |
| `sha256` | string \| null | resolved identity of the held bytes | FR-003 |
| `page_count` | int ≥ 1 | known after PDF/deck load; absent before | FR-012, D009 |
| `page` | int ≥ 1 | the page currently painted | FR-012 |
| `fit` | `contain` \| `width` \| `height` | the fit currently painted (images/PDFs) | FR-013 |
| `playing` | bool | true only while the held video is actually playing | FR-010 |
| `duration_s` | number | loaded clip duration in seconds (0 until ready) | FR-009 |
| `pan` | `{x, y}` px | current pan offset, for the D-pad's travel-end disabling | FR-014 |
| `position_s` | number | last known playhead, throttled writes | FR-003/FR-009 |
| `overflow` | `{x, y}` px | measured for the current fit/page/box | FR-015/FR-016 |

**Relationships**: describes the **Held entry** as the source resolved it.
**Validation**: the dock treats a missing/stale record as "not playing, no
overrides" — the guard and pad row therefore fail safe (no prompt, no row)
rather than blocking navigation on absent information.
**State transitions**: rewritten on load, page change, play/pause/end,
fit/box change, and at most every few seconds while playing (position).

### Per-entry media memory — `gkps-media-memory` (source-owned)

| Field | Type | Constraints | From |
| --- | --- | --- | --- |
| `entries[<entry_key>]` | record | one per media entry ever held in this profile | FR-003 |
| `.page` | int ≥ 1 | last page shown | FR-012 |
| `.position_s` | number | last paused/seek position | FR-003 |
| `.fit` | `contain` \| `width` \| `height` | images/PDFs only | FR-013 |
| `.pan` | `{x, y}` px | clamped to the entry's last measured overflow | FR-014/FR-015 |
| `.sha256` | string | identity the above was recorded against | FR-003 |

**Relationships**: keyed by the same entry identity the islands use
(`entry_key` verbatim from `projectorEntryData`, minted as `entry-<pk>`).
**Validation**: a record whose `sha256` no longer matches the resolved
entry is discarded wholesale (FR-003) — page/fit/pan from a replaced file
are never carried over.
**State transitions**: created first time an entry is held; updated on
page change, pause, stop (position→0), fit change and pan settle; removed
when the entry leaves the service's islands.

### Held entry (derived, not stored)

The last media entry the dock display state pointed at, resolved per read:
display state's service + screen → `entry_index` → entry of type `media`.
A Go To state or a non-media entry leaves the held entry unchanged
(FR-002). The source re-resolves on its island poll (≤10 s, D004), so file
replacement and entry deletion arrive without a refresh (FR-019); a held
entry that vanishes from the islands clears the hold (paint nothing).

## Invariants

- The source never paints bytes whose SHA is not the resolved entry's
  current identity (FR-005, FR-019).
- The dock never prompts (FR-010) unless `gkps-media-info.playing` is true
  for the held entry.
- Pan magnitude never exceeds the measured overflow on its axis
  (FR-015); the pad row's presence and its overflow axes always agree.
- Media records are never session-stamped: an OBS restart re-resolves the
  held entry and repaints from memory (Saturday's cue survives).
- No record here crosses to the room computer: all three keys exist only
  in the OBS browser profile.

## Not modelled

- Server-side media identity, eligibility and transfer state — unchanged
  and owned by specs 246–273; this slice only consumes them.
- OBS scene composition — the source's presence in a scene is the
  operator's OBS-side fact, deliberately unmodelled (D001).
- The room projector's page/fit/play state — a separate surface on a
  separate machine, untouched by this slice.
