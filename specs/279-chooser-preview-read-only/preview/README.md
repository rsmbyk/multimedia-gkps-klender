# Preview — the Generate chooser's text preview is read-only

Preview: `specs/279-chooser-preview-read-only/preview/index.html` — five static panels built
from the app's preview modal markup, the real preview split classes and the project's tokens
(`static/styles/design/tokens.css`, `static/styles/design/components.css`). It is a static
comparison page, not a second app; the e2e drives the real page.

## Panels

1. **Doa Damai · Multi-line · read-only** — a 3-line option with the default pairing. Two gap
   rows exist; only after line 2 is marked (`Remove break`), after line 1 is disabled and shows
   no hover label or marker. The footer shows the `Multi-line` label, no control.
2. **Doa Perubahan · Custom breaks · read-only** — a 4-line option with a saved break after
   line 1. Three gap rows; only after line 1 is marked. The footer shows `Custom breaks`.
3. **Doa Singkat · Single-screen · read-only** — a 2-line option with no gap rows at all.
   The footer shows `Single-screen`.
4. **Doa Penutup · Multi-line · editable** — an ordinary text entry with the same 3-line
   default pairing. The gaps are enabled and the footer keeps the 42px screen-mode control
   with Multi-line selected.
5. **Doa Lain · Single-screen · read-only (ordinary entry)** — an ordinary single-screen
   Text entry. It has no gap rows and the footer shows `Single-screen` with no control.

## How to drive it

1. Open the file above (or `::preview{file=...}` in the desktop chat).
2. Switch with the toolbar button between light and dark. The tokens are the project's.
3. Read each panel's footer: a read-only panel has a label only; the editable multi-line
   panel keeps the 42px control.
4. Read each gap: read-only gaps are non-interactive (`pointer-events: none` on the gap in
   the template/CSS), so the hover cannot fire at all; the test still forces the gap enabled
   under the pointer to check the CSS marker/label suppression, then restores it. The static
   page shows the gap labels for legibility; the real app reveals the editable prompt on
   hover/focus.

## Measured numbers

At 1440×900 from the e2e:

- Read-only footer: **44.5px** (13px label + 12px top/bottom padding, no 42px control).
- Editable footer: **67px** (42px control + 12px top/bottom padding + 1px border).
- Read-only gap hover: the real read-only gap has `pointer-events: none`, so it is not
  hoverable; the test forces it enabled with `pointer-events: auto` under the pointer
  (Chromium does not match `:hover` on disabled controls, so the test enables it, checks, then
  restores disabled), and the `::before` is `border-top-style: none` and
  `background: none`; the disabled label opacity is `0`.
- Doa Damai (3 lines, multi-line, default): 2 gap rows, 1 set, `aria-pressed` after line 2.
- Doa Perubahan (4 lines, custom `[1]`): 3 gap rows, 1 set, `aria-pressed` after line 1.
- Doa Dua (4 lines, custom `[1,3]`): 3 gap rows, 2 sets, `aria-pressed` after lines 1 and 3.
- Doa Singkat (2 lines, single-screen): 0 gap rows.
- Ordinary Doa Penutup (3 lines, multi-line, editable): 2 gap rows, enabled; footer 67px.
- Ordinary Doa Lain (3 lines, single-screen, read-only): 0 gap rows; footer 44.5px.

The text and split geometry are unchanged by the read-only state; only the controls and the
footer's height differ.

## Files

- `preview/index.html` — this static preview.
- `multimedia/web/templates/reading/_preview_src.html` — the preview split; the
  `preview_readonly` flag and the single-screen read-only gap suppression live here.
- `multimedia/web/templates/reading/_generate_modal.html` — passes `preview_readonly=1` for
  chooser options.
- `multimedia/web/templates/reading/tatib.html` — the view supplies `preview_readonly` for
  page-level text blocks (an option or an ordinary single-screen entry); the template passes
  it to the preview source.
- `static/web/preview.js` — disables gaps and hides the mode control when `can-edit` is false;
  `saveBreaks` now returns unless the split is editable.
- `static/styles/design/components.css` — a read-only split's gaps are non-interactive
  (`pointer-events: none`) and draw no hover marker or label (`border-top: 0;
  background: none; cursor: default`); the page loads it as `?v=7`.
- `tests/e2e/test_tatib_templates.py` — `test_a_chooser_text_preview_is_view_only` drives the
  real page and checks four read-only option states (including custom `[1,3]`), the editable
  ordinary multi-line, and the read-only ordinary single-screen; it asserts the real read-only
  gap is not hoverable (`pointer-events: none`), then forces it enabled under the pointer and
  checks the label and marker are gone.