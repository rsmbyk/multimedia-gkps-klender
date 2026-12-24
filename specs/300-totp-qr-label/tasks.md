# Tasks: Clean single-label TOTP provisioning URI without account suffix

**Spec**: `specs/300-totp-qr-label/spec.md`
**Plan**: `specs/300-totp-qr-label/plan.md`
**Verification split**: 11 test · 1 inspection · 0 manual

## Phase 1 — Setup

- [X] T001 Verify the baseline test lane runs in the slice worktree (`py -3.11 manage.py test multimedia.app_settings` with `DJANGO_DEVELOPMENT_MODE=True` and `DJANGO_SECRET_KEY` set)

## Phase 2 — US1 (P1) 🎯 MVP

**Goal**: Make `POST /settings/security/totp-qr/` and default `manage.py generate_settings_totp` emit a clean single-label URI (`otpauth://totp/Multimedia%20GKPS%20Klender?secret=<CANONICAL>&algorithm=SHA1&digits=6&period=30`) with no `:settings` suffix and no `&issuer=` parameter.
**Independent test**: Decode the QR SVG returned by `POST /settings/security/totp-qr/` and inspect `manage.py generate_settings_totp` default stdout; confirm exact payload without `:settings` or `&issuer=`.

- [X] T002 [US1] Write failing unit & endpoint tests in `multimedia/app_settings/tests.py` (`TotpAndQrTests.test_build_otpauth_uri_default_uses_single_label_without_suffix_or_issuer_param`, strengthen `test_totp_generate_secret_and_management_command_output` default stdout assertions, strengthen `SettingsDirectoryAndSecurityTests.test_security_page_and_on_demand_totp_qr_popup_endpoint` decoded URI assertions, and update `test_qr_svg_round_trip_across_versions_1_to_10` so V7 tests the 116-byte default URI and V9 tests the 160-byte `account='settings'` URI) — run `py -3.11 manage.py test multimedia.app_settings.tests.TotpAndQrTests multimedia.app_settings.tests.SettingsDirectoryAndSecurityTests` to confirm red-first failure before editing production code (`FR-001`, `FR-003`, `FR-004`, `US1/AC1`, `US1/AC2`)
- [X] T003 [US1] Update `multimedia/app_settings/totp.py` (`DEFAULT_ACCOUNT = ''`, omit `:` and `&issuer=` when account is empty) and clarify `--label` help text in `multimedia/app_settings/management/commands/generate_settings_totp.py` (`FR-001`, `FR-003`)
- [X] T004 [US1] Run `py -3.11 manage.py test multimedia.app_settings` and verify all US1 default-label unit, CLI, endpoint, and Version 7/9 QR round-trip tests pass green (`FR-001`, `FR-003`, `FR-004`, `US1/AC1`, `US1/AC2`, `SC-003`)

## Phase 3 — US2 (P2)

**Goal**: Keep explicit `issuer`+`account` and single-sided label overrides working cleanly with safe percent-encoding while rejecting empty/blank labels with `ValueError`.
**Independent test**: Exercise `totp.build_otpauth_uri()` and `manage.py generate_settings_totp --label owner --issuer ...` across explicit two-part, single-part, reserved-character (`:`, `/`), and empty/whitespace/`None` inputs.

- [X] T005 [US2] Write failing unit tests in `multimedia/app_settings/tests.py::TotpAndQrTests` (`test_build_otpauth_uri_handles_overrides_escaping_and_empty_labels` plus explicit `--label` / `--issuer` flag check in `test_totp_generate_secret_and_management_command_output`) covering `account`-only (blank `issuer`), whitespace trimming, reserved characters `:` and `/` percent-encoded with `safe=''`, explicit two-part `issuer`+`account`, and `ValueError` when both are empty/whitespace/`None` — confirm red failures before extending `build_otpauth_uri()` (`FR-002`, `US2/AC1`, `US2/AC2`, `US2/AC3`, `SC-002`)
- [X] T006 [US2] Complete `build_otpauth_uri()` in `multimedia/app_settings/totp.py` with whitespace stripping, `quote(..., safe='')`, single-sided `issuer`-or-`account` handling without `&issuer=`, two-part `Issuer:Account` + `&issuer=Issuer`, and both-empty `ValueError` validation — run `py -3.11 manage.py test multimedia.app_settings.tests.TotpAndQrTests` and verify green (`FR-002`, `FR-004`, `US2/AC1`, `US2/AC2`, `US2/AC3`, `SC-002`)

## Phase 4 — Polish & Delivery

- [X] T007 Run independent `jsQR` inspection (`INSP-01`) over rendered SVGs for the default 116-byte `otpauth://` URI (Version 7) and Versions 1–10, confirming 10/10 exact payload decodes and zero `:settings` or `&issuer=` in the default URI (`SC-001`)
- [X] T008 Run full `py -3.11 manage.py test multimedia.app_settings`, `py -3.11 manage.py check`, and `py -3.11 manage.py makemigrations --check --dry-run` (`SC-003`)
- [X] T009 Run Converge (`specs/300-totp-qr-label/converge.md`) comparing shipped code against every row of Plan's traceability table
- [X] T010 Run Fold & delivery bookkeeping: move `ITEM-322` to `In progress` during Implement, clarify the single-label default `otpauth://` URI under `docs/spec/app-settings.md` (`R2`), write `specs/300-totp-qr-label/fold.md`, and create ONE local green Fold commit (`Refs #757`, no UTF-8 BOM, holding push until owner's word; apply `1.48.2` `VERSION` bump + `CHANGELOG.md` `### Fixed` line pre-merge per `VER-04` / `C-SDD-VER`)

## Phase 5 — Convergence

<!-- written by Converge only; absent until it runs -->
