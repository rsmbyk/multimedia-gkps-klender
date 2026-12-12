# Data Model: Picker menus inside the entry modal get the modal's backdrop

**Spec**: `specs/277-picker-menu-backdrop/spec.md`

This slice changes no data. It paints an existing pseudo-element and adds an animation override;
there is no entity, field, relationship, migration, storage key or API shape to model.

## Entities

| Entity | Change |
| --- | --- |
| (none) | No entity is added, changed or removed. The picker menu's DOM (popover, `hidden`, position) and the dialog's `::backdrop` are browser presentation state, not modelled data. |

## Invariants

- The menu's open/closed state is the browser's popover state; the slice adds no data and no
  new state transition.
- The dialog's scrim and the menu's scrim both read `--backdrop`; no stored value controls
  either.
- No server write, request or persistence is introduced by the backdrop.

## Not modelled

- The popover's top-layer stacking and dismissal are browser behaviour, not application data.
- The menu's geometry and options are existing DOM/presentation state; the slice does not change
  them, so there is no entity to record.