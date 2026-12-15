# Tasks: Hidden authenticated app settings page

**Spec**: `specs/298-app-settings/spec.md`
**Plan**: `specs/298-app-settings/plan.md`
**Verification split**: 39 test · 2 inspection · 1 manual

Run order is sequential in one thread (`[P]` = order-independent within its phase, not concurrent). Every `Verified by: test` group starts with a failing test task run red before the implementation task that turns it green (`C-SDD-TDD`).

## Phase 1 — Setup

- [X] T001 Move `ITEM-320` from `Ready` to `In progress` in `backlog/items/ITEM-320-app-settings.md` (`status: in-progress`) and `backlog/board.md`
- [X] T002 Create `multimedia/app_settings/` skeleton (`__init__.py`, `apps.py`, `urls.py`, `models.py`), register `'multimedia.app_settings'` in `multimedia/settings.py` `INSTALLED_APPS`, and add `APP_SETTINGS_TOTP_SECRET` config setting (`multimedia/settings.py`) plus optional `.env.example` documentation
- [X] T003 [P] Append `.settings-*` styles from approved `specs/298-app-settings/preview/index.html` into `static/styles/design/components.css` using `tokens.css` variables
- [X] T004 [P] Create `static/web/app-settings.js` (sign-in mode toggle, mobile drawer toggle/scrim/`Escape`, `<details>` filter popover mutual-close/outside-click/`Escape`/`Reset`, `<dialog>` QR fetch & DOM clear on close) and shared `multimedia/app_settings/templates/app_settings/base.html`

## Phase 2 — Foundational

- [X] T005 [P] Write failing schema/backfill & serializer isolation tests in `multimedia/bible/tests.py::BibleVersionMetadataMigrationTests` (`test_version_migration_backfills_tb_sim_labels_with_null_created_at_and_timestamps_new_versions`) and `multimedia/songs/tests.py::BookCreatedAtMigrationTests` (`test_book_created_at_migration_keeps_existing_null_and_timestamps_new_books`) plus `multimedia/songs/tests.py::BookContractTests.test_book_serializer_excludes_created_at_metadata`; run red
- [X] T006 Add `old_testament_label`, `new_testament_label`, and nullable `created_at` to `bible.Version` (`multimedia/bible/models.py`, `migrations/0005_...`, `migrations/0006_backfill_version_testament_labels.py`), add nullable `created_at` to `songs.Book` (`multimedia/songs/models.py`, `migrations/0018_book_created_at.py`), and exclude `'created_at'` in `multimedia/api/songs/serializers.py::BookSerializer`; run T005 green
- [X] T007 Implement `ActivityLog` and `OwnerAuthState` models with constraints and indexes (`-created_at, -id`, `object_type`, `action`, `ip_address`) in `multimedia/app_settings/models.py` and generate `multimedia/app_settings/migrations/0001_initial.py`
- [X] T008 [P] Implement `multimedia/app_settings/formatting.py` (`format_jakarta_dt` converting UTC to `Asia/Jakarta` as `YYYY-MM-DD HH:MM` or `'—'`, `format_utc_dt` for `Security` card timestamps)
- [X] T009 [P] Implement `multimedia/app_settings/totp.py` (RFC 6238 6-digit SHA-1 verify with ±1 step skew, constant-time compare, unset/malformed fail-closed, Base32 generator, `otpauth://` URI, grouped key) and `multimedia/app_settings/qr.py` (pure-Python ISO/IEC 18004 Byte-mode ECC-M SVG encoder `192×192` `#FFFFFF`/`#111111`)
- [X] T010 Implement `multimedia/app_settings/auth.py` (session payload binding `APP_SETTINGS_TOTP_SECRET` SHA-256 hash or `user.pk` + `user.get_session_auth_hash()`, browser-close cookie + 24h inactivity expiry, DB-backed `OwnerAuthState` shared rate limiting and TOTP step replay guard, `@owner_required` and `Cache-Control: no-store` / `X-Robots-Tag: noindex, nofollow` response helpers)
- [X] T011 Implement `multimedia/app_settings/activity.py` (`extract_client_ip` with leftmost valid `X-Forwarded-For` falling back to `REMOTE_ADDR`, canonical label snapshot builders for all 6 `ActivityObjectType`s, `log_activity` helper)
- [X] T012 Register `path('settings/', include('multimedia.app_settings.urls'))` in `multimedia/urls.py`

