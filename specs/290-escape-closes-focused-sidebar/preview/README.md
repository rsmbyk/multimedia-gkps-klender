# Preview: Escape closes the focused sidebar

**Spec**: `specs/290-escape-closes-focused-sidebar/spec.md`
**Shape**: `static`
**Open**: `specs/290-escape-closes-focused-sidebar/preview/index.html` opened directly

## Run

```sh
none: open the file directly
```

A keyboard specimen, not a visual one. It carries the shell's two columns (the left list of
services, the right list of that service's contents) with the real class names and the proposed
Escape rule, so the four focus states can be reached by hand. It is not the app: no fetches, no
server-rendered context.

## States to try

| State | How to reach it | What should happen |
| --- | --- | --- |
| ring on a left-list row | `Ring on a left-list row`, then Escape | left column closes, right column stays open, focus moves to the Tata Ibadah rail tile |
| ring on a right-list row | `Open both`, `Ring on a right-list row`, then Escape | right column closes, left column stays open, focus moves to the rail tile |
| ring on the stage | `Open both`, `Ring on the stage`, then Escape | nothing closes, focus stays on the stage |
| ring outside both lists | `Ring on the body`, then Escape | nothing closes |
| today's behaviour | tick `Simulate today`, then Escape with any ring | both columns close, focus moves to the rail tile |
| filter with text | click into the left filter, type, then Escape | the filter clears and neither column closes |
| empty filter | clear the filter, then Escape | the left column closes, the right stays open, focus moves to the rail tile |

## What a static page cannot show

Anything that fetches — server-rendered context, the API, uploaded media. This slice changes only
the Escape rule and focus return on the existing page, so the specimen exercises the rule directly;
the live app carries the regression proof.

## What is not a preview

A screenshot, a static image and a recording are not previews.