# Data Model: upload a media entry file without the companion

**Spec**: `specs/273-upload-media-without-companion/spec.md`

No schema change and no migration: every entity below already exists. This slice adds a new *producer* of the same rows (the browser), not new rows.

## Entities

### MediaIdentity (existing, `multimedia/tatib/models.py`)

| Field | Type | Constraints | From |
| --- | --- | --- | --- |
| `sha256` | char(64) | primary key; lowercase hex fingerprint of the bytes | FR-001 |
| `byte_count` | positive int | 1 – 200,000,000 | FR-005 |
| `family` | char(6) | one of `image` `audio` `video` `pdf` `slides`; content-detected in the browser on this path | FR-004 |
| `display_filename` | char(255) | plain filename, no path separators | FR-001/FR-005 |
| `created_at` | datetime | set by `auto_now_add` | — |

**Relationships**: `MediaIdentity` 1—1 `MediaShare`; `MediaIdentity` 1—n `ServiceEntry.media`.
**Validation**: `clean()`/`clean_fields()` via `/editor/media/register` (unchanged); a second registration of the same sha with a different size or family is a 409 conflict (unchanged).
**State transitions**: `absent → registered` on the first successful register call (companion path or this slice's browser path); never mutated afterwards.

### MediaShare (existing)

| Field | Type | Constraints | From |
| --- | --- | --- | --- |
| `media` | FK `MediaIdentity` | primary key, cascade | FR-002 |
| `object_key` | char(255) | `<GKPS_R2_PREFIX>/<sha256>` | FR-002 |
| `status` | char(10) | `pending` \| `available` | FR-003 |
| `completion_token_hash` | char(64) | hash of the one-hour completion token; cleared on completion | FR-002 |
| `uploaded_at` / `expires_at` | datetime | set together at completion; expiry = upload + 7 days | FR-002 |

**Relationships**: belongs to exactly one `MediaIdentity`; created by `begin_share`, completed by `complete_share`.
**State transitions on this slice's path**: `(none) → pending` at begin → `available` at complete (server HEAD confirms the stored size equals `byte_count`); `pending → deleted` by daily cleanup after one day abandoned; `available → deleted` at expiry by the same cleanup and the bucket lifecycle backstop. A `begin` against an already-`available` unexpired share is a no-op that answers "already online" — the browser then skips the PUT entirely.

### ServiceEntry (media kind, existing)

Unchanged: created or repointed through the existing entry save with `media=<sha256>`, `media_filename=<name>`; the version guard applies as today (spec 271).

## Invariants

- An entry is saved only after its identity exists **and** (on this path) its share completed — the entry never points at bytes that exist nowhere reachable (FR-003).
- `MediaIdentity.sha256` is the hash of the uploaded bytes: computed over the whole `File` in the browser before registration, and re-verified by the receiving companion (SHA-256 fingerprint check) before the file joins any local library — a mismatch can orphan a share, never corrupt a library (FR-001, Edge Cases).
- Re-registering known bytes reuses the identity (`get_or_create`); size/family disagreement is a 409, never an overwrite (FR-002).
- Local rows are never deleted by this slice: replacing an entry's file leaves the old identity, its share, and any local copy untouched (FR-009, spec 271).

## Not modelled

- The browser's chosen `File` and its identification progress — transient page state, deliberately not persisted (no queue; closing the tab abandons the upload, and the pending share cleanup reclaims it).
- Cross-computer acquisition — the receiving companion's existing download/verify/import machinery (spec 112) is consumed as-is and modelled there.
