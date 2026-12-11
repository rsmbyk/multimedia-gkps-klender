# Data Model: Dock item click keeps hidden words

**Spec**: `specs/275-dock-item-click-keeps-hidden/spec.md`

## Entities

No new entity, field, model, migration or storage key. The stored display state
(`gkps-display`: `{service, screen, on, translation, at, session, goto}`) is unchanged in shape;
this slice changes only what an item-click move writes into `on`, and adds one optional field to
one broadcast message.

| Existing object | Type | What the slice does with it | From |
| --- | --- | --- | --- |
| display state `on` | stored boolean | An item-click move writes it unchanged (when a service is on air) instead of forcing true | FR-001, FR-002, FR-004 |
| `show(service, screen, shown?)` | `display.js` verb | Optional `shown`; omitted = true, as today for every caller | FR-004, FR-005 |
| `screen(screen, shown?)` | `display.js` verb (`moveTo`) | Optional `shown`; omitted = true, as today (the eye's resume path depends on it) | FR-004, FR-005 |
| `{type: 'show', …, on}` broadcast | channel message | Carries the written flag; absent `on` reads as shown for old senders | FR-004 |
| projector `showing` | projector-local boolean | Set from `message.on !== false` in both `show` branches | FR-004 |
| `projectScreen(index, keepShown?)` | dock-local function | Item-click branches pass `keepShown`; all other callers keep today's behaviour | FR-001–FR-003 |

**Relationships**: the dock's eye button *reflects* `on`; the projector and overlay *paint*
from it; item clicks *move* `screen` (and end any go to, as every service-screen move does)
without touching `on`.

**Validation**: `shown` is coerced strictly (`shown === false` keeps hidden; anything else,
including omitted, shows) so no caller can write a non-boolean flag. No new validation surface.

**Item-click move transitions** (service on air = `state.service != null`):

| Before | Click | After |
| --- | --- | --- |
| service on air, `on: true` | screen row / Next band | `screen` = target, `on: true` (as today) |
| service on air, `on: false` | screen row / Next band | `screen` = target, `on: false` |
| other service on air, `on: false` | item in browsed entry | `service` = browsed, `screen` = target, `on: false` |
| nothing on air | screen row | `service` = browsed, `screen` = target, `on: true` (as today) |

## Invariants

- An item click never changes `on` when a service is on air, and always shows the words from idle (FR-001–FR-003).
- The move is one stored write and one broadcast; no surface flashes the words between writes (FR-004).
- Every verb and path outside the two item-click branches keeps its current `on` behaviour (FR-005).
- A `show` broadcast without `on` still means shown, so older tabs and the projector's own posts are unaffected (FR-004).

## Not modelled

- The eye button's hide/show acts themselves — owned by spec 119/display-state R2, unchanged.
- Following mode and centring — `dock/R15`, unchanged except that its item-click trigger now also preserves `on`.
- The projector's own keyboard `showing` toggle — a separate surface's act, out of scope.
