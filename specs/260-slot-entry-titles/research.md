# Research: Generated entries carry the slot's title

Slice: `specs/260-slot-entry-titles`. Capability read: `docs/spec/reading.md`, R34–R38; the rule is a
modification of R36. Every decision below was checked against the live preview and the code at
`335e82dd` before gate 1. **Unknowns remaining: 0.**

## D001 — The generator owns the authoritative title, not the Set form

- **Decision**: at **Create**, set the resolved entry's `title` from the slot row. The Set form may
  hold any title; generation overwrites it for text and media.
- **Rationale**: the validate endpoint writes nothing (R36) and generate rebinds the stored form
  data; a formerly settled record can carry an old or hand-edited title. The row the operator read
  in the order is the single source of truth.
- **Alternatives**: trust the form's `title` (current behaviour — proven by `check_generate.py`:
  `HACKED` on base) · reject a mismatched form title at generation (makes older drafts ungeneratable).
- **Provenance**: `views.py` `entry_validate` → `tatib_generate`; base/slice `preview/check_generate.py`.

## D002 — Scope is text and media only

- **Decision**: apply the override only when the resolved kind is TEXT or MEDIA. Song and passage
  keep their source title.
- **Rationale**: the owner's report names text and media in both sentences; song/passage have no
  Title field and paint their stage label from the citation, so widening the rule changes a record
  the operator never sees.
- **Alternatives**: all four fill kinds (one uniform rule, invisible on screen, wider behaviour
  change) · no generation change and only a modal prefill (leaves the reported choice defect).
- **Provenance**: spec Input and assumption 8; Clarify question timed out through the native tool.

## D003 — The modal identifies the slot by primary key, not by a copied string

- **Decision**: `openSlotForm` appends `&slot=<fill-in pk>`; the view loads the row and requires
  `kind=FILL_IN` on the same Tata Ibadah before prefill.
- **Rationale**: passing the title as a free query value would let any caller lock any title and
  would drift from the template after a rename. The pk keeps one source.
- **Alternatives**: send `title=<text>` in the URL (spoofable, no consistency) · prefill in JS from
  the row's DOM text (fragment fetch then cannot know the title, and validation re-renders lose it).
- **Provenance**: `static/web/entries.js` `newUrl`/`openSlotForm`; `views.py` `_locked_slot_title`;
  probe `text.value == "Doa Pembuka"` on slice.

## D004 — `readonly`, not `disabled`

- **Decision**: render `readonly` on the Title input when the fill-in Set form is open.
- **Rationale**: the value still submits and stays focusable/copyable; the field is visible as a
  fixed fact rather than a missing control. Measured `readOnly: true`, `disabled: false`,
  `pointer-events: auto`, focusable, and real `Input.insertText` leaves the value unchanged.
- **Alternatives**: `disabled` (value absent from POST, needs a hidden mirror and reads as a broken
  field) · JS key handler (can be bypassed and adds state).
- **Provenance**: browser probe on `8780` vs `8781`; spec `## UI/UX`.

## D005 — The lock survives validation

- **Decision**: `entry_validate` passes the same slot title and locked flag on its 400 re-render.
- **Rationale**: an invalid file or empty text returns the form fragment; dropping the lock there
  would let the operator edit the title mid-error and make the modal disagree with generation.
- **Alternatives**: rely on bound form data (probe showed `HACKED` on base after a 400) · clear the
  form on error (loses the operator's other fields).
- **Provenance**: probe POST with `title=HACKED` → slice re-render `Liturgi`/`readOnly true`.

## D006 — Ordinary Add and Add option stay untouched

- **Decision**: `entry_form` applies the prefill only when there is no `pk`, no `parent`, and the
  `slot` pk resolves to a fill-in; `entry_validate` uses the same resolution.
- **Rationale**: `parent` identifies a choice's option and must keep its own title; an Edit form has
  a `pk`. The guard is structural, not a class on the button.
- **Alternatives**: a modal-level flag set by the opener (stale when the fragment is re-fetched) ·
  a CSS class on the field (does not stop typing).
- **Provenance**: probe `otherForms` all `""`/`false` on both sides; `FR-005`.

## D007 — `_copy_entry` takes an optional title override

- **Decision**: add `title=None` to the existing copy helper and pass the slot's title at the
  choice branch; fill-ins set `entry.title` on the unsaved instance before `save()`.
- **Rationale**: one INSERT per generated row, no follow-up UPDATE, and no change to the other call
  sites of `_copy_entry` (copy-as-template keeps source titles).
- **Alternatives**: copy then `save(update_fields=['title'])` (two writes) · new parallel helper
  (duplicates the twelve copied fields).
- **Provenance**: `views.py` `_copy_entry`; `check_generate.py` output preserves text, media identity
  and order.

## D008 — No schema, route or new component

- **Decision**: only three behaviour files change; no migration, no URL entry, no CSS or new JS
  state machine. The modal fragment and the existing `readonly` field are the design.
- **Rationale**: the capability already models slot titles and entry titles; a fourth field is not
  needed. Fewer surfaces mean fewer drift points across the parallel slices on `develop`.
- **Alternatives**: a dedicated `slot_title` column on `ServiceEntry` (schema change for a derived
  value) · a new endpoint (no new information crosses the wire).
- **Provenance**: spec Assumptions 4 and 6; `git diff --name-only` at Converge.

## D009 — Verification shape

- **Decision**: fast Django `Client` tests for the fragment and endpoint rules; one Playwright E2E
  module for the clicked path (written in Implement, run at push); `preview/probe.py` and
  `preview/check_generate.py` for the frozen before/after numbers; one manual production row.
- **Rationale**: user-visible acceptance stays Playwright per repo contract, but the in-between
  evidence must stay fast and targeted per the owner's standing preference. The probe reads real
  pages on two worktrees against one database, so it proves values rather than a drawing.
- **Alternatives**: only E2E (slow, cannot be the in-between evidence) · only inspection (no red
  test for a server-side write).
- **Provenance**: repo `docs/PROCESS.md` Tests part and C-SDD-TDD; spec `## UI/UX`.
