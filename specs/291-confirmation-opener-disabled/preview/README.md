# Preview: Confirmation opener disabled

**Spec**: `specs/291-confirmation-opener-disabled/spec.md`
**Shape**: `static`
**Open**: `specs/291-confirmation-opener-disabled/preview/index.html` opened directly

## Run

```sh
none: open the file directly
```

Specimens are assembled from the project's real Edit-header and
Generate-footer markup and stylesheets (`preview/assets/` carries copies of
`tokens.css`, `components.css` and `generate.css`, unmodified — the spec
280/289 practice). Both buttons' disabled paints already exist in those
sheets (spec 266); this slice changes no CSS.

## States to click through

| State | How to reach it | What to look for |
| --- | --- | --- |
| copy enabled | open the file, panel 1 first row | Header button at rest (34px, 8px radius); hover/focus/active reachable |
| copy disabled | panel 1 second row | Same button at opacity .45 with `not-allowed` cursor — the state it holds while its confirmation (or Leave guard) is up |
| generate enabled | panel 2 first row | Footer **Create** at rest (38px, `--active-bg` fill); hover/focus reachable |
| generate disabled | panel 2 second row | **Create** on the `--divider` fill with `--head-ink` text — the state it holds while the create confirmation is up |
| accept after failure | panels 1–4 | The confirmation's own accept/Delete button disabled in the same `--divider` or danger paint — the state after a failed request, held until the dialog closes (Clarify, FR-003) |
| sidebar delete | panel 3 | Row Edit/Delete 26px at opacity .45 while the delete confirmation is open |
| preview + media remove | panel 4 | Mode button and 36px Remove disabled while their confirmations are open, with their accepts disabled after failure |
| responsive | resize the window | Nothing moves: no geometry changes at any width |

## Live or static

**Static** is one or more HTML pages assembled from the project's real templates, class names, stylesheets, tokens and assets, opened directly. It is a preview, not a fallback — no reason sentence, and no server of its own.

**What a static page cannot show:** anything that fetches — server-rendered context, the API, uploaded media. A slice that changes one of those is previewed live.

This slice changes no fetching surface; it changes only the disabled state
timing of two already-rendered buttons. The live lock/unlock behaviour across
every close route is proven by the Playwright E2E lane the plan declares —
the static specimens prove only that the two states paint as specified.

## What is not a preview

A screenshot, a static image and a recording are not previews.
