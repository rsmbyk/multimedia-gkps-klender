# Data Model: Edit hymn-book verse lyrics for the signed-in owner

**Spec**: `specs/303-hymn-verse-lyric-editing/spec.md`

No models, migrations or storage change. This file records the existing
fields whose mutability the slice re-partitions, and the non-persisted
authorization fact it introduces.

## Entities (existing models, mutability after this slice)

### `songs.Verse`

| Field | Type | Constraints | From |
| --- | --- | --- | --- |
| `id` | BigAutoField (project default) | primary key | — |
| `song` | FK `Song`, CASCADE | immutable for hymn verses on every HTTP path (FR-002/FR-005) | FR-002 |
| `number` | PositiveInteger ≥1, unique per live song | immutable for hymn verses on every HTTP path — no renumber, no renumber-on-delete (FR-002/FR-003/FR-005) | FR-002 |
| `lyric` | TextField | blank-after-strip refused with 400 on the web path (FR-002); writable via API for ordinary songs only (FR-005) | FR-002 |
| `version` | PositiveInteger, `editable=False` | bumped once per real lyric change on the web path (spec 254) | FR-007 |

**Relationships**: `Song` 1—n `Verse` (ordered by `number`); Tata Ibadah
`ServiceEntry.verses` names verse IDs, so a lyric-only change is visible to
referencing services through the existing version bump.
**State transitions**: none added. Soft-delete lifecycle unchanged and
unreachable for hymn verses over HTTP.

### `songs.Song` / `songs.Book` (API mutability only)

| Field | API rule after this slice | From |
| --- | --- | --- |
| `Song.book` (`book_id` write field) | write refused when the song is hymn or the target book is hymn | FR-006 |
| `Song.title`, `Song.is_untitled` | write refused on hymn songs | FR-006 |
| `Song.number`, `sub_number`, `key` | already read-only in the serializer (unchanged) | — |
| `Book.is_hymn_book` | create-true and any change refused; updates/deletes of hymn books refused | FR-006 |
| `Book.name`, `Book.short_name` | writable on ordinary books (unchanged); refused on hymn books via update-refusal | FR-006 |

## Authorization fact (not persisted)

### Owner session validity

| Aspect | Value |
| --- | --- |
| Source | `request.session['app_settings_owner']` via `auth.get_owner_session` |
| Methods | TOTP (`method='totp'`, fingerprint of env secret) or superuser password (`method='password'`, fingerprint of session-auth hash) |
| Lifetime | browser-close cookie, revoked after 24h inactivity or credential change/revocation |
| Effect in this slice | read-only boolean per request: unlocks FR-001/FR-002 only; confers no rights on any other endpoint (D002) |

## Invariants

- A hymn verse's `(song, number)` pair is immutable over HTTP after this
  slice — web, modal and API alike (FR-002/FR-003/FR-005).
- `Verse.lyric` of a hymn verse changes only through `verse_save` under a
  valid owner session, and that change bumps `Verse.version`,
  `Song.version` and referencing services, and writes exactly one
  `ActivityLog` row (FR-002/FR-007).
- A refused write (400/403) changes no row and writes no activity row
  (FR-007, `app-settings/R5`).

## Not modelled

- **Django user / staff status**: deliberately not an input in either
  direction — an ordinary login neither unlocks (FR-004) nor is required
  for (D002) hymn lyric editing.
- **New settings routes or search**: rejected with the surface decision
  (D001); the song page's existing navigation finds the hymn.
