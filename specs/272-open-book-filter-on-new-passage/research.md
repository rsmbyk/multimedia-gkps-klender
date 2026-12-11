# Research: Open the book filter on a new passage

**Spec**: `specs/272-open-book-filter-on-new-passage/spec.md`
**Unknowns remaining**: 0

## D001 — The change is client-side in `static/web/entries.js`

- **Decision**: Change the initial book-picker state in the existing form wiring; no server,
  template, data-model or design-token change.
- **Rationale**: The form is server-rendered; the menu is a JS popover whose open state is
  client state. The new/edit switch already exists as `data-entry-mode` on the form, and the
  picker is wired by `wireScripture`. The smallest correct change is in that wiring.
- **Alternatives considered**: a server-rendered `open` attribute/hook (more surface, and the
  menu is a popover the JS must open anyway); a CSS-only open (a popover cannot be opened by
  CSS); a new endpoint or data field (no requirement, more risk).
- **Provenance**: research; `static/web/entries.js`, `multimedia/web/templates/reading/_entry_form.html`,
  `docs/spec/reading.md` R59.

## D002 — Key the open state to the form's own `data-entry-mode`, not the opener

- **Decision**: The form's `data-entry-mode` (`new` / `edit`) decides whether the menu opens
  and the Book field takes focus.
- **Rationale**: The same new scripture form can open from the empty state's `+ Passage`, an
  add row, or a scripture slot; the opener varies. The mode is on the form itself and survives
  the fetch/wire. A flag passed from the click handler would be lost on a re-render and could
  open on an edited-in error.
- **Alternatives considered**: a per-call `openBookFilter` argument from the opener (fragile on
  re-render), inferring newness from an empty stored book (a new form could carry a prefilled
  value), reading the modal title (a presentation detail, not the mode).
- **Provenance**: research; `static/web/entries.js` `focusFirst`/`wireScripture`; spec 238's
  form-mode convention.

## D003 — Focus the Book search input for a new form

- **Decision**: For a new scripture form, focus `#entry-book-search` instead of the generic
  first focusable control.
- **Rationale**: The first DOM control is the hidden `#id_book_translation` select, which cannot
  take focus; the search input is the real first stop and the field the operator types into.
  The song picker's new-song behaviour already focuses its search field (spec 210).
- **Alternatives considered**: focus the picker trigger (may not open the menu or may focus a
  button), focus the first visible control (the hidden select is skipped but the Chapter
  button comes next, leaving the Book field unfocused), leave focus (typing would not start).
- **Provenance**: research; `static/web/entries.js` `focusFirst`; spec 210's new-song focus.

## D004 — Open the menu after resetting the filter to an empty query

- **Decision**: Call `filterBooks('')` and then `bookCombo.show()` for a new form.
- **Rationale**: The list must be the full, unfiltered, Testament-grouped list; showing before
  the reset could paint a stale/filtered list. The show is the last step, so the menu is open
  with the full list.
- **Alternatives considered**: show before filtering (stale list risk), show in a separate
  callback (timing/ordering risk), filter after showing (a visible flash of the full list then
  a re-filter).
- **Provenance**: research; `static/web/entries.js` `wireScripture` order; spec 238's filter
  behaviour.

## D005 — Gate the open on the initial load, not every wire

- **Decision**: Pass `openBookFilter` only from the initial `load` onLoad; a 400 re-render wires
  without the flag, so an edited-in error does not yank the menu open.
- **Rationale**: The flag is an initial-state instruction, not a persistent mode; a re-render
  after an error should return to the normal closed state. The mode guard still keeps edit closed.
- **Alternatives considered**: always show for new forms (bad on re-render/error), detect the
  mode only (would reopen after every re-render), pass the flag from the 400 path too (same bug).
- **Provenance**: research; `static/web/entries.js` `load` onLoad vs the 400 re-render path;
  spec 272 FR-005/FR-006.

## D006 — Edit never opens the menu or moves focus

- **Decision**: Both the focus and the show are guarded by `data-entry-mode !== 'edit'`.
- **Rationale**: Edit shows the stored book; opening the list would cover the form and hide
  the values the operator is there to change. The deliberate picker click still opens it, as
  today.
- **Alternatives considered**: show and let the operator close (against the intent), focus the
  stored book field (the spec says not focused), open on edit and rely on Escape (hidden cost).
- **Provenance**: research; `static/web/entries.js` guards; spec 272 FR-003/US2.

## D007 — The preview is live

- **Decision**: The preview is the slice app served live (`http://127.0.0.1:8793/...`), not a
  static snapshot.
- **Rationale**: The change is a script's initial state after a fetch; a static page with the
  real markup but no script shows the result, not the code path. SDD-06 allows live for a
  slice that changes script behaviour; the live app is the project's own components.
- **Alternatives considered**: a static page assembled from the real template/CSS/JS (possible,
  but the load path/fetch is not static and the harness would duplicate the flag), a screenshot
  or DOM clone (not a preview per SDD-06), a second static server (out of scope).
- **Provenance**: research; `docs/PROCESS.md` SDD-06; the slice's `preview/README.md`.

## D008 — The new E2E use 1440×900; the 1200×900 default has the known backdrop issue

- **Decision**: The new tests set a 1440×900 viewport; the pre-existing suite default 1200×900
  hits the drawer-backdrop pointer interception (ITEM-174), unrelated to this slice.
- **Rationale**: 1440×900 avoids the known interception and still exercises the menu; fixing
  the backdrop is another item and out of scope. The 320 test uses its own viewport and passes.
- **Alternatives considered**: fix the backdrop in this slice (out of scope, risk), use
  `force=True` clicks (fragile and hides the real interception), use 1200 with retries (slow,
  flaky).
- **Provenance**: research; `backlog/items/ITEM-174-...`; the suite's existing failures.

## D009 — The tests assert observable state, not implementation

- **Decision**: The new tests assert the menu visible, the input focused, the query empty, the
  hidden values empty, Matius visible, Escape/outside-click hide the menu with one dialog and
  the values unchanged, the 320 menu inside the viewport, and edit hidden/not focused/stored
  book. The full 66-option list is a live-probe check because the E2E fixture's book list is
  one book.
- **Rationale**: The requirements name observable outcomes; the fixture's data set differs from
  the live app's full list, so a hard 66 in E2E would assert the fixture, not the behaviour.
- **Alternatives considered**: assert 66 in E2E (fails on the fixture), assert only the menu
  visible (misses focus/values), use the live app for every assertion (not an E2E).
- **Provenance**: research; the fixture's book list; `preview/probe.py` (66 on the live app).

## D010 — Fold modifies `reading/R59`, it does not add a new requirement

- **Decision**: The capability delta is `modified R59`; the existing ID and scenarios stay, and
  two scenarios are added for the new/edit initial states.
- **Rationale**: The book picker already exists (spec 238/R59); the slice changes its initial
  state. A new R number would imply a new capability; renumbering R59 would break references.
- **Alternatives considered**: a new R60 for the initial state (duplicates the picker),
  renumber R59 (breaks stable IDs), fold only the spec without the capability block (drift).
- **Provenance**: research; `docs/spec/reading.md` R59; SDD-23 fold rules.