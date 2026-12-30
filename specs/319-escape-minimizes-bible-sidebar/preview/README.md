# Static preview — Escape minimizes the Bible book sidebar (spec 319)

**Static preview at** `specs/319-escape-minimizes-bible-sidebar/preview/index.html`
Open it directly in a browser (no server). It is a state preview assembled from the
repo's real tokens and class names; it is not a pixel-fidelity copy of the reading page,
and it cannot show server-rendered context or fetches. The real page is verified by the
E2E tests after implementation.

## What it shows

The Alkitab book sidebar has three states (`open` → `mini` → `closed`). Escape on the
first list while open now minimizes it (`data-nav=mini`) and leaves the chapter list
(`data-ch=open`) open. From `mini`, Escape closes it (`closed`). The other sections
(Kidung, Tata Ibadah) still close; the contents list closes only itself; the stage,
body and rail close nothing; a `<dialog>` owns Escape; and below 1272px the whole drawer
stack closes.

## States reachable by hand

Use the buttons in the lower right, then press the real **Escape** key (or the
**Press Escape** button, which dispatches on the current focus without moving it).

| Setup | Before Escape | After Escape |
| --- | --- | --- |
| Alkitab open + book row | `nav=open`, `ch=open`, focus book | `nav=mini`, `ch=open`, focus Alkitab rail |
| Mini + mini row | `nav=mini`, `ch=open`, focus book | `nav=closed`, `ch=open`, focus Alkitab rail |
| Contents row | `nav=open`, `ch=open`, focus chapter | `nav=open`, `ch=closed`, focus Alkitab rail |
| Stage focus | `nav=open`, `ch=open`, focus `#read` | unchanged |
| Kidung + book row | Kidung, `nav=open`, `ch=open`, focus book | Kidung `nav=closed`, `ch=open`, focus Kidung rail |
| Tata Ibadah + book row | Tata Ibadah, `nav=open`, `ch=open`, focus book | Tata Ibadah `nav=closed`, `ch=open`, focus Tata Ibadah rail |
| Narrow + drawer stack | `data-narrow`, `nav=open`, `ch=open`, focus book | all `closed`, focus Alkitab rail |
| Filter with text | `nav=open`, `ch=open`, filter = `gen` | filter cleared, `nav`/`ch` unchanged |
| Empty filter | `nav=open`, `ch=open`, filter empty | `nav=mini`, `ch=open`, focus Alkitab rail |
| Open dialog | dialog open, sidebars open | dialog closed, sidebars open |

The readout (bottom left) shows `section`, `data-nav`, `data-ch` and the focused element
after every change.

## UI/UX numbers

No visual change: the `mini` state is the existing spec 090 / R98 state. The only
visible difference is that the sidebar stops at `mini` instead of sliding out to
`closed`. The keyboard outcomes are the numbers above; the focus target is the section's
rail tile (`.rail [data-panel="<section>"]`), the same element the chevrons and
whole-stack handler use. The preview uses the repo's real tokens (`--rail-w: 80px`,
`--nav-w: 18.5rem`, `--mini-w: 80px`, `--ch-w: 80px`, `--focus: #1C5C3C`) and class
names; the mini/closed width rules are the real ones. Below 1272px the whole-stack rule
is unchanged. The Clarify item was skipped (no answer), and the recorded assumption is
close from `mini`; the no-op variant is a one-condition change.

## Probe

From this folder:

```sh
python probe.py
```

The probe uses real Escape key presses and asserts every row above (plus the dialog and
the two filter cases). All checks pass.