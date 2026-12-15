# Data Model: ISO/IEC 18004 format-bit placement for the TOTP setup QR code

**Spec**: `specs/299-totp-qr-format-bits/spec.md`

## Entities

### Format Information Bitstring (in-memory matrix artifact)

| Field | Type | Constraints | From |
| --- | --- | --- | --- |
| `ecc_bits` | 2-bit integer | Fixed to `0b00` (ISO/IEC 18004 ECC Level M) | FR-001 |
| `mask_id` | 3-bit integer | `0..7` (lowest penalty score across 8 candidate masks) | FR-001 |
| `masked_word` | 15-bit integer | BCH(15, 5) encoded `(ecc_bits << 3) \| mask_id` XOR `0x5412`; matches ISO/IEC 18004 Table C.1 | FR-001, FR-004 |
| `coords_tl` | tuple of 15 `(row, col)` pairs | Ordered MSB-first (`bit 14` → `bit 0`): `(8,0)..(8,5), (8,7), (8,8), (7,8), (5,8)..(0,8)` | FR-001 |
| `coords_split` | tuple of 15 `(row, col)` pairs | Ordered MSB-first (`bit 14` → `bit 0`): `(size-1,8)..(size-7,8), (8,size-8)..(8,size-1)` | FR-001 |
| `dark_module` | boolean cell at `(size - 8, 8)` | Always `True` (dark); disjoint from `coords_tl` and `coords_split` | FR-002 |

**Relationships**: Derived inside `encode_qr_matrix()` (`multimedia/app_settings/qr.py`) for each candidate mask `0..7` and serialized to `<svg>` via `render_qr_svg()` for `POST /settings/security/totp-qr/`.
**Validation**: `_bch_format_bits(0b00, mask_id)` outputs the exact 15-bit ISO/IEC 18004 Table C.1 codewords; every module in `coords_tl` and `coords_split` carries identical bits MSB-first; `(size - 8, 8)` remains dark (`True`).
**State transitions**: Stateless per-render encoding (`text -> matrix -> SVG string`).

## Invariants

- For every QR version `1..10` and every mask `0..7`, reading `coords_tl` MSB-first and reading `coords_split` MSB-first both yield the exact same 15-bit Table C.1 BCH(15, 5) codeword (`FR-001`).
- The fixed dark module at `(size - 8, 8)` is never overwritten during `_apply_format_bits()` and always stays `True` (`FR-002`).
- `render_qr_svg()` keeps `192×192` pixel dimensions, `#FFFFFF` 4-module quiet zone, `#111111` dark path fill, and all endpoint/URI contracts (`FR-003`).

## Not modelled

- **Database schema / Django models / migrations**: No models, columns, indexes, or migrations are added or modified; `APP_SETTINGS_TOTP_SECRET` stays environment-only (`app-settings/R2`).
