# Data Model: Hidden authenticated app settings page

**Spec**: `specs/298-app-settings/spec.md`

## Entities

### 1. Bible Translation (`bible.Version` — extended in `multimedia/bible/models.py`)

| Field | Type | Constraints | From |
| --- | --- | --- | --- |
| `id` | BigAutoField | primary key (existing) | FR-005 |
| `lang` | ForeignKey(`Language`) | `models.PROTECT` (existing) | — |
| `name` | CharField(32) | required (existing) | FR-005 |
| `abbreviation` | CharField(8) | `blank=True, null=True` (existing) | FR-005 |
| `old_testament_label` | CharField(64) | `blank=True, default=''` (added) | FR-006 |
| `new_testament_label` | CharField(64) | `blank=True, default=''` (added) | FR-006 |
| `created_at` | DateTimeField | `auto_now_add=True, null=True, blank=True`, UTC stored (added) | FR-005, FR-006 |

- **Migrations**:
  - `bible/0005_version_testament_labels_and_created_at.py`: adds `old_testament_label`, `new_testament_label`, and `created_at` (`default=None` on `AddField` so existing rows remain `created_at IS NULL`, while `auto_now_add=True` stamps new creations).
  - `bible/0006_backfill_version_testament_labels.py`: idempotent data migration setting `(old_testament_label, new_testament_label)` to `('Perjanjian Lama', 'Perjanjian Baru')` where `abbreviation='TB'` and `('Padan na Basaia', 'Padan na Baru')` where `abbreviation='SIM'` (preserving `created_at=NULL` and leaving public `TESTAMENT_LABELS` untouched).
- **Read query (`/settings/bible-translations/`)**: `bible.Version.objects.order_by(F('created_at').asc(nulls_first=True), 'id')`.

### 2. Hymn Book (`songs.Book` — extended in `multimedia/songs/models.py`)

| Field | Type | Constraints | From |
| --- | --- | --- | --- |
| `id` | BigAutoField | primary key (existing) | FR-005 |
| `version` | PositiveIntegerField | optimistic lock version (existing) | — |
| `is_deleted` | BooleanField | `default=False, db_index=True` (existing) | FR-005 |
| `deleted_at` | DateTimeField | `null=True, blank=True` (existing) | — |
| `deleted_by` | ForeignKey(`AUTH_USER_MODEL`) | `SET_NULL, null=True, blank=True` (existing) | — |
| `name` | CharField(32) | `unique=True` (existing) | FR-005 |
| `short_name` | CharField(8) | `blank=True`, unique validator (existing) | FR-005 |
| `is_hymn_book` | BooleanField | `default=False` (existing) | FR-005 |
| `created_at` | DateTimeField | `auto_now_add=True, null=True, blank=True`, UTC stored (added) | FR-005, FR-006 |

- **Relationships**: `Book` 1—n `Song` (`is_deleted`); `Song` 1—n `Verse` (`is_deleted`).
- **Migrations & API isolation**:
  - `songs/0018_book_created_at.py`: adds nullable `created_at` (`default=None` on `AddField`, `auto_now_add=True` on model so existing rows keep `NULL` and new books auto-stamp UTC).
  - `multimedia/api/songs/serializers.py`: `BookSerializer.Meta.exclude` includes `'created_at'` so `/api/songs/books` response schema does not change.
- **Read query (`/settings/hymn-books/`)**:
  `songs.Book.objects.active().filter(is_hymn_book=True).annotate(song_count=Count('song', filter=Q(song__is_deleted=False), distinct=True), verse_count=Count('song__verse', filter=Q(song__is_deleted=False, song__verse__is_deleted=False), distinct=True)).order_by(F('created_at').asc(nulls_first=True), 'id')`.

### 3. Activity Log (`app_settings.ActivityLog` — new in `multimedia/app_settings/models.py`)

| Field | Type | Constraints | From |
| --- | --- | --- | --- |
| `id` | BigAutoField | primary key | FR-010 |
| `created_at` | DateTimeField | `auto_now_add=True, editable=False, db_index=True` (UTC) | FR-009 |
| `object_type` | CharField(24) | `choices=ActivityObjectType.choices, db_index=True` | FR-009, FR-010 |
| `action` | CharField(12) | `choices=ActivityAction.choices, db_index=True` | FR-009, FR-010 |
| `object_id` | PositiveBigIntegerField | non-FK PK snapshot | FR-009 |
| `object_label` | CharField(255) | non-empty snapshot truncated to `255` chars cleanly | FR-009, FR-010 |
| `ip_address` | GenericIPAddressField | `null=True, blank=True, db_index=True` (`protocol='both'`) | FR-009, FR-010 |