## Phase 3 — US1: Sole owner authenticates at the hidden settings endpoint (P1) 🎯 MVP

**Goal**: Only the sole owner can authenticate at `/settings/` via TOTP (default) or superuser password fallback, protected by shared rate limiting, step replay blocking, CSRF, and maintenance-mode bypass, with zero `superuser` or `Django` wording exposed.
**Independent test**: TOTP/QR unit tests pass; anonymous visitors, non-superusers, ordinary Django sessions, replayed TOTP steps, and rate-limited attackers are denied; TOTP + password fallback both open owner sessions even under `MAINTENANCE_MODE=True`.

- [X] T013 [P] [US1] Write failing unit tests in `multimedia/app_settings/tests.py::TotpAndQrTests` (`test_totp_verify_accepts_valid_current_and_adjacent_steps`, `test_totp_verify_fails_closed_when_secret_unset_or_malformed`, `test_totp_generate_secret_and_management_command_output`, `test_qr_svg_round_trip_encodes_valid_iso18004_matrix`); run red
- [X] T014 [US1] Implement `multimedia/app_settings/management/commands/generate_settings_totp.py` and verify `totp.py` / `qr.py`; run T013 green
- [X] T015 [P] [US1] Write failing auth & gate integration tests in `multimedia/app_settings/tests.py::SettingsAuthTests` (`test_unauthenticated_get_settings_renders_minimal_totp_signin_without_internal_terms`, `test_unauthenticated_subpage_get_redirects_and_writes_reject`, `test_totp_login_establishes_owner_session_and_blocks_step_replay`, `test_superuser_password_fallback_works_even_when_totp_secret_unset`, `test_non_superuser_ordinary_django_login_and_invalid_credentials_rejected`, `test_shared_rate_limit_blocks_repeated_totp_and_password_failures`, `test_settings_remains_accessible_under_maintenance_mode`, `test_csrf_enforced_and_proxy_https_origin_accepted`); run red
- [X] T016 [US1] Implement `multimedia/app_settings/templates/app_settings/signin.html`, `signin_view` (`GET`/`POST /settings/`), `app_settings/urls.py`, and `@owner_required` sub-page guards in `multimedia/app_settings/views.py`; run T015 green

## Phase 4 — US3: Unlinked URL secrecy, stealth headers & `/admin/` removal (P1)

**Goal**: `/settings/` stays unlinked across public templates, `/robots.txt`, and `/sitemap.xml` with `no-store`/`noindex, nofollow` on every settings/auth/QR response, unmatched paths answer 404, and `/admin/` is completely disabled.
**Independent test**: Public HTML, `/robots.txt`, `/sitemap.xml`, unmatched `/settings/...` paths, `/admin/...`, and headers on every settings endpoint satisfy non-exposure and 404 contracts.

- [X] T017 [P] [US3] Write failing visibility & `/admin/` removal tests in `multimedia/app_settings/tests.py::SettingsVisibilityAndAdminRemovalTests` (`test_settings_never_exposed_in_public_ui_robots_or_sitemap`, `test_every_settings_and_qr_response_carries_nostore_and_noindex`, `test_unmatched_settings_paths_and_django_admin_return_custom_404`); run red
- [X] T018 [US3] Remove `admin` import & `path('admin/', admin.site.urls)` from `multimedia/urls.py`, retire `SoftDeleteAdminTests` (`multimedia/songs/tests.py`) after moving model-level soft-delete actor/reference preservation assertions into `SoftDeleteTests`, and enforce security headers + `<meta name="robots" content="noindex, nofollow">` across all `app_settings` templates and handlers; run T017 green

