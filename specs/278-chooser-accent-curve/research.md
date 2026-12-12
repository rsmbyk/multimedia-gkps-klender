# Research: The Generate chooser marker vs the notification accent

**Date**: 2026-12-12 · **Slice**: `specs/278-chooser-accent-curve` · **Card**: ITEM-302

## Current marker

`static/styles/design/generate.css` (~720–745):

```css
.choose__item { position: relative; overflow: hidden; }
.choose__item::before {
  content: ""; position: absolute; left: 0; top: 0; bottom: 0;
  width: 3px; background: var(--active-bg); opacity: 0;
  transition: opacity var(--ease); pointer-events: none;
}
.choose__item[data-chosen="true"]::before { opacity: 1; }
```

The 3px box cannot carry a 10px radius; the row's `overflow: hidden` clips it, leaving a
straight edge at the corner. Measured at 1440×900: the row is `531 × 80.2031`; the before is
`3 × 78.2` with `radius: 0px`; the accent runs as a straight slab from y+6 to y+78 at x 1–3.5.

## Notification

`static/styles/design/components.css` (~3410–3470):

```css
.edit-toast {
  border-left: 3px solid var(--toast-accent);
  border-radius: 10px; /* inherited surface radius */
  ...
}
```

The toast's accent is part of a full-size box, so the outer edge is the surface's 10px corner
and the inner edge the border's inner curve. Measured: `560 × 65.38`, 3px left border, 10px
radius; its left-edge profile starts at x+4 at the top and reaches x+0 by y+10, then tapers at
the bottom.

## Winning construction

```css
.choose__item { position: relative; overflow: visible; }
.choose__item::before {
  content: ""; position: absolute; top: -1px; left: -1px;
  width: calc(100% + 2px); height: calc(100% + 2px);
  box-sizing: border-box; background: transparent;
  border: 3px solid var(--active-bg);
  border-top: 0; border-right: 0; border-bottom: 0;
  border-radius: inherit; opacity: 0; transition: opacity var(--ease);
  pointer-events: none;
}
.choose__item[data-chosen="true"]::before { opacity: 1; }
```

The before border box equals the row box within 0.5px; only the left 3px is painted; the
radius is inherited. Measured in the static preview: row `440 × 63.40625`, before
`440 × 63.4062`, border `[0,0,0,3]px`, radius `10px`, background transparent; chosen opacity
1, pending/unchosen 0. The pixel profile matches the toast within 1px at both corners.

## Why not a 3px box

A 3px-wide box with `border-radius: 10px` clamps to a 3px radius (the smaller dimension), so
it cannot hold the 10px curve; `overflow: hidden` on the row clips the box to a straight edge.
A full-size layer with only the left border painted carries the row's own corner without
clipping.

## Theme values

Light: `--active-bg: rgb(28, 92, 60)`, chosen name `rgb(28, 92, 60)`; unchosen divider
`rgb(217, 214, 205)`. Dark: `--active-bg: rgb(124, 156, 240)`, chosen name the same; unchosen
text `rgb(245, 243, 238)`. No new literal; both use the token.
