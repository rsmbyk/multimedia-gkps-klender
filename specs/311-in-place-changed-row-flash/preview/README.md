# Preview: only changed rows flash

**Spec**: `specs/311-in-place-changed-row-flash/spec.md`
**Shape**: `static`
**Open**: `specs/311-in-place-changed-row-flash/preview/index.html` opened directly

## Run

none: open the file directly

## States to click through

| State | How to reach it | What to look for |
| --- | --- | --- |
| default | open the file | Four demos: songbook sidebar, service stage entry edit, service stage add, contents list |
| before fix | press each "before fix" button | Every row or entry flashes (`row-flash` or `tatib__flash`) — the reported defect |
| after fix | press each "after fix" button | Only the edited row or entry flashes; renumbered and reordered rows stay calm and slide |
| added stage entry | press "Add entry — after fix" in demo 3 | New entry enters, then flashes `tatib__flash`; its new contents row enters, then flashes `row-flash`; existing entries and renumbered contents rows carry no flash |
| renumbered contents | press "Add entry — after fix" in demo 4 | New row enters, then flashes `row-flash`; renumbered rows carry no flash |
| reduced motion | OS setting `prefers-reduced-motion: reduce`, then replay | No slide or enter motion; flash colour only on the edited row or entry |

## Live or static

**Static** is one HTML page assembled from the product's real tokens, `components.css`,
row classes and cue classes, opened directly.

**What this page cannot show:** the real same-page save response and the reconciler diff.
Those are verified by `tests/e2e/test_inplace_updates.py` after gate 1 and gate 2.
