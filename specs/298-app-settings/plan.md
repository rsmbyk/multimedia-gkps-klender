# Implementation Plan: Hidden authenticated app settings page

**Spec**: `specs/298-app-settings/spec.md`
**Branch**: `feat/298-app-settings`
**Bump**: `minor` — introduces the new authenticated `app-settings` capability (`R1`–`R5`, additive columns on `bible.Version` and `songs.Book`, new `ActivityLog` and `OwnerAuthState` models) and retires the internal Django `/admin/` operator route (`routing/R6`) under `VER-10`; `VERSION` (`1.47.0` at Plan) remains unchanged until the pre-merge delivery commit applies the bump alongside `CHANGELOG.md` (`C-SDD-VER`).
**Preview**: static preview at `specs/298-app-settings/preview/index.html` (gate 1 accepted 2026-12-15)

## Technical Context

| Field | Value |
| --- | --- |
| Language / version | Python 3.12 (prod/Docker) / 3.11 (local Windows test runner), Django 4.0.1 (`requirements.txt`), ES5-compatible progressive vanilla JS |
| Primary dependencies | Zero new dependencies added; uses Django 4.0, DRF 3.13, `python-decouple`, `tzdata==2021.5`, stdlib (`hmac`, `hashlib`, `base64`, `secrets`, `struct`, `ipaddress`, `zoneinfo`) |
| Storage | PostgreSQL in production/Compose; SQLite when `DJANGO_DEVELOPMENT_MODE=True`. Adds nullable metadata columns on `bible.Version` and `songs.Book`, plus new `app_settings.ActivityLog` and `app_settings.OwnerAuthState` tables |
| Testing | Django `TestCase` / `TransactionTestCase` / `APITestCase` (`py -3.11 manage.py test` locally); Playwright (`StaticLiveServerTestCase`, `@tag('e2e')`) in `tests/e2e/test_app_settings.py` (`playwright==1.47.0` via `requirements-dev.txt` in Docker/CI) |
| Target platform | Linux container / Railway / Vercel WSGI behind HTTPS reverse proxy (`SECURE_PROXY_SSL_HEADER`) + Docker Compose local stack |
| Project type | Server-rendered Django application + REST API (`api`) with design-language templates (`tokens.css` / `components.css`) |
| Performance goals | `/settings/activity-logs/`: bounded to 2 indexed SQL queries per load (`SELECT COUNT(*)` + `LIMIT 50 OFFSET ...`), computing `IP address` options strictly from the ≤ 50 rows on the current page (zero full-table `DISTINCT` query); directory pages 1 indexed query each; zero runtime overhead on public reads (`/`, `/bible/`, `/songs/`, `/projector/`) |
| Constraints | Never expose `/settings/` in public templates, `/robots.txt`, or `/sitemap.xml`; never mention `superuser` or `Django` in `/settings/` sign-in copy/markup; omit TOTP secret & QR from initial `/settings/security/` HTML; `Cache-Control: no-store` & `X-Robots-Tag: noindex, nofollow` on all settings/auth/QR responses; stay accessible under `MAINTENANCE_MODE=True`; disable `/admin/` completely (`404` everywhere) |
| Scale / scope | New app `multimedia/app_settings/`, additive migrations in `bible` & `songs`, atomic activity hooks across 14 web write endpoints and 5 DRF API ViewSets (+ `.reorder`), `.settings-*` CSS in `components.css`, `static/web/app-settings.js`, E2E suite `tests/e2e/test_app_settings.py`, and docs/Fold updates |

## Constitution Check

No `CONSTITUTION.md` exists in this repository (`SDD-01`: optional, never auto-created), so there is no separate constitution principle table to satisfy. Project conventions in `AGENTS.md` and `docs/PROCESS.md` (`sdd`, `tdd`, `git-flow`, `semver`, `kanban`) apply cleanly with zero violations.

Re-checked after Phase 1: pass — no constitution to violate; existing folded capabilities (`routing/R1`–`R5`, `deployment/R1`) and public reading views remain untouched, `BookSerializer` keeps its existing `/api/songs/books` shape by excluding `created_at`, and all preview visual components map 1:1 to `components.css` and Django templates.

