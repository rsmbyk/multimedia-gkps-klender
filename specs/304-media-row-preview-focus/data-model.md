# Data Model: Media Library row buttons hide again after the preview closes

**Spec**: [spec.md](spec.md)

No new or changed entities, fields, or storage. This slice changes only
client-side focus and paint state on an existing page.

## State

- **Row focus state** (existing, spec 282): exactly one
  `.media-library__file` row is the list's Tab stop (`tabindex="0"`, others
  `-1`); `focusedSha` in `media-library.js` tracks it. Unchanged.
- **Quiet marker** (existing, spec 058): `.focus-restore-quiet` on the
  element `window.gkpsFocus.restoreQuietly` last focused; cleared globally
  on the next Tab keydown (`static/web/focus.js`). This slice extends its
  use to the Media Library row as a restoration target.
- **Preview trigger** (existing): `preview.js`'s `trigger` +
  `keyboardOpened` (`event.detail === 0`) decide the restoration flavour on
  dialog `close`. This slice adds one resolution rule: a trigger carrying
  `data-row-opener` restores to its enclosing row instead of to itself.
- **Button paint state** (derived, no storage): opacity/`pointer-events`
  from hover, non-quiet focus, or the `hover: none` outright rule.

## Invariants

- A pointer-opened preview's close leaves DOM focus on the row with the
  quiet marker set, and paints no buttons by focus alone.
- A keyboard-opened preview's close leaves DOM focus on the row without
  the quiet marker, and paints its buttons.
- No non-media-row trigger changes target or flavour.
