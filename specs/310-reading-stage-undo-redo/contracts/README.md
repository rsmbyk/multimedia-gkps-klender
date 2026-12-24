# Contracts: none

This slice exposes no external interface: no new endpoint, no new URL, no
request/response shape changes, no settings keys, no storage keys. Undo and
redo replay the editor endpoints that already exist (`entry_save`,
`entry_delete`, `entry_reorder`, `entry_screen_breaks`, old-item save/delete,
generic `editor_save`, verse new/save/delete/reorder — see `research.md` D2),
with guard fields refreshed from the same form fragments the modals load.

The only new surface is intra-page: two `CustomEvent`s dispatched on
`document` (`history:record` from the save sites, consumed by
`static/web/history.js`). They never leave the tab and are specified in
`data-model.md`, not here — stated explicitly per SDD-12 rather than left
absent.