## Phase 0 — Research

See [`research.md`](research.md). **Unknowns remaining: 0.**

## Phase 1 — Design

- [`data-model.md`](data-model.md) — `bible.Version` additions + `TB`/`SIM` backfill, `songs.Book.created_at` addition, `app_settings.ActivityLog`, and `app_settings.OwnerAuthState` (plus invariants & not-modelled env/session secrets).
- [`contracts/endpoints.md`](contracts/endpoints.md) — exact HTTP, header, CSRF, query-parameter, `/admin/` removal, CLI management command, and 19-entrypoint activity capture contracts.
- [`quickstart.md`](quickstart.md) — verified runnable baseline checks, slice test suite, and Docker Playwright commands.

## Traceability

Every `FR-001`–`FR-010`, `SC-001`–`SC-007`, and `US1`–`US5` acceptance scenario maps to explicit test functions, inspections, or manual verification below (referencing preview UI components from `specs/298-app-settings/preview/index.html` per `SDD-13`).

| Requirement / Scenario | Component / file | Verified by | Notes |
| --- | --- | --- | --- |
| `FR-001` · `US1/AC1` · `SC-001` (Fixed unlinked `/settings/` + minimal auth gating) | `multimedia/urls.py`, `multimedia/app_settings/urls.py`, `multimedia/app_settings/views.py`, `multimedia/app_settings/templates/app_settings/signin.html` | `test` → `multimedia/app_settings/tests.py::SettingsAuthTests.test_unauthenticated_get_settings_renders_minimal_totp_signin_without_internal_terms` + `test_unauthenticated_subpage_get_redirects_and_writes_reject` | Verifies `.maintenance__card` sign-in directly at `/settings/`, 302 redirect on sub-page GET, 403 on unauthenticated POST (2 tests) |
| `FR-002` · `US1/AC1` · `SC-001` (TOTP default + `Sign in with password` toggle, zero `superuser`/`Django` strings) | `multimedia/app_settings/templates/app_settings/signin.html`, `static/web/app-settings.js`, `multimedia/app_settings/views.py` | `test` → `tests/e2e/test_app_settings.py::AppSettingsE2ETests.test_signin_mode_toggle_totp_qr_modal_and_signout` | Covered together with `SettingsAuthTests.test_unauthenticated_get_settings_renders_minimal_totp_signin_without_internal_terms` above (1 E2E test here) |
| `FR-003` (`totp.py`, CLI `generate_settings_totp`, TOTP skew + fail-closed) | `multimedia/app_settings/totp.py`, `multimedia/app_settings/management/commands/generate_settings_totp.py`, `multimedia/settings.py`, `.env.example` | `test` → `multimedia/app_settings/tests.py::TotpAndQrTests.test_totp_verify_accepts_valid_current_and_adjacent_steps` + `test_totp_verify_fails_closed_when_secret_unset_or_malformed` + `test_totp_generate_secret_and_management_command_output` | Unit tests for RFC 6238 verification, unset/malformed secret refusal, and management command URI/secret output (3 tests) |
| `FR-003` · `US1/AC2`–`AC3` · `SC-002` · Edge case (Dual auth, replay guard, rate limit, non-owner & ordinary Django login rejection) | `multimedia/app_settings/auth.py`, `multimedia/app_settings/models.py` (`OwnerAuthState`), `multimedia/app_settings/views.py` | `test` → `multimedia/app_settings/tests.py::SettingsAuthTests.test_totp_login_establishes_owner_session_and_blocks_step_replay` + `test_superuser_password_fallback_works_even_when_totp_secret_unset` + `test_non_superuser_ordinary_django_login_and_invalid_credentials_rejected` + `test_shared_rate_limit_blocks_repeated_totp_and_password_failures` | Verifies step replay blocking, password fallback when TOTP unset, staff/ordinary login refusal, and shared 429 lockout (4 tests) |
| `FR-003` · `FR-004` · `US4/AC2` · `SC-002` (Browser-close cookie, 24h inactivity expiry, secret/password/superuser invalidation) | `multimedia/app_settings/auth.py`, `multimedia/app_settings/views.py` | `test` → `multimedia/app_settings/tests.py::SettingsSessionLifecycleTests.test_session_expires_on_24h_inactivity_and_sets_browser_close_cookie` + `test_totp_secret_rotation_immediately_invalidates_totp_sessions` + `test_password_change_or_superuser_revocation_invalidates_password_sessions` | Verifies cookie `expires_at_browser_close`, 24h cutoff, secret rotation, password change, and `is_superuser=False` immediate invalidation (3 tests) |
| `FR-004` · `FR-008` · `US4/AC1` · `SC-001` (Explicit CSRF-protected `POST /settings/logout/`, HTTPS proxy CSRF) | `multimedia/app_settings/views.py`, `multimedia/app_settings/templates/app_settings/base.html` | `test` → `multimedia/app_settings/tests.py::SettingsAuthTests.test_csrf_enforced_and_proxy_https_origin_accepted` + `SettingsSessionLifecycleTests.test_logout_requires_csrf_post_clears_owner_session_and_redirects` | Covers CSRF rejection (`403`), `X-Forwarded-Proto: https`, and sidebar `Sign out` clearing session (2 tests) |
| `FR-004` · `routing/R6` · Edge case (Disable `/admin/` → 404; unmatched `/settings/...` → 404; retire `/admin/` tests) | `multimedia/urls.py`, `multimedia/songs/tests.py` (`SoftDeleteTests`) | `test` → `multimedia/app_settings/tests.py::SettingsVisibilityAndAdminRemovalTests.test_unmatched_settings_paths_and_django_admin_return_custom_404` | Verifies `/admin/`, `/admin/login/`, and `/settings/nope/` answer custom 404 under `DEBUG=False` (`routing/R4`, `routing/R6`) (1 test) |
| `FR-005` · `US2/AC1` · `US2/AC2`–`AC5` · `SC-003` (`General`, `Bible translations`, `Hymn books` pages, sorting, `Asia/Jakarta` `YYYY-MM-DD HH:MM`, empty states) | `multimedia/app_settings/views.py`, `multimedia/app_settings/formatting.py`, `multimedia/app_settings/templates/app_settings/{general,bible_translations,hymn_books}.html` | `test` → `multimedia/app_settings/tests.py::SettingsDirectoryAndSecurityTests.test_general_overview_and_sidebar_order_render_cleanly` + `test_bible_translations_table_sorting_jakarta_dates_and_empty_state` + `test_hymn_books_table_active_counts_sorting_jakarta_dates_and_empty_state` | Verifies sidebar nav order, `F('created_at').asc(nulls_first=True), 'id'` sort, active-only song & distinct verse counts, `—` vs `YYYY-MM-DD HH:MM`, empty strings (3 tests) |
| `FR-005` · `US2/AC6`–`AC7` · `SC-002` (`Security` cards + on-demand `<dialog>` QR popup + SVG accuracy + unconfigured hide/fail-closed) | `multimedia/app_settings/qr.py`, `multimedia/app_settings/views.py`, `multimedia/app_settings/templates/app_settings/security.html`, `static/web/app-settings.js` | `test` → `multimedia/app_settings/tests.py::TotpAndQrTests.test_qr_svg_round_trip_encodes_valid_iso18004_matrix` + `SettingsDirectoryAndSecurityTests.test_security_page_and_on_demand_totp_qr_popup_endpoint` | Verifies 3-row `Session & authentication` card, `TOTP status`, omitted secret in initial HTML, hidden `Show QR code` + fail-closed `409` when unconfigured, and ISO 18004 matrix correctness (2 tests) |
| `FR-006` · `SC-003` · Edge case (`bible.Version` & `songs.Book` migrations, `TB`/`SIM` backfill, `BookSerializer` isolation) | `multimedia/bible/models.py`, `multimedia/bible/migrations/0005–0006`, `multimedia/songs/models.py`, `multimedia/songs/migrations/0018`, `multimedia/api/songs/serializers.py` | `test` → `multimedia/bible/tests.py::BibleVersionMetadataMigrationTests.test_version_migration_backfills_tb_sim_labels_with_null_created_at_and_timestamps_new_versions` + `multimedia/songs/tests.py::BookCreatedAtMigrationTests.test_book_created_at_migration_keeps_existing_null_and_timestamps_new_books` + `multimedia/songs/tests.py::BookContractTests.test_book_serializer_excludes_created_at_metadata` | Uses `MigrationExecutor` forward/backward state tests and serializer field assertions (3 tests) |
| `FR-007` · `US1/AC4` · `US3/AC1`–`AC3` · `SC-004` · `SC-005` (Crawler invisibility, headers, `MAINTENANCE_MODE` bypass) | `multimedia/app_settings/views.py`, `multimedia/app_settings/templates/app_settings/*.html`, `multimedia/public_endpoints.py` (unchanged) | `test` → `multimedia/app_settings/tests.py::SettingsVisibilityAndAdminRemovalTests.test_settings_never_exposed_in_public_ui_robots_or_sitemap` + `test_every_settings_and_qr_response_carries_nostore_and_noindex` + `SettingsAuthTests.test_settings_remains_accessible_under_maintenance_mode` | Checks `/`, `/robots.txt` (`SITE_INDEXABLE=True` & `False`), `/sitemap.xml`, all headers/`<meta>` tags, and `MAINTENANCE_MODE=True` (3 tests) |
| `FR-009` · `US5/AC1` · `US5/AC5` · `SC-007` · Edge cases (6-object web & API `ActivityLog` capture, IP extraction, deleted snapshots, zero failure/409/no-op logs) | `multimedia/app_settings/models.py` (`ActivityLog`), `multimedia/app_settings/activity.py`, `multimedia/web/reading/{views,verses}.py`, `multimedia/api/{songs,tatib}/views.py` | `test` → `multimedia/app_settings/tests.py::ActivityLogModelAndIpExtractionTests.test_extract_client_ip_prefers_leftmost_valid_xff_with_remote_addr_fallback` + `test_activity_log_timestamps_store_utc_and_format_jakarta_without_suffix` + `ActivityLogsWebAndApiCaptureTests.test_web_editor_and_verse_writes_log_songbook_song_verse_and_service_events` + `test_web_tatib_entries_choices_slots_generate_copy_reorder_and_legacy_items_log_accurately` + `test_rest_api_writes_log_all_five_viewsets_and_reorder` + `test_failed_conflict_rollback_and_noop_writes_record_zero_activity_logs` + `test_deleted_targets_preserve_activity_log_target_snapshots` | Covers all 14 web views, all 5 DRF ViewSets + `.reorder`, XFF IP parsing, deleted snapshots, 400/403/409/rollback/no-op guards (7 tests) |
| `FR-010` · `US5/AC2`–`AC4` · `SC-007` · `UI/UX` (`/settings/activity-logs/` columns, newest-first, top+bottom 50/page pagination, current-page `IP address` filter, `Object`/`Action` multi-select, E2E drawer/filters) | `multimedia/app_settings/views.py`, `multimedia/app_settings/templates/app_settings/activity_logs.html`, `static/styles/design/components.css`, `static/web/app-settings.js` | `test` → `multimedia/app_settings/tests.py::ActivityLogsViewAndFiltersTests.test_activity_logs_table_columns_newest_first_order_and_top_bottom_50_pagination` + `test_activity_logs_multiselect_ip_object_action_or_and_filtering_and_pagination_links` + `test_ip_filter_uses_only_current_page_ips_without_full_table_distinct_query` + `test_activity_logs_ignores_malformed_filters_clamps_pages_and_renders_empty_states` + `tests/e2e/test_app_settings.py::AppSettingsE2ETests.test_activity_logs_in_header_multiselect_filters_pagination_and_mobile_drawer` | Verifies exact query count (`assertNumQueries`, zero `DISTINCT`), `ipaddress.ip_address()` safety, OR/AND filters, synced pagination, empty/filtered-empty states, and desktop/mobile E2E interaction (5 tests) |
| `SC-006` · `FR-006` · `FR-007` · `routing/R1`–`R5` · `deployment/R1` (Existing public, error, reading, and legacy API routes unaffected) | Existing `multimedia/web/tests.py`, `multimedia/songs/tests.py` (`SoftDeleteTests`), `multimedia/api/tatib/tests.py` | `inspection` — run `ErrorPageTests`, `MaintenanceModeTests`, `PublicEndpointTests`, `SoftDeleteTests`, `BookContractTests`, `SearchSongsTests`, `LegacyTatibApiCompatibilityTests`, `manage.py check`, `manage.py makemigrations --check --dry-run`; confirm green and confirm `TESTAMENT_LABELS` & env flags unchanged | Regression guard across existing capabilities (`INSP-01`) |
| `UI/UX` · `FR-002` · `FR-004` (Preview design parity, tokens, copy rules) | `static/styles/design/components.css`, `static/web/app-settings.js`, `multimedia/app_settings/templates/app_settings/*.html` | `inspection` — diff shipped `.settings-*` CSS, DOM classes, copy strings, and `<meta name="robots">` against accepted `specs/298-app-settings/preview/index.html`; verify zero `superuser`/`Django` text or attributes (`INSP-02`) | Ensures faithful execution of approved Gate 1 preview (`INSP-02`) |
| `FR-003` · `FR-005` · `US2/AC6` (Real phone authenticator scan & end-to-end HTTPS/Docker Playwright sign-off) | `manage.py generate_settings_totp`, `POST /settings/security/totp-qr/`, `tests/e2e/test_app_settings.py` | `manual` — (1) run `manage.py generate_settings_totp`, set `APP_SETTINGS_TOTP_SECRET` locally, sign in by password, click `Show QR code`, scan with a real authenticator app, sign out, and sign back in with the 6-digit app code; (2) run `docker compose exec -T web python manage.py test tests.e2e.test_app_settings` in Chromium where Docker/Playwright is present (`MAN-01`) | Human/device authenticator app compatibility and full Chromium suite execution outside Windows host (`MAN-01`) |

