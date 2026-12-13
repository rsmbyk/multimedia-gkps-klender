# Data Model: Note heading icon overlap

**Spec**: `specs/289-note-heading-icon-overlap/spec.md`

No entity, field or schema changes. For completeness, the one in-memory shape
that changes is the reading stage item for a note (`_tatib_stage` in
`multimedia/web/reading/views.py`):

| Key | Before (spec 287) | After (spec 289) |
| --- | --- | --- |
| `title` | the note text | `''` (untitled-text shape) |
| `paras` | `[]` | `_clamped_paragraphs(text)` — voice/mark/text dicts, clipped path as text |
| `clipped` / `preview` | `False` / `None` | from the clamp, preview on clip as text entries |
| toc `label_lines` / `titled` | `[text]` / `True` | `_label_lines(text)` / `False`; label unchanged for one-line notes |

## Invariants

- `ServiceEntry.resolve()` for NOTE stays `('', '')` (spec 287 D002); stage
  body text comes from the row's `text` in the builder only.
- The icon span renders for a note regardless of heading presence.

## Not modelled

- Nothing new: the modifier class and its padding rules are presentation.
