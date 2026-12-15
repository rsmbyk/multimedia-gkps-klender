# Fold: Hidden authenticated app settings page

**Date**: 2026-12-15 · **Slice**: `specs/298-app-settings` · **Converge**: pass 1, Converged (0 gaps)

## Capabilities touched

| Capability file | Operation | Detail |
| --- | --- | --- |
| `docs/spec/app-settings.md` | `created` R1–R5 | New capability capturing hidden `/settings/` routing & secrecy (`R1`), dual TOTP/password auth & on-demand QR modal (`R2`), design-token shell & sign-out (`R3`), Bible translations & Hymn books directories (`R4`), and six-object ActivityLog capture & bounded multi-filter audit view (`R5`) |
| `docs/spec/routing.md` | `added` R6 | Appended R6 (Django built-in `/admin/` disabled); header `last folded` → `2026-12-15`, slice `298-app-settings` prepended to `slices`; existing `R1`–`R5` untouched |

Requirements: `app-settings` `0 → 5` (`R1`–`R5`); `routing` `5 → 6` (`R1`–`R6`, zero edits to `R1`–`R5`).

## Not folded — accepted gaps

- None (manual verification item `MAN-01` tracks real phone authenticator scan and full Docker Chromium Playwright run).

## Slice bookkeeping folded alongside

- `specs/README.md`: appended index row `298`.
- `CHANGELOG.md`: one `## [Unreleased]` `### Added` line (`VER-07`). `VERSION` remains `1.47.0` here — `bump: minor` declared in `plan.md` and `ITEM-320` applies alongside the release heading in the pre-merge delivery commit (`C-SDD-VER`).
- Card `ITEM-320` (`#753`): `bump: minor` recorded; status `in-progress` (`In review` / `Done` transitions ride the PR/merge delivery commits per `C-SDD-BOARD`).
- Docs: `docs/ARCHITECTURE.md` updated with `app_settings` role and disabled `/admin/` (`T030`).

## Idempotence

Re-running this fold changes nothing: `docs/spec/app-settings.md` carries `R1`–`R5` once, `docs/spec/routing.md` header already lists `298-app-settings` with `R6` appended once, and `specs/README.md` + `CHANGELOG.md` hold one entry for slice `298`.
