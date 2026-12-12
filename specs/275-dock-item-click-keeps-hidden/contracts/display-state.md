# Contract: Display-state verbs and the `show` broadcast (delta)

**Spec**: `specs/275-dock-item-click-keeps-hidden/spec.md` · **Capability**: `display-state/R2` (modified)

## Verbs

| Verb | Before | After |
| --- | --- | --- |
| `show(service, screen)` | writes `on: true`, ends any go to, posts `show` | unchanged when `shown` is omitted |
| `show(service, screen, shown)` | — | writes `on` = (`shown` is not `false`), ends any go to, posts `show` with `on` |
| `screen(screen)` (`moveTo`) | writes `on: true`, ends any go to, posts `show` | unchanged when `shown` is omitted |
| `screen(screen, shown)` | — | writes `on` = (`shown` is not `false`), ends any go to, posts `show` with `on` |

The dock's item-click branches are the only callers that pass `shown`, and they pass the current
flag-read: `state.service != null ? state.on : true` (idle starts shown). Every other caller —
transport, keys, the eye's resume, the reading page's project control, `applyFreshData` — omits
the argument and keeps today's behaviour (FR-005).

## Broadcast

`{type: 'show', service, screen}` gains an optional `on` boolean carrying the flag just written.

| Receiver | Rule |
| --- | --- |
| display module (another tab) | `on` in the message if present, else `true` (today's assumption, kept for old senders) |
| projector | `showing = message.on !== false` in both the adopt-service and same-service branches |
| overlay | unchanged — it re-reads the stored state on any message, so the stored flag governs |

A `hide` broadcast, and every other message type, is unchanged.
