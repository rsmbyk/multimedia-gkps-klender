# Implementation Plan: ISO/IEC 18004 format-bit placement for the TOTP setup QR code

**Spec**: `specs/299-totp-qr-format-bits/spec.md`
**Branch**: `fix/299-totp-qr-format-bits`
**Bump**: `patch` — fixes ISO/IEC 18004 format-bit ordering, split-copy coverage, and dark-module preservation in an existing capability (`app-settings/R2`) with no new capability or breaking change (`1.48.0` → `1.48.1`, applied immediately before merge per `VER-04` / `C-SDD-VER`).
**Preview**: `n/a — no visual layout, sizing, colour, typography, copy, or interaction changes; only the internal ISO/IEC 18004 format-information bits inside the existing 192×192 QR SVG change.`

## Technical Context

| Field | Value |
| --- | --- |
| Language / version | Python 3.12 (prod/Railway) / 3.11 (local Windows test runner), Django 4.0.1 |
| Primary dependencies | Zero new dependencies; pure-Python encoder (`multimedia/app_settings/qr.py`) using stdlib only; `jsQR` (Node) used only as an external verification cross-check |
| Storage | None — stateless in-memory QR matrix encoding; zero DB schema or migration changes |
| Testing | Django `SimpleTestCase` / `TestCase` (`py -3.11 manage.py test multimedia.app_settings` with `DJANGO_DEVELOPMENT_MODE=True`) + independent `jsQR` raster decode |
| Target platform | Linux container / Railway WSGI (`Dockerfile.cloudrun`) & local Windows/Docker dev |
| Project type | Server-rendered Django application (`multimedia.app_settings`) |
| Performance goals | Negligible (encoding one ≤57×57 Version ≤10 QR matrix on demand inside `POST /settings/security/totp-qr/`) |
| Constraints | Keep `POST /settings/security/totp-qr/` contract, `otpauth://` URI, manual setup key, `192×192` SVG dimensions, 4-module `#FFFFFF` quiet zone, and `no-store` / `noindex, nofollow` headers intact; zero third-party Python QR dependencies |
| Scale / scope | Two Python source files (`multimedia/app_settings/qr.py`, `multimedia/app_settings/tests.py`) plus `docs/spec/app-settings.md` at Fold |

## Constitution Check

No `CONSTITUTION.md` exists in this repository (`SDD-01`), so there are no constitution principles to satisfy. Repository conventions (`AGENTS.md`, `docs/PROCESS.md`: `sdd`, `tdd`, `git-flow`, `semver`, `kanban`) apply cleanly with zero violations.

Re-checked after Phase 1: pass — zero schema/model/API changes, pure-Python dependency-free encoder preserved, and all requirements trace cleanly to executable tests or `jsQR` inspection.

## Phase 0 — Research

See [`research.md`](research.md). **Unknowns remaining: 0.**

## Phase 1 — Design

- [`data-model.md`](data-model.md) — Format Information Bitstring layout, ISO/IEC 18004 Figure 25 coordinates, and dark-module invariants (`no DB models`).
- [`contracts/README.md`](contracts/README.md) — `none` (existing `POST /settings/security/totp-qr/` HTTP/JSON/SVG contract preserved).
- [`quickstart.md`](quickstart.md) — verified commands for running `multimedia.app_settings` tests, Django checks, and `jsQR` cross-verification.

## Traceability

