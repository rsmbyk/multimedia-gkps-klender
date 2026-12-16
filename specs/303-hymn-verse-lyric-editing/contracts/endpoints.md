# Contracts: Edit hymn-book verse lyrics for the signed-in owner

**Spec**: `specs/303-hymn-verse-lyric-editing/spec.md`

## Interfaces exposed by this slice

| Interface | Kind | Defined in | Consumed by |
| --- | --- | --- | --- |
| `POST /editor/verse/<pk>/save/` (`web-verse-save`) | HTTP (web JSON/form) | §1 below | reading-page verse modal (`static/web/songs_verse.js`) |
| `GET /editor/verse/<pk>/` (`web-editor-edit`) | HTTP (modal fragment) | §1 below | reading-page verse modal |
| `/api/songs/books`, `/api/songs/songs`, `/api/songs/verses` writes | HTTP (REST) | §2 below | existing API clients/tests; OBS/reading read-only |

## 1. Web verse verbs (`multimedia/web/reading/verses.py`, editors)

Unchanged for ordinary songs. For a verse whose song's book has
`is_hymn_book=True`:

- `verse_save` (`POST`, CSRF): valid owner session → existing contract
  (200 `{"ok": true, "verse": pk, "number": n}` on a real change; blank
  lyric → 400 `{"error": "The lyric cannot be blank."}`; unchanged →
  200 no-op; stale version → the spec-254 409). Without a valid owner
  session → **403** `Hymn songs are read-only.`, no write, no log row.
  Payload fields other than `lyric` (and the version guard's
  `expected_version`) are ignored, as today — `number`/`song` in the
  body never move the verse.
- `verse_new`, `verse_delete`, `verse_reorder`: **403** for hymn songs
  for every caller, owner included (unchanged responses).
- `GET /editor/verse/<pk>/` modal fragment: renders for a hymn verse
  only under a valid owner session, with `lyric_only` context — the
  *Delete verse* control and reference note do not render. Create
  (`/editor/verse/new/?song=<hymn song>`) still 404s for everyone.
- `SongDetailView` context gains `can_edit_hymn_lyrics` (hymn book ∧
  valid owner session); `song.html` renders the pencil under it and
  under today's `can_edit_verses`, the grip/Add controls only under the
  latter.

## 2. Songs REST API (`multimedia/api/songs/`)

Reads (`GET`/`HEAD`, list and detail) are unchanged on all three
viewsets. Writes:

- **Verses** (`POST/PATCH/PUT/DELETE`): 403 `{"detail": …}` when the
  affected verse belongs to a hymn book — for create, when the payload's
  `song` is in a hymn book; for update/delete, when the stored verse is.
  No row changes, no `ActivityLog` row. Ordinary-book verse writes keep
  today's statuses (201/200/204) and activity rows.
- **Songs**: 403 when the stored song is hymn (update/delete), or the
  payload's `book_id` names a hymn book (create/update). Ordinary
  writes unchanged.
- **Books**: 403 when the stored book is hymn (update/delete); 403 when
  a create sets `is_hymn_book=true` or an update changes the flag.
  Ordinary creates/updates/deletes unchanged.

Validation order: a hymn refusal is a permission refusal (403) raised
before save; payloads that fail serializer validation for independent
reasons (e.g. a deleted `song`) keep their existing 400s where the
hymn check cannot be determined from a valid target.
