# Implementation Plan: Clean single-label TOTP provisioning URI without account suffix

**Spec**: `specs/300-totp-qr-label/spec.md`
**Branch**: `fix/300-totp-qr-label`
**Bump**: `patch` — refines the default TOTP provisioning URI label in an existing capability (`app-settings/R2`) with no new capability or breaking change (`1.48.1` → `1.48.2`, applied immediately before merge per `VER-04` / `C-SDD-VER`).
**Preview**: `n/a — no web layout, sizing, colour, typography, copy, or dialog interaction changes; only the otpauth:// URI string encoded inside the existing 192×192 QR SVG and printed by manage.py generate_settings_totp changes.`

## Technical Context

| Field | Value |
| --- | --- |
| Language / version | Python 3.12 (prod/Railway) / 3.11 (local Windows test runner), Django 4.0.1 |
| Primary dependencies | Zero new dependencies; pure-Python TOTP & QR helpers (`multimedia/app_settings/{totp,qr}.py`) using stdlib only; `jsQR` (Node) used only as an external verification cross-check |
| Storage | None — stateless URI construction and QR matrix encoding; zero DB schema or migration changes |
| Testing | Django `SimpleTestCase` / `TestCase` (`py -3.11 manage.py test multimedia.app_settings` with `DJANGO_DEVELOPMENT_MODE=True`) + independent `jsQR` raster decode |
| Target platform | Linux container / Railway WSGI (`Dockerfile.cloudrun`) & local Windows/Docker dev |
| Project type | Server-rendered Django application (`multimedia.app_settings`) |
| Performance goals | Negligible (string formatting for one provisioning URI on `POST /settings/security/totp-qr/` or CLI invocation; default SVG drops from Version 9 to Version 7) |
| Constraints | Keep `POST /settings/security/totp-qr/` JSON/SVG/header contracts, `DEFAULT_ISSUER`/`DEFAULT_ACCOUNT` exports, `--issuer`/`--label` CLI flags, and `APP_SETTINGS_TOTP_SECRET` / RFC 6238 code calculation unchanged; preserve full Versions 1–10 QR test coverage |
| Scale / scope | Three Python files (`multimedia/app_settings/totp.py`, `multimedia/app_settings/management/commands/generate_settings_totp.py`, `multimedia/app_settings/tests.py`) plus `docs/spec/app-settings.md` at Fold |

## Constitution Check

No `CONSTITUTION.md` exists in this repository (`SDD-01`), so there are no constitution principles to satisfy. Repository conventions (`AGENTS.md`, `docs/PROCESS.md`: `sdd`, `tdd`, `git-flow`, `semver`, `kanban`) apply cleanly with zero violations.

Re-checked after Phase 1: pass — zero schema/model/API changes, pure-Python dependency-free helpers preserved, backward-compatible explicit overrides retained, and every requirement traces cleanly to executable tests or `jsQR` inspection.

## Phase 0 — Research

See [`research.md`](research.md). **Unknowns remaining: 0.**

## Phase 1 — Design

- [`data-model.md`](data-model.md) — TOTP Provisioning URI value fields, escaping rules, and validation invariants (`no DB models`).
- [`contracts/README.md`](contracts/README.md) — HTTP/SVG/URI/CLI contracts for single-label defaults and explicit overrides.
- [`quickstart.md`](quickstart.md) — verified commands for running `multimedia.app_settings` tests, Django checks, and `jsQR` cross-verification.

## Traceability

