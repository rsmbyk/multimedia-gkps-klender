# app-settings

**capability**: `app-settings`
**last folded**: 2026-12-16
**slices**: `300-totp-qr-label`, `299-totp-qr-format-bits`, `298-app-settings`

Hidden owner-only settings and operational visibility console mounted at `/settings/`. Replaces Django's disabled `/admin/` (`routing/R6`) while staying unlinked from public surfaces and invisible to crawlers.

### R1 — Hidden unlinked console at `/settings/` with `no-store` and crawler invisibility

The settings surface SHALL be served at `/settings/` (`general/`, `bible-translations/`, `hymn-books/`, `activity-logs/`, `security/`, `logout/`, `security/totp-qr/`) without any link in public templates, `/robots.txt`, or `/sitemap.xml` (`routing/R5`), SHALL remain reachable when `MAINTENANCE_MODE` is enabled, SHALL return `Cache-Control: no-store` and `X-Robots-Tag: noindex, nofollow` across every settings/auth/QR response (with `<meta name="robots" content="noindex, nofollow">` in HTML), and SHALL return `404` (`routing/R4`) on unmatched `/settings/...` sub-paths. Unauthenticated `GET` to any named sub-page SHALL redirect (`302`) to `/settings/`, and unauthenticated writes SHALL be rejected (`403`) without state changes. (spec 298)

**Scenarios**

- **Given** `MAINTENANCE_MODE` is on or off and public reading routes, `/robots.txt`, or `/sitemap.xml` are inspected, **When** rendered, **Then** `/settings/` never appears anywhere in public markup or discovery feeds, while `/settings/` remains directly reachable.
- **Given** an unauthenticated visitor requests a named sub-page (`/settings/general/`) or posts to `/settings/logout/` or `/settings/security/totp-qr/`, **When** handled, **Then** `GET` redirects `302` to `/settings/`, writes fail `403`, and every response carries `Cache-Control: no-store` and `X-Robots-Tag: noindex, nofollow`.

### R2 — Dual-mode owner authentication, replay protection, rate limit, and on-demand QR setup

`GET /settings/` SHALL render a minimal rate-limited sign-in page defaulting to 6-digit RFC 6238 TOTP verification (`Verify`) alongside a `Sign in with password` toggle (`Sign in`) without mentioning `Django`, `superuser`, or backend internals in copy or HTML markup. Authentication SHALL accept (a) 6-digit TOTP against env-only `APP_SETTINGS_TOTP_SECRET` (±1 step skew, constant-time compare, provisioned via `manage.py generate_settings_totp` and failing closed when unset/malformed) with immediate step-replay rejection, or (b) active Django superuser credentials (`is_active and is_superuser`) regardless of whether TOTP is configured, rejecting non-superuser accounts and ignoring pre-existing ordinary Django sessions. Shared DB-backed rate limiting (`OwnerAuthState`) SHALL lock repeated failures (`429`) across both modes. Valid authentication SHALL issue a CSRF-protected `HttpOnly` browser-close session expiring after 24 hours of inactivity and bound to the credential fingerprint so secret rotation, password change, or superuser revocation invalidates sessions immediately. `/settings/security/` SHALL omit secrets and QR SVG from initial HTML and reveal them on demand only via CSRF-protected `POST /settings/security/totp-qr/` inside a modal `<dialog>` cleared from the DOM on close (hidden button and `409` fail-closed when TOTP is unconfigured), rendering a `192×192` monochrome SVG (`4`-module `#FFFFFF` quiet zone) whose QR matrix encodes the canonical `otpauth://` URI (defaulting to single-label `otpauth://totp/Multimedia%20GKPS%20Klender?secret=<CANONICAL>&algorithm=SHA1&digits=6&period=30` with `:account` and `&issuer=` omitted unless an explicit non-empty account suffix is supplied, percent-encoding label components with `safe=''`, failing closed with `ValueError` when both issuer and account are empty, and preserving `--issuer`/`--label` overrides on `manage.py generate_settings_totp`) in ISO/IEC 18004 Byte mode ECC-M (Versions 1–10) with MSB-first BCH(15, 5) Table C.1 format strings placed at both ISO/IEC 18004 Figure 25 locations (top-left perimeter and split bottom-left/top-right strip) and preserving the fixed dark module at `(size - 8, 8)`. (spec 298, 299, 300)

**Scenarios**

- **Given** `APP_SETTINGS_TOTP_SECRET` is unset, **When** an anonymous visitor submits any 6-digit code, **Then** verification fails closed with a generic error; **When** an active superuser signs in via password mode, **Then** `/settings/general/` opens and `/settings/security/` hides `Show QR code` (`TOTP status: Not configured`).
- **Given** an authenticated owner session exists, **When** `APP_SETTINGS_TOTP_SECRET` rotates (for TOTP sessions) or the superuser password/`is_superuser` changes (for password sessions), or 24 hours of inactivity elapse, **Then** the next `/settings/...` request denies access and redirects to `/settings/`.
- **Given** `APP_SETTINGS_TOTP_SECRET` is configured and the owner opens the QR dialog via `POST /settings/security/totp-qr/`, **When** the returned SVG is decoded by an ISO/IEC 18004 reader across Versions 1–10 and Masks `0..7`, **Then** both Figure 25 format strips match ISO/IEC 18004 Table C.1 MSB-first, `(size - 8, 8)` remains dark, and the decoded payload equals the suffix-free canonical `otpauth://totp/Multimedia%20GKPS%20Klender?secret=<CANONICAL>&algorithm=SHA1&digits=6&period=30` URI (with no `:settings` and no `&issuer=`).

### R3 — Custom design-token shell and explicit CSRF sign-out

All authenticated `/settings/...` views SHALL use custom server-rendered templates styled with `tokens.css` / `components.css` (248px desktop sidebar + ≤720px drawer featuring `General`, `Bible translations`, `Hymn books`, `Activity logs`, `Security`, and sidebar-footer CSRF-protected `POST /settings/logout/` `Sign out`), presenting an empty overview card on `/settings/general/` and the 3-row `Session & authentication` card (`Authentication`, `Signed in` UTC, `Last activity` UTC) beside `Authenticator app` on `/settings/security/`. (spec 298)

**Scenarios**

- **Given** the authenticated owner opens `/settings/security/`, **When** rendered, **Then** `Session & authentication` shows only `Authentication`, `Signed in`, and `Last activity` (no expiry row or extra sign-out control), and activating sidebar `Sign out` (`POST /settings/logout/` with CSRF) clears the session and redirects to `/settings/`.

### R4 — Directory tables for Bible translations and active hymn books

`bible.Version` SHALL store `old_testament_label`, `new_testament_label` (backfilled for `TB` and `SIM`), and nullable `created_at` (`NULL` for pre-existing rows, `auto_now_add` on new rows); `songs.Book` SHALL store nullable `created_at` (`NULL` for pre-existing rows, excluded from `BookSerializer` API payloads). `/settings/bible-translations/` (`Name`, `Short code`, `Old Testament`, `New Testament`, `Added`) and `/settings/hymn-books/` (`Name`, `Short name`, `Songs`, `Total verses`, `Added` across active `is_hymn_book=True`, `is_deleted=False` books with distinct active song and verse counts) SHALL both sort `created_at` ascending (`NULLS FIRST`) with `id` ascending tie-breaker, format timestamps in `Asia/Jakarta` (`YYYY-MM-DD HH:MM`, no timezone suffix, or `—` when `NULL`), and render empty-state copy when zero rows qualify. (spec 298)

**Scenarios**

- **Given** seeded `SIM`/`TB` versions (`created_at=NULL`) and newly added versions exist, **When** `/settings/bible-translations/` renders, **Then** seeded rows appear first with `—` in `Added` followed by newly added versions in `Asia/Jakarta` `YYYY-MM-DD HH:MM` order.
- **Given** active hymn books, non-hymn books, and soft-deleted songs/verses exist, **When** `/settings/hymn-books/` renders, **Then** only active hymn books appear, counting only active (`is_deleted=False`) songs and active verses.

### R5 — Six-object chronological `ActivityLog` capture and bounded multi-filter audit view

Every committed HTTP create, edit, or delete mutation across web editors (`multimedia/web/reading/{views,verses}.py`) and DRF ViewSets (`BookViewSet`, `SongViewSet`, `VerseViewSet`, `TataIbadahViewSet`, `TataIbadahItemViewSet` including `.reorder`) SHALL atomically write an `ActivityLog` row capturing UTC `created_at`, `object_type` (`songbook`, `song` incl. `verse_reorder`, `song_verse`, `service` incl. generate/copy/`entry_reorder`/API `reorder`, `service_entry` incl. legacy `TataIbadahItem` and parent `CHOICE` deletes, or `choice_option` for child `ServiceEntry` options), `action` (`create`, `edit`, `delete`), `object_id`, immutable `object_label` snapshot, and client `ip_address` (leftmost valid IP in `X-Forwarded-For` falling back to `REMOTE_ADDR`, or `NULL`), recording zero rows on `400`/`403`/`409`, rolled-back transactions, or no-op writes. `/settings/activity-logs/` SHALL display columns `Time` (`Asia/Jakarta` `YYYY-MM-DD HH:MM`, no suffix), `IP address`, `Object`, `Action`, and `Target` newest-first (`-created_at`, `-id`) at 50 rows/page with synchronized top and bottom pagination bars and in-header multi-select `?ip=`, `?object=`, and `?action=` filter popovers (`OR` within column, `AND` across all three), building `IP address` filter options strictly in Python from current-page rows unioned with active validated `?ip=` selections (using `ipaddress.ip_address()`, zero whole-table `DISTINCT` SQL scan, ignoring malformed params, clamping out-of-range pages, preserving filters on pagination links, and keeping `<thead>` visible on filtered empty). (spec 298)

**Scenarios**

- **Given** HTTP/API creates, edits, reorders, generates, or deletes occur across monitored objects alongside invalid `400`/`409`/no-op requests, **When** committed, **Then** only real mutations create `ActivityLog` rows with preserved target snapshots even after deletion, and `400`/`403`/`409`/no-ops log zero rows.
- **Given** >50 `ActivityLog` entries exist across pages, **When** `/settings/activity-logs/` renders, **Then** only `COUNT(*)` and `LIMIT 50` queries hit `app_settings_activitylog` with zero `DISTINCT` queries, top and bottom pagination stay synchronized with preserved `?ip=`/`?object=`/`?action=` filters, and only current-page IPs (plus active valid `?ip=` choices) appear in the `IP address` filter menu.
