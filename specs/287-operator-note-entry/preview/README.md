# Preview: Operator note entry

**Spec**: `specs/287-operator-note-entry/spec.md`
**Shape**: `static`
**Open**: `specs/287-operator-note-entry/preview/index.html` opened directly

## Run

```sh
none: open the file directly
```

Specimens are assembled from the project's real editor, dock, projector and
overlay markup and stylesheets (`preview/assets/` carries copies of
`tokens.css`, `components.css`, `obs-dock.css`, `obs-overlay.css`,
`projector.css`, `fonts.css`). The proposals under review are the note kind
itself: its folded-page glyph, the fifth add button and empty-service tile,
and the note stage heading carrying that glyph.

## States to click through

| State | How to reach it | What to look for |
| --- | --- | --- |
| default | open the file | Panels 1–8: editor contents, empty tiles, dock with the note live, projector blank stage + cue, overlay empty |
| empty | panel 2 (empty service tiles) | Five 52px tiles in a 300px row; panel 3's blank form with Save/Preview disabled |
| error | type then clear the note text in panel 3 | Save/Preview disable again; no entry can be saved blank |
| filled/enabled | type in panel 3, or read panel 4 | Buttons enable with text; Edit form carries the saved line |
| hover | hover a cue running label (panels 6–7) | Still copy truncates with `…`; hover scrolls the full line |
| live/next | panels 5–7 | Dock live row + Rest item; cue prefix on the note (6) vs next segment before it (7) |
| loading | n/a | The note adds no fetch or loading state |
| responsive | narrow the window (dock header at 320px) | Dock header wraps inside its box; panels restack below 900px |
| reduced motion | Reduced-motion cue toggle, or OS setting | Cue label keeps the still copy only |
| dark theme | Dark theme toggle (editor/dock panels) | Tokens flip; projector stage stays pinned dark by design |

## Live or static

**Static** is one or more HTML pages assembled from the project's real templates, class names, stylesheets, tokens and assets, opened directly. It is a preview, not a fallback — no reason sentence, and no server of its own.

**What a static page cannot show:** anything that fetches — server-rendered context, the API, uploaded media. A slice that changes one of those is previewed live.

This slice's preview is static by that rule's letter only where nothing
fetches: the specimens paint fixed sample entries. The behaviour that does
fetch or depend on server state — saving a note, generation carry, live
stepping through the shared display state, search indexing — is proved at
Implement by the spec's E2E, not by this page. Panel 3's enable-on-type is a
two-line specimen script mirroring the text form's guard.

## What is not a preview

A screenshot, a static image and a recording are not previews.
