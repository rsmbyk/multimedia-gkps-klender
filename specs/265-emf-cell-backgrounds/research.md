# Research: a converted deck keeps the fills its pictures paint

**Spec**: `specs/265-emf-cell-backgrounds/spec.md`
**Unknowns remaining**: 0

## D001 — The patch runs on the temp copy inside `slide_pdf`, between the copy and the convert

- **Decision**: add one call in `multimedia/local_media.py::slide_pdf` after
  `shutil.copyfile(source, input_path)` (L524) and before `convert(input_path, output_path)`
  (L526), which patches `input_path` in place; if the patch step raises, the pristine copy is
  restored from `source` and the conversion proceeds on it.
- **Rationale**: the temporary directory is the only place both deck formats already arrive as
  bytes the library owns — the suffix is chosen by signature at L519 (`PK\x03\x04` → `.pptx`,
  else `.ppt`), so one call covers both formats, and the stored file plus its SHA never move
  (US1-AC3, spec 166's R3). The full-pipeline proof patched exactly this position on the real
  deck: white fill operators 103 → 1453, changed pages exactly {2, 11, 13, 14}, the other 13
  pixel-identical.
- **Alternatives considered**: patch at import — rejected, it rewrites the operator's stored
  bytes and SHA, contradicting US1-AC3 and spec 166's identity rules; patch inside
  `convert_slides` — rejected, FR-004 freezes the conversion command and its limits, and
  `convert_slides` is also the pure command builder the tests call directly; patch the derived
  PDF afterwards — rejected, compositing rectangles over rendered text is a different defect
  class and would lose text selection and search.
- **Provenance**: research (pipeline reading of `slide_pdf` L495–532 plus the full-pipeline
  patch experiment).

## D002 — Qualify an EMF with the stateful contract, then flip

- **Decision**: an EMF qualifies iff its record chain parses cleanly to EOF, it carries at
  least one `ExtTextOut`, every one of those runs under an effective background mode of
  TRANSPARENT with no `ETO_OPAQUE` and the rectangle `(0, 0, -1, -1)`, and one background
  colour is uniform across all of them; then every TRANSPARENT `SETBKMODE` value becomes
  OPAQUE — four-byte value writes only. Otherwise the file is byte-identical. (Owner decision,
  recorded in the spec's Clarifications.)
- **Rationale**: Phase 0 falsified the spec's original premise — every `EXTTEXTOUTW` in all
  four deck EMFs reads `fOptions = 0x0`. wingdi.h's `EMRTEXT` puts `fOptions` at record+52
  and `rcl` at record+56 (measured `(0, 0, -1, -1)` on every text); the `2` at record+24 is
  `iGraphicsMode` (GM_ADVANCED), which is why the proven patcher's `ETO_OPAQUE` test at +24
  passed vacuously. A stateful walk (`SETBKMODE`/`SETBKCOLOR` with a `SAVEDC`/`RESTOREDC`
  stack) therefore qualifies all four deck EMFs — 6, 2, 8 and 2 flips, 18 cells — and the
  flip is proven end to end: `image18` SVG export 0 → 25 white fills (one per text), the whole
  deck 103 → 1453 fill operators, changed set {2, 11, 13, 14}.
- **Alternatives considered**: always flip — rejected, no safety gate: a deck whose texts sit
  under OPAQUE for a reason would gain fills Windows does not paint; the original
  `ETO_OPAQUE`-gated flip — rejected, it never fires on these files (`fOptions = 0x0`
  everywhere), so the fix would be a no-op; patch the EMF+ `GDICOMMENT` payloads instead —
  rejected, LibreOffice ignores EMF+ (that is precisely why the fills are missing), so writing
  there changes nothing the converter reads.
- **Provenance**: owner decision (stateful contract, 2026-12-05, recorded in the spec's
  Clarifications) for the contract; research (Phase 0 record walks and the flip measurements)
  for the falsification and the proof.

## D003 — `.pptx`: an in-place zip span patch, CRC fields updated, nothing else

- **Decision**: for each `ppt/media/*.emf` entry: read the local header (flag, method,
  name/extra lengths, compressed size), decompress with raw deflate (`wbits=-15`), qualify and
  patch, recompress at levels 1..9 until the result fits the original compressed size, zero-pad
  to that size, write the span, and update the two CRC fields that cover it (local header at
  +14, central directory at +16). Entries with a data descriptor (flag bit 3) are left
  unchanged; if no level fits, the part is left unchanged (FR-002).
- **Rationale**: measured on the reported deck: all four EMFs are method 8, flag 6, no
  descriptor, and every level fit (image18: 1788 ≤ 1848 compressed). The patched file differs
  from the original in 28,474 bytes — all inside the four data spans and the eight CRC fields
  — with **0 bytes outside**; `zipfile.testzip()` passes; LibreOffice converts it and the
  page-by-page diff is exactly {2, 11, 13, 14}. FR-001's "every other byte unchanged" thus
  holds literally, checksum fields included in the stated exception.
- **Alternatives considered**: rewrite the whole zip (what the proven `patch_pptx.py` did,
  `writestr` per entry) — rejected, it re-frames every entry with the writer's own compressor
  settings, so byte-identity outside the EMF spans is not guaranteed; a STORED-only path —
  rejected as the sole strategy since the deck's EMFs are deflated (a stored EMF is handled by
  the same code as a same-length direct write).
- **Provenance**: research (in-place patch experiment: byte-diff outside spans = 0, CRC
  verification, LibreOffice conversion, page diff).

## D004 — `.ppt`: locate the EMF blips in the `Pictures` stream, recompress into the same space

- **Decision**: open the compound file (directory, then FAT and miniFAT chains — both are
  needed: the deck's `Pictures` stream is 2,592,175 bytes across 5,063 non-contiguous
  sectors), walk its flat OfficeArt records (`<HHI>` header: u16 verinst, u16 type, u32 length)
  and take the `0xF01A` (BlipEMF) bodies — 16-byte UID, a 34-byte header whose first field is
  the uncompressed size, then the zlib stream (signature-located after the UID). Decompress,
  qualify and patch, recompress at zlib levels into the same budget, zero-pad, write back
  through the chain. A blip whose payload is not zlib but starts with an EMR header is patched
  as raw same-length data; anything unrecognized is left unchanged (FR-002).
- **Rationale**: measured on LibreOffice's `.ppt` round-trip of the reported deck: 24 blips
  (20 PNG `0xF01E`, 4 EMF `0xF01A`), and all four zlib payloads decompress byte-exact to
  `image6/18/19/20` (44,472 / 10,300 / 140,744 / 5,920 bytes). The patched recompression fit
  image18's budget at level 6 (1,794 ≤ 1,796), and LibreOffice re-imports the result: page
  11's white fraction goes 0.028 → 0.063 at 60 dpi, with the unpatched file at 0.028.
- **Alternatives considered**: a raw scan for ` EMF` headers (the first attempt) — rejected,
  it misses compressed blips entirely, which is what made the deck look EMF-free;
  `olefile` — rejected, see D005; committing LibreOffice's exported `.ppt` as the fixture —
  rejected, it embeds the reported deck's bytes (D008), see D006.
- **Provenance**: research (compound-file walk, zlib blip experiments, LibreOffice round-trip
  conversion with a page measurement).

## D005 — Parsing is stdlib only; no new dependency

- **Decision**: `struct` for the EMR walk and the compound-file structures, `zipfile` and
  `zlib` for the archive, and a hand-rolled minimal compound-file reader (directory, FAT,
  miniFAT, stream chains — about a hundred lines) for `.ppt`. `requirements.txt` is not
  touched.
- **Rationale**: the whole Phase 0 toolchain and every experiment above ran on the standard
  library; the repo declares no binary-format dependency (`requirements.txt` has no olefile,
  Pillow or python-pptx), and the slice reads two well-specified structures. Fail-safe
  behaviour (FR-002) makes a partial reader safe by construction: anything it does not
  recognize leaves the part alone.
- **Alternatives considered**: `olefile` — rejected, a new runtime dependency on the hosting
  platform for one stream read when the walk is already proven; `python-pptx` — rejected, a
  new dependency that cannot write an archive back byte-faithfully (its save re-frames
  entries, which is exactly what D003 avoids); Pillow — irrelevant, it does not write EMF
  record streams.
- **Provenance**: research (`requirements.txt` inspection; the experiment code ran on
  stdlib).

## D006 — Fixtures are synthetic; the `.ppt` fixture is generated at test time

- **Decision**: tests build their own inputs. A test helper writes synthetic EMFs with
  `struct` — a qualifying one in the deck's field shape, plus failing variants (an
  `ETO_OPAQUE` text, mixed background colours, a non-empty rectangle, no text, truncated) —
  and assembles a minimal valid `.pptx` around one with `zipfile` in the test itself. The
  `.ppt` fixture is generated in-test by LibreOffice (`--convert-to ppt` from that
  `.pptx`), skipped when LibreOffice is absent — the pattern
  `test_real_impress_converts_verified_pptx_when_installed` already uses.
