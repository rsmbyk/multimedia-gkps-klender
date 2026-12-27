---
id: ITEM-320
status: done
title: 'Hidden authenticated app settings page'
type: feat
priority: P1
effort: M
created: 2026-12-15
updated: 2026-12-15
spec: specs/298-app-settings
branch: feat/298-app-settings
pr: 754
issue: 753
closed_at: 2026-12-15
closed_reason: merged into develop via #754
bump: minor
release_version: 1.52.0
---

# ITEM-320: Hidden authenticated app settings page

## Summary

Add an unlinked, TOTP-authenticated `/settings/` multi-page console (with password fallback, empty `General` overview, read-only `Bible translations` and `Hymn books` directories backed by metadata migrations, `Activity logs` audit trail with timestamp and IP address, `Security` with modal QR popup, and disabled `/admin/`).

## Notes

- Owner request (2026-12-15): add admin/settings page(s) to set/configure app values, hidden and inaccessible to others, guarded by authentication; expanded to include read-only `Bible translations` and `Hymn books` directory menus plus an `Activity logs` audit menu.
- Slice `298` on `feat/298-app-settings`.
- Clarify & Gate 1 rulings (2026-12-15):
  - Fixed unlinked base URL `/settings/` (`/settings/general/`, `/settings/bible-translations/`, `/settings/hymn-books/`, `/settings/activity-logs/`, `/settings/security/`), omitted from public UI, `/sitemap.xml`, and `/robots.txt`.
  - Unauthenticated `GET /settings/` renders a minimal rate-limited sign-in page (`noindex, nofollow`, `Cache-Control: no-store`, zero mention of `superuser` or `Django`) defaulting to 6-digit RFC 6238 TOTP code with a `Sign in with password` toggle (`is_active and is_superuser`); unauthenticated sub-pages redirect to `/settings/`.
  - TOTP secret stays strictly in the `APP_SETTINGS_TOTP_SECRET` env var (never in DB), provisioned via a Django management command (`secret` + `otpauth://` QR URI). When unset, `/settings/security/` shows `TOTP status: Not configured` and hides `Show QR code`, while password sign-in still works.
  - Clicking `Show QR code` on `/settings/security/` opens a modal `<dialog>` popup fetching the SVG QR code and grouped `Manual setup key` on demand (`POST /settings/security/totp-qr/`), cleared from DOM on close.
  - `General` (`/settings/general/`) is a clean empty overview card; `Bible translations` (`/settings/bible-translations/`) displays `bible.Version` rows (`Name`, `Short code`, `Old Testament`, `New Testament`, `Added` in `Asia/Jakarta` `YYYY-MM-DD HH:MM`); `Hymn books` (`/settings/hymn-books/`) displays active hymn books (`is_hymn_book=True`, `is_deleted=False`) with `Name`, `Short name`, active `Songs`, active `Total verses`, and `Added` in `Asia/Jakarta` `YYYY-MM-DD HH:MM` (both sorted by added date ascending, undated first, with `id` ascending as tie-breaker); `Activity logs` (`/settings/activity-logs/`) displays a newest-first 50/page table (`Time` in `Asia/Jakarta` `YYYY-MM-DD HH:MM`, `IP address`, `Object`, `Action`, `Target`) with in-header `IP address` (distinct IPs on the current page unioned with active `?ip=` selections, avoiding full-table `DISTINCT`), `Object`, and `Action` multi-select checkbox filter dropdowns and synchronized top + bottom pagination bars.
  - Persistent create/edit/delete activity logging captures web editor and REST API mutations across six objects: songbooks (`songs.Book`), songs (`songs.Song`, plus `verse_reorder` as `Edited` on the parent song), song verses (`songs.Verse` create/edit/delete across web editors and REST API), services (`tatib.TataIbadah`), service entries (`tatib.ServiceEntry` with `parent_id is None` + legacy `TataIbadahItem`), and choice options (`tatib.ServiceEntry` with `parent_id is not None`), with UTC timestamp stored in DB (displayed in `Asia/Jakarta` as `YYYY-MM-DD HH:MM`), target snapshot, and reverse-proxy IP address (`X-Forwarded-For` leftmost valid IP falling back to `REMOTE_ADDR`), recording nothing on failed/409/no-op writes.
  - `bible.Version` gains `old_testament_label`, `new_testament_label`, and nullable `created_at` (backfilling `TB` and `SIM` testament labels; `created_at` `NULL` / `—` for pre-existing rows); `songs.Book` gains nullable `created_at` (`NULL` / `—` for pre-existing rows).
  - Custom design-language multi-page layout with a settings navigation sidebar; sessions expire on browser close, after 24 hours of inactivity, or immediately when the authenticating secret/password rotates.
  - Django's built-in `/admin/` route disabled completely (returns 404 everywhere).

## Acceptance sketch

- Given an unauthenticated visitor opens `/settings/`, then a minimal rate-limited sign-in page renders defaulting to TOTP with a `Sign in with password` toggle (`Cache-Control: no-store`, `X-Robots-Tag: noindex, nofollow`, no `superuser`/`Django` copy), while `/admin/` returns 404.
- Given the owner authenticates via a valid 6-digit TOTP code (matching `APP_SETTINGS_TOTP_SECRET`) or active `is_superuser` credentials (even if `APP_SETTINGS_TOTP_SECRET` is unset), then an `HttpOnly` credential-bound session opens and `/settings/general/`, `/settings/bible-translations/`, `/settings/hymn-books/`, `/settings/activity-logs/`, and `/settings/security/` work even when `MAINTENANCE_MODE` is enabled.
- Given `bible.Version` rows exist, when the owner opens `/settings/bible-translations/`, then each translation's name, short code, Old Testament label, New Testament label, and added timestamp (or `—`) display cleanly.
- Given active hymn books exist, when the owner opens `/settings/hymn-books/`, then each active hymn book's name, short name, active song count, active verse count, and added timestamp (or `—`) display cleanly without non-hymn songbooks or soft-deleted items.
- Given `APP_SETTINGS_TOTP_SECRET` is configured and the owner activates `Show QR code` on `/settings/security/`, then a modal `<dialog>` popup displays the SVG QR and manual setup key on demand without embedding the secret in initial HTML.
- Given users create, edit, or delete songbooks, songs, song verses, services, service entries, or choice options through web editors or REST API, when the owner opens `/settings/activity-logs/`, then each committed action appears newest first with `Asia/Jakarta` (`YYYY-MM-DD HH:MM`) timestamp, object, action, captured target label (even after deletion), and IP address, multi-select filterable from the `Object`, `Action`, and `IP address` (current-page IPs unioned with active selections) column headers (`OR` within each filter, `AND` across) with synchronized top and bottom 50/page pagination.
- Given public pages, `/robots.txt`, or `/sitemap.xml` are inspected, then `/settings/` is never linked or listed.

## Links

- Spec: [298](../../specs/298-app-settings/spec.md)
- Related items: ITEM-316 (custom error pages, spec 294), ITEM-319 (core public endpoints, spec 297)