## Phase 5 — US4: Owner session expiry and explicit sign-out (P2)

**Goal**: Sessions expire on browser close or 24 hours of inactivity, revoke immediately on secret rotation / password change / superuser revocation, and clear on explicit CSRF-protected `POST /settings/logout/`.
**Independent test**: Expiry, secret/password/superuser revocation, and CSRF sign-out invalidate subsequent `/settings/...` access immediately.

- [X] T019 [P] [US4] Write failing session lifecycle tests in `multimedia/app_settings/tests.py::SettingsSessionLifecycleTests` (`test_logout_requires_csrf_post_clears_owner_session_and_redirects`, `test_session_expires_on_24h_inactivity_and_sets_browser_close_cookie`, `test_totp_secret_rotation_immediately_invalidates_totp_sessions`, `test_password_change_or_superuser_revocation_invalidates_password_sessions`); run red
- [X] T020 [US4] Implement `logout_view` (`POST /settings/logout/`) in `multimedia/app_settings/views.py` and session inactivity/fingerprint validation in `multimedia/app_settings/auth.py`; run T019 green

## Phase 6 — US2: Directory pages, General overview & Security QR popup (P1)

**Goal**: Authenticated owner navigates `General`, `Bible translations`, `Hymn books`, and `Security` (`Session & authentication` + `Authenticator app` modal QR popup without exposing secrets in initial HTML).
**Independent test**: Sidebar links, clean `General` overview, `Asia/Jakarta` `YYYY-MM-DD HH:MM` directory tables (`created_at ASC NULLS FIRST, id ASC`, active-only song/verse counts, empty states), and `/settings/security/` + `POST /settings/security/totp-qr/` work end to end.

- [X] T021 [P] [US2] Write failing directory & security tests in `multimedia/app_settings/tests.py::SettingsDirectoryAndSecurityTests` (`test_general_overview_and_sidebar_order_render_cleanly`, `test_bible_translations_table_sorting_jakarta_dates_and_empty_state`, `test_hymn_books_table_active_counts_sorting_jakarta_dates_and_empty_state`, `test_security_page_and_on_demand_totp_qr_popup_endpoint`); run red
- [X] T022 [US2] Implement `general_view`, `bible_translations_view`, `hymn_books_view`, `security_view`, and `totp_qr_view` (`POST /settings/security/totp-qr/`) in `multimedia/app_settings/views.py` plus templates `general.html`, `bible_translations.html`, `hymn_books.html`, and `security.html`; run T021 green

## Phase 7 — US5: Six-object activity logs, filtering & top/bottom pagination (P1)

**Goal**: Every committed HTTP create/edit/delete across web editors and REST API for `songbook`, `song`, `song_verse`, `service`, `service_entry`, and `choice_option` logs atomically with UTC timestamp + client IP, and renders on `/settings/activity-logs/` (`Time`, `IP address`, `Object`, `Action`, `Target`, synced 50/page pagination top+bottom, and in-header multi-select filters with current-page IP list and zero `DISTINCT` scan).
**Independent test**: All 14 web views, all 5 API ViewSets (+ `.reorder`), IP extraction, deleted target snapshots, zero failure/409/rollback/no-op logs, and view filters/pagination pass without N+1 or `DISTINCT` DB scans.

