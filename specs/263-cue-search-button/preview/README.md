# Preview: Go To search button in the projector corner cue

**Spec**: `specs/263-cue-search-button/spec.md`
**Shape**: `live`
**Open**: `http://127.0.0.1:8787/projector?service=312`

## Run

```sh
# From this worktree, with the repo's venv and the compose stack running:
eval "$(python specs/263-cue-search-button/preview/db_url.py)"
/home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python manage.py collectstatic --noinput
/home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python manage.py runserver 0.0.0.0:8787 --noreload
```

The comparison base (commit `868832ce`) is served the same way from
`~/.hermes/worktrees/multimedia-gkps-klender/gkps-263-base` on port 8788. The helper prints a
shell `export` and reads the database URL from the running compose container at call time; it
stores no credential on disk.

## States to click through

| State | How to reach it | What to look for |
| --- | --- | --- |
| Rest | Open service 312 at 1920×1080 | Magnifier immediately right of the service-list icon, same 24px band and muted colour |
| Hover | Move the pointer over the magnifier | Colour and fill match the service-list button's hover |
| Active | Press and hold on the magnifier | Colour and fill match the service-list button's `:active` |
| Open | Click the magnifier | Go To panel opens, input focused, `aria-expanded="true"` |
| Close | Press Escape, or click at the magnifier while open | Panel closes through its own overlay, `aria-expanded="false"` |
| Keyboard parity | Press `G` with the panel closed | Same panel and same `aria-expanded` state as the button |
| Empty | Open service 323 (no entries) | Button still painted at x=58, 24×24, and still opens Go To |
| Loading | Open Go To before the index is ready | Existing "Loading search…" line and spinner; no new button spinner |
| Audio locked | Open a service with a playing recording and click the button | Nothing opens; the recording continues |
| Corner hidden | Press `C` | Button disappears with the cue; `C` restores it |
| Narrow | Resize to 1280×720 | Button keeps its 24×24 box and 2px gap; cue text still ellipsises |

## Evidence

`preview/probe.py` drives both live routes and writes compact JSON lines for each state plus
screenshots under `preview/shots/`. It produced the numbers frozen in the spec's `## UI/UX`.

## Live or static

**Live** is served from the project: its own route, components and tokens, running.

**Static** is one or more HTML pages assembled from the project's real templates, class names,
stylesheets, tokens and assets, opened directly. It is a preview, not a fallback — no reason
sentence, and no server of its own.

**What a static page cannot show:** anything that fetches — server-rendered context, the API,
uploaded media. A slice that changes one of those is previewed live.

## What is not a preview

A screenshot, a static image and a recording are not previews.
