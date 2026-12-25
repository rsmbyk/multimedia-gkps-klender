# Research: Undo a deleted legacy Tata Ibadah row

**Spec**: `specs/312-undo-legacy-row-delete/spec.md`
**Unknowns remaining**: 0

## D001 — The legacy-row create write

- **Decision**: a new endpoint `POST /editor/item/new/save/?tatib=<id>`
  (`name='web-old-item-save-new'`), guarded like `old_item_save`:
  `editors.editors_allowed`, POST only, `version_guard.locked(TataIbadah, ...)`
  on the parent with `expected_parent_version`, an `activity_log` entry, and a
  bump of the parent version.
- **Rationale**: `old_item_form`/`old_item_save`/`old_item_delete` exist; there is
  no create verb. The create mirrors their guards so the undo replay goes through
  the same version-guard contract every other write uses (spec 310 D2: refreshed
  guards; FR-003).
- **Alternatives considered**: (a) replay a `ServiceEntry` create — rejected: it
  silently changes the row's model (the card's explicit warning); (b) a generic
  item endpoint — rejected: the legacy row's form (`LegacyItemForm`) and kind
  rules differ from `ServiceEntry`'s; a separate small verb is the smallest
  honest thing.
- **Provenance**: research

## D002 — Restoring the original order_number

- **Decision**: the create takes the original `order_number` (k) from the posted
  fields; in the same transaction it shifts rows at `order_number >= k` up by 1
  in both tables (`TataIbadahItem` and `ServiceEntry`), then inserts the
  recreated row at k. This undoes the delete's `_compact_service_order`, so every
  row returns to its original `order_number`.
- **Rationale**: owner decision (Clarify, 2026-12-25: keep the deleted row's
  original `order_number`). `old_item_delete` runs `_compact_service_order`,
  which renumbers 1..N; the restore must shift the rows back up to make room.
- **Alternatives considered**: append at the end (loses the seam); fresh number
  at the seam with neighbours renumbered (owner rejected).
- **Provenance**: owner decision (Clarify)

## D003 — Capturing the deleted row's fields and order_number

- **Decision**: `captureDeleteForHistory(id, oldItem)` no longer returns null for
  a legacy row. It fetches the legacy edit form (`oldItemEditUrl(id)`,
  `/editor/item/<pk>/edit/`) and reads its fields (`title`, `text`, and the new
  hidden `kind` + `order_number` inputs in `_old_item_form.html`), then returns
  the delete entry: `op: 'delete'`, `label: 'delete row'`, `targetKind:
  'old-item'`, `targetId: id`, `saveUrl: <legacy create url>?tatib=<id>`,
  `getUrl: oldItemEditUrl(id)`, `deleteUrl: <legacy delete url>`, `before:
  fields`, `seam: historySeamFor(id)`.
- **Rationale**: the existing `ServiceEntry` delete capture already fetches the
  edit form for its fields (`historyPairsFromParsedForm`); the legacy edit form
  needs `order_number` and `kind` as hidden inputs because neither is in the
  stage DOM.
- **Alternatives considered**: reading the `order_number` from the DOM —
  rejected: the stage markup carries `data-old-item-pk` but not the order
  number.
- **Provenance**: research

## D004 — The `historySeamFor` lookup for legacy rows

- **Decision**: `historySeamFor(id)` looks up `[data-entry-pk="<id>"],
  [data-old-item-pk="<id>"]` (it currently queries only `data-entry-pk`).
- **Rationale**: the seam value (`l<pk>` / `e<pk>` / `start`) is captured for the
  entry; for a legacy row the element is `data-old-item-pk`, and the seam is
  recorded on the delete entry (kept for parity with the `ServiceEntry` delete
  entry; the order restore is driven by `order_number`).
- **Alternatives considered**: none — the lookup is one selector.
- **Provenance**: research

## D005 — The kind on a create

- **Decision**: the create view reads `kind` from POST (`text` |
  `end_of_section`), sets `instance.item_type = TataIbadahItemType[...]` and
  `instance.tatib = service` before `LegacyItemForm(data=..., instance=instance)`
  validates, so the form's `__init__` pops `title` for `end_of_section`.
- **Rationale**: `LegacyItemForm` edits `['title', 'text']` and relies on
  `self.instance.item_type` to decide the title field; a create must set the kind
  first.
- **Alternatives considered**: a separate create form — rejected: the same
  validation rules apply (text required for TEXT, note optional for
  END_OF_SECTION).
- **Provenance**: research

## D006 — The create's activity entry

- **Decision**: the create logs `ActivityAction.CREATE` with
  `ActivityObjectType.SERVICE_ENTRY` and `activity_log.label_legacy_item(saved)`
  — beside the delete's DELETE entry (owner decision, Clarify 2026-12-25).
- **Rationale**: the `ServiceEntry` create/undo path logs CREATE; the owner chose
  the same for the legacy recreate.
- **Alternatives considered**: no activity entry — owner rejected.
- **Provenance**: owner decision (Clarify)

## D007 — The response shape

- **Decision**: `JsonResponse({'ok': True, 'id': saved.pk, 'kind': 'old-item'})`.
- **Rationale**: the history replay reads `data.id` to remap `idMap[targetId]`;
  `kind: 'old-item'` matches `old_item_save`'s response and the history's kind
  names.
- **Alternatives considered**: none.
- **Provenance**: research

## D008 — The replay path

- **Decision**: the existing delete-undo branch in `history.js` `execute()` is
  used unchanged: `execForm(entry, entry.before, entry.saveUrl, null, { seam:
  entry.seam })` — `getUrl` null → `freshGuards(null)` →
  `{expected_parent_version: pageVersion()}`; `saveUrl` is the legacy create URL;
  `before` carries `kind`, `title`, `text`, `order_number`.
- **Rationale**: the legacy delete entry is the same `op: 'delete'` shape; the
  existing branch already handles the create replay and the idMap remap.
- **Alternatives considered**: a separate op — rejected: the delete entry shape
  already fits.
- **Provenance**: research

## D009 — The create endpoint's URL wiring

- **Decision**: `_editor_modal.html` adds
  `data-old-item-save-new-url="{% url 'web-old-item-save-new' %}"`; `entries.js`
  reads `modal.dataset.oldItemSaveNewUrl || '/editor/item/new/save/'` and appends
  `?tatib=<pageId>`.
- **Rationale**: mirrors the existing `data-entry-save-new-url` pattern.
- **Alternatives considered**: hard-coding the URL in JS — rejected: the modal
  attributes are the established seam.
- **Provenance**: research

## D010 — Tests

- **Decision**: unit tests in `multimedia/web/tests.py`
  (`LegacyTatibItemEditorTests`) for the create view: guards (editors_allowed,
  parent version conflict), order restore (rows at >= k shift up, exact prior
  numbering), kind preservation (text / end_of_section), activity CREATE; E2E in
  `tests/e2e/test_reading_history.py` for delete → undo → row back at its seam
  as a `TataIbadahItem`, redo → deleted again; the existing spec 310 undo/redo
  suite stays green (SC-003).
- **Rationale**: the spec's SCs and the repo's test-first rule.
- **Alternatives considered**: none.
- **Provenance**: research

## Open

<!-- empty -->