- [X] T023 [P] [US5] Write failing activity log extraction, capture, snapshot, and failure/no-op tests in `multimedia/app_settings/tests.py` (`ActivityLogModelAndIpExtractionTests`: `test_extract_client_ip_prefers_leftmost_valid_xff_with_remote_addr_fallback`, `test_activity_log_timestamps_store_utc_and_format_jakarta_without_suffix`; `ActivityLogsWebAndApiCaptureTests`: `test_web_editor_and_verse_writes_log_songbook_song_verse_and_service_events`, `test_web_tatib_entries_choices_slots_generate_copy_reorder_and_legacy_items_log_accurately`, `test_rest_api_writes_log_all_five_viewsets_and_reorder`, `test_failed_conflict_rollback_and_noop_writes_record_zero_activity_logs`, `test_deleted_targets_preserve_activity_log_target_snapshots`); run red
- [X] T024 [US5] Wire atomic `log_activity(...)` calls into `multimedia/web/reading/views.py` (`editor_save`, `editor_delete`, `old_item_save`, `old_item_delete`, `entry_save`, `entry_screen_breaks`, `entry_delete`, `tatib_generate`, `tatib_copy_as_template`, and `entry_reorder` fixing no-op check against `before != [e.pk for e in order]`)
- [X] T025 [US5] Wire atomic `log_activity(...)` calls into `multimedia/web/reading/verses.py` (`verse_new`, `verse_save`, `verse_delete`, `verse_reorder`)
- [X] T026 [US5] Wire atomic `log_activity(...)` calls into `multimedia/api/songs/views.py` (`BookViewSet`, `SongViewSet`, `VerseViewSet`) and `multimedia/api/tatib/views.py` (`TataIbadahViewSet`, `TataIbadahItemViewSet` including `.reorder`); run T023 green
- [X] T027 [P] [US5] Write failing `/settings/activity-logs/` view, filter & query-efficiency tests in `multimedia/app_settings/tests.py::ActivityLogsViewAndFiltersTests` (`test_activity_logs_table_columns_newest_first_order_and_top_bottom_50_pagination`, `test_activity_logs_multiselect_ip_object_action_or_and_filtering_and_pagination_links`, `test_ip_filter_uses_only_current_page_ips_without_full_table_distinct_query`, `test_activity_logs_ignores_malformed_filters_clamps_pages_and_renders_empty_states`); run red
- [X] T028 [US5] Implement `activity_logs_view` and `multimedia/app_settings/templates/app_settings/activity_logs.html` (`Time`, `IP address`, `Object`, `Action`, `Target`, synced top/bottom pagination, in-header `<details>` filter popovers, current-page IP list unioned with active valid `?ip=` selections, `No IPs on this page.` empty state, `OR`/`AND` filter logic); run T027 green

## Phase 8 — Polish

- [X] T029 [P] Write Playwright E2E tests in `tests/e2e/test_app_settings.py::AppSettingsE2ETests` (`test_signin_mode_toggle_totp_qr_modal_and_signout`, `test_activity_logs_in_header_multiselect_filters_pagination_and_mobile_drawer`); run red → green (skips gracefully where Playwright is absent; runnable in Docker/CI)
- [X] T030 Update `docs/ARCHITECTURE.md` summarizing `multimedia.app_settings` and disabled `/admin/`, and confirm public reading `TESTAMENT_LABELS` & env flags stay unchanged
- [X] T031 Run `py -3.11 manage.py check`, `py -3.11 manage.py makemigrations --check --dry-run`, all slice tests, and regression suites (`ErrorPageTests`, `MaintenanceModeTests`, `PublicEndpointTests`, `SoftDeleteTests`, `BookContractTests`, `SearchSongsTests`, `LegacyTatibApiCompatibilityTests`) (`INSP-01`) and verify shipped templates/CSS against `specs/298-app-settings/preview/index.html` (`INSP-02`)
- [X] T032 Execute Converge & Fold (`specs/298-app-settings/converge.md`, `specs/298-app-settings/fold.md`, `docs/spec/app-settings.md`, `docs/spec/routing.md` `R6`, `specs/README.md`) and create the first local commit on `feat/298-app-settings` (`GIT-06`, Conventional Commits `GIT-11`) leaving branch unpushed (`GIT-07`) for Closing Report (`SDD-27`); update `VERSION`/`CHANGELOG.md` and `ITEM-320` only upon delivery/merge instruction (`C-SDD-VER`, `C-BOARD-VER`)

## Phase 9 — Convergence

### Pass 1 — 2026-12-15

Converged (0 gaps across FR-001–FR-010, SC-001–SC-007, `INSP-01`, and `INSP-02`; `MAN-01` recorded for real-device TOTP scan + Docker Chromium Playwright suite). See `specs/298-app-settings/converge.md`.
