# Analysis: ISO/IEC 18004 format-bit placement for the TOTP setup QR code

**Date**: 2026-12-15
**Spec**: `specs/299-totp-qr-format-bits/spec.md` (`sha256:e98cd97c4a90e636c95a14ceec7c3f287b9f0454e741478cd54f3ae3ed858ff2`)
**Plan**: `specs/299-totp-qr-format-bits/plan.md` (`sha256:0b949dd3898bfbabd2db2b9b58b24102c25f0bb517ef51094daeb9c597edfceb`)
**Tasks**: `specs/299-totp-qr-format-bits/tasks.md` (`sha256:48b984e3afb2c0f385c0016c40d345ff3f42ab0579e2dbea66c6d3e3fb750a2c`)

## Findings

| ID | Severity | Kind | Artifact | Finding | Disposition |
| --- | --- | --- | --- | --- | --- |
| — | — | — | — | None — zero constitution, ambiguity, contradiction, or coverage findings across `spec.md`, `plan.md`, `research.md`, `data-model.md`, `contracts/README.md`, `quickstart.md`, and `tasks.md`. | — |

## Coverage

| Requirement | In plan | In tasks | Accounts for |
| --- | --- | --- | --- |
| `FR-001` | ✅ | ✅ | `T003`, `T004` (`_apply_format_bits` MSB-first ISO/IEC 18004 Fig. 25 placement) |
| `FR-002` | ✅ | ✅ | `T003`, `T004` (preserves fixed dark module `(size - 8, 8)` across masks `0..7`) |
| `FR-003` | ✅ | ✅ | `T004`, `T005` (`POST /settings/security/totp-qr/`, URI, manual key, `192×192` SVG, headers unchanged) |
| `FR-004` | ✅ | ✅ | `T002`, `T003`, `T006` (`_decode_svg_qr` checks both Fig. 25 strips, Table C.1, dark module, V1–V10) |
| `US1/AC1` | ✅ | ✅ | `T003`, `T005` (canonical `otpauth://` URI QR matrix & endpoint verification) |
| `US1/AC2` | ✅ | ✅ | `T003`, `T005` (Versions 1–10, Masks `0..7`, 160-byte URI, V10 overflow `ValueError`) |
| `US2/AC1` | ✅ | ✅ | `T002`, `T006` (SVG verifier checks both strips, BCH(15, 5), dark module, V7–V10 BCH(18, 6), RS) |
| `US2/AC2` | ✅ | ✅ | `T003`, `T006` (reference payload coordinates match Table C.1 across masks `0..7`) |
| `SC-001` | ✅ | ✅ | `T007` (independent `jsQR` inspection across Versions 1–10 + `otpauth://` URI) |
| `SC-002` | ✅ | ✅ | `T003`, `T005` (Table C.1 bitstrings & `(size - 8, 8)` dark module 8/8 masks) |
| `SC-003` | ✅ | ✅ | `T005`, `T008` (full `multimedia.app_settings` suite + `check` + `makemigrations --check`) |

**Coverage**: 100% (11/11) · **CRITICAL**: 0 · **HIGH/MED/LOW**: 0

## Applied mechanically

- None.

## Escalated

- None.

## History

- **2026-12-15 (Pass 1)** — Read `spec.md`, `plan.md`, `tasks.md` (and `research.md`, `data-model.md`, `contracts/README.md`, `quickstart.md`, `checklists/requirements.md`); 100% traceability coverage (11/11), 0 CRITICAL, 0 findings; Gate 2 ready.