**Verification split**: 39 test · 2 inspection · 1 manual

*(Count check: 34 tests in `multimedia/app_settings/tests.py` + 1 in `multimedia/bible/tests.py` + 2 in `multimedia/songs/tests.py` + 2 Playwright E2E tests in `tests/e2e/test_app_settings.py` = **39 test**; plus `INSP-01` & `INSP-02` = **2 inspection**; plus `MAN-01` = **1 manual**.)*

## Complexity Tracking

| Violation | Why needed | Simpler alternative rejected because |
| --- | --- | --- |
| (none) | — | — |

## Project Structure

### Documentation

```text
specs/298-app-settings/
  spec.md  plan.md  research.md  data-model.md  quickstart.md  tasks.md
  analysis.md  converge.md  fold.md
  contracts/endpoints.md
  checklists/requirements.md
  preview/index.html  preview/README.md
```

### Source

```text
multimedia/app_settings/
  __init__.py
  apps.py
  models.py                                 ActivityLog (6 objects, 3 actions) + OwnerAuthState
  migrations/0001_initial.py                ActivityLog + OwnerAuthState schema & indexes
  totp.py                                   RFC 6238 verify/generate/URI/manual-key helpers
  qr.py                                     Pure-Python ISO/IEC 18004 Byte-mode ECC-M SVG QR encoder
  formatting.py                             Asia/Jakarta (YYYY-MM-DD HH:MM) & UTC formatters
  auth.py                                   Dual-mode auth, fingerprint session check, rate limit, replay lock
  activity.py                               XFF/REMOTE_ADDR extraction, snapshot formatters, atomic log_activity helper
  urls.py                                   /settings/ sub-routes
  views.py                                  Sign-in, logout, General, Bible translations, Hymn books, Activity logs, Security, POST totp-qr
  tests.py                                  34 unit & integration tests (Auth, TOTP/QR, Lifecycle, Visibility, Directories, Capture, Filters)
  management/commands/generate_settings_totp.py
  templates/app_settings/
    base.html                               248px sidebar shell + mobile topbar + drawer
    signin.html                             Centred .maintenance__card dual-mode login (zero superuser/Django copy)
    general.html                            Clean overview card
    bible_translations.html                 bible.Version table (created_at ASC NULLS FIRST, id ASC)
    hymn_books.html                         Active hymn books table + distinct active counts
    activity_logs.html                      Time, IP address, Object, Action, Target + top/bottom pagination + in-header <details> filters
    security.html                           3-row Session & authentication + Authenticator app + modal <dialog> QR popup
multimedia/bible/models.py                  Add old_testament_label, new_testament_label, nullable created_at on Version
multimedia/bible/migrations/0005_*.py       Schema migration adding nullable created_at & testament label fields
multimedia/bible/migrations/0006_*.py       Data migration backfilling TB and SIM testament labels
multimedia/bible/tests.py                   BibleVersionMetadataMigrationTests
multimedia/songs/models.py                  Add nullable created_at on Book
multimedia/songs/migrations/0018_*.py       Schema migration adding nullable created_at on Book
multimedia/songs/tests.py                   Retire SoftDeleteAdminTests (move actor/ref check to SoftDeleteTests) + BookCreatedAtMigrationTests + BookContractTests update
multimedia/api/songs/serializers.py         Exclude created_at from BookSerializer
multimedia/api/songs/views.py               Atomic ActivityLog capture on BookViewSet, SongViewSet, VerseViewSet
multimedia/api/tatib/views.py               Atomic ActivityLog capture on TataIbadahViewSet, TataIbadahItemViewSet (+ .reorder)
multimedia/web/reading/views.py             Atomic ActivityLog capture across 10 web write endpoints (+ entry_reorder no-op fix)
multimedia/web/reading/verses.py            Atomic ActivityLog capture across 4 song-verse web endpoints
multimedia/settings.py                      Register multimedia.app_settings + APP_SETTINGS_TOTP_SECRET env setting
.env.example                                Document optional # APP_SETTINGS_TOTP_SECRET=
multimedia/urls.py                          Mount path('settings/', ...); remove admin import & path('admin/', ...)
static/styles/design/components.css         Append .settings-* rules matching preview/index.html
static/web/app-settings.js                  Mode toggle, drawer, in-header <details> ergonomics, <dialog> QR fetch & close clear
tests/e2e/test_app_settings.py              2 Playwright Chromium E2E tests (desktop + 390x844 mobile)
docs/ARCHITECTURE.md                        Document app_settings module and disabled /admin/
docs/spec/app-settings.md                   Fold: new capability R1–R5
docs/spec/routing.md                        Fold: new R6 (disabled /admin/)
specs/README.md                             Add slice 298 index row
CHANGELOG.md & VERSION                      Delivery commit only (C-SDD-VER): minor bump 1.47.0 -> 1.48.0
backlog/items/ITEM-320-app-settings.md      Ready -> In progress -> In review -> Done
backlog/board.md                            Card column transitions
```

