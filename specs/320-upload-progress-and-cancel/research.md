# Research: upload progress and control (spec 320)

**Slice**: `specs/320-upload-progress-and-cancel` — **Branch**: `feat/320-upload-progress-and-cancel`
**Spec**: [`spec.md`](spec.md) (Accepted — gate 1, 2026-12-29) — **Unknowns remaining: 0**

Every decision below was read from the code on the branch base (`origin/develop` at `3a97014e`)
or measured on the develop Compose stack (`127.0.0.1:63404`, companion at `127.0.0.1:63174`).

## D001 — Where the Save button's label comes from today

`static/web/media-entry.js` `wire()` installs one capture-phase `submit` listener on
`form[data-media-create], form[data-media-edit]` (line 452). The handler:

- `uploadState.cancelled = false; uploadState.busy = true; save.disabled = true;` — **no label
  change** (line 467–469);
- companion path: `status()` → `fetch(helper + '/import', {method: 'POST', body: item.sourceFile})`
  (line 478–482) — a `fetch` body reports no upload progress;
- online path: `uploadOnline(item)` → register, `begin`, `putOnline(begin.url, item.sourceFile)`
  (an `XMLHttpRequest` whose `upload.onprogress` sets `save.textContent = 'Uploading… N%'`,
  line 342–346), complete;
- then `register` (POST `form.dataset.mediaRegisterUrl`), hidden fields, `form.dataset.mediaReady`,
  `save.textContent = 'Save'`, re-dispatch submit (line 500–516);
- `catch`: `save.textContent = 'Save'`, `showError(...)`, `sync()` (line 517–524).

So the one place a working label can appear is this handler and `putOnline`/the import; the
Plan adds a single label helper used by all three.

## D002 — How the companion import gets upload progress (FR-002, SC-001, SC-009)

The import must be a request the browser reports progress for. `XMLHttpRequest.upload.onprogress`
is the mechanism the online path already uses (`putOnline`, line 342). Decision: replace the
import `fetch` with a small `putImport(url, token, filename, file, onProgress)` returning a Promise:
`xhr.open('POST', helper + '/import')`, headers `X-GKPS-Media-Token`, `X-GKPS-Filename`, no
explicit `Content-Type` (the browser sets `multipart`… no: the body is the `File` itself, so the
browser sends its own type — the current `fetch` sends no header either), `xhr.upload.onprogress`
calls `setSaveLabel('Uploading… ' + Math.round(loaded / total * 100) + '%')` when `lengthComputable
&& total`, `xhr.onload` parses `JSON.parse(xhr.responseText)` and rejects with `body.error` on
non-2xx, `xhr.onerror` rejects with a `TypeError('Failed to fetch')`-equivalent so the spec 273
fallback (`problem instanceof TypeError`) keeps working, `xhr.onabort` rejects with a
`cancelled`-marked error (the checking state stays cancellable). `xhr.send(file)`.
The response body shape is unchanged (`/v1/import` answers the library item JSON).

The percentage is the browser's own: `loaded / total` where `total = file.size`. It applies to the
companion import exactly as to the online PUT. When `lengthComputable` is false or `total` is 0
nothing is written (the label stays `Saving…`).

## D003 — What "while saving" means in code (FR-003, FR-018)

`uploadState.busy` today covers the **check** after choosing a file *and* the save. FR-003 and
FR-018 need a distinct saving span (from the Save press until the save ends), while the check
stays dismissible and replaceable (spec Edge Cases). Decision: add `uploadState.saving` — set
`true` in the submit handler together with `save.disabled = true` (before any `await`), set
`false` in every exit (success re-dispatch, `catch`, and the cancelled-early returns at lines 499
and 509). One helper `beginSaving()` / `endSaving()` sets the button label, disables/enables the
Cancel button and the file-replacing controls, so no exit can miss one.

