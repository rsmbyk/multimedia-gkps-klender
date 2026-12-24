---
id: ITEM-303
status: done
title: 'A text option previewed from the Generate chooser is read-only'
type: fix
priority: P2
effort: S
created: 2026-12-12
updated: 2026-12-12
spec: specs/279-chooser-preview-read-only
branch: feat/279-chooser-preview-read-only
pr: #715
issue: #714
closed_at: 2026-12-12
closed_reason: merged into develop (PR #715)
bump: patch
release_version: 1.52.0
---

# ITEM-303: A text option previewed from the Generate chooser is read-only

## Summary

The Generate chooser offers each choice option a Preview. That preview shows a candidate
option, not an entry being edited, so its text screen split and screen mode must not be
changeable from it: every Add/Remove gap is disabled, the screen-mode control is replaced by
a read-only label, and no save request is sent. The option's text and its saved/default split
still show, and the Generate modal and chooser stay open. An ordinary multi-line text
entry's own preview on the template page keeps its editing affordances; an ordinary
single-screen text entry's own preview is read-only. The preview source also refuses to save a
read-only split even if a future caller reaches `saveBreaks`.

## Notes

- The read-only state is carried by the existing preview contract: `_preview_src.html` sets
  `data-can-edit="false"` for chooser options (`preview_readonly=1`) and for page-level text
  blocks (the view supplies the flag: an option or an ordinary single-screen entry);
  `wireSplit` already disables gaps and hides the mode control from that flag. A read-only
  single-screen option or entry has no gap rows, because it has one screen.
- No route, server view, model field, colour literal or new payload key. The only JS change is
  a guard in `saveBreaks` for a non-editable split.
- The e2e covers the three read-only option states, the editable ordinary multi-line and the
  read-only ordinary single-screen, including the two-break option; the app viewer tests cover
  viewer read-only for ordinary entries and the chooser option. The static preview shows the
  same panels.

## Acceptance sketch

- Given a text choice with a default multi-line option, when its Preview opens, the text and
  default split show, no gap is editable, the mode control is hidden, the footer reads
  `Multi-line`, and the generate modal remains open.
- Given a single-screen option, when its Preview opens, the text shows as one screen, there are
  no gap rows, the footer reads `Single-screen`, and the generate modal remains open.
- Given an option with a saved custom break, when its Preview opens, the saved gap reads
  `Remove break`, the other eligible gaps read `Add break`, all are disabled, the footer reads
  `Custom breaks`, and the generate modal remains open.
- Given Escape from any read-only preview, only the preview closes; the chooser layer and the
  generate modal stay open.
- Given an ordinary multi-line text entry, when its Preview opens, its gaps are enabled, its
  footer control is present, and it remains editable. Given an ordinary single-screen text
  entry, its preview is read-only: no editable gaps, the mode control hidden, and the
  `Single-screen` label.

## Links

- Spec: [279](../specs/279-chooser-preview-read-only/spec.md)
- Related: spec 167 FR-013/FR-015 (`specs/167-tata-ibadah-templates/spec.md`), spec 069
  (`specs/069-manual-text-screen-breaks/spec.md`), spec 079
  (`specs/079-unified-text-screen-mode/spec.md`)