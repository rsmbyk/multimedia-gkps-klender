# Contracts: Hidden authenticated app settings page

**Spec**: `specs/298-app-settings/spec.md`

Every `/settings/...` response (200, 302, 403, 405, 429, or 404 when handled by the settings app) sets `Cache-Control: no-store` and `X-Robots-Tag: noindex, nofollow`. Every HTML template in `app_settings` emits `<meta name="robots" content="noindex, nofollow">`. None of `/settings/...` routes appear in public templates, `/robots.txt`, or `/sitemap.xml`. All `/settings/...` routes stay reachable when `MAINTENANCE_MODE=True`.

## 1. Authentication & Security Endpoints

### `GET /settings/` & `POST /settings/`
- **Access**:
  - Authenticated owner on `GET` → `302 Found` to `/settings/general/`.
  - Unauthenticated visitor on `GET` → `200 OK` minimal sign-in card defaulting to TOTP (`Authentication code`) with `Sign in with password` toggle (`Username`, `Password`). **Zero mention** of `superuser`, `Django`, or any backend framework/role name in visible copy, labels, IDs, or HTML attributes.
- **POST payloads (CSRF required, else 403 via `routing/R4`)**:
  - `mode=totp` (default when omitted): `code` (6 digits validated RFC 6238 against `APP_SETTINGS_TOTP_SECRET`, ±1 step skew, replay-blocked per `OwnerAuthState`). Fails closed if secret unset/malformed.
  - `mode=password`: `username` + `password` checked via Django `authenticate(...)` enforcing `user.is_active and user.is_superuser`; works regardless of `APP_SETTINGS_TOTP_SECRET`.
- **Outcomes**:
  - Success → `session.cycle_key()`, `session.set_expiry(0)`, write `session['app_settings_owner']` (method + credential fingerprint + UTC timestamps), `302 Found` to `/settings/general/`.
  - Invalid credentials / unconfigured TOTP / non-superuser → `200 OK` re-rendering active mode with generic error (`Invalid code. Please try again.` or `Invalid credentials. Please try again.`), never revealing whether TOTP or username exists.
  - Rate-limited (`>= 5` failures within 15 min for client IP across either mode) → `429 Too Many Requests` rendering `Too many attempts. Try again in a few minutes.` with inputs and submit disabled.
- **Other HTTP methods**: `405 Method Not Allowed`.

### `POST /settings/logout/`
- **Access**: Requires active valid owner session + valid CSRF token; unauthenticated or invalid CSRF → `403 Forbidden`. Non-POST → `405 Method Not Allowed`.
- **Behaviour**: Pops `app_settings_owner` from session, cycles session key, returns `302 Found` to `/settings/`.

### `POST /settings/security/totp-qr/`
- **Access**: Requires valid owner session + valid CSRF token; unauthenticated → `403 Forbidden` JSON `{"detail": "Authentication required."}`. Non-POST → `405 Method Not Allowed`.
- **Configured response (`200 OK`, `application/json`, `Cache-Control: no-store`, `X-Robots-Tag: noindex, nofollow`)**:
  ```json
  {
    "svg": "<svg ...>...</svg>",
    "manual_key": "XXXX XXXX XXXX XXXX XXXX XXXX XXXX XXXX"
  }
  ```
- **Unconfigured / invalid secret response (`409 Conflict`, `application/json`)**:
  `{"detail": "TOTP authenticator is not configured."}` — never creates, persists, or guesses a secret.

## 2. Authenticated Settings Pages

Unauthenticated `GET` to any named sub-page below returns `302 Found` to `/settings/`. Non-GET writes without auth return `403 Forbidden`. Unmatched paths under `/settings/...` fall through URL resolution to `handler404` (`404 Not Found`, `routing/R4`, even before authentication). Pre-existing ordinary Django logins (`request.user` without valid `app_settings_owner` fingerprint) do not bypass authentication.

| Route | Method | Card / Table Contract | Empty / Special State |
| --- | --- | --- | --- |
| `/settings/general/` | `GET`, `HEAD` | Sidebar (`General`, `Bible translations`, `Hymn books`, `Activity logs`, `Security`, footer `Sign out`) + empty overview card | Static overview message only |
| `/settings/bible-translations/` | `GET`, `HEAD` | Columns: `Name`, `Short code`, `Old Testament`, `New Testament`, `Added`; ordered `F('created_at').asc(nulls_first=True), 'id'`; `Added` formatted `Asia/Jakarta` `YYYY-MM-DD HH:MM` or `—` | Empty text: `No Bible translations available yet.` |
| `/settings/hymn-books/` | `GET`, `HEAD` | Active hymn books (`is_hymn_book=True`, `is_deleted=False`), columns: `Name`, `Short name`, `Songs`, `Total verses`, `Added`; ordered `F('created_at').asc(nulls_first=True), 'id'`; `Added` formatted `Asia/Jakarta` `YYYY-MM-DD HH:MM` or `—` | Empty text: `No hymn books available yet.` |
| `/settings/activity-logs/` | `GET`, `HEAD` | Columns in exact order: `Time`, `IP address`, `Object`, `Action`, `Target`; sorted `('-created_at', '-id')`; 50/page with synchronized top & bottom pagination bars; in-header multi-select `?ip=`, `?object=`, `?action=` (`OR` within column, `AND` across); `Time` formatted `Asia/Jakarta` `YYYY-MM-DD HH:MM` | `IP address` options built strictly from current page's ≤ 50 rows unioned with active valid `?ip=` params (`none` → `— (Unknown)`, or `No IPs on this page.` + disabled `Apply`); empty text: `No activity logs recorded yet.` (unfiltered, table hidden) or `No activity logs match the selected filters.` (filtered, `<thead>` + top-bar `Clear filters` visible) |
| `/settings/security/` | `GET`, `HEAD` | Card 1 (`Session & authentication`): 3 rows (`Authentication`, `Signed in` UTC, `Last activity` UTC — no `Session expiry`, no `Django admin`, no `Sign out` button). Card 2 (`Authenticator app`): `TOTP status` (`Configured` \| `Not configured`) + `Show QR code` trigger button opening modal `<dialog>` fetching `POST /settings/security/totp-qr/` on demand | When unconfigured: `TOTP status` = `Not configured`, `Show QR code` omitted/hidden, helper note names `manage.py generate_settings_totp` and `APP_SETTINGS_TOTP_SECRET`; secret/QR never in initial HTML |

