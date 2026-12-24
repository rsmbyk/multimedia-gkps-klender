# Static preview — spec 310

**Spec**: `specs/310-reading-stage-undo-redo/spec.md`
**Shape**: `static`
**Open**: `static preview at specs/310-reading-stage-undo-redo/preview/index.html`
(open the file directly; it links the project's real `tokens.css` and
`components.css` by relative path).

The specimen is the real `.read__head` markup (eyebrow left, Project right, title
row below) from a service page and a song page, with this slice's proposed
`.reading-history` rules in its `<style>` block. A static page cannot show the
undo write itself — that behaviour is specified as FR-003/FR-004 scenarios and is
verified by tests at Implement, not by this preview (SDD-06).

## States to click through

Drive them with the bar at the foot of the page:

| State | What to look for |
| --- | --- |
| At rest — hidden (default) | no cluster in layout; header measures identical to today's page; returning here morphs the pill out to scaleX(.72) over 180ms |
| After an edit — undo only | 34px pill morphs in from its centre (220ms, scaleX .72→1), labelled Undo enabled, labelled Redo at .45 opacity disabled |
| Undone once — both | both buttons enabled; pair's centre place never moves |
| Freshness badge showing | badge pill top-centre, cluster morphs out fast (120ms) and hides even though history exists |
| Phone specimen (390px) | same centre/line position; header does not reflow |
| Dark mode (toggle in the foot bar) | `[data-theme="dark"]` as the app sets it; pressed accent resolves to #7C9CF0 / #0D1838 from the tokens, measures unchanged |

Hover/pressed/focus: hover takes `--icon-hover-bg`; press (and hold) an enabled
button for the primary colour fill (`--active-bg`) at scale .94, releasing springs
back over 120ms; Tab
to a button for the 2px focus outline. Measurements are frozen in
`spec.md` §UI/UX.
