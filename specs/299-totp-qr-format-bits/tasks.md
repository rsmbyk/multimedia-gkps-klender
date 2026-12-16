# Tasks: ISO/IEC 18004 format-bit placement for the TOTP setup QR code

**Spec**: `specs/299-totp-qr-format-bits/spec.md`
**Plan**: `specs/299-totp-qr-format-bits/plan.md`
**Verification split**: 10 test · 1 inspection · 0 manual

## Phase 1 — Setup

- [X] T001 Verify the baseline test lane runs in the slice worktree (`py -3.11 manage.py test multimedia.app_settings` with `DJANGO_DEVELOPMENT_MODE=True` and `DJANGO_SECRET_KEY` set)

## Phase 2 — Foundational

- [X] T002 Fix `_decode_svg_qr()` in `multimedia/app_settings/tests.py` to decode BOTH ISO/IEC 18004 Figure 25 format locations MSB-first (`coords_tl` and `coords_split`), assert both match the same ISO/IEC 18004 Table C.1 BCH(15, 5) codeword, and assert `(dim - 8, 8)` is dark — run `py -3.11 manage.py test multimedia.app_settings.tests.TotpAndQrTests` to observe red-first failure against current `qr.py` (`US2/AC1`, `FR-004`)

## Phase 3 — US1 (P1) 🎯 MVP

**Goal**: Produce ISO/IEC 18004 Figure 25 / Table C.1 compliant QR matrices so authenticator apps scan the TOTP QR code reliably while keeping endpoints, URIs, and SVG styling unchanged.
**Independent test**: Generate the SVG from `POST /settings/security/totp-qr/` (and `render_qr_svg(totp.build_otpauth_uri(...))`) and verify compliant ISO/IEC 18004 decoding + exact payload recovery.

- [X] T003 [US1] Write failing unit tests in `multimedia/app_settings/tests.py::TotpAndQrTests` (`test_qr_format_bits_match_iso18004_table_c1_for_all_masks`, `test_qr_format_bits_preserve_dark_module_for_all_masks`, `test_qr_svg_round_trip_across_versions_1_to_10`, `test_qr_capacity_limit_raises_value_error`) covering all 8 masks (`0..7`), dark-module preservation on bit-7-zero masks (`0, 1, 5, 7`), Versions 1–10 + 160-byte `otpauth://` URI, and V10 overflow (`FR-001`, `FR-002`, `US1/AC1`, `US1/AC2`, `SC-002`) — run tests to confirm red failures before editing production code
- [X] T004 [US1] Fix `_apply_format_bits()` in `multimedia/app_settings/qr.py` to place the 15-bit masked BCH(15, 5) format word MSB-first into both explicit ISO/IEC 18004 Figure 25 coordinate tuples (`coords_tl` and `coords_split`) without touching `(size - 8, 8)` (`FR-001`, `FR-002`, `FR-003`)
- [X] T005 [US1] Run `py -3.11 manage.py test multimedia.app_settings` and verify all US1 tests, existing `test_qr_svg_round_trip_encodes_valid_iso18004_matrix`, and `test_security_page_and_on_demand_totp_qr_popup_endpoint` / header tests pass green (`FR-003`, `US1/AC1`, `US1/AC2`, `SC-002`, `SC-003`)

## Phase 4 — US2 (P2)

**Goal**: Ensure the automated test decoder rejects format-bit reversals, split-copy mismatches, and overwritten dark modules across versions and masks.
**Independent test**: Pass deliberately malformed SVG matrices into `_decode_svg_qr()` and verify each defect raises `AssertionError`.

- [X] T006 [US2] Write negative unit test `test_qr_svg_decoder_rejects_broken_format_or_dark_module` in `multimedia/app_settings/tests.py::TotpAndQrTests` asserting `_decode_svg_qr()` rejects bit-reversed format strips, split-copy corruption, and a white module at `(dim - 8, 8)` (`US2/AC1`, `US2/AC2`, `FR-004`) — run and verify green

## Phase 5 — Polish & Delivery

- [X] T007 Run `jsQR` inspection (`INSP-01`) over rendered SVGs for Versions 1–10 and the canonical `otpauth://` URI, confirming 10/10 exact payload decodes (`SC-001`)
- [X] T008 Run full `py -3.11 manage.py test multimedia.app_settings`, `py -3.11 manage.py check`, and `py -3.11 manage.py makemigrations --check --dry-run` (`SC-003`)
- [X] T009 Run Converge (`specs/299-totp-qr-format-bits/converge.md`) comparing shipped code against every row of Plan's traceability table
- [X] T010 Run Fold & delivery bookkeeping: move `ITEM-321` to `In progress` during Implement, clarify ISO/IEC 18004 Figure 25 / Table C.1 QR conformance in `docs/spec/app-settings.md` (`R2`), write `specs/299-totp-qr-format-bits/fold.md`, and stage the green Fold commit (holding `push` until the owner's word; apply `1.48.1` `VERSION` bump + `CHANGELOG.md` `### Fixed` line pre-merge per `VER-04` / `C-SDD-VER`)

## Phase 6 — Convergence

<!-- written by Converge only; absent until it runs -->
