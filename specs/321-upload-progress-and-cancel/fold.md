# Fold: upload progress and control for media entries and the Media Library

**Capabilities**: `docs/spec/media-library.md`
**Folded at**: 2026-12-30

## Delta

| Type | Requirement | Change |
| --- | --- | --- |
| `added` | `media-library/R13` | A media entry save shows its progress on the Save button (the label changes in the same frame as the press, `Uploading… N%` with a total on the companion import and the online PUT, `Saving…` otherwise, never `Save` again while saving), the drop area shows `Checking…` with the chosen file's name while it is checked, the save is non-cancellable, and the chosen file cannot be replaced while it runs (spec 321, FR-001–FR-005, FR-017, FR-018) |
| `added` | `media-library/R14` | Share online answers at once with an indefinite ring in the share slot (same 40×40 box as the ring, no row height), turning into the determinate ring when the transfer is active; refusal returns the button and names the cause; `share()` returns `{online: true}` or `{jobId}` (spec 321, FR-006–FR-008) |
| `added` | `media-library/R15` | Cancelling an upload answers at once (disabled, cancelling), the companion sends at most 64 KB more and marks it `cancelled` (the upload loop checks per 64 KB block, progress written per 1 MB), the row shows Share online as soon as the cancel is acknowledged without a poll wait, a progress poll updates the ring in place; endpoints, poll cadence and the Transfers dialog unchanged (spec 321, FR-009–FR-012, FR-016) |
| `added` | `media-library/R16` | `GET /media-library/cloud/config/` answers `{"configured": bool}` (200; 405 otherwise; no secret), read only when the companion is unreachable (spec 321, FR-013) |
| `modified` | `media-library/R8` | A media entry **save** is not cancellable: Cancel disabled, backdrop click and Escape do nothing, `#mediaCancelUploadDialog` not opened for it — the confirmation-first rule now covers the check after choosing a file only; when the companion is unreachable and sharing is unconfigured the dialog names it before a file is chosen, makes no upload request and creates no entry; the configured fallback stays (spec 321, FR-003, FR-013, FR-014) |
| `modified` | `media-library/R9` | The cloud control's box carries the upload states: pending ring at once on the Share online click, the determinate cancel ring when active, the disabled cancelling ring on a cancel press (spec 321, FR-011) |
| `modified` | `media-library/R10` | A poll that only advances an active upload's `bytes_done` updates that row's ring in place (no rebuild; the cancel element stays the same node) (spec 321, FR-009) |
| — | `media-library/R1`, `R2`–`R7`, `R11`, `R12` | Preserved verbatim (guards) |

## Drift guard

- **Files changed in this capability**: `static/web/media-entry.js` (Save-button label, `Checking…`, non-cancellable save, file lock, `putImport` XHR, config read), `static/web/media-library.js` (pending/cancelling/dismissed states, in-place ring), `static/web/media-handoff.js` (`share()` returns `{online: true}` / `{jobId}`), `static/styles/design/components.css` (the ring states block), `multimedia/web/templates/reading/_entry_form.html` (the `[data-media-checking]` block), `multimedia/web/templates/reading/base.html` (cache busters `media-entry.js?v=1`, `media-library.js?v=6`, `media-handoff.js?v=1`), `multimedia/web/reading/views.py` (`media_cloud_config`), `multimedia/web/urls.py` (`web-media-cloud-config`), `multimedia/local_transfers.py` (64 KB upload block, 1 MB progress write), tests (`tests/e2e/test_media_entry_save_progress.py` new, `tests/e2e/test_media_library_share_progress.py` new, `tests/e2e/test_media_library.py` two cancel tests rewritten, `multimedia/test_local_media.py` UploadCancelTests, `multimedia/web/test_media.py` CloudConfigTests)
- **Declared no behaviour change**: no — the delta above is the whole behaviour change; every changed file is covered by it
- Counts: `media-library` requirements 12 → 16

## Collision recheck (analysis A1)

At Fold (2026-12-30) `origin/develop`'s `docs/spec/media-library.md` ends at `R12` and no other
branch claims `R13`–`R16`; spec 320 and ITEM-350/351 having been taken by `320-consistent-target-cue` / `319-escape-minimizes-bible-sidebar` on develop, this slice was renumbered to spec 321 with cards ITEM-352/353/354 at delivery (2026-12-30), and origin/develop was merged in. Rechecked again in the closing report
before any push.