The dialog's existing close interception in `media-entry.js` (lines 16–56): `editorDialog.close`
is overridden to call `askCancelUpload()` first (which opens `#mediaCancelUploadDialog` while
`_gkpsMediaBusyUpload()` is true), the capture `keydown` handler intercepts Escape the same way,
and the Cancel button of the editor calls `editorDialog.close()`. With FR-003:

- `editorDialog._gkpsMediaSaving = function () { return uploadState.saving; }` — while it returns
  true the `close` override returns immediately without closing and without opening the
  confirmation; the Escape capture handler does `preventDefault() + stopPropagation()` and opens
  no confirmation; the Cancel button is `disabled`.
- The confirmation dialog is not opened for a media entry **save**; it still opens for the
  **check** (busy, not saving) as today — closing then abandons the check (`cancelUpload`).
- `#mediaCancelUploadDialog` markup stays (`base.html` 498); nothing removed.

## D004 — Disabling the file-replacing controls (FR-018, SC-011)

The controls that replace the chosen file in the entry dialog (read from
`_entry_form.html` lines 42–50 and `media-entry.js`):

| Control | Selector | Handler today |
| --- | --- | --- |
| Choose another file (two: prompt and selected) | `[data-media-choose]` | `button.onclick = input.click()` (line 401) |
| File input | `[data-media-file]` | `input.onchange = choose(input.files[0])` (line 402) |
| Drop on the drop area | `[data-media-drop]` `ondrop` | `choose(event.dataTransfer.files[0])` (line 405) |
| Media Library picker rows | `[data-media-library-list] [data-media-hash]` | `button.onclick = selected.library = item; sync()` (line 244) |
| Tabs | `[data-media-tab-button]` | `selectTab(...)` (line 397) — **stays enabled** (viewing only) |

Decision: `lockFileControls(locked)` sets `disabled = locked` on the two choose buttons, the file
input and every `[data-media-hash]` row button; `choose(file)` returns early when
`uploadState.saving` (the drop path and any programmatic path), and the library row `onclick`
returns early when `uploadState.saving`. Rows rendered by `renderLibrary()` while saving (a
`refreshLibrary()` resolving mid-save) honour `uploadState.saving` — `renderLibrary()` calls
`lockFileControls(uploadState.saving)` at its end. Tab switching stays possible.

## D005 — The `Checking…` state in the drop area (FR-017, SC-010)

Markup today (`_entry_form.html` line 43–46): `[data-media-drop]` holds `[data-media-prompt]`
(idle) and `[data-media-selected]` (chosen file). Decision: add a third block inside
`[data-media-drop]`, hidden by default:

```html
<div data-media-checking hidden><strong data-media-checking-name></strong><p data-media-checking-label>Checking…</p></div>
```

