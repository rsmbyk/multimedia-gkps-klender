# Preview: upload progress and control (spec 320)

**Spec**: `specs/320-upload-progress-and-cancel/spec.md`
**Shape**: `static`
**Open**: `specs/320-upload-progress-and-cancel/preview/index.html` opened directly

## Run

none: open the file directly.

## What the preview shows

Built from the live Media Library page of the develop stack (real
`reading/media_library.html` and `reading/base.html` markup, real class names,
`tokens.css` / `components.css` / `generate.css` by relative path — the page's own
scripts are stripped). The file list is four demo rows and the media entry dialog
is the real `form[data-entry-form="media"]` skeleton filled with a chosen file.

| State | How to reach it | What to look for |
| --- | --- | --- |
| Row at rest, hover | hover a row | the share button and the remove button show on hover as today; the row height is unchanged |
| Share → pending (indefinite) | click the cloud button on a row | the button is replaced at once by an animated 36×36 ring (indeterminate); a second click does nothing |
| Share → progress | wait ~1.2 s | the indeterminate ring becomes the determinate ring (`--progress` arc) with the × cancel control |
| Cancel | click the × | the ring disables at once (cancelling), then the row returns to the Share online button after ~0.5 s |
| Online glyph | the third row | unchanged: available-online glyph with its remaining-days count |
| New media dialog — form | "Open the media entry dialog" | the real entry form for media with a chosen file and its note; the Media Library tab shows the picker rows (a click picks that file as today) |
| Checking — after choosing a file | click "Choose another file" in the dialog | the drop area shows the chosen file’s name with `Checking…` (not the idle prompt) and the Save button is disabled; after ~1.4 s the file shows as selected and Save is enabled. Production (before): the drop area stays on the previous file and Save is merely disabled |
| Saving — on the Save button | press Save | **no dialog, overlay, bar or spinner**: the Save button is disabled and its label changes in the same frame — `Saving…` at once, then `Uploading… N%` as the bytes go, then `Saving…` again while registering; the dialog closes when the save finishes. **The save is not cancellable**: the Cancel button is disabled and a backdrop click or Escape does nothing while it runs. **The chosen file cannot be replaced**: the Choose another file buttons, the file input and the Media Library picker rows are disabled and a drop is ignored while it runs. Production (before): the button disables and the label stays `Save` (the modal sits still), Cancel still opens the cancel confirmation and the file can still be replaced, then the dialog goes |
| Production (before) | "See production (before)" | Share online leaves the row untouched for ~1.2 s (no pending ring; the next poll turns it into the ring); cancel gives no immediate answer; choosing a file sits still; on the companion import path Save disables and stays `Save`, and Cancel still opens the cancel-upload confirmation |

## Numbers (measured on the develop stack and the preview in headless Chromium 159)

- Companion cancel granularity today: the upload loop checks its cancel event once per
  1 MB block. Probe with a 5 MB file: cancel set after block 2 → the loop sent exactly 2
  blocks (2,097,152 bytes) and ended `cancelled`. Proposed bound: at most 64 KB more.
- Share online → indeterminate ring: today 0 change until the 2 s poll (or the share
  round trip finishes); proposed: the pending ring in the same frame as the click.
- Saving progress on the Save button (gate-1 final shape: "no, use the current progress on the
  button", then "the modal stales ... the upload indicator on the button does not show", then
  "the save process should not be cancelable. disable the cancel button and the modal's
  overlay click while saving the media/file"): no overlay, bar or spinner is added — the Save
  button (`.editor__save`, 38px tall, right-aligned in the actions row) disables and its label
  changes in the same frame as the press: `Saving…` at once, then `Uploading… N%` while the
  bytes move, then `Saving…` again while registering, then the dialog closes. **While saving
  the modal is not cancellable**: Cancel is disabled (`opacity .45`, cursor `not-allowed`), a
  backdrop click does nothing and Escape does nothing — no `#mediaCancelUploadDialog` opens
  for a media entry save. Measured in the preview: at rest Cancel enabled; after Save → +150 ms
  button `Saving…` disabled, Cancel disabled; a Cancel click and a backdrop click at (10,10)
  leave the modal open with no confirmation and the label climbing (`Uploading… 15%`,
  `Uploading… 24%`, `Uploading… 69%`); Escape does nothing; the dialog closes when the save
  completes. Before (production): Cancel is enabled during the save and its click opens
  `#mediaCancelUploadDialog`. While saving, the chosen file cannot be replaced (owner, gate 1
  2026-12-29: "also prevent them from replacing the files (either from file picker or media
  library picker)"): the `[data-media-choose]` buttons and the `[data-media-file]` input are
  disabled, the Media Library picker rows (`[data-media-library-list] [data-media-hash]`) are
  disabled (`opacity .45`, cursor `not-allowed`), and a drop on the drop area is ignored;
  switching tabs stays possible. Before (production): those controls stay enabled and a pick
  replaces the chosen file mid-save. Zero `.media-entry__saving`, `.editor__progress`,
  `.editor__loading-spinner` or `[inert]` elements in the modal.
- Measuring the real thing on the develop stack (6.1 MB PDF, companion reachable, inspect and
  import slowed 300 ms): after choosing the file the drop area keeps the idle prompt for ~1 s
  (observed at +250/+500/+750 ms, selected at +1000 ms); after pressing Save the button reads
  `Save` at +0.28 s, +0.49 s and +1.34 s, `POST /v1/import` runs at +10.65…11.40 s from the
  probe start and the dialog closes at +2.29 s from the press — the same still modal whether
  working or hung. With the fix (FR-002, FR-017): the label changes in the Save press handler
  before the first await; the import moves from `fetch` (no progress) to an XHR carrying
  `upload.onprogress`; choosing a file shows `Checking…` in the drop area (preview:
  `khotbah.pdf` + `Checking…`, Save disabled; after 1.4 s the file shows selected and Save is
  enabled).
- Row slot: 36×36px (40×40 at ≤ 600px) — the pending ring and the determinate ring are
  the same box as the share button today; row height unchanged.

## Live or static

**Static**: the live Media Library page captured from the develop stack, its scripts
removed and its assets re-pointed by relative path, with the proposal in one marked
`<style id="proposed320">` block toggled by the "See production (before)" button, and a
small demo script that drives the states (the Checking… drop-area state, the Media Library
tab picker, the Save button: `Saving…` → `Uploading… N%` → `Saving…` → close, with Cancel
disabled, backdrop and Escape inert, and the file-replacing controls disabled while saving).

**What a static page cannot show:** the real upload progress from the browser's XHR,
the companion's transfer rows and the server's answer to "is online sharing
configured" — those are stated as requirements and are checked in the E2E lane; the
US4 line (companion unreachable) is not moved in this preview.
