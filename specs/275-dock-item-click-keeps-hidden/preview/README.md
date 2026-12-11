# Preview: Dock item click keeps hidden words

**Spec**: `specs/275-dock-item-click-keeps-hidden/spec.md`
**Shape**: `static`
**Open**: `specs/275-dock-item-click-keeps-hidden/preview/index.html` opened directly

## Run

```sh
none: open the file directly
```

The page links the repo's real `tokens.css` and `obs-dock.css` and copies the runner head (eye
button included) and entry-list markup from `reading/obs_dock.html`. Its script is a small
simulation of the two item-click moves — today's (`on` forced true) and the candidate's (`on`
carried through) — driving the real eye button's pressed face and a mock projector stage.

## States to click through

| State | How to reach it | What to look for |
| --- | --- | --- |
| shown | default state | words on the stage, eye unpressed ("Hide words") |
| hidden | press the eye in the dock head | stage black, eye pressed ("Display this service") |
| before | `Before`, hide the words, expand entry 2, click a screen row | the row jumps **and the words come back** (today's defect) |
| after | `After`, hide the words, expand entry 2, click a screen row | the row jumps, the words **stay hidden**, the eye stays pressed |
| Next band | `After`, hide the words, click the bold Next row in the readout flow | (the band is a list-level slot in the real dock; the preview's rows carry the same rule) |
| responsive | resize below 720 px | dock and stage stack; nothing reflows inside the dock |

## Live or static

**Static** — one HTML page assembled from the project's real templates, class names and
stylesheets, opened directly. It cannot show the real display-state broadcast between tabs; the
shipped behaviour is verified live by the slice's E2E probe (dock + projector pages in one
browser context).

## What is not a preview

A screenshot, a static image and a recording are not previews.
