# Research: a same-song re-pick keeps the verses, and Save follows the ticked set

**Spec**: `specs/286-song-verse-picker-reset-and-save-gate/spec.md`
**Unknowns remaining**: 0

## D001 — Same-song detection is by the hidden song select, not the label

- **Decision**: compare the option's `data-song` with the `#id_song` value before swapping; only
  then pass the current ticked IDs through to the verse render.
- **Rationale**: the hidden select is the form's song carrier and the value the server receives;
  the option label can duplicate or wrap and is not the identity.
- **Alternatives considered**: title matching (fragile with duplicate titles), a server echo of
  the previous selection (extra round trip and a new contract), URL state (none exists).
- **Provenance**: `reading/R30`; spec 210's picker; the form's hidden select is the submit carrier.

## D002 — The kept set is the intersection, and an empty intersection stays empty

- **Decision**: `keepIds` = the current ticked IDs that the returned verse list carries; an
  explicit empty array means keep nothing; only the undefined case (fresh or different song)
  defaults to verse 1.
- **Rationale**: the owner decided twice that the same song keeps its ticks and that an empty
  kept set stays empty; missing IDs are dropped rather than resurrected.
- **Alternatives considered**: always verse 1 (rejected — violates empty-stays-empty), union
  (rejected — resurrects verses that are gone), whole-list reset (rejected — the bug itself).
- **Provenance**: owner decision; spec 286 US1-AC3.

## D003 — The gate re-runs on every programmatic render, including All/Clear and a drag commit

- **Decision**: `notifyVerseChange()` dispatches a bubbling `change` on the form after the grid
  rebuild; the All/Clear handlers and the drag-preview commit call it too.
- **Rationale**: `entryRequired` listens to `input`/`change` and reads the same checked boxes the
  form submits; the grid rebuild is the only place the controls change, so the gate must follow
  the ticked set, not the picker event.
- **Alternatives considered**: calling `entryRequired`'s rule directly (couples the picker to the
  gate and duplicates the rule), mutating the button directly (drifts when the rule changes).
- **Provenance**: spec 286 US2; `static/web/entries.js` `entryRequired`.

## D004 — No backend, model, template or payload change

- **Decision**: `static/web/entries.js` and the E2E pins only; the existing verse endpoint keeps
  its `{id, number}` payload and the form keeps submitting `name="verses"` IDs.
- **Rationale**: the fault is a client render/gate omission; an API change would regress the
  stored list and the 210/235 contracts for no server-side need.
- **Alternatives considered**: a kept-IDs parameter on the verse endpoint (rejected — extra
  contract, no server logic), server-rendered checkboxes on re-pick (rejected — the checkboxes
  already arrive correctly for Edit; the gap is the client re-render).
- **Provenance**: spec 286 FR-286-06; `reading/R30`/`R43`; spec 210.

## D005 — The preview is a static states page; the live path is E2E

- **Decision**: the preview renders the resulting states (fresh, same-song keep, Edit 1/3/5,
  different song, empty, no-verse, no-song) from the real markup/CSS; the fetch/keep logic is not
  reimplemented.
- **Rationale**: a static page cannot show a fetch, and a mock would test the mock; the E2E pins
  execute the real code path.
- **Alternatives considered**: a JS harness that mocks the verse request (rejected — tests the
  mock), a live `runserver` preview page (rejected — duplicates the E2E and needs a server).
- **Provenance**: repo preview convention; spec 210's preview.

## D006 — The tile-grid test enables the gate for the server-400 attempt only

- **Decision**: `test_a_failed_save_keeps_the_tile_grid` clears all, enables the Save button for
  the attempt, clicks Save, and asserts the re-rendered five-across grid; the disabled state stays
  pinned by `test_song_save_disabled_after_clearing_all_verses`.
- **Rationale**: the old test clicked a disabled button and timed out; the disabled state is
  already pinned, so enabling it for the 400 path tests the intended re-render without weakening
  the gate pin.
- **Alternatives considered**: drop the test (rejected — the grid-after-400 is real behavior),
  tick a verse first (rejected — the zero-tick 400 is the case).
- **Provenance**: test review; the gate is tested separately.

## Open

<!-- empty when Phase 0 is finished; anything here blocks Phase 1 -->