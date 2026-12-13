# Preview — the next-screen congregation cue

> Acceptance preview: the **real projector page** at `http://127.0.0.1:8766/projector?service=336`
> (slice worktree on port 8766, seeded preview service), with the mark implemented in the
> worktree. This static mock is a fallback for reading the cue in isolation.

Static mock at `specs/288-next-screen-cue/preview/index.html`. It is the projector's
corner cue at its real size, built from the project's own `tokens.css`, `fonts.css` and
`projector.css`, with the proposed `.cue-congregation` rule carried in the page's own
`<style>` and ported into `static/styles/design/projector.css` (the real page). The words
are scaled down so the preview pane fits; the cue is not.

## States

| State | How to reach it | What it shows |
| --- | --- | --- |
| Next screen has a congregational line | The page opens here; or click **Next screen: `J: Amin.`** | The speech-bubble mark sits at the bottom right as part of the right-edge shortcuts control, immediately left of the keyboard-shortcuts button in the same 34×24px box (outside the cue), kept in bright `--on`; the cue text and the next-entry arrow are unchanged. |
| Next screen has no congregational line | Click **Next screen: `P: ...`** | The mark is gone (`display: none`); the cue is exactly the current cue, with the same progress and next-entry label. |

Both states are also captured by the probe at 1440, 900, 600 and 375px wide. The real
page shows the same two states: screen 0 (`P: Marilah...`, next screen `J: Amin.`) shows
the mark; screen 1 (`J: Amin.`) hides it. The seeded service's screen 6 (the rest before
`Berdiri`) shows the mark because the next screen starts a new entry with a congregational
line.

## Run

```bash
/home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python \
  specs/288-next-screen-cue/preview/probe.py
```

Run it from the slice worktree. The page is self-contained except for the three
stylesheets above, which resolve relatively.

## Probe results

`probe.py` measures the mark in both states at 1440×700, 900×700, 600×700 and 375×700,
writes `shots/cue-<width>-<state>.png`, and checks: the mark is shown only in the
congregational state; it is a 34×24 box with a 34×24px SVG (the keyboard button's box); its
colour is bright `rgb(232, 228, 220)` (`--on`); its
accessible label is `Next screen has a line for the congregation`; the next-entry button
stays visible; and the cue does not overflow.

Recorded result: **8/8 rows, no failures.** The mark is a 34×24 box with a 34×24px SVG at every width, sits 8px left of the keyboard-shortcuts button and aligned with it, the cue stays inside its right constraint, and the next-entry and keyboard buttons remain visible. The screenshots are in `preview/shots/` (gitignored).

## What this preview does not show

The static mock is a fallback. The acceptance preview is the real page, where
`static/web/projector.js` computes the immediate next screen's voice and toggles the mark on
every screen move and service refresh; the worktree build above is measured on that page.
The repo e2e test `tests/e2e/test_projector_cue.py` covers the same states in CI.