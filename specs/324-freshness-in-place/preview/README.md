# Preview: freshness updates the page in place (spec 324)

**Spec**: `specs/324-freshness-in-place/spec.md`
**Shape**: `static`
**Open**: `specs/324-freshness-in-place/preview/index.html` opened directly

## Run

none: open the file directly.

## What the preview shows

The reading page's real wrapper `<article class="read" id="read" data-page-kind="service"
data-page-id="12" data-page-version="5">`, its head, two real `section.tatib__item` rows
(`h2.read__sec`, `p.tatib__tx`, `span.entry__acts` with `button.entry__ctrl`) built from
`tatib.html`'s markup, the shipped stylesheets (`tokens.css`, `components.css`,
`generate.css` by relative path) and the shipped `#freshnessBadge` markup copied from
`base.html`. The bar at the bottom is preview chrome only.

Two modes, switched in the bar:

| Mode | What a save from another computer does |
| --- | --- |
| **Today — invalidate (spec 258)** | the page sets `data-page-stale="true"` on `<html>`, closes the open dialog, disables every enabled `#read` button, and shows `#freshnessBadge` with `This page was edited elsewhere.`; the operator must press Reload |
| **Spec 324 — update in place** | the badge first reads `This page was edited elsewhere — updating…` while the page fetches its own URL, then the text of `Votum` becomes the edited one, `#read[data-page-version]` moves 5 → 6, the badge hides, no control was disabled — **even while an editor dialog is open**: the page updates behind it and the dialog's typed text is untouched |

## Controls

| Control | Action | What to look for |
| --- | --- | --- |
| **Another computer edits the service** | bumps the simulated server version and runs one poll 300 ms later (the real interval is 10 s) | Spec 324 mode: the updating badge, then the new text by itself, badge hidden, controls untouched. Today mode: the badge, the buttons go dim |
| **Another computer removes entry 1** | the other computer deletes the entry the dialog edits | Spec 324 mode: the page updates and **the open dialog for entry 1 closes at once** (FR-005); a dialog for any other entry would stay open |
| **The update fetch fails** | toggles the simulated failed fetch (offline / 5xx) | Spec 324 mode: after the edit the badge stays and **today's invalidation** applies (buttons disabled, an open dialog closes); **Poll now** with the toggle off retries and swaps the content, clearing the invalidation |
| **Poll now** | one poll, as the 10 s timer would | the retry path of the failed update, and the «same version» no-op |
| **Edit "Votum" (entry 1)** | opens the editor dialog for entry 1 | type in the textarea, then **Another computer edits the service** while it is open: the page behind updates, the dialog stays open with your typed text. Then press **Save**: the stale version is refused (**409 conflict**) — the dialog shows `This record changed. Reopen it and try again.`, re-opens the entry with the fresh content keeping your typed text, and one more **Save** applies it |
| the badge's **Reload** | the shipped in-place reload | the content swaps, the badge hides, the buttons come back; works in the fallback invalidation too |
| the readout line | always visible | page version, server version, updates, reloads, controls disabled yes/no, badge state and its text, dialog state, conflict saves, whether an update is in flight |

The dialog's re-open in the preview is simplified: it appends the fresh content to the typed
text (so the field visibly holds both), where the real re-open reloads the entry form at the new
version with the operator's text kept. While a modal dialog is open the preview bar cannot be
clicked (the dialog swallows pointer events); `window.__pv324.edit()` / `.remove()` / `.poll()` /
`.save()` / `.type(text)` / `.reload()` in the console drive the same calls.

## What a static page cannot show

The real `/freshness/page/` poll and its fences (generation token, pending writes, save
refreshes, reorder baselines, malformed payloads), the real 409 response and the real form
re-open — the preview drives both by hand; the real timing and fences are verified by the
slice's Playwright test module at Implement/Converge. The final badge wording is settled at
Implement.

## What is not a preview

A screenshot, a static image and a recording are not previews.