| Requirement | Component / file | Verified by | Notes |
| --- | --- | --- | --- |
| `FR-001` | `multimedia/app_settings/totp.py` (`DEFAULT_ISSUER`, `DEFAULT_ACCOUNT`) | `test` → `multimedia/app_settings/tests.py::TotpAndQrTests.test_build_otpauth_uri_default_uses_single_label_without_suffix_or_issuer_param` | Confirms `DEFAULT_ISSUER == 'Multimedia GKPS Klender'`, `DEFAULT_ACCOUNT == ''`, and exact default `otpauth://` URI |
| `FR-002` | `multimedia/app_settings/totp.py` (`build_otpauth_uri`) | `test` → `multimedia/app_settings/tests.py::TotpAndQrTests.test_build_otpauth_uri_handles_overrides_escaping_and_empty_labels` | Verifies `.strip()`, `quote(..., safe='')`, single-label emission without `:`/`&issuer=`, two-part emission, and empty-label `ValueError` |
| `FR-003` | `multimedia/app_settings/management/commands/generate_settings_totp.py`, `multimedia/app_settings/views.py` (`totp_qr_view`) | `test` → `multimedia/app_settings/tests.py::TotpAndQrTests.test_totp_generate_secret_and_management_command_output` | Verifies CLI defaults and `--issuer`/`--label` flags alongside `SettingsDirectoryAndSecurityTests.test_security_page_and_on_demand_totp_qr_popup_endpoint` (`192×192` SVG, modal, manual key, `no-store`/`noindex`) |
| `FR-004` | `multimedia/app_settings/tests.py` (`TotpAndQrTests`, `SettingsDirectoryAndSecurityTests`) | `test` → `multimedia/app_settings/tests.py::TotpAndQrTests.test_qr_svg_round_trip_across_versions_1_to_10` | Preserves V1–V10 QR coverage (V7 for 116-byte default URI, V9 for 160-byte `account='settings'` URI) alongside default/override/rejection tests |
| `US1/AC1` | `multimedia/app_settings/views.py`, `totp.py`, `qr.py` | `test` → `multimedia/app_settings/tests.py::SettingsDirectoryAndSecurityTests.test_security_page_and_on_demand_totp_qr_popup_endpoint` | Decodes returned SVG and asserts exact `otpauth://totp/Multimedia%20GKPS%20Klender?secret=...&algorithm=SHA1&digits=6&period=30` without `:settings` or `&issuer=` |
| `US1/AC2` | `multimedia/app_settings/management/commands/generate_settings_totp.py` | `test` → `multimedia/app_settings/tests.py::TotpAndQrTests.test_totp_generate_secret_and_management_command_output` | Runs `call_command('generate_settings_totp')` with no flags and verifies suffix-free `Provisioning URI:` without `:settings` or `&issuer=` |
| `US2/AC1` | `multimedia/app_settings/totp.py`, `generate_settings_totp.py` | `test` → `multimedia/app_settings/tests.py::TotpAndQrTests.test_build_otpauth_uri_handles_overrides_escaping_and_empty_labels` | Verifies explicit non-empty `issuer` and `account` emit `<issuer>:<account>` + `&issuer=<issuer>` (plus CLI `--label owner`) |
| `US2/AC2` | `multimedia/app_settings/totp.py` (`build_otpauth_uri`) | `test` → `multimedia/app_settings/tests.py::TotpAndQrTests.test_build_otpauth_uri_handles_overrides_escaping_and_empty_labels` | Verifies single non-empty `issuer`-only or `account`-only input emits colonless path without `&issuer=` |
| `US2/AC3` | `multimedia/app_settings/totp.py` (`build_otpauth_uri`) | `test` → `multimedia/app_settings/tests.py::TotpAndQrTests.test_build_otpauth_uri_handles_overrides_escaping_and_empty_labels` | Verifies empty, whitespace-only, and `None` values for both `issuer` and `account` raise `ValueError` |
| `SC-001` | `multimedia/app_settings/views.py`, `totp.py`, `qr.py`, `generate_settings_totp.py` | `inspection` — run independent `jsQR` over rendered SVGs for the default 116-byte `otpauth://` URI (Version 7) and Versions 1–10 | Requires 10/10 exact payload matches (`match=true`) with zero `:settings` or `&issuer=` in default URI (`INSP-01`) |
| `SC-002` | `multimedia/app_settings/totp.py`, `qr.py`, `tests.py` | `test` → `multimedia/app_settings/tests.py::TotpAndQrTests.test_build_otpauth_uri_handles_overrides_escaping_and_empty_labels` | Covers all label combinations, reserved character escaping (`safe=''`), empty-label `ValueError`, and V1–V10 SVG round-trips |
| `SC-003` | `multimedia/app_settings` | `test` → `py -3.11 manage.py test multimedia.app_settings` | Full `app_settings` suite (`0` failures/errors) plus `manage.py check` and `makemigrations --check --dry-run` |

**Verification split**: 11 test · 1 inspection · 0 manual

## Complexity Tracking

| Violation | Why needed | Simpler alternative rejected because |
| --- | --- | --- |
| (none) | — | — |

## Project Structure

### Documentation

```text
specs/300-totp-qr-label/
  spec.md  plan.md  research.md  data-model.md  quickstart.md  tasks.md
  analysis.md  converge.md  fold.md
  contracts/README.md
  checklists/requirements.md
```

### Source

```text
multimedia/app_settings/
  totp.py                                         # Set DEFAULT_ACCOUNT = '' and clean single/two-part URI formatting in build_otpauth_uri()
  management/commands/generate_settings_totp.py   # Update --label help text; keep defaults & overrides intact
  tests.py                                        # Verify default suffix-free URI, overrides, escaping, rejections, and V7/V9 QR round-trips
docs/spec/
  app-settings.md                                 # Document single-label default otpauth:// URI format under R2 at Fold
```

### Structure Decision

Confine runtime changes to `multimedia/app_settings/totp.py` and `--label` help copy in `generate_settings_totp.py`, and test updates to `multimedia/app_settings/tests.py`, leaving `qr.py`, `views.py`, templates, CSS, JS, and migrations untouched.
