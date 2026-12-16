# Analysis: Clean single-label TOTP provisioning URI without account suffix

**Date**: 2026-12-16
**Spec**: `specs/300-totp-qr-label/spec.md` (`sha256:3c76214522ca1e0e60085c0ac244d5b4482be421c50272739a482c1aeb7ca83a`)
**Plan**: `specs/300-totp-qr-label/plan.md` (`sha256:02a98cf710a67099a58d4567f42561c50e53ac7e04b0f97e0c2f2912073bab87`)
**Tasks**: `specs/300-totp-qr-label/tasks.md` (`sha256:add88c7db3c35f4f832e027732656a3b278fff5a3f6a24a5e236f221e97a46a8`)

## Findings

| ID | Severity | Kind | Artifact | Finding | Disposition |
| --- | --- | --- | --- | --- | --- |
| — | — | — | — | None — zero constitution, ambiguity, contradiction, or coverage findings across `spec.md`, `plan.md`, `research.md`, `data-model.md`, `contracts/README.md`, `quickstart.md`, and `tasks.md`. | — |

## Coverage

| Requirement | In plan | In tasks | Accounts for |
| --- | --- | --- | --- |
| `FR-001` | ✅ | ✅ | `T002`, `T003`, `T004` (`DEFAULT_ISSUER = 'Multimedia GKPS Klender'`, `DEFAULT_ACCOUNT = ''`) |
| `FR-002` | ✅ | ✅ | `T005`, `T006` (`strip()`, `quote(..., safe='')`, single-label without `:`/`&issuer=`, two-part emission, empty `ValueError`) |
| `FR-003` | ✅ | ✅ | `T002`, `T003`, `T004` (`generate_settings_totp` defaults + `--issuer`/`--label` flags, unchanged `POST /settings/security/totp-qr/` contract) |
| `FR-004` | ✅ | ✅ | `T002`, `T004`, `T006` (default/override/rejection tests + Version 7 116-byte default & Version 9 160-byte explicit-account QR round-trips) |
| `US1/AC1` | ✅ | ✅ | `T002`, `T004` (endpoint `POST /settings/security/totp-qr/` SVG decode yields single-label suffix-free URI) |
| `US1/AC2` | ✅ | ✅ | `T002`, `T004` (`manage.py generate_settings_totp` default stdout `Provisioning URI:` without `:settings` or `&issuer=`) |
| `US2/AC1` | ✅ | ✅ | `T005`, `T006` (explicit non-empty `issuer` + `account` and CLI `--label` / `--issuer` flags emit `<issuer>:<account>` + `&issuer=`) |
| `US2/AC2` | ✅ | ✅ | `T005`, `T006` (`issuer`-only and `account`-only emit colonless path label without `&issuer=`) |
| `US2/AC3` | ✅ | ✅ | `T005`, `T006` (both empty / whitespace / `None` raise `ValueError`) |
| `SC-001` | ✅ | ✅ | `T007` (independent `jsQR` decode `INSP-01` across Version 7 default URI & Versions 1–10) |
| `SC-002` | ✅ | ✅ | `T005`, `T006` (all label combinations, reserved character escaping, empty-label `ValueError`, Versions 1–10 round-trips) |
| `SC-003` | ✅ | ✅ | `T004`, `T008` (full `multimedia.app_settings` suite + `manage.py check` + `makemigrations --check --dry-run`) |

**Coverage**: 100% (12/12) · **CRITICAL**: 0 · **HIGH/MED/LOW**: 0

## Applied mechanically

- None.

## Escalated

- None.

## History

- **2026-12-16 (Pass 1)** — Read `spec.md`, `plan.md`, `tasks.md` (and `research.md`, `data-model.md`, `contracts/README.md`, `quickstart.md`, `checklists/requirements.md`); 100% traceability coverage (12/12), 0 CRITICAL, 0 findings; Gate 2 ready.
