# Feature Specification: a converted deck keeps the fills its pictures paint

**Slice**: `specs/265-emf-cell-backgrounds`
**Branch**: `fix/265-emf-cell-backgrounds`
**Created**: 2026-12-05
**Status**: Accepted (owner, gate 1, 2026-12-05)
**Input**: "the ppt/pptx backgrounds/text colors fail to render" — `/tatib/318/` page 11 shows
the schedule table's black text floating on the photograph where Google Slides and PowerPoint
show the white cells (owner's screenshot of the projection); direction chosen 2026-12-05:
"Byte-patch EMFs at conversion".

## What happens today

A deck converts through the companion's own LibreOffice (`convert_slides` in
`multimedia/local_media.py`) to a derived PDF the projector paints (`docs/spec/projector.md`).
Its four tables are not PowerPoint tables at all: slides 2, 11, 13 and 14 carry them as embedded
EMF pictures (`ppt/media/image6/18/19/20.emf`), and the deck contains no native `graphicFrame`
table anywhere. A binary `.ppt` deck carries the same kind of picture inside an OLE container
instead of `ppt/media/` — the same EMFs, a different place to find them.

Inside those EMFs a cell's text is drawn by `EXTTEXTOUTW` records, and every one of them in all
four files reads `fOptions = 0x0` — none carries `ETO_OPAQUE` — with the rectangle
`(0, 0, -1, -1)` and, at the point it runs, an effective background mode of `TRANSPARENT` and
one uniform background colour (white). The GDI stream holds no vector fill record at all: its
only paint records are `BITBLT` rasters. The white cells that PowerPoint and Google Slides
paint therefore come from the EMF+ `GDICOMMENT` payloads all four files carry — the part those
renderers read and LibreOffice's EMF import drops. What LibreOffice does read is the GDI
text-background path, and while the background mode is `TRANSPARENT` it drops the fill behind
every text run, so the PDF serves black cell text directly on the photograph underneath.
Setting the background mode to `OPAQUE` makes it paint each run's background in the current
background colour instead — the flip the proof below applies.

Measured on the reported deck (17 pages) with real conversions of the real file:

- `image18.emf` holds 215 records: all 25 of its `EXTTEXTOUTW` records read `fOptions = 0x0`,
  and its `SETBKMODE` records read TRANSPARENT (twice) and OPAQUE (once). LibreOffice's own SVG
  export of the file paints **0** white fills; flipping only the two TRANSPARENT records to
  OPAQUE makes it paint **exactly 25** — one per text record, 1:1.
- Converting the whole deck with all four EMFs patched that way takes the white fill operators in
  the PDF from **103 to 1453**. A page-by-page image diff of the 17 pages changes **only pages 2,
  11, 13 and 14** — the four EMF tables — and leaves the other 13 pixel-identical.
- It is not a version: LibreOffice 26.8.2.2 (the host) and 25.2.3.2 (the media image) drop the
  fills identically, and ImageMagick delegates EMF rendering back to LibreOffice, so it is not an
  independent check either.

Visible today: page 11's schedule table over the photograph and page 14's table over the grass
show text with no cell backgrounds; pages 2 and 13 sit on white slide backgrounds, where the
missing white cells show only against the tables' own coloured rows.

## User Scenarios & Testing

### US1 — A deck whose pictures paint cell fills converts with those fills (P1)

**Why this priority**: this is the reported defect. A projected schedule table whose cell
backgrounds are gone puts black text on a photograph; the congregation cannot read it.

**Independent Test**: convert a fixture deck carrying an EMF that paints fills the reported way —
every `ExtTextOut` under an effective TRANSPARENT `SETBKMODE`, one background colour across them
— and count the white fill operators inside the table's region of the derived PDF: they are
present, where the same conversion today yields none.

**Acceptance scenarios**

1. **Given** a deck whose EMF picture carries at least one `ExtTextOut`, every one of them under
   an effective TRANSPARENT `SETBKMODE` with one uniform background colour and the rectangle
   `(0, 0, -1, -1)`, **When** it is converted, **Then** the derived PDF carries those fills —
   each cell shows its fill colour behind its text.
