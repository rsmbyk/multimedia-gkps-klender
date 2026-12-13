# Contract: editor entry endpoints with `kind=note` (spec 287)

The entry endpoints are generic over kind (`multimedia/web/urls.py`); this
slice registers `note` in them. Editors gate, CSRF and the compact-dialog
fragment responses are unchanged for every kind.

**Form fetch** — `GET /editor/entry/new/?kind=note&tatib=<id>` and
`GET /editor/entry/<pk>/edit/` answer the new/edit note form fragment
(`New note` / `Edit note`, one `text` field). An unknown kind still answers
`404 Unknown kind.`; a note pk on the edit URL answers its own form.

**Save** — `POST /editor/entry/new/save/?tatib=<id>` (optional `after`) and
`POST /editor/entry/<pk>/save/` accept `kind=7` (the stored NOTE value, fixed
by the URL kind as for every kind) and `text`. The form strips the text.

| Status | Body | When |
| --- | --- | --- |
| 200 | the re-rendered entry fragment / redirect as today | note saved (created at the ordered position, or updated in place) |
| 400 | the form fragment with the field error | blank or whitespace-only text: `A note entry needs its text.` |
| 403 | as today | caller is not an editor |
| 404 | `Unknown kind.` | kind name not registered (unchanged) |

**Preview** — `POST /editor/entry/preview/` with JSON
`{"kind": "note", "entry": "<pk or ''>", "text": "<current field value>"}`.

| Status | Body | When |
| --- | --- | --- |
| 200 | the read-only preview fragment (`preview_readonly`) showing the stage heading specimen | text non-blank |
| 400 | `{"error": "A note needs its text."}` | text blank |

**Unchanged neighbours**: reorder and delete endpoints (a note is an ordinary
entry to both), the slot validate endpoint (slots are not notes; a note pk
there still answers `That entry is not a slot.`), screen-breaks endpoint
(notes carry no breaks), song-options/song-verses/chapter-verses endpoints,
and every other kind's form, save and preview shapes.
