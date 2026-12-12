# Contracts: Dock item click keeps hidden words

**Spec**: `specs/275-dock-item-click-keeps-hidden/spec.md`

## Interfaces exposed by this slice

| Interface | Kind | Defined in | Consumed by |
| --- | --- | --- | --- |
| `gkpsDisplay.show(service, screen, shown?)` / `gkpsDisplay.screen(screen, shown?)` | in-page JS verbs | `contracts/display-state.md` | the dock (`obs-dock.js`) |
| `{type: 'show', service, screen, on}` broadcast | BroadcastChannel message on `gkps-service-display` | `contracts/display-state.md` | other tabs' display module, the projector |

## Not exposed

No HTTP endpoint, server payload, stored format or CLI changes. The stored `gkps-display`
shape is byte-identical; only the `on` value an item-click move carries into it changes.