- **Closed enums**:
  - `ActivityObjectType`: `songbook` (`Songbook`), `song` (`Song`), `song_verse` (`Song verse`), `service` (`Service`), `service_entry` (`Service entry`), `choice_option` (`Choice option`).
  - `ActivityAction`: `create` (`Created`), `edit` (`Edited`), `delete` (`Deleted`).
- **Indexes & ordering**: `Meta.ordering = ('-created_at', '-id')`, plus composite `models.Index(fields=['-created_at', '-id'], name='app_settings_act_recent_idx')`.
- **Target label snapshot conventions** (captured inside the mutation transaction; retained intact if the target or its parent is later deleted/soft-deleted):
  - `songbook`: `book.name`
  - `song`: `f'{song.book.name} — {song.title}'` (with fallback `#<pk>` if untitled)
  - `song_verse`: `f'{song.book.name} — {song.title} · Verse {verse.number}'`
  - `service`: `f'{service.name} ({service.date:%Y-%m-%d})'` if `service.date` else `f'{service.name} (Template)'`
  - `service_entry`: `f'{service.name} — {summary}'` where `summary` combines entry citation/title/kind (e.g. `Scripture (Mazmur 23:1-6)`, `Text`, `Section break`, or legacy item title/snippet)
  - `choice_option`: `f'{service.name} · {parent_label} · {option_summary}'`
- **Relationships**: Zero hard foreign keys to domain tables so hard deletes (`TataIbadahItem.delete()`, `ServiceEntry.delete()`) and `ActivityLog` persistence never conflict or cascade-delete audit history.

### 4. Owner Auth State (`app_settings.OwnerAuthState` — new internal model in `multimedia/app_settings/models.py`)

| Field | Type | Constraints | From |
| --- | --- | --- | --- |
| `key` | CharField(80) | primary key (`'ip:<addr>'`, `'ip:unknown'`, `'totp:global'`) | FR-003 |
| `failures` | PositiveIntegerField | `default=0` | FR-003 |
| `window_started_at` | DateTimeField | `null=True, blank=True` | FR-003 |
| `locked_until` | DateTimeField | `null=True, blank=True` | FR-003 |
| `last_accepted_step` | BigIntegerField | `null=True, blank=True` (`int(time // 30)` on `'totp:global'`) | FR-003 |

- **State transitions**:
  - Sign-in failure (invalid TOTP, invalid/non-superuser password, unconfigured TOTP): increments `failures` within a 15-minute sliding window; at `>= 5` failures sets `locked_until = now + 15 minutes`, blocking both TOTP and password attempts (`HTTP 429`) until expiry.
  - Sign-in success: resets client rate-limit row (`failures=0, window_started_at=None, locked_until=None`); for TOTP mode, atomically records `last_accepted_step = step` on `'totp:global'` inside `select_for_update()` so any subsequent TOTP submission with `step <= last_accepted_step` fails.

## Invariants

- All persisted `created_at` / timestamp columns remain timezone-aware UTC (`USE_TZ = True`); table presentation (`Bible translations`, `Hymn books`, `Activity logs`) converts to `Asia/Jakarta` (`UTC+7`) formatted strictly as `YYYY-MM-DD HH:MM` with no trailing timezone label (or `'—'` when `NULL`).
- Pre-existing `bible.Version` and `songs.Book` rows prior to this migration carry `created_at = NULL`, sort ahead of dated rows via `NULLS FIRST` + `id ASC`, and render `'—'`.
- Failed (`400`/`403`/`409`), rolled-back, or zero-change no-op mutations NEVER persist an `ActivityLog` row.
- Client IP normalization validates both `X-Forwarded-For` (leftmost valid IP) and `REMOTE_ADDR` via `ipaddress.ip_address()`, and `?ip=` filter parameters validate identically before hitting PostgreSQL `inet` queries.
- Page filtering builds the `IP address` checklist solely from the ≤ 50 rows on the current `ActivityLog` page unioned with active valid `?ip=` query values — never issuing `SELECT DISTINCT ip_address` across all rows.

## Not modelled

- **TOTP shared secret (`APP_SETTINGS_TOTP_SECRET`)**: Kept strictly in environment configuration (per Clarify / Gate 1 rulings); zero database table or column stores the secret or QR image.
- **Owner session table**: Stored in Django's existing session engine under namespaced `request.session['app_settings_owner']`, bound to credential fingerprint (`APP_SETTINGS_TOTP_SECRET` SHA-256 hash or `user.pk` + `user.get_session_auth_hash()`), `HttpOnly`, browser-close cookie lifetime + 24-hour inactivity expiry.
- **Automated log retention purge**: Not scheduled or persisted in this slice; explicitly noted as a future operational improvement if unauthenticated open editing attracts high volume.
