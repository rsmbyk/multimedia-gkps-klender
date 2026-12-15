# Converge: Hidden authenticated app settings page

## Pass 1 — 2026-12-15

Checked every row of `specs/298-app-settings/plan.md` Traceability against the implemented code in `multimedia/app_settings/`, `multimedia/bible/`, `multimedia/songs/`, `multimedia/web/reading/`, `multimedia/api/`, `multimedia/urls.py`, `static/styles/design/components.css`, `static/web/app-settings.js`, `tests/e2e/test_app_settings.py`, and live Django test output (`py -3.11 manage.py test` under `DJANGO_DEVELOPMENT_MODE=True`). Every `test` row failed red before its implementation task (`T005`, `T013`, `T015`, `T017`, `T019`, `T021`, `T023`, `T027`) and passed green afterwards.

| Row | Checked | Evidence |
| --- | --- | --- |
| `FR-001` · `US1/AC1` · `SC-001` | by test | `SettingsAuthTests.test_unauthenticated_get_settings_renders_minimal_totp_signin_without_internal_terms` + `test_unauthenticated_subpage_get_redirects_and_writes_reject` — green (`200` sign-in card at `/settings/`, `302` sub-page GET redirect, `403` unauthenticated writes) |
| `FR-002` · `US1/AC1` · `SC-001` | by test | `SettingsAuthTests.test_unauthenticated_get_settings_renders_minimal_totp_signin_without_internal_terms` green (`0` occurrences of `superuser`/`django`, TOTP default + `Sign in with password` toggle); browser interaction codified in `tests/e2e/test_app_settings.py::AppSettingsE2ETests.test_signin_mode_toggle_totp_qr_modal_and_signout` (skipped on Windows host lacking Playwright; runnable in Docker Chromium under `MAN-01`) |
| `FR-003` (CLI & TOTP units) | by test | `TotpAndQrTests` (`test_totp_verify_accepts_valid_current_and_adjacent_steps`, `test_totp_verify_fails_closed_when_secret_unset_or_malformed`, `test_totp_generate_secret_and_management_command_output`) — 3/3 green |
| `FR-003` · `US1/AC2`–`AC3` · `SC-002` | by test | `SettingsAuthTests` (`test_totp_login_establishes_owner_session_and_blocks_step_replay`, `test_superuser_password_fallback_works_even_when_totp_secret_unset`, `test_non_superuser_ordinary_django_login_and_invalid_credentials_rejected`, `test_shared_rate_limit_blocks_repeated_totp_and_password_failures`) — 4/4 green |
| `FR-003` · `FR-004` · `US4/AC2` · `SC-002` | by test | `SettingsSessionLifecycleTests` (`test_session_expires_on_24h_inactivity_and_sets_browser_close_cookie`, `test_totp_secret_rotation_immediately_invalidates_totp_sessions`, `test_password_change_or_superuser_revocation_invalidates_password_sessions`) — 3/3 green |
| `FR-004` · `FR-008` · `US4/AC1` · `SC-001` | by test | `SettingsAuthTests.test_csrf_enforced_and_proxy_https_origin_accepted` + `SettingsSessionLifecycleTests.test_logout_requires_csrf_post_clears_owner_session_and_redirects` — 2/2 green |
| `FR-004` · `routing/R6` (disabled `/admin/`) | by test | `SettingsVisibilityAndAdminRemovalTests.test_unmatched_settings_paths_and_django_admin_return_custom_404` + retired `SoftDeleteAdminTests` coverage preserved in `SoftDeleteTests` — green (`404` HTML + JSON under `DEBUG=False`) |
| `FR-005` · `US2/AC1`–`AC5` · `SC-003` | by test | `SettingsDirectoryAndSecurityTests` (`test_general_overview_and_sidebar_order_render_cleanly`, `test_bible_translations_table_sorting_jakarta_dates_and_empty_state`, `test_hymn_books_table_active_counts_sorting_jakarta_dates_and_empty_state`) — 3/3 green |
| `FR-005` · `US2/AC6`–`AC7` · `SC-002` | by test | `TotpAndQrTests.test_qr_svg_round_trip_encodes_valid_iso18004_matrix` + `SettingsDirectoryAndSecurityTests.test_security_page_and_on_demand_totp_qr_popup_endpoint` — 2/2 green |
| `FR-006` · `SC-003` | by test | `BibleVersionMetadataMigrationTests` (1 green), `BookCreatedAtMigrationTests` (1 green), `BookContractTests.test_book_serializer_excludes_created_at_metadata` (green) — 3/3 green |
| `FR-007` · `US1/AC4` · `US3/AC1`–`AC3` · `SC-004` · `SC-005` | by test | `SettingsVisibilityAndAdminRemovalTests` (`test_settings_never_exposed_in_public_ui_robots_or_sitemap`, `test_every_settings_and_qr_response_carries_nostore_and_noindex`) + `SettingsAuthTests.test_settings_remains_accessible_under_maintenance_mode` — 3/3 green |
| `FR-009` · `US5/AC1` · `US5/AC5` · `SC-007` | by test | `ActivityLogModelAndIpExtractionTests` (2 green) + `ActivityLogsWebAndApiCaptureTests` (5 green: all 14 web views, all 5 DRF ViewSets + `.reorder`, 400/403/409/rollback/no-op guards, deleted snapshots) — 7/7 green |
| `FR-010` · `US5/AC2`–`AC4` · `SC-007` · `UI/UX` | by test | `ActivityLogsViewAndFiltersTests` (4 green: 2 `app_settings_activitylog` queries, zero `DISTINCT`, current-page IP list, OR/AND filters, malformed `?ip=`/`?page=` safety, top+bottom pagination, empty/filtered-empty states) + `AppSettingsE2ETests.test_activity_logs_in_header_multiselect_filters_pagination_and_mobile_drawer` (`MAN-01`) |
| `SC-006` · `FR-006` · `FR-007` (`INSP-01`) | checked by inspection | `manage.py check` (0 issues), `makemigrations --check --dry-run` (No changes detected), and combined slice + regression suite (`118/118` green covering `app_settings`, `bible`, `songs.tests`, `ErrorPageTests`, `MaintenanceModeTests`, `PublicEndpointTests`, `RetiredWebRouteTests`, `api.tatib.tests`, `web.reading`); pre-existing `MergeDuplicateSongbooksMigrationTests` verified failing identically on unmodified `develop` (`tatib_tataibadah` missing `version`) |
| `UI/UX` · `FR-002` · `FR-004` (`INSP-02`) | checked by inspection | Shipped `.settings-*` styles in `components.css` (scoped under `body.settings-body`, zero `[data-preview-chrome]`), `app-settings.js`, and `app_settings/templates/app_settings/*.html` verified aligned with `preview/index.html`; `signin.html` has zero `superuser`/`django` terms; all templates carry `noindex, nofollow`; zero personal names across diff |
| `MAN-01` (Real phone scan & Docker Chromium E2E) | manual | Pending owner/CI execution in Chromium container & physical authenticator device (graceful host E2E skip verified: `Ran 2 tests ... OK (skipped=2)`) |

### Findings by type

- **missing**: none.
- **partial**: none.
- **contradicts**: none.
- **unrequested**: none (`docs/ARCHITECTURE.md` update tracked in `T030`).

### Outcome

**Converged** (pass 1 of 3). All 37 non-browser slice tests pass locally, both Playwright E2E tests are discovered and cleanly gated for Docker/CI execution, `INSP-01` and `INSP-02` pass, and `MAN-01` documents the physical authenticator + Chromium check; Fold proceeds.