2. **Given** the reported deck, **When** it is converted, **Then** pages 2, 11, 13 and 14 carry
   the fills (page 11's table region goes from 0 % white to about 21 % at 60 dpi) and the other 13
   pages are unchanged, pixel for pixel.
3. **Given** the reported deck, **When** it is converted, **Then** the stored file in the library
   is untouched: the patch happens on the way to the converter, never on the library's own bytes.
4. **Given** a deck with no EMF picture at all (native tables, PNG images), **When** it is
   converted, **Then** every part of the archive reaches the converter byte-identical and the PDF
   is what it is today.
5. **Given** a binary `.ppt` deck whose EMF picture paints cell backgrounds the reported way,
   **When** it is converted, **Then** its derived PDF carries the fills too, and every byte of the
   file outside the patched records is unchanged.

### US2 — A derivative converted before the change is converted again (P2)

**Why this priority**: the reported deck is already converted and cached on the running
instance; without this story the fix ships and page 11 keeps showing the broken render until the
file is removed and re-uploaded. Spec 166 gave the same story P2 for the same reason.

**Independent Test**: convert a deck, change the converter's revision, convert again: the second
call writes a new PDF instead of returning the first, and the library's own record for the deck
is unchanged.

**Acceptance scenarios**

1. **Given** a deck already converted, **When** the converter's revision changes with this
   slice, **Then** the next request converts again and the page shows the fills.
2. **Given** that deck requested twice afterwards, **When** nothing else in the converter's
   identity has changed, **Then** it is converted once, and concurrent requests share that one
   conversion as they do today.
3. **Given** an older derivative, **When** the new one is written, **Then** the library's record —
   the deck's SHA, name, family, references and deadline — is unchanged, and the old PDF ages out
   with the file as it does today.

### US3 — Only a qualifying EMF is ever touched (P3)

**Why this priority**: the slice rewrites bytes inside whatever deck the operator uploads; the
contract that keeps that safe is what lets the fix ship at all, but it guards US1 rather than
delivering visible value on its own.

**Independent Test**: hand the patch step EMFs that fail the contract — one whose text runs sit
under an OPAQUE background mode, one whose background colours differ between runs, one whose
record stream cannot be parsed — and every one comes back byte-identical, with a deck
containing them converting exactly as it does today.

**Acceptance scenarios**

1. **Given** an EMF that fails any part of the contract — a text run under an OPAQUE background
   mode, a run carrying `ETO_OPAQUE`, a rectangle other than `(0, 0, -1, -1)`, background
   colours that differ between runs — **When** the deck is converted, **Then** that part reaches
   the converter byte-identical — no record, offset or size changed.
2. **Given** an EMF with no `ExtTextOut` record at all, or one that already draws every
   background `OPAQUE`, **When** it is converted, **Then** it reaches the converter
   byte-identical as well.
3. **Given** an EMF whose record stream cannot be parsed — truncated or corrupt — or a binary
   deck whose OLE container cannot be opened, **When** the deck is converted, **Then** the file is
   left as it is and the conversion proceeds as it does today: a broken picture never breaks the
   deck.
4. **Given** a `.wmf` part in a deck, **When** it is converted, **Then** it is left as it is —
   a different record layout, and a WMF with this defect is its own card.

### Edge Cases

- **When** a `.ppt` (binary) deck carries EMF pictures, **Then** they are patched too — the same
  contract applied to the EMF streams inside its OLE container (Clarify, 2026-12-05: cover
  `.ppt` in this slice).
- **When** a `.ppt`'s OLE container cannot be opened, or an EMF stream inside it does not parse,
  **Then** the file reaches the converter byte-identical and the conversion proceeds as today.
- **When** a deck holds several qualifying EMFs, **Then** each is patched independently under the
  same contract, and one failure leaves only that part unpatched.
- **When** the patch step cannot run at all — no space, a temp directory it cannot write, **Then**
  the conversion proceeds with the original archive, exactly as today (FR-002).
- **When** a deck is converted twice concurrently while the patch runs, **Then** both requests
  convert the same patched input and share one derivative, as they share one conversion today.
- **When** an existing derivative was produced by an older converter, **Then** it is not deleted
  by this slice: the new one is written beside it and the old one ages out with the file's own
  removal (spec 166's rule, unchanged).
- **When** LibreOffice is missing or a conversion fails or times out, **Then** the behaviour is
  today's: the same message, no derivative cached, the next request retries; the 120-second
  ceiling, the 2 GB memory and 400 MB file limits and the private profile stay as they are.

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | Before a deck reaches the converter, each EMF it carries — a `ppt/media/*.emf` part of a `.pptx`, or an EMF stream inside a `.ppt`'s OLE container — SHALL be tested against the patch contract (Key Entities): a record chain that parses cleanly to the end of the file, at least one `ExtTextOut`, every one of them under an effective background mode of TRANSPARENT with no `ETO_OPAQUE` and the rectangle `(0, 0, -1, -1)`, and one background colour uniform across all of them. An EMF that qualifies SHALL have every `SETBKMODE` value that reads TRANSPARENT set to OPAQUE — a four-byte value change per record, with no record, offset or size altered — and every byte of the deck outside that EMF's data (plus, for a `.pptx`, the archive checksum fields that cover it) SHALL reach the converter unchanged; an EMF that does not qualify SHALL reach it byte-identical. | `new: media-library` → R7 |
| FR-002 | An EMF that does not meet that contract — a record stream that cannot be parsed, no `ExtTextOut` at all, any `ExtTextOut` outside those conditions, a container that cannot be opened, or a patched stream whose recompression does not fit the space the file gives it — SHALL reach the converter unchanged, and a patch step that cannot run SHALL NOT fail the conversion. | `new: media-library` → R7 |
| FR-003 | The converter's revision SHALL change with this behaviour, so every derivative converted before it — not only decks that contain EMF parts — is converted again on its next request, while an unchanged converter still converts a deck once and shares that conversion between concurrent requests. | `new: media-library` → R7 |
| FR-004 | Nothing else changes: the conversion command, its 120-second ceiling, its 2 GB memory and 400 MB file limits and its private profile; the library's own record for a deck; the projector's painting and fitting; routes, payloads, the upload and transfer flow. | `media-library/R2`, `media-library/R3` |

### Key Entities

- **EMF part** — `ppt/media/*.emf` inside a `.pptx` archive: a fixed header followed by a record
  stream. The records this slice reads are `SETBKMODE` (its OPAQUE/TRANSPARENT value),
  `EXTTEXTOUTW` (its options flags, its background mode at that point in the stream, its
  background colour and its rectangle) and `SAVEDC`/`RESTOREDC` (which make the background mode
  stateful rather than global).
- **OLE container** — the compound file a binary `.ppt` wraps around its contents. Its EMF
  blips are found inside it and patched in place: the patched EMF is recompressed into the space
  the blip already occupies, so every byte outside that span is unchanged; when the recompressed
  form does not fit, the file is left alone (FR-002).
- **The patch contract** — an EMF qualifies only when its record chain parses cleanly to the end
  of the file, it carries at least one `ExtTextOut`, every one of those runs under an effective
  background mode of TRANSPARENT with no `ETO_OPAQUE` and the rectangle `(0, 0, -1, -1)`, and a
  single background colour is uniform across all of them; then every TRANSPARENT `SETBKMODE`
  value becomes OPAQUE — four-byte writes into the value field, no record, offset or size
  touched. The equivalence: every run in a qualifying file then gets that one colour painted
  behind its own text extent — the colour PowerPoint and Google Slides already show behind it
  (the white cells in the owner's screenshot) — so the flip only adds the fills the other
  renderers draw; a file outside the condition, and everything else in a qualifying one, is
  byte-identical.
- **Derived PDF** — `derived-slides/<sha>-<key>.pdf` (spec 166): disposable, rebuilt from the
  library's own bytes when the key changes, removed with the source.
- **Converter revision** — the constant in the identity that keys the derivative; this slice
  changes it, which is what re-converts what was converted before.

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | A qualifying fixture deck converts with its cell fills: the table region of the derived PDF gains the fills it has none of today. | white-fill operator count and white-pixel fraction in the table's region, before vs after, from `pdftoppm` renders of both PDFs |
| SC-002 | The reported deck's four table pages carry the fills, and only those pages change. | page-by-page image diff of the 17 pages: changed set = {2, 11, 13, 14}, the other 13 pixel-identical |
| SC-003 | A non-qualifying EMF reaches the converter byte-identical. | SHA-256 of the archive part before vs after the patch step (test) |
| SC-004 | A derivative converted before the change is converted again after it, and only then. | identity unit test plus a real conversion that writes a second PDF instead of returning the first (test) |
| SC-005 | The suite is green, with existing assertions unchanged. | `manage.py test multimedia` and the reported E2E set |
| SC-006 | A binary `.ppt` deck with a qualifying EMF converts with its fills, and its bytes outside the patched records are unchanged. | fill-operator count in the table region as SC-001, plus a diff of the whole file outside the patched ranges (test) |

## UI/UX

`static preview at specs/265-emf-cell-backgrounds/preview/index.html` — pages 11 and 14 (the two
visibly broken ones) and 2 and 13 (the two silently broken ones) of the reported deck, today's
render beside the proposed one, both from real conversions of the real file, with the numbers
below. (Spec 166's accepted shape for this capability: the slice changes no markup, CSS or
script — the visible surface is a rendered page.)

- **Layout / position**: unchanged — every text box stays where LibreOffice places it today
  (spec 166's work); only fills appear.
- **Size / spacing**: unchanged.
- **Colour / typography**: page 11's table region **0 % white → 21 % white** (60 dpi, the
  table's box), page 14's **0 % → 25 %**; the PDF's white fill operators **103 → 1453**; the
  cells return to white behind black text instead of the photograph showing through.
- **States**: one — a converted page. Nothing on any screen gains a hover, focus, active,
  disabled, empty, error or loading state; the projector's own empty and error states are
  untouched.
- **Motion**: none. A deck converted before is converted again on its first request after the
  change; no animation, no spinner, no copy changes.

## Assumptions

- **Both deck formats are in scope.** The reported deck is `.pptx` (EMFs at `ppt/media/*.emf`);
  binary `.ppt` carries its EMFs inside an OLE container. The default taken while the request was
  silent — `.pptx` only, carding the `.ppt` case — is superseded by Clarify's answer of
  2026-12-05: cover both. A `.wmf` part stays out of scope: a different record layout, and a WMF
  with this defect is its own card.
- **The patch runs at conversion, never on the stored file.** The library keeps the operator's
  own bytes and SHA (spec 166's identity and R3's scenarios stay true); the patched copy exists
  only on the way to the converter.
- **The contract is the safety mechanism.** Flipping only under the contract means every text
  run in the file already shares one background colour under a TRANSPARENT mode, so the flip
  paints that one colour behind each run's own extent — the fills the other renderers already
  show — and nothing else; it is a four-byte value change with no offsets or sizes touched.
  All four EMFs of the reported deck qualify, flipping 6, 2, 8 and 2 `SETBKMODE` values.
- **Fail-safe by default.** Anything the parser does not understand leaves the part alone; a
  picture the slice cannot read must never cost the operator a whole deck.
- **The revision bump is spec 166's mechanism, not new text.** R3 already keys the derivative on
  the converter's revision; this slice changes the constant, so R3 itself is not modified.
- **The reported deck stays out of the repo** (spec 166's D008). A synthetic fixture deck whose
  EMF paints fills the reported way is committed with the tests instead.
- **"Correct" is what PowerPoint and Google Slides draw.** The reference for a right render is
  the owner's screenshot of the projection and the other renderers' output — the white cells,
  painted from the EMF+ data LibreOffice ignores; the byte-patch experiment confirms the fix by
  producing exactly one fill per text run in `image18` (25 for 25) and by changing no page but
  the four tables'.
- **ImageMagick is not an arbiter.** It delegates EMF rendering to LibreOffice, so only
  LibreOffice's own output and poppler's render of the derived PDF are measurements here.

## Clarifications

### Session 2026-12-05

- Q: Binary `.ppt` decks store their EMFs inside an OLE container, not `ppt/media/` — patch them
  too, or ship `.pptx` only and card the `.ppt` case? **A: Cover `.ppt` in this slice too**
  (owner, 2026-12-05). The earlier `.pptx`-only default is recorded as superseded under
  Assumptions.
- Q: Phase 0 falsified FR-001's original qualifying condition — no `ExtTextOut` in any of the
  four EMFs carries `ETO_OPAQUE` (`fOptions = 0x0` everywhere), so "flip only under
  `ETO_OPAQUE`" would never fire. What qualifies an EMF now? **A: Stateful contract** (owner,
  2026-12-05): an EMF qualifies iff its record chain parses cleanly to EOF, it carries at least
  one `ExtTextOut`, every `ExtTextOut` runs under an effective background mode of TRANSPARENT
  with no `ETO_OPAQUE` and the rectangle `(0, 0, -1, -1)`, and one background colour is uniform
  across all of them — then every TRANSPARENT `SETBKMODE` value is flipped to OPAQUE (four-byte
  value writes); otherwise the file is byte-identical. All four deck EMFs qualify (6, 2, 8 and 2
  flips, 18 cells). Recorded in FR-001/FR-002, US1/US3 and Key Entities; the pre-Phase-0
  wording is superseded.

Zero open markers remain.