`choose(file)` sets `[data-media-checking-name]` to `file.name`, hides `[data-media-prompt]` and
`[data-media-selected]`, shows `[data-media-checking]` and disables Save **synchronously** before
`await status()`; every exit of `choose()` restores: success → `sync()` shows the selected file
(`[data-media-checking]` hidden); failure → `[data-media-checking]` hidden and `sync()`. A second
file during a check replaces the name (the first check is abandoned by `cancelUpload()` as today).
CSS: `[data-media-checking]` uses the drop area's existing centered column (`display: flex;
flex-direction: column; align-items: center; gap: 9px`), `strong` 17px, `p` 12px `--head-ink` —
the same values the drop area already gives its children (`.media-entry__drop > div`, `strong`,
`p` in `components.css` 826–830), so only a `[hidden]` guard is needed.

## D006 — In-place progress on the row (FR-009, SC-007)

`static/web/media-library.js` `row(file)` draws the active upload's ring (lines 134–139) and
stores `el._gkpsSignature = JSON.stringify([… upload ? [upload.id, upload.bytes_done, upload.size,
upload.status] : null])` (lines 237–242). The reconciler (lines 353–403) keeps the live DOM node
only while the signature is equal — so every poll whose `bytes_done` advanced replaces the row,
the ring button (the cancel control under the pointer) included. Decision:

- drop `upload.bytes_done` from the signature — `upload ? [upload.id, upload.size, upload.status]
  : null` (plus the new share state, D007);
- add `applyUploadRing(liveRow, upload)` that writes `--progress` and the aria-label of the live
  row's `.media-handoff__ring` (the same arithmetic as `row()`), called from `render()` for a
  reused row (`placed === live`) whose upload is present;
- the ring's element therefore survives every poll while the upload state is unchanged; a
  cancelled/completed upload changes the signature (no active upload) and the row rebuilds.

## D007 — Pending, cancelling and cancelled states on the row (FR-006, FR-008, FR-011, FR-012)

`share()` in `media-handoff.js` (lines 218–227) posts `begin`, writes `/transfers`, then calls
`poll()`; the row only redraws on the 2 s `media:status` event. The cancel ring's click
(`media-library.js` line 139) calls `write('/transfers/' + id, 'DELETE').then(refresh)` — and
`refresh()` only reads `/status` and `/files`, never `/transfers`, so the ring stays until the
next poll. Decisions, all in `media-library.js` (+ one CSS block):

- **pending** — a closure map `sharing = {}` keyed by sha holding `{jobId: null | <id>}`. The
  share button's click sets `sharing[sha] = {jobId: null}` and calls `render()` **synchronously**
  (before `handoff.share(...)` is awaited); `row(file)` draws, in the share button's slot and
  with the same classes (`media-library__cloud-button media-handoff__ring
  media-handoff__ring--pending`), a disabled `<button>` with `aria-label="Sharing <name>
  online…"` and no click handler (a disabled button ignores clicks). `sharing[sha]` is part of
  the row signature so the 2 s poll does not rebuild the pending row back into a Share button.
  `media-handoff.js` `share()` returns what it already awaits: `{online: true}` when the server
  says the file is already online, else `{jobId: <id>}` from the `POST /v1/transfers` answer —
  the library stores that `jobId` in `sharing[sha]`. It is cleared when `jobs` (every poll)
  contains a job with that id — an active one draws the determinate ring (that branch comes
  first in `row()`), a finished/failed one leaves the Share button or the online glyph — or
  immediately on `{online: true}`; on rejection the entry is deleted, the row re-renders and the
  existing `window.alert(error.message)` names the cause.
