# Analysis: Hidden authenticated app settings page

**Spec**: `specs/298-app-settings/spec.md`
**Plan**: `specs/298-app-settings/plan.md`
**Tasks**: `specs/298-app-settings/tasks.md`
**Date**: 2026-12-15 (run 1 of 1)

## Artifacts read (SHA-256)

| Artifact | SHA-256 |
| --- | --- |
| `spec.md` | `e4c75523de6705de8c98cb078ac0668b727f049ac16d564b54c60e6a04c3504d` |
| `plan.md` | `0bc0098aa010c70a2e0ebfcfa72853c7254d203450ddabef67b2b5a54a72dd77` |
| `research.md` | `231c491bc48b1a8b119ee200d5f778afc57f29f5801a9388814b5a2af1bab5fd` |
| `data-model.md` | `c520a73225cc479cf8a50c5e09c5824a0059421013d2d4066c914129ff51e506` |
| `quickstart.md` | `202b164e96f91df85c182f51e897b6da8ac5ec76ef6e6355f6382c2e282b2d34` |
| `tasks.md` | `9c786066d13be458c64645f9f05fa273870d1bb542a234a47880652d1e52d468` |
| `contracts/endpoints.md` | `db3b1016a0950630ff3604ad4d6c8ee34051be3dd236109b8772fa0d8a1f522b` |
| `checklists/requirements.md` | `6294731bc90810a8136b75c445a5f338b74b371a80df75d7d9b1742339b92bc2` |

## Findings

| ID | Severity | Kind | Artifact | Finding | Disposition |
| --- | --- | --- | --- | --- | --- |
| A1 | LOW (environment) | toolchain | `quickstart.md`, `tasks.md` | Host Windows `py -3.11` runs Django/DRF unit, migration, and integration tests (`manage.py check` + 29 baseline web tests green), whereas `playwright` is absent on the host Windows Python environment (installed via `requirements-dev.txt` in Docker/CI). New Playwright E2E tests (`T029`) skip gracefully with `@unittest.skipUnless(HAS_PLAYWRIGHT, ...)` locally and require Docker/CI (`MAN-01`) to execute Chromium assertions. | Accepted boundary documented in `research.md` D008, `plan.md` (`MAN-01`), and `quickstart.md` |
| A2 | LOW (baseline) | test-baseline | `multimedia/api/songs/tests.py`, `multimedia/songs/tests.py` | Unmodified `develop` has two pre-existing local test conditions: (1) `SongApiSoftDeleteTests` line 35 fails on pre-existing `'version'` field in `/api/songs/books` (`ITEM-217`); (2) `SoftDeleteAdminTests` errors without collected `_static/` and calls `reverse('admin:...')` on `/admin/` (retired into `SoftDeleteTests` in `T018` because this slice disables `/admin/`). | Documented in `research.md` D001 & D008; `T006` excludes `'created_at'` from `BookSerializer` so zero new API regressions are introduced; `T018` preserves model-level soft-delete coverage (`TDD-07`) |
| A3 | info | checklist | `checklists/requirements.md` | Pre-Gate-1 `CHK003` and `CHK008` retain early wording (`FR-001`–`FR-008`, configurable settings), while Gate 1 revisions (`FR-009`–`FR-010`, `SC-007`, clean `General` overview, `Asia/Jakarta` `YYYY-MM-DD HH:MM`, current-page `IP address` filter, superuser fallback, `/admin/` removal) are captured in appended `CHK009`–`CHK016` per `SDD-15` (append-only checklist). | Left `CHK001`–`CHK008` untouched per `SDD-15`; reviewer verifies full current scope across `CHK001`–`CHK016` |
| A4 | info | operations | `spec.md`, `data-model.md` | `ActivityLog` has no automated retention cap/purge in this slice (each page query is fixed at `COUNT(*)` + `LIMIT 50` with current-page IP filtering, though open crowd editing without login could grow the table over time). | Accepted per Gate 1 approval; future retention policy remains out-of-slice and cleanly addable |

## Coverage

