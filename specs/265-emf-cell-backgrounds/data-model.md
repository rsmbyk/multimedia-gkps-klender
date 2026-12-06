# Data Model: a converted deck keeps the fills its pictures paint

**Spec**: `specs/265-emf-cell-backgrounds/spec.md`

## Entities

### `DeckInput` — the temp copy inside `slide_pdf`

| Field | Type | Constraints | From |
| --- | --- | --- | --- |
| `input_path` | path | `PK\x03\x04` magic → `.pptx`, else `.ppt`; chosen by signature, not extension | FR-001 |
| `source` | path | the operator's stored file — never written | US1-AC3 |
| `kind` | `pptx` \| `ppt` | derived once from the magic | FR-001 |
| `container` | zip central directory \| CFB | `.pptx`: local headers + central directory; `.ppt`: **OLE container** — directory, FAT and miniFAT chains (both required: non-contiguous sectors), see D004 | FR-001 |

**Relationships**: `DeckInput` 1—n `MediaPart` (per container).
**Validation**: an unrecognised container fails every part lookup → every part stays unchanged.
**State transitions**: `copied → patched (best effort) → converted` — the patch step may fail and
restore the pristine copy; the convert step always runs (FR-002).

### `MediaPart` — one embedded EMF

| Field | Type | Constraints | From |
| --- | --- | --- | --- |
| `location` | zip entry name / CFB stream + span | only `ppt/media/*.emf` (pptx) or `0xF01A` blips (ppt) | FR-001 |
| `payload` | bytes | the EMR byte stream | FR-001 |
| `budget` | int | compressed size available in place (recompression must fit, else unchanged) | FR-002 |
| `records` | EMR chain | parsed from offset 0: `nSize ≥ 8`, 4-aligned, ends exactly at `EMR_EOF` (14) | FR-001 |
| `decision` | `flipped` \| `unchanged` | one of exactly two outcomes — never a partial patch | FR-001 |

**Relationships**: `DeckInput` 1—n `MediaPart`; `MediaPart` 1—n `EMRRecord`.
**Validation**: qualification (below) decides `decision`; any parse error forces `unchanged`.
**State transitions**: `read → qualified → flipped | unchanged` — terminal; a part is written at
most once.

### `EMRRecord` — one record in the chain

| Field | Type | Constraints | From |
| --- | --- | --- | --- |
| `type` | u32 @+0 | `1` HEADER, `14` EOF, `18` SETBKMODE, `24` SETTEXTCOLOR, `25` SETBKCOLOR, `33` SAVEDC, `34` RESTOREDC, `70` GDICOMMENT, `76` BITBLT, `83/84` EXTTEXTOUTA/W | FR-001 |
| `size` | u32 @+4 | ≥ 8, multiple of 4, no overrun past `nSize` | FR-001 |
| `value` | u32 @+8 | `SETBKMODE`: 1 OPAQUE, 2 TRANSPARENT (the byte the patch rewrites) | FR-001 |
| `bkcolor` | u32 @+8 | `SETBKCOLOR`: the background colour in force | FR-001 |
| `fOptions` | u32 @+52 | `EXTTEXTOUT*`: `ETO_OPAQUE = 0x02` — must be absent | FR-001 |
| `rcl` | i32×4 @+56 | `EXTTEXTOUT*`: must be `(0, 0, -1, -1)` | FR-001 |

**Relationships**: `EMRRecord` is a flat chain (no nesting); `SAVEDC`/`RESTOREDC` pair by a stack
the walk keeps, not by a field.
**Validation**: field offsets are wingdi.h's `EMR` + `EMRTEXT`, confirmed against the reported
deck's bytes (Phase 0).
**State transitions**: none — records are immutable reads; only `SETBKMODE` *values* are written,
and only after qualification.

### Qualification (the stateful contract)

The walk carries two pieces of state — the effective `SETBKMODE` (stacked by `SAVEDC`/`RESTOREDC`)
and the effective `SETBKCOLOR`. An EMF qualifies iff **all** hold:

1. the chain parses cleanly to `EMR_EOF` with no overrun (FR-001),
2. it carries ≥ 1 `EXTTEXTOUTA/W`,
3. every such text runs under effective bkmode TRANSPARENT with `fOptions` carrying no
   `ETO_OPAQUE` and `rcl = (0, 0, -1, -1)`,
4. one background colour is uniform across all of them.

Then each TRANSPARENT `SETBKMODE` value (u32 @+8) becomes OPAQUE — 4-byte writes at recorded
offsets only. Otherwise the payload is byte-identical. Measured on the reported deck: all four
EMFs qualify — 6 / 2 / 8 / 2 flips, 18 cells (Assumptions).

### `DerivedPDF` — the derivative the patch feeds

| Field | Type | Constraints | From |
| --- | --- | --- | --- |
| `path` | `derived-slides/<sha>-<key>.pdf` | disposable; rebuilt from the library's own bytes when the key changes; removed with the source (spec 166) | Key Entities |
| `key` | `sha256(converter_identity(version))[:16]` | changes iff the converter revision changes | FR-003 |

**Relationships**: `DeckInput` 1—1 `DerivedPDF` (produced by the convert step).
**Validation**: a changed key forces a fresh conversion instead of returning the stored PDF.
**State transitions**: `absent → built → stale (key changed) → rebuilt` — never mutated in place.

### `ConverterRevision` — the constant in the identity

| Field | Type | Constraints | From |
| --- | --- | --- | --- |
| `CONVERTER_REVISION` | str in `multimedia/local_media.py` | `'1'` → `'2'` with this behaviour; changes with the conversion input, nothing else | FR-003 |

**Relationships**: feeds `DerivedPDF.key` for every deck — including decks without EMF parts.
**Validation**: unchanged converter → a deck converts once and shares that conversion between
concurrent requests (FR-003).
**State transitions**: bumped exactly once by this slice; later slices bump it only when the
conversion input changes.

## Invariants

- **I1** — The operator's stored deck bytes and SHA never change; the patch runs only on the
  temp copy (US1-AC3, spec 166 R3).
- **I2** — A part is either flipped under the contract or byte-identical; there is no third
  outcome and no partial patch (FR-001, FR-002).
- **I3** — Outside a patched part's own data span (plus, for a `.pptx`, the archive checksum
  fields that cover it) every byte of the container is unchanged (FR-001).
- **I4** — Conversion input is never silently skipped *for the reported defect*: the four deck
  EMFs qualify, so their pages gain fills (US1).
- **I5** — Any parse failure, budget overflow, or unrecognised structure leaves the input
  byte-identical and the conversion proceeds (FR-002).
- **I6** — `CONVERTER_REVISION` changes whenever the conversion input changes, so derivatives
  regenerate once (FR-003).

## Not modelled

- **EMF+ `GDICOMMENT` payloads** — read only to count/provenance; the patch never writes them
  (LibreOffice ignores EMF+ — that is the defect, D002).
- **The reported deck and its bytes** — D008: never in the repo; measurements live in this
  pack's prose only.
- **Text content, glyphs, layout** — the patch touches no string or geometry byte; only
  `SETBKMODE` values and the container's checksum fields.
- **`.wmf` parts** — explicitly out of scope (own card).
