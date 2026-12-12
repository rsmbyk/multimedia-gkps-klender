# Data Model: projector media loading indicator

**Slice**: `specs/280-projector-media-loading` · **Card**: ITEM-304

No persistent data changes: no model, migration, payload key or stored state. The slice
adds one runtime pending state per media family token already carried by
`static/web/projector.js`:

| State | Scope | Set when | Cleared when |
| --- | --- | --- | --- |
| Ring visible + box `aria-busy` | the active screen's media box (`.screen__media-loading` unhidden) | the family renderer hosts the box (`render*Screen`), and at each `paintPDFScreen` | the current load token settles ready or failed (CSS/JS field rules in research D7), the screen ceases to be active, or the display hides — each via the family's existing `clear*Screen` |

The ring element itself is a `hidden` span in each media box in `projector.html`,
toggled by attribute exactly like the missing glyphs beside it. No identity, ordering
or lifecycle beyond the load token each renderer already owns.