| Requirement | In plan | In tasks | Accounts for |
| --- | --- | --- | --- |
| FR-001 | ✅ | ✅ | Fixed unlinked `/settings/` route, auth gating, unmatched 404 (`T012`, `T015`, `T016`, `T017`, `T018`) |
| FR-002 | ✅ | ✅ | Minimal rate-limited sign-in page, TOTP default + `Sign in with password` toggle, zero `superuser`/`Django` text, sub-page redirects & write rejections (`T015`, `T016`, `T029`, `INSP-02`) |
| FR-003 | ✅ | ✅ | RFC 6238 TOTP (`APP_SETTINGS_TOTP_SECRET`), `generate_settings_totp` CLI, `is_superuser` fallback even when TOTP unset, credential-fingerprint session binding, browser-close + 24h expiry, replay blocking, shared rate limit (`T009`, `T010`, `T013`–`T016`, `T019`, `T020`) |
| FR-004 | ✅ | ✅ | Custom design-language sidebar layout, disabled `/admin/` returning 404 (`routing/R6`), explicit sign-out (`T003`, `T004`, `T017`–`T020`, `T029`, `INSP-02`) |
| FR-005 | ✅ | ✅ | `/settings/general/`, `/settings/bible-translations/`, `/settings/hymn-books/` (active counts, `Asia/Jakarta` `YYYY-MM-DD HH:MM`, `NULLS FIRST`), `/settings/activity-logs/`, `/settings/security/` (3-row session card + modal `<dialog>` QR popup / hidden when unconfigured) (`T008`, `T009`, `T021`, `T022`, `T027`–`T029`, `MAN-01`) |
| FR-006 | ✅ | ✅ | `bible.Version` testament labels + `TB`/`SIM` backfill + nullable `created_at`, `songs.Book.created_at`, `BookSerializer` isolation, untouched `TESTAMENT_LABELS` & env flags (`T005`, `T006`, `INSP-01`) |
| FR-007 | ✅ | ✅ | `Cache-Control: no-store`, `X-Robots-Tag: noindex, nofollow`, `<meta name="robots">`, `MAINTENANCE_MODE` bypass, zero exposure in public templates / `/robots.txt` / `/sitemap.xml` (`T010`, `T015`–`T018`, `INSP-01`) |
| FR-008 | ✅ | ✅ | CSRF validation across `POST /settings/`, `POST /settings/logout/`, and `POST /settings/security/totp-qr/` under `deployment/R1` (`T010`, `T015`, `T016`, `T019`–`T022`) |
| FR-009 | ✅ | ✅ | Persistent atomic `ActivityLog` capture across all 14 web write endpoints and 5 DRF API ViewSets (+ `.reorder`) for `songbook`, `song`, `song_verse`, `service`, `service_entry`, `choice_option`, IP extraction, deleted snapshots, zero error/409/rollback/no-op logs (`T007`, `T011`, `T023`–`T026`) |
| FR-010 | ✅ | ✅ | `/settings/activity-logs/` table (`Time` in `Asia/Jakarta` `YYYY-MM-DD HH:MM`, `IP address`, `Object`, `Action`, `Target`), newest-first 50/page synced top & bottom pagination, current-page `IP address` options union active valid `?ip=` without `DISTINCT` scan, `OR`/`AND` filters, malformed query resilience, empty/filtered-empty states (`T008`, `T027`–`T029`) |
| SC-001 | ✅ | ✅ | Unauthenticated read/write/non-owner refusal (`T015`, `T016`, `T019`, `T020`) |
| SC-002 | ✅ | ✅ | TOTP + superuser password fallback, rotation invalidation, rate limit, replay block, on-demand QR (`T013`–`T016`, `T019`–`T022`) |
| SC-003 | ✅ | ✅ | Migrations, `TB`/`SIM` backfill, sorting, active hymn counts, empty states, public reading untouched (`T005`, `T006`, `T021`, `T022`, `INSP-01`) |
| SC-004 | ✅ | ✅ | Public HTML, `/robots.txt`, `/sitemap.xml`, `no-store`/`noindex` (`T017`, `T018`) |
| SC-005 | ✅ | ✅ | Accessible under `MAINTENANCE_MODE=True` (`T015`, `T016`) |
| SC-006 | ✅ | ✅ | Existing `routing/R1`–`R5`, `deployment/R1`, reading, legacy tatib API green (`T031`, `INSP-01`) |
| SC-007 | ✅ | ✅ | 6-object web/API capture, IP extraction, deleted snapshots, zero failed/no-op logs, filters, synced pagination (`T023`–`T029`) |

**Coverage**: 100% (10/10 FR · 7/7 SC · 5/5 US) · **CRITICAL**: 0 · **HIGH/MED/LOW**: 0 HIGH / 0 MED / 2 LOW / 2 info · **Checklist**: 16 items, 0 ticked (`CHK001`–`CHK016`, reviewer-owned) · **Tasks**: 32 unticked (`T001`–`T032`) · **Open `[NEEDS CLARIFICATION]` markers**: 0.

## Applied mechanically

- Verified baseline quickstart test count directly against `py -3.11 manage.py test` (corrected `19 tests` to observed `29 tests` in `quickstart.md` prior to hashing).
- Checked `ITEM-319` YAML frontmatter convention (`issue: 751` without `#` so YAML does not treat `#` as a comment) when setting `issue: 753` on `ITEM-320`.
- Reconciled exact 39-test / 2-inspection / 1-manual verification split identically across `plan.md`, `tasks.md`, and this analysis.

## Escalated

- None — zero `CRITICAL` findings and zero ambiguous intent conflicts.

## History

- 2026-12-15 run 1 — 0 CRITICAL, 0 HIGH, 2 LOW (`A1`–`A2`), 2 info (`A3`–`A4`); 100% traceability coverage (`10/10 FR · 7/7 SC · 5/5 US`). Gate 2 ready for owner review.