| Requirement | Component / file | Verified by | Notes |
| --- | --- | --- | --- |
| `FR-001` | `multimedia/app_settings/qr.py` (`_apply_format_bits`) | `test` → `multimedia/app_settings/tests.py::TotpAndQrTests.test_qr_format_bits_match_iso18004_table_c1_for_all_masks` | Verifies MSB-first Figure 25 coordinates (`coords_tl` & `coords_split`) against ISO/IEC 18004 Table C.1 |
| `FR-002` | `multimedia/app_settings/qr.py` (`_apply_format_bits`) | `test` → `multimedia/app_settings/tests.py::TotpAndQrTests.test_qr_format_bits_preserve_dark_module_for_all_masks` | Verifies `(size - 8, 8)` remains dark (`True`) across all 8 masks including bit-7-zero masks `0, 1, 5, 7` |
| `FR-003` | `multimedia/app_settings/views.py`, `totp.py`, `qr.py` | `test` → `multimedia/app_settings/tests.py::SettingsDirectoryAndSecurityTests.test_security_page_and_on_demand_totp_qr_popup_endpoint` | Confirms endpoint JSON (`svg`, `manual_key`), `192×192` SVG, quiet zone, `otpauth://` URI, and `no-store`/`noindex` headers unchanged |
| `FR-004` | `multimedia/app_settings/tests.py` (`_decode_svg_qr`, `TotpAndQrTests`) | `test` → `multimedia/app_settings/tests.py::TotpAndQrTests.test_qr_svg_round_trip_across_versions_1_to_10` | Enforces both Fig. 25 copies MSB-first + Table C.1 BCH(15, 5) + dark module across Versions 1–10 and Masks 0–7 |
| `US1/AC1` | `multimedia/app_settings/views.py`, `qr.py` | `test` → `multimedia/app_settings/tests.py::TotpAndQrTests.test_qr_svg_round_trip_encodes_valid_iso18004_matrix` | Decodes SVG returned for canonical `otpauth://totp/...` URI and verifies ECC-M + dark module + payload |
| `US1/AC2` | `multimedia/app_settings/qr.py` | `test` → `multimedia/app_settings/tests.py::TotpAndQrTests.test_qr_capacity_limit_raises_value_error` | Covers V10 byte-mode capacity boundary & overflow `ValueError` alongside V1–V10 + 160-byte URI round-trips |
| `US2/AC1` | `multimedia/app_settings/tests.py` (`_decode_svg_qr`) | `test` → `multimedia/app_settings/tests.py::TotpAndQrTests.test_qr_svg_decoder_rejects_broken_format_or_dark_module` | Proves verifier rejects reversed bits, split-copy corruption, and cleared `(dim - 8, 8)` dark module |
| `US2/AC2` | `multimedia/app_settings/qr.py`, `tests.py` | `test` → `multimedia/app_settings/tests.py::TotpAndQrTests.test_qr_format_bits_match_iso18004_table_c1_for_all_masks` | Checks every coordinate in both Figure 25 strips against published Table C.1 bitstrings for masks `0..7` |
| `SC-001` | `multimedia/app_settings/qr.py` | `inspection` — run independent `jsQR` over rendered SVGs for V1–V10 and the default `otpauth://` URI | Requires 10/10 exact payload matches (`INSP-01`) |
| `SC-002` | `multimedia/app_settings/qr.py`, `tests.py` | `test` → `multimedia/app_settings/tests.py::TotpAndQrTests.test_qr_format_bits_match_iso18004_table_c1_for_all_masks` | Confirms Table C.1 bitstrings match verbatim & `(size - 8, 8)` is dark for 8/8 mask patterns |
| `SC-003` | `multimedia/app_settings` | `test` → `py -3.11 manage.py test multimedia.app_settings` | Full `app_settings` suite (`0` failures/errors) plus `manage.py check` and `makemigrations --check --dry-run` |

**Verification split**: 10 test · 1 inspection · 0 manual

## Complexity Tracking

| Violation | Why needed | Simpler alternative rejected because |
| --- | --- | --- |
| (none) | — | — |

## Project Structure

### Documentation

```text
specs/299-totp-qr-format-bits/
  spec.md  plan.md  research.md  data-model.md  quickstart.md  tasks.md
  analysis.md  converge.md  fold.md
  contracts/README.md
  checklists/requirements.md
```

### Source

```text
multimedia/app_settings/
  qr.py          # Fix _apply_format_bits() to ISO/IEC 18004 Figure 25 MSB-first layout
  tests.py       # Fix _decode_svg_qr() & add mask/version/negative QR placement tests
docs/spec/
  app-settings.md  # Clarify ISO/IEC 18004 Figure 25 / Table C.1 QR conformance under R2 at Fold
```

### Structure Decision

Confine runtime changes strictly to `multimedia/app_settings/qr.py` (`_apply_format_bits`) and test changes to `multimedia/app_settings/tests.py`, leaving endpoints, TOTP helpers, templates, CSS, and migrations untouched.