- **cancelling** — the ring's click sets `cancel.disabled = true`, `classList.add(
  'media-handoff__ring--cancelling')`, `title = 'Cancelling upload'`, aria-label
  `'Cancelling upload of <name>'`, then `write(DELETE)`. On success: `dismissed[upload.id] =
  true`, then `handoff.poll()` (a fetch of `/transfers` — no wait for the 2 s timer) — `row()`
  treats a dismissed job as no upload, so the Share online button shows at once; the map entry is
  dropped when `jobs` no longer carries that job as active. On failure: undo the disabled/class,
  `window.alert(error.message)` (the same naming the library uses for share failures). The
  dismissed job is included in the signature (`upload ? [upload.id, upload.size, upload.status,
  dismissed[upload.id] ? 1 : 0]`) so an intermediate poll does not flip the row back to a ring.
- **CSS** — one block in `components.css` (the accepted preview's `PROPOSED_CSS` verbatim):
  `.media-handoff__ring--pending { background: none; cursor: default; }`, its `::after` spinner
  (18×18, 2px `--divider`/`--focus`, `media-handoff-spin 800ms linear infinite`), the keyframes,
  `.media-handoff__ring[disabled] { opacity: .55; cursor: default; }`, and
  `@media (prefers-reduced-motion: reduce) { .media-handoff__ring--pending::after { animation:
  none; } }`. `.media-handoff__ring--cancelling` adds no new pixels (the disabled ring is the
  state); the class is the hook the tests assert.

## D008 — Companion upload granularity (FR-010, SC-006)

`local_transfers.py` `_upload` (lines 238–264) checks `event.is_set()` once per loop iteration
and reads `stream.read(1024 * 1024)` — 1 MB per check (the 5 MB probe: cancel set after block 2
→ 2,097,152 bytes sent). Decision: read `64 * 1024` bytes per block in `_upload` only (downloads
keep 1 MB — FR-016 leaves them alone). `self._progress(job_id, sent)` today writes SQLite on
every block; with 64 KB blocks that would be 16× the writes. Throttle the progress write: report
when `sent - reported >= 262144` (256 KB) or `sent == size`, keeping the row's percentage
smooth at the 2 s poll cadence. The cancel check stays at the top of every 64 KB iteration, so
after the event is set at most one further 64 KB block is sent. `cancel()` still only sets the
event (no wait); the DELETE response stays `{'cancelled': <bool>}`.

## D009 — The "is online sharing configured" answer (FR-013, assumption)

No endpoint answers this today: `media_cloud_status` returns online shares, `media_share`
(`begin`) raises `CloudUnavailable` → HTTP 503 with `{'error': 'Online sharing is not
configured.'}` (`media_handoff.config()`, lines 18–33, reads `GKPS_R2_*`). Decision: one small
view `media_cloud_config` in `multimedia/web/reading/views.py` — `GET
/media-library/cloud/config/` → `200 {'configured': true}` when `media_handoff.config()`
succeeds, `200 {'configured': false}` on `CloudUnavailable`; `405` otherwise; no secrets, no
database read. URL `path('media-library/cloud/config/', reading_views.media_cloud_config,
name='web-media-cloud-config')` in `multimedia/web/urls.py` beside `cloud/status/`,
`cloud/manifest/`, `cloud/cleanup/` (the two-segment `cloud/<sha>/<operation>/` pattern stays
below them). It changes no existing endpoint (FR-016).

## D010 — Where the dialog learns the answer and what it says (FR-013, FR-014)

`media-entry.js` `refreshLibrary()` (lines 266–291) fetches the companion's `/files` on `wire()`;
its `catch` is the exact moment the dialog knows the library is unavailable. Decision: there —
and only there, so the reachable path makes no extra request (FR-015) — fetch
`/media-library/cloud/config/` (`credentials: 'same-origin'`, `cache: 'no-store'`), store
`onlineConfig = true | false | null` (null when that request itself fails — read as unconfigured
only when the server names it so: `{configured: false}`). Wording (the spec names the behaviour,
not the exact characters):

- library unavailable + `configured === false`:
  - Upload tab, before a file is chosen (the idle prompt's note, `[data-media-note]`, set from
    the idle branch): "Online sharing is not configured on this server. A file can only be added
    while this computer's Media Library is available." — no seven-day promise;
  - after a file is identified in the page (`uploaded.online` branch of `sync()`): instead of
    "will be shared online for seven days…" → "Online sharing is not configured on this server,
    so this file cannot be added while this computer's Media Library is unavailable.";
  - the library tab's unavailable message (`refreshLibrary` catch): drop "Upload a file instead —
    it will be shared online for seven days." and say the configuration is missing;
  - Save is still reachable and the existing `begin` 503 refusal (`problem.unconfigured` →
    error dialog "Online sharing is not configured") stays as the refusal — no upload request,
    no entry (today's behaviour, now honest before the choice).
- library unavailable + `configured === true` → the spec 273 fallback text and flow unchanged
  (FR-014).
- companion reachable → nothing changes; no config request is made (FR-015).

## D011 — Cache busters

`base.html` loads `media-entry.js` and `media-handoff.js` without a `?v=` and `media-library.js`
with `?v=5` (lines 535, 539, 540). Changed static scripts get a bumped cache buster in
`base.html` (`media-entry.js?v=1`, `media-library.js?v=6`, `media-handoff.js?v=1` — or bump the
existing `?v=`), as spec 318 did for `reading.js` (`?v=15` → `?v=16`).
