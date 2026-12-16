# Feature Specification: Clean single-label TOTP provisioning URI without account suffix

**Slice**: `specs/300-totp-qr-label`
**Branch**: `fix/300-totp-qr-label`
**Created**: 2026-12-15
**Status**: Accepted
**Input**: Owner feedback after scanning the staging TOTP QR code: Google Authenticator displays `settings` after `Multimedia GKPS Klender`; display only `Multimedia GKPS Klender` without any suffix.

## User Scenarios & Testing

### US1 — Authenticator apps display only "Multimedia GKPS Klender" with no suffix (P1)

**Why this priority**: The settings console is a single-site owner console; appending `:settings` adds redundant clutter in authenticator apps while duplicating `&issuer=` would repeat the site name.
**Independent Test**: Call `POST /settings/security/totp-qr/` and `manage.py generate_settings_totp` with defaults, decode the QR SVG, and verify both emit `otpauth://totp/Multimedia%20GKPS%20Klender?secret=<CANONICAL>&algorithm=SHA1&digits=6&period=30` with no `:settings` and no `&issuer=`.

**Acceptance scenarios**

1. **Given** `APP_SETTINGS_TOTP_SECRET` is configured and the owner opens the QR dialog via `POST /settings/security/totp-qr/`, **When** the returned `192×192` SVG is decoded by an ISO/IEC 18004 reader, **Then** the payload equals `otpauth://totp/Multimedia%20GKPS%20Klender?secret=<CANONICAL>&algorithm=SHA1&digits=6&period=30` (single label, no `:settings` suffix, no `&issuer=` query parameter, valid ISO/IEC 18004 ECC-M Version 7 QR matrix).
2. **Given** an operator runs `manage.py generate_settings_totp` with no flags, **When** output is printed to stdout, **Then** `Provisioning URI:` equals `otpauth://totp/Multimedia%20GKPS%20Klender?secret=<GENERATED>&algorithm=SHA1&digits=6&period=30` and contains neither `:settings` nor `&issuer=`.

### US2 — Explicit account and issuer overrides stay supported and empty labels fail closed (P2)

**Why this priority**: Callers and operators passing explicit `--label` / `--issuer` arguments to `generate_settings_totp` or `build_otpauth_uri()` must retain standard `Issuer:Account` + `&issuer=Issuer` formatting, while blank labels must never produce an invalid `otpauth://totp/?secret=...` URI.
**Independent Test**: Call `totp.build_otpauth_uri()` and `manage.py generate_settings_totp` across explicit `issuer`+`account`, `account`-only (blank `issuer`), `issuer`-only (blank `account`), whitespace-only, and both-empty inputs.

**Acceptance scenarios**

1. **Given** both non-empty `issuer` and non-empty `account` (e.g. `issuer='GKPS Klender Service', account='owner'` or `manage.py generate_settings_totp --label owner`), **When** `build_otpauth_uri()` runs, **Then** it emits `otpauth://totp/<percent-encoded issuer>:<percent-encoded account>?secret=<CANONICAL>&issuer=<percent-encoded issuer>&algorithm=SHA1&digits=6&period=30`.
2. **Given** only one of `issuer` or `account` is non-empty (after stripping whitespace), **When** `build_otpauth_uri()` runs, **Then** it emits a single percent-encoded path label `otpauth://totp/<percent-encoded label>?secret=<CANONICAL>&algorithm=SHA1&digits=6&period=30` with no colon and no `&issuer=` parameter.
3. **Given** both `issuer` and `account` are empty or whitespace-only (or `None`), **When** `build_otpauth_uri()` runs, **Then** it raises `ValueError`.

### Edge Cases