- **Rationale**: no `.ppt` carrying these EMFs exists outside the reported deck (a disk scan
  found no `.ppt` on the machine at all), and the deck itself may not enter the repo (D008).
  LibreOffice's `.ppt` export preserves EMFs as compressed `0xF01A` blips (measured — D004),
  so a synthetic deck round-trips into a real fixture with only synthetic bytes in it. The
  patcher's unit tests need no converter at all — pure functions over bytes — so only the
  conversion assertions carry the LibreOffice skip.
- **Alternatives considered**: commit a pre-generated `.ppt` binary — rejected, an opaque blob
  in the repo that only a script can regenerate, against the repo's generate-at-run-time
  pattern; hand-build a compound-file `.ppt` in test code — rejected, hundreds of lines faking
  a container LibreOffice must accept, for no extra coverage; weaken SC-006 to an inspection —
  rejected, the criterion is written as a test and the round-trip is cheap.
- **Provenance**: research (disk scan, the `.ppt` export experiment, and the existing test
  pattern at `multimedia/test_local_media.py:176-200`).

## D007 — The bump is `patch`

- **Decision**: `bump: patch`, declared in this pack and in the card's frontmatter.
- **Rationale**: a defect fix in shipped behaviour — no new capability, no interface, model or
  dependency change. VER-03 wants the declaration at Plan and shown at gate 2; VER-10 classes
  a fix as patch (spec 264's analysis F-003 recorded the same rule after a late declaration).
- **Alternatives considered**: `minor` — rejected, nothing user-visible is added, only a
  render defect is repaired; `none` — rejected, a fix still versions.
- **Provenance**: versioning rules VER-03, VER-04, VER-10; `VERSION` at `1.37.23` on the
  branch base `daf41f8c`.

## Open

<!-- empty: Phase 0 is finished -->