### `/settings/activity-logs/` Query Parameter Contract

- `?object=<val>` (repeatable): allowed `{songbook, song, song_verse, service, service_entry, choice_option}`. Invalid values are ignored individually while remaining valid selections still filter.
- `?action=<val>` (repeatable): allowed `{create, edit, delete}`. Invalid values ignored individually.
- `?ip=<val>` (repeatable): allowed `'none'` (matches `ip_address__isnull=True`) OR any string accepted by Python `ipaddress.ip_address()`, normalized via `str(ip_obj)` before querying `ip_address__in`. Malformed strings are ignored individually without DB errors.
- `?page=<n>`: non-integer, `< 1`, or `> num_pages` handled via Django `Paginator.get_page()` (clamped cleanly to page `1` or last page without 500s).
- Both top and bottom `Previous` / `Next` pagination links preserve all active validated `?ip=`, `?object=`, and `?action=` values.

## 3. Disabled Legacy Admin Route (`routing/R6`)

- `/admin/` and `/admin/<any-sub-path>`: removed completely from `multimedia/urls.py`, answering `404 Not Found` everywhere (`routing/R4` custom error page when `DEBUG=False`, while `/robots.txt` retains `Disallow: /admin/` under `SITE_INDEXABLE=True`).

## 4. Management Command CLI (`FR-003`)

- Command: `python manage.py generate_settings_totp` (optional `--issuer`, `--label` flags with sensible defaults e.g. `Multimedia GKPS Klender` / `settings`).
- Output: prints fresh 32-char Base32 `APP_SETTINGS_TOTP_SECRET=...`, grouped manual key, `otpauth://totp/...` URI, and instructions to set `APP_SETTINGS_TOTP_SECRET` in the host environment. Writes **nothing** to the database or `.env`.

## 5. Activity Capture Matrix (`FR-009`)

| Surface | Entrypoint | Object Type | Action Rules & No-Op Guard | Target Label Snapshot |
| --- | --- | --- | --- | --- |
| Web | `editor_save(kind='songbook')` | `songbook` | `create` if `pk is None`, `edit` if `pk is not None and changed`; skip if not `changed` | `saved.name` |
| Web | `editor_save(kind='song')` | `song` | `create` if `pk is None`, `edit` if `pk is not None and changed`; skip if not `changed` | `f'{saved.book.name} — {saved.title}'` |
| Web | `editor_save(kind='verse')` | `song_verse` | `create` if `pk is None`, `edit` if `pk is not None and changed`; skip if not `changed` | `f'{saved.song.book.name} — {saved.song.title} · Verse {saved.number}'` |
| Web | `editor_save(kind='tatib')` | `service` | `create` if `pk is None`, `edit` if `pk is not None and changed`; skip if not `changed` | `f'{saved.name} ({saved.date:%Y-%m-%d})'` or `f'{saved.name} (Template)'` |
| Web | `editor_delete` | `songbook` / `song` / `service` | `delete` once when committed (`tatib` and `template` map to `service`); skip on 400 referenced refusal or 409 | Pre-delete snapshot of `record` |
| Web | `verse_new`, `verse_save`, `verse_delete` | `song_verse` | `create`, `edit` (only when `current.lyric != lyric`), `delete` (skip on 400 referenced refusal / 409) | `f'{song.book.name} — {song.title} · Verse {verse.number}'` |
| Web | `verse_reorder` | `song` | Single `edit` on parent `Song` when live verse ID sequence changed; skip on no-op or 400/409 | `f'{song.book.name} — {song.title}'` |
| Web | `entry_save`, `entry_screen_breaks` | `service_entry` (`parent_id is None`) or `choice_option` (`parent_id is not None`) | `create` (new entry/option), `edit` only when `changed` | Parent-service + entry/choice-option summary |
| Web | `entry_delete` | `service_entry` (`parent_id is None`, incl. deleting parent `CHOICE` once) or `choice_option` (`parent_id is not None`) | Single `delete` when committed; no duplicate per-option logs on `CHOICE` cascade delete | Pre-delete summary of entry or choice option |
| Web | `entry_reorder` | `service` | Single `edit` on parent service when `before != [e.pk for e in order]`; skip on no-op or 400/409 | Service snapshot (`name (date)` or `name (Template)`) |
| Web | `tatib_generate`, `tatib_copy_as_template` | `service` | Single `create` on the newly created service/template (not per copied child entry); skip on 400/409 | New service/template snapshot |
| Web | `old_item_save`, `old_item_delete` | `service_entry` | `edit` (when `changed`) or `delete` | Legacy item snapshot (`service.name — ...`) |
| API | `BookViewSet`, `SongViewSet`, `VerseViewSet`, `TataIbadahViewSet`, `TataIbadahItemViewSet` | `songbook`, `song`, `song_verse`, `service`, `service_entry` | `create` (`perform_create`), `edit` (`perform_update`, only if tracked fields changed), `delete` (`perform_destroy`), plus single `service` `edit` on `TataIbadahItemViewSet.reorder` if any `order_number` changed | Same canonical snapshot helpers |
