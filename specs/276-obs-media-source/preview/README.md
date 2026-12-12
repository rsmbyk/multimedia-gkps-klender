# Preview: OBS media source transport

**Spec**: `specs/276-obs-media-source/spec.md`
**Shape**: `static`
**Open**: `specs/276-obs-media-source/preview/index.html` opened directly

## Run

none: open the file directly (it links the project's real
`static/styles/design/` sheets by relative path).

## States to click through

| State | How to reach it | What to look for |
| --- | --- | --- |
| default (song, today) | open the file | bait strip only; no media controls |
| PDF fit-width, pad row in | scenario **PDF FIT-WIDTH**, then hold the joystick nub displaced | page strip in the bait slot, FIT chip, pad row morphed in above transport; content scrolls by rate, stops dead on release |
| PDF contain, pad row out | scenario **PDF CONTAIN**, or cycle FIT back to contain | pad row gone; no overflow |
| image, bytes missing | scenario **IMAGE MISSING** | transparent stage stand-in; byte state in transport; no pad row |
| video playing + guard | scenario **VIDEO PLAYING**, then next/prev arrow | PAUSE/STOP in transport; switch prompt; Escape/stay keeps playing |
| video paused by confirm | **PAUSE & SWITCH** in the prompt, then PLAY | frozen frame held; play resumes in place |
| responsive | narrow the window | dock column wraps under the stage; transport rows keep their order |

## Live or static

**Static**: assembled from the project's real dock markup classes
(`dock__transport`, `transportrow`, `transchip`, `baitstrip`/`bait`,
`navpair`/`navbtn`) and stylesheets (`tokens.css`, `obs-dock.css`), with the
slice's new markup (page strip in the bait slot, fit chip, conditional pad
row, video transport) added in place. Fit/pan arithmetic mirrors spec 158's
projector math; the joystick is a working spring-back rate control.

**What a static page cannot show:** anything that fetches — server-rendered
context, the API, uploaded media. This slice changes all three (companion
bytes, projector islands), so per SDD-06 its fetching behaviour is verified
live at Implement/Converge and by the Plan Phase 0 OBS spike, not by this
page. This preview proves only layout, states, motion and the pan/fit math
in a browser at OBS source size. That tier gap is named at gate 1 for the
owner to accept or reject.

## What is not a preview

A screenshot, a static image and a recording are not previews.
