# Research: Editing a settled fill-in reopens its form filled

**Spec**: `specs/280-edit-fill-in-prefill/spec.md`
**Unknowns remaining**: 0

## D001 — Render the reopened form on the server, bound to the settled data

- **Decision**: Reopening a settled fill-in POSTs its settled data (the validate echo the dialog
  already holds) to the existing entry-form route as `initial__<field>` pairs; the view renders
  that kind's form bound to those values — the same rendering an ordinary entry's Edit form and a
  400 re-render already produce.
- **Rationale**: Every kind's filled state is already server-rendered correctly somewhere:
  `_entry_book_options` picks the book and edition from the bound `book_translation`, the song
  form builds its verse choices and label from the bound song (`SongEntryForm._chosen_song`,
  `_entry_song_option_label`), the text form renders words and the settled screen mode, and the
  locked Title logic (spec 260) already resolves the slot from the same `slot` parameter. Binding
  reuses all of it verbatim instead of re-deriving it in the browser.
- **Alternatives considered**: (a) Client-side DOM application before wiring — the song label
  format, verse-tile construction, scripture edition toggle and book `aria-selected`, and the
  media picker's selection state all live inside picker closures and server context; replicating
  them client-side duplicates two renderers. (b) GET query parameters — collides with the route's
  own `kind` parameter and puts a text fill-in's words in the URL, where length limits apply.
- **Provenance**: research

## D002 — A reopened slot form reads as an Edit, in heading and picker behaviour

- **Decision**: The filled form's heading is `Edit <kind>`, and the dialog wires it in edit mode
  (the passage book filter does not auto-open, the song search is not auto-focused) — the
  ordinary Edit form's behaviour.
- **Rationale**: The row's button already says Edit; the heading and the pickers' new-form
  behaviours (spec 272's open book filter, spec 210's focused song search) are for choosing from
  nothing, which is not this moment.
- **Alternatives considered**: Keep the New form's heading and new-mode behaviours throughout —
  rejected at Clarify.
- **Provenance**: `owner decision; research inconclusive` (Clarify, 2026-12-12)

## D003 — Media: the settled file is the initial library selection; unchanged re-save skips upload/register

- **Decision**: On a slot media form, the hidden settled media hash/filename seed the picker's
  library selection (its real companion record replaces the seed when the library answers), the
  form names the file as currently set, and submitting that unchanged selection posts straight
  to validate — no upload, no re-registration. Picking another library file or uploading uses
  the existing register/upload paths untouched.
- **Rationale**: The file was already registered with Django when the slot was first settled
  (the validate POST carried its hash with a registered `MediaIdentity`), so re-registering an
  unchanged selection can only add failure modes (409 on metadata drift, companion absence). The
  seeded selection's family/size are unknown until the companion answers, so it cannot pose as
  an upload selection (its meta line would print unknowns) — the library selection is the honest
  seat for it.
- **Alternatives considered**: (a) Synthesize an upload selection from hash+filename — the
  picker renders family/size it does not have, and its submit path tries to register them.
  (b) Render the slot form as a media Edit form — there is no entry to edit; the slot is
  validated, never saved.
- **Provenance**: research

## D004 — Initial data is honoured only for the slot's own fill-in on its own template

- **Decision**: `initial__*` values bind the form only when `slot` names a fill-in on the form's
  own Tata Ibadah; otherwise they are ignored and the form opens blank.
- **Rationale**: The settled data is client-held by design (D005), so the server must not let
  parameters addressed at one slot fill another slot's — or any ordinary Add — form. The guard
  costs one filtered lookup on the same pattern `_locked_slot_title` already uses.
- **Alternatives considered**: Trust the dialog's parameters — leaves a cross-template prefill
  reachable by a crafted request and contradicts the slot==this-template rule the locked title
  already enforces.
- **Provenance**: research

## D005 — No server-side settled state; the Create payload does not change

- **Decision**: Settled data stays where spec 167 put it — the dialog's `settled` and its
  seven-day draft — and generation still re-validates the same data shape at Create.
- **Rationale**: Persistence would add a model, lifecycle and cleanup rules for what is a
  reopening convenience within one dialog session/draft. The validate echo already round-trips
  every field as lists (spec 167's generate contract), which is exactly what binding needs.
- **Alternatives considered**: Store the resolution on the slot row server-side at validate
  time — rejected: it makes the template a write target of a flow whose contract is
  validate-never-write, and drafts already survive reloads client-side.
- **Provenance**: research

## Open

<!-- empty: Phase 0 finished at zero unknowns -->
