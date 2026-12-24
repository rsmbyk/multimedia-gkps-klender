# Data Model: Preview the current value in a service entry's new/edit modal

**Spec**: `specs/281-entry-modal-preview/spec.md`

No database entity, model field or migration is added. The slice has three transient,
render-time/DOM entities: the request payload, the preview fragment, and the media source the
client reads from the form.

## Entities

### Form preview payload (transient request)

| Field | Type | Constraints | From |
| --- | --- | --- | --- |
| `kind` | enum `text` \| `scripture` \| `song` | required; anything else → 400 `Unknown kind.` | `entries.js` `previewPayload` |
| `entry` | string (pk or `''`) | optional; a text entry used to reuse its saved split | `form.dataset.entryId` |
| `title` | string | may be empty; echoed in the fragment's `preview__ref` | form `title` |
| `text` | string | required non-blank for a text preview; the form disables Preview when blank | form `textarea[name=text]` |
| `default_screen_mode` | enum `multi_line` \| `single_screen` | defaults to `multi_line` when absent/invalid | form `default_screen_mode` |
| `book_translation` | string (pk) | required with `chapter`/`verse_start` for scripture | hidden picker |
| `chapter` | string (int) | required for scripture | hidden picker |
| `verse_start` | string (int) | required for scripture | hidden picker |
| `verse_end` | string (int) | optional; inclusive end | hidden picker |
| `song` | string (pk) | required for song | hidden picker |
| `verses` | array of string ids | non-empty for song; stored verse IDs, not numbers (spec 189) | checked `[name=verses]` |

Media is **not** in this payload: the client reads the form's media source and builds the media
markup itself.

### Preview fragment (server-rendered HTML for `#previewContent`)

One fragment per request, keyed by `preview.kind`:

| Kind | Fields | Notes |
| --- | --- | --- |
| `image` / `audio` / `video` / `pdf` / `slides` | `title`, `sha256`, `filename` (audio/video), plus the host attributes (`data-preview-image`/`-audio`/`-video`/`-pdf`/`-slides`) | The modal passes `preview_readonly=True`, so the host is read-only; inline media adds `data-preview-inline="true"` |
| `editable_text` | `title`, `lines[]` (`index`, `present`, `can_break_after`, `multi_boundary`, `voice`, `mark`), `breaks_json`, `default_screen_mode`, `single_screen_paragraphs`, `screen_state_signature`, `signature`, `save_url` (empty for the modal), `reset_notice` | `data-can-edit` is false when `preview_readonly` or `not editor_enabled` |
| `song` | `heading`, `reference`, `paras[]` or `verses[]` (`number`, `lines`) | Tabs when more than one verse; otherwise paras with the reference |

The fragment is the same markup the stage's preview source renders, so the modal and the stage
share one template.

### Media source (client-side, transient)

| Field | Type | Constraints | From |
| --- | --- | --- | --- |
| `mode` | enum `blob` \| `sha` | `blob` for a chosen file, `sha` for a library item | `media-entry.js` `source()` |
| `source` | string | blob URL or 64-char sha256 | `URL.createObjectURL(file)` / `item.sha256` |
| `filename` / `title` | string | the chosen file name or the library name | `file.name` / `item.name` |
| `family` | string | `image`/`audio`/`video`/`pdf`/`slides` | the media item |
| `size` | number | informational | the file/item |

**Relationships**: Form preview payload → Preview fragment (one per request, read-only). Media
source → media host in the fragment (one host, optionally inline). An unsaved slides source is
imported to the Media Library before the fragment is built, so its `mode` becomes `sha`.

**Validation**:
- A text preview requires non-blank text; the form disables Preview otherwise. A missing `entry`
  falls back to the form's text/mode with no saved split.
- A scripture preview requires `book_translation`, `chapter` and `verse_start`; otherwise 400.
- A song preview requires `song` and at least one verse; otherwise 400.
- An unknown `kind` is 400. A malformed/non-object JSON body is 400.
- A media preview requires a chosen file or library item; the form disables Preview otherwise, and
  a missing source shows the status line rather than an empty dialog.

**State transitions**: none persistent. The payload is built per click, the fragment is rendered
per response, and the media source is revoked with the dialog (`revokeInlineContent` for blob
URLs). An unsaved slides file moves from `blob` to `sha` after the import, then the entry stays
unsaved.

## Invariants

- A modal preview fragment is always rendered with `editor_enabled=False` and
  `preview_readonly=True`, so a text split carries `data-can-edit="false"` and an empty `save_url`.
- A text fragment's `breaks_json` is the saved split only when the line shape is unchanged;
  otherwise it is `null` and `reset_notice` is true.
- A passage or song fragment contains no `data-can-edit` attribute.
- A media host has exactly one of the five host attributes and, when inline, `data-preview-inline="true"`.
- No preview request carries a save URL or a write intent; the endpoint is read-only and
  `@require_POST` but performs no save.

## Not modelled

- The transient `ServiceEntry` built by `_modal_entry` for scripture/song is unsaved and not an
  entity of the data model; it exists only to reuse `_entry_preview`.
- The slides import is a Media Library write (a new library row/asset), not modelled here; the
  entry itself remains unsaved and no Save is sent.
- Blob URLs are ephemeral browser handles and are revoked on dialog close; they are not stored.