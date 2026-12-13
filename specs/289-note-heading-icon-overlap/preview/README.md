# Preview: Note heading icon overlap

**Spec**: `specs/289-note-heading-icon-overlap/spec.md`
**Shape**: `static`
**Open**: `specs/289-note-heading-icon-overlap/preview/index.html` opened directly

## Run

```sh
none: open the file directly
```

Specimens are assembled from the project's real reading-stage and Generate
markup and stylesheets (`preview/assets/` carries copies of `tokens.css`,
`components.css`, `generate.css` with the candidate note-column rules
appended, the spec 280 practice).

## States to click through

| State | How to reach it | What to look for |
| --- | --- | --- |
| default | open the file | Panel 1: note heading clear of its icon in the 64px column; scripture control unchanged |
| narrow | shrink the window to ≤520px | Note column drops to 60px with the icon, as scripture/song do |
| generate row | panel 2 | Fixed note row heading starts clear of the icon at 64px |

## Live or static

**Static** is one or more HTML pages assembled from the project's real templates, class names, stylesheets, tokens and assets, opened directly. It is a preview, not a fallback — no reason sentence, and no server of its own.

**What a static page cannot show:** anything that fetches — server-rendered context, the API, uploaded media. A slice that changes one of those is previewed live.

This slice changes only CSS classes/rules on already-rendered rows; the
pinned unit tests (`tatib__item--note` in the rendered stage, the column
rules in both stylesheets) carry the regression proof the owner directed
instead of a browser E2E lane.

## What is not a preview

A screenshot, a static image and a recording are not previews.
