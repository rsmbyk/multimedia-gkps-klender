# Contracts: Preview the current value in a service entry's new/edit modal

**Spec**: `specs/281-entry-modal-preview/spec.md`

## Interfaces exposed by this slice

| Interface | Kind | Defined in | Consumed by |
| --- | --- | --- | --- |
| `POST /editor/entry/preview/` | HTTP endpoint (JSON in, HTML out) | `contracts/entry-preview.md` | `static/web/entries.js` `openFormPreview` (all four entry kinds) |

## `POST /editor/entry/preview/`

Read-only. It performs no save and no screen-break write; it requires the same CSRF/session
context as the other editor endpoints and returns HTML fragment markup for `#previewContent`.

### Request

- Content type: `application/json`.
- Body (object):

```json
{"kind": "text", "entry": "12", "title": "Prayer", "text": "one\ntwo\nthree",
 "default_screen_mode": "multi_line"}
```

| Field | Type | Notes |
| --- | --- | --- |
| `kind` | `"text"` \| `"scripture"` \| `"song"` | required; media is not sent (the client builds media markup) |
| `entry` | string | the edited entry's pk, or `""` for a new entry; used only to reuse a text split |
| `title` | string | optional; echoed |
| `text` | string | required for `text`; blank text is not previewable (the form disables the button) |
| `default_screen_mode` | `"multi_line"` \| `"single_screen"` | optional; defaults to `multi_line` |
| `book_translation`, `chapter`, `verse_start`, `verse_end` | string ints | required for `scripture` (book/chapter/start) |
| `song`, `verses` | string / array of strings | required for `song` (song and ≥1 verse id) |

### Responses

- `200 OK` — the HTML fragment (`reading/_entry_preview_fragment.html`) for the value. For a text
  fragment: `data-can-edit="false"`, `data-save-url=""`, and `data-screen-breaks` equal to the
  saved split only when the line shape matches, otherwise `null` with the reset notice.
- `400 Bad Request` — JSON `{"error": "..."}` for: invalid/non-object JSON, unknown `kind`,
  incomplete scripture (missing book/chapter/start), incomplete song (missing song or verses), or
  an invalid text mode (falls back to `multi_line`, not an error).

### Errors

| Condition | Status | Body |
| --- | --- | --- |
| Invalid JSON / non-object | 400 | `{"error": "Preview request is not valid JSON."}` |
| Unknown kind | 400 | `{"error": "Unknown kind."}` |
| Scripture incomplete | 400 | `{"error": "A passage needs a book, chapter and start verse."}` |
| Song incomplete | 400 | `{"error": "A song needs a song and at least one verse."}` |

The client treats any non-2xx as a failed preview and shows the form's status line
("The preview could not be opened. Your entry was not changed.") without changing the entry.

## Not exposed

- No GET/PUT/PATCH/DELETE for previews; no save route, no model endpoint and no payload key in
  the Save request. The endpoint returns HTML, not JSON, so it cannot be mistaken for a write
  contract, and it carries no entry identifier beyond the optional `entry` pk used for the text
  split.
- Media previews are not an HTTP contract: the client builds the media markup from the blob URL or
  sha256 and the dialog's existing media renderers load it. Slides are imported through the
  existing `/media/import` helper before the fragment is built, which is a library write, not a
  preview write.