### Structure Decision

Creating `multimedia/app_settings` keeps hidden owner authentication, TOTP/QR utilities, audit persistence, and management commands decoupled from public reading and editing apps while registering `path('settings/', include('multimedia.app_settings.urls'))` cleanly at the project URL root (`multimedia/urls.py`). Explicitly calling `log_activity(...)` inside each write view and DRF ViewSet transaction avoids ORM signal blind spots (`SoftDeleteModel.soft_delete()`, `TataIbadah.is_active=False`, multi-row template copies) while binding `request` IP extraction atomically to the database transaction.

## Plan Exit Gate (SDD-14)

- **Requirement coverage**: 10/10 `FR` rows and 7/7 `SC` rows traced explicitly in Traceability above.
- **Entity coverage**: All persisted and non-persisted domain concepts in `spec.md` covered in [`data-model.md`](data-model.md).
- **Interface coverage**: All routes, query filters, error/security headers, `/admin/` removal, CLI command, and 19 write hooks specified in [`contracts/endpoints.md`](contracts/endpoints.md).
- **Decision provenance**: `D001`–`D009` recorded in [`research.md`](research.md) with repository evidence and owner rulings.
- **Constitution conformance**: No `CONSTITUTION.md` present; `AGENTS.md` / `docs/PROCESS.md` rules honoured (`routing/R1`–`R5` & `deployment/R1` intact).
- **Zero unknowns**: `research.md` lists `**Unknowns remaining**: 0`.
- **Verification declared & quickstart runnable**: `39 test · 2 inspection · 1 manual`; baseline checks in [`quickstart.md`](quickstart.md) executed green today (`manage.py check` + 29 baseline tests).
