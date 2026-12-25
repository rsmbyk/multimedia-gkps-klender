# Contracts: Undo a deleted legacy Tata Ibadah row

**Spec**: `specs/311-undo-legacy-row-delete/spec.md`

## New endpoint — legacy-row create write

`POST /editor/item/new/save/?tatib=<service id>` (`name='web-old-item-save-new'`)

Guards: `editors.editors_allowed` (403), POST only (405), `version_guard` on the
parent `TataIbadah` with `expected_parent_version` (409 on conflict).

Request (form-encoded):

| Field | Value |
| --- | --- |
| `kind` | `text` or `end_of_section` |
| `title` | optional (text rows) |
| `text` | the row text (required for text rows) |
| `order_number` | the deleted row's original number |
| `expected_parent_version` | the service version |

Response `200`: `{"ok": true, "id": <new pk>, "kind": "old-item"}`.

Behaviour: in one transaction, lock the parent; shift rows at `order_number >= k`
up by 1 in both tables; insert the row at k with `version = 1`; bump the parent
version; log a CREATE activity entry.

Errors: `400` with the form re-rendered (validation), `403`, `405`, `409`.
