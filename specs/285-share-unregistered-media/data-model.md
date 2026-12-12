# Data Model: Share a local file that has no server identity yet (spec 285)

No schema change: no model, migration or new endpoint. This note records the shapes the
slice reads and writes.

## MediaIdentity (existing; begin-share may now create it)

`multimedia/tatib/models.py::MediaIdentity` — the server-side identity of one immutable
file's bytes.

| Field | Type / constraints | From |
| --- | --- | --- |
| `sha256` | string, 64 lowercase hex, primary key | companion file record / URL (URL authoritative at begin) |
| `byte_count` | positive int, 1 … 200,000,000 | caller metadata `size` |
| `family` | one of `image`/`audio`/`video`/`pdf`/`slides` | caller metadata `family` |
| `display_filename` | plain filename, no `/` or `\` | caller metadata `name`; first stored name wins on reuse |
| `created_at` | auto | — |

**Validation**: `clean_fields()` + `clean()` via `_register_media` (shared with
`media_register`). **Conflict rule**: an existing identity whose `byte_count` or
`family` disagrees with supplied metadata refuses (409); the stored row is never mutated
by a share.

## MediaShare (existing; one expiry guard added)

`multimedia/tatib/models.py::MediaShare` — one temporary online copy per identity.

| Field | Notes for this slice |
| --- | --- |
| `media` | OneToOne to the identity being shared |
| `status` | `pending` until completion verifies size; then `available` with 7-day expiry |
| `expires_at` | null while pending — and, defensively, null must read as *not live* everywhere (D4) |

## Companion file record (existing, read-only here)

The slice newly reads three fields the Media Library row already renders from:
`size`, `family`, `name` (beside the already-used `sha256`).

## Invariants

- An identity is created only from validated metadata; invalid metadata creates nothing
  and refuses 400 (FR-002).
- Supplied metadata never overwrites a stored identity's size or family; disagreement
  refuses 409 and starts no upload (FR-001, FR-002).
- A registered identity with no share is a complete, ordinary state — sharing it later
  needs no entry, and an entry may reference it later by the same sha (FR-001, FR-007).

## Not modelled

- File bytes, R2 objects and transfer jobs: unchanged, owned by the companion and
  `media_handoff` as spec 112 settled.