- **When** `issuer` or `account` contains reserved URI characters (`:`, `/`, spaces), **Then** percent-encoding uses `safe=''` so colons or slashes inside a single label never get parsed as an `Issuer:Account` separator or extra path segment.
- **When** existing QR test coverage exercises QR Versions 1 through 10, **Then** the default 32-character secret URI (116 bytes) exercises Version 7 (`45×45` modules) while Version 9 (`53×53` modules) remains covered by a 160-byte explicit-account URI (`account='settings'`), preserving full Versions 1–10 ISO/IEC 18004 verification.
- **When** the TOTP secret itself is unchanged on an environment, **Then** existing authenticator entries continue producing identical 6-digit RFC 6238 codes without re-provisioning; re-scanning the new QR adds an entry labeled strictly `Multimedia GKPS Klender`.

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | `multimedia.app_settings.totp.DEFAULT_ISSUER` MUST remain `'Multimedia GKPS Klender'` and `DEFAULT_ACCOUNT` MUST be `''` so the default provisioning URI carries no account suffix. | `app-settings/R2` |
| FR-002 | `totp.build_otpauth_uri(secret, account=DEFAULT_ACCOUNT, issuer=DEFAULT_ISSUER)` MUST strip whitespace on `issuer` and `account`, percent-encode label components with `safe=''`, emit `otpauth://totp/<label>?secret=<canonical>&algorithm=SHA1&digits=6&period=30` (omitting `:` and `&issuer=`) when only one of `issuer` or `account` is non-empty, emit `otpauth://totp/<issuer>:<account>?secret=<canonical>&issuer=<issuer>&algorithm=SHA1&digits=6&period=30` when both are non-empty, and raise `ValueError` when both are empty. | `app-settings/R2` |
| FR-003 | `manage.py generate_settings_totp` MUST use `totp.DEFAULT_ISSUER` and `totp.DEFAULT_ACCOUNT` (`''`) by default while keeping `--issuer` and `--label` CLI flags backward compatible, and `POST /settings/security/totp-qr/` MUST continue delegating to `totp.build_otpauth_uri(secret)` with unchanged `192×192` SVG rendering, modal `<dialog>`, manual setup key, and `no-store` / `noindex, nofollow` headers. | `app-settings/R2` |
| FR-004 | Automated tests in `multimedia/app_settings/tests.py` MUST verify the default suffix-free URI across `build_otpauth_uri()`, `manage.py generate_settings_totp`, and `POST /settings/security/totp-qr/`, verify explicit two-part and single-part overrides plus both-empty `ValueError` rejection, and keep QR Versions 1–10 round-trip coverage intact (Version 7 for the 116-byte default URI, Version 9 for a 160-byte explicit-account URI). | `app-settings/R2` |

### Key Entities

- **TOTP Provisioning URI (`otpauth://totp/...`)** — Google Authenticator Key URI carrying a single path label (`Multimedia%20GKPS%20Klender`) when no account suffix is set, or `Issuer:Account` plus `&issuer=Issuer` when both issuer and account are provided, along with canonical Base32 `secret`, `algorithm=SHA1`, `digits=6`, and `period=30`.

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | Decoding the SVG from `POST /settings/security/totp-qr/` (and inspecting `manage.py generate_settings_totp` default stdout) yields exact `otpauth://totp/Multimedia%20GKPS%20Klender?secret=<CANONICAL>&algorithm=SHA1&digits=6&period=30` with no `:settings` and no `&issuer=`, confirmed by both the in-repo ISO/IEC 18004 verifier and independent `jsQR` decode. | Unit/endpoint test assertions in `multimedia/app_settings/tests.py` + `jsQR` verification check |
| SC-002 | All label variants (default single label, explicit `issuer`+`account`, `account`-only, reserved characters `:`/`/`, and both-empty `ValueError`) and all QR Versions 1–10 pass automated unit tests. | Automated unit test assertions in `multimedia/app_settings/tests.py` |
| SC-003 | Zero regressions in `multimedia.app_settings` (`py -3.11 manage.py test multimedia.app_settings` exits 0 with 0 failures/errors). | `py -3.11 manage.py test multimedia.app_settings` |

## UI/UX

`n/a — no web layout, sizing, colour, typography, copy, or dialog interaction changes; only the otpauth:// URI string encoded inside the existing 192×192 QR SVG and printed by manage.py generate_settings_totp changes.`

## Assumptions

- Omit the `&issuer=` query parameter when `account` is empty (rather than sending both `Multimedia%20GKPS%20Klender` in the path and `&issuer=Multimedia%20GKPS%20Klender`), because Google Authenticator treats a colonless path as the account name and displays duplicate text (`Multimedia GKPS Klender (Multimedia GKPS Klender)` or `Multimedia GKPS Klender: Multimedia GKPS Klender`) when `&issuer=` repeats the same string.
- Retain the `DEFAULT_ISSUER` and `DEFAULT_ACCOUNT` module constants and the `--issuer` / `--label` CLI flags so existing callers and tests keep working without breaking imports or CLI invocations.
- Changing the provisioning URI label does not change the TOTP secret or RFC 6238 code calculation; existing enrolled authenticator entries remain valid and do not require rotating `APP_SETTINGS_TOTP_SECRET`.
- SemVer bump is `patch` (declared formally at Plan) — refines the existing TOTP provisioning label in `app-settings/R2` without adding a new capability or breaking existing authentication.

## Clarifications

### Session 2026-12-15

- None required — owner request is unambiguous ("just Multimedia GKPS Klender without any suffix") and Google Authenticator Key URI rules for single-label entries are confirmed; zero `[NEEDS CLARIFICATION]` markers remain.
