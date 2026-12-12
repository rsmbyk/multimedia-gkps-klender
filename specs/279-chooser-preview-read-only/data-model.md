# Data Model: a text option previewed from the Generate chooser is read-only

**Slice**: `specs/279-chooser-preview-read-only` · **Card**: ITEM-303

## No schema, model or migration change

The read-only state is a render-time flag on the preview source, not a new field:

- `_preview_src.html` renders `data-can-edit="false"` when `preview_readonly` is passed or
  `editor_enabled` is false. `preview_readonly` is a template include variable, not a model
  field. It is `1` for a chooser option and supplied by the view for a page-level text block:
`row.parent_id` or an ordinary single-screen text entry; false for a multi-line ordinary entry
and other preview kinds. The template passes the flag to the partial.
- The option's stored text, `default_screen_mode` and `screen_breaks` are unchanged. The
  preview reads them; it does not write them.
- The preview dialog's existing contract is unchanged: `.preview__split` carries
  `data-screen-breaks`, `data-default-screen-mode`, `data-screen-state-signature`,
  `data-text-signature`, `data-save-url` and `data-can-edit`; `[data-break-after]` rows carry
  the break position and `aria-pressed`; the footer carries `[data-mode-readonly]` and
  `[data-preview-screen-mode]`.
- `saveBreaks` gains an early return for a non-editable split. It still writes the same
  endpoint/payload when the split is editable; no new route or payload key.

## Entities

### Chooser option preview source
- Template context: `option` (a text option), `preview_readonly=1`, `default_screen_mode`,
  `screen_breaks`; no persistence.
- Rendered: `.entry__preview-src[data-preview-for="<anchor>"]`, `.preview__split`,
  `[data-break-after]` rows, footer.
- State: read-only for every role.

### Page-level option preview source
- Template context: `item` (entry/option), `option_of`, `default_screen_mode`;
  `preview_readonly=item.option_of`; no persistence.
- Rendered: the same partial, first in document order before the generate modal.
- State: read-only for a chooser option; editable only for a multi-line ordinary entry.

### Ordinary page-level entry preview source
- Template context: `item`, `option_of`, `default_screen_mode`;
  `preview_readonly=item.option_of or item.default_screen_mode == 'single_screen'`;
  no persistence.
- State: editable multi-line for an editor; read-only single-screen; viewer read-only in both.

### Preview split
- `data-screen-breaks`, `data-default-screen-mode`, `data-screen-state-signature`,
  `data-text-signature`, `data-save-url`, `data-can-edit`; `[data-break-after]` rows carry the
  break position and `aria-pressed`; no persistence.
- State: read-only single-screen has zero gap rows; editable single-screen may have them.

### Read-only footer
- `[data-mode-readonly]` label; `modeControl.hidden = !canEdit`; no persistence.

### Save guard
- `saveBreaks` returns unless `split.dataset.canEdit === 'true'`; no persistence.

## Invariants

- A chooser option source is read-only in both the page-level and generate-modal copies.
- An ordinary text entry source is editable for an editor and read-only for a viewer; an
  ordinary single-screen entry is read-only for both.
- A read-only single-screen option has zero `[data-break-after]` rows; an ordinary
  single-screen entry is read-only and also has zero gap rows after the slice.
- No request is made from a read-only split: the gap buttons are disabled, the mode control is
  hidden, and `saveBreaks` returns before the fetch.

## Not modelled

- No database model, route, endpoint or payload; the read-only state is template context and DOM.
- No new field on `ServiceEntry`, `ChoiceOption` or any other model.