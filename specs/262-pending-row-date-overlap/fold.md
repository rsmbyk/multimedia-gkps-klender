# Fold: Hide pending sidebar controls, keep the row content

**Capability**: `docs/spec/reading.md`
**Folded at**: 2026-11-30

## Delta

| Type | Requirement | Change |
| --- | --- | --- |
| `modified` | `reading/R41` | The control-reveal rule gains a pending-lock exception: while any sidebar row is locked by a fetch, its edit/delete/add and other locked controls do not paint, and the row's date, Today badge, name, number and title stay painted; the pending dim stays and hover/focus reveal returns on settlement. The full replacement block is below. |
| `modified` | header | `last folded` moved to 2026-11-30 and `262-pending-row-date-overlap` prepended to `slices`. |

`reading/R61` is unchanged: the lock, bar, placeholder, status region and supersede rules still hold;
only the painted state of the row's controls changes, which belongs to R41's reveal rule.

### Replacement block — `reading/R41`

> ### R41 — Sidebar records are deleted through a confirmed, guarded action
>
> Where editing is allowed, a non-hymn songbook row, a song of a non-hymn songbook, and every Tata Ibadah
> service and template row SHALL carry a delete control beside the edit control — the same 26px box,
> hidden at rest, revealed while the row is hovered or while its own edit/delete control takes
> `:focus-visible`, drawn outright on touch screens. While a sidebar row is locked by a pending fetch,
> it SHALL hide those controls instead: no edit, delete, add or other locked control paints in any
> sidebar list, while the row's date, Today badge, name, number and title stay painted. The row keeps
> its pending dim, and the hover/focus reveal SHALL return when the fetch settles (spec 262). A dated
> service row SHALL hide its displayed date while the row is hovered or one of those controls is
> focus-visible for that reveal, so the controls never cover it; the row's accessible label keeps the date.
> Focusing the row's own link — for example by clicking it — SHALL NOT hide the date or the Today badge
> (spec 201). Clicking delete SHALL open the shared editor modal on a confirm state fetched from the
> server — naming the record and its kind's noun (`song`, `songbook`, `Tata Ibadah`, `template`) — and
> only the confirmed submit SHALL POST to the record's delete endpoint with the CSRF token. Hymn
> songbooks, their songs, a song of an already-deleted songbook, and a record named through the wrong
> kind SHALL be refused by the endpoints. A deleted song or songbook soft-deletes; a deleted service or
> template leaves the lists by its active flag. On success the row leaves its sidebar and a neighbour
> takes focus. When the deleted record was the one on stage, the shell SHALL keep reading mode and paint
> the parent list with a nothing-open stage: a generic empty-screen icon above the heading "Nothing
> open." and the subtitle "Choose a song or service from the list.", centred on both axes of the stage,
> with no verses, actions, search landing or search results. The two side panels stay on the deleted
> record's parent list, including the template mode. The state SHALL be carried by an explicit
> `stage=empty` flag on that list's URL so a reload paints the same view, and the history entry SHALL be
> replaced, so Back never revisits the removal. A delete of a row that was not on stage SHALL leave the
> stage and its URL untouched (spec 221).
>
> #### Scenario: a locked sidebar row
> - WHEN a row's fetch is pending in either sidebar, with the pointer on it or away from it
> - THEN no edit, delete, add or other locked control paints, and the row's date, Today badge, name, number or title stays painted
> - WHEN the fetch settles
> - THEN hover and focus reveal the controls again as at rest
>
> All other scenarios under R41 are unchanged by this slice.

## Drift guard

- **Files changed in this capability**: `static/styles/design/components.css` (one declaration),
  `tests/e2e/test_pending_sidebar_controls.py` (new targeted module), `docs/spec/reading.md` (R41
  and header), plus the slice's spec pack and the ITEM-284 board card.
- **Declared no behaviour change**: no — the pending row's controls are now hidden instead of painted
  at `0.45`; every other state is unchanged.

## Verification

- Targeted E2E module: 5/5 green twice, with a red run of 4 failures at the base declaration.
- Live preview held-fetch probe: `PASS` on service, songbook and second-level song rows.
- Converge: pass 1, zero findings.
