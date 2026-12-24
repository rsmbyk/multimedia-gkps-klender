# Research: Note heading icon overlap

**Spec**: `specs/289-note-heading-icon-overlap/spec.md`
**Unknowns remaining**: 0

## D001 — Root cause: the icon is absolute, the note item lacks the reserving class

- **Decision**: Give the note item `tatib__item--note` in both templates that
  render it (reading stage, Generate fixed rows) and reserve the
  scripture/song column for it: `padding-left: 64px`, 60px at ≤520px, in
  `components.css`, plus the 64px column over the 24px base in `generate.css`.
- **Rationale**: Read in code — `.entry__kind-icon` is `position:absolute;
  left:24px` (20px box), and only `.tatib__item--scripture`/`.tatib__item--song`
  reserve `padding-left: 64px` (60px in the ≤520px media query). Spec 287
  added the icon include for notes without the item class, so note heading
  text starts at the 12px base padding, underneath the icon. The sidebar
  contents mark is inline flow and was never affected (owner screenshot:
  sidebar row reads clean).
- **Alternatives considered**: In-flow icon (drop absolute positioning for
  notes) — rejected: it would move the icon off the shared centre line the
  other kinds use and change the heading's alignment with scripture/song
  rows. Negative margin hacks on the heading — rejected: padding on the item
  is the established mechanism.
- **Provenance**: research (owner screenshot + code read).

## D002 — Render the note like an untitled text entry on the reading stage

- **Decision**: In `_tatib_stage`, the note branch stops setting a heading
  title: `title=''`, paragraphs from `_clamped_paragraphs(text)` (with the
  clipped-preview path mirroring text), contents label from
  `_label_lines(text)` with `titled=False`. The icon include moves out of
  the `{% if item.title %}` heading block so it still renders with no heading.
- **Rationale**: Owner ruling 2026-12-13. This is the exact path an untitled
  text entry takes in the same builder (`shows_text`, clamped paragraphs,
  label-from-body), so voice marks, clipping and the preview affordance all
  behave as operators already know them. `resolve()` stays `('', '')` — the
  stage text comes from the row's own `text` in the builder, never from the
  display pair.
- **Alternatives considered**: Keep the heading and only fix padding —
  superseded by the owner's revision. Render paras through the ordinary
  builder flow by widening `resolve()` — rejected in spec 287 D002 and still
  rejected: resolve must never feed display surfaces operator words.
- **Provenance**: owner decision 2026-12-13 (untitled-style display, icon
  kept); research for the builder path.

## D003 — No browser E2E for this fix; unit pins plus preview inspection

- **Decision**: Verification is the two unit pins already written
  (rendered modifier class + stylesheet column rules, red before the fix)
  and inspection of the static preview specimens against the implemented
  surfaces at Converge. No new Playwright lane.
- **Rationale**: Owner direction 2026-12-13 ("can we skip e2e for this?").
  The defect is a missing class/rule pair; the pins fail without exactly
  that pair and pass with it, and the preview shows the resulting geometry
  at both breakpoints. A browser geometry probe would measure the same two
  rules at much higher cost (the first attempt timed out on the missing
  class, 92s for three reds).
- **Alternatives considered**: Keep the geometry E2E — rejected by the owner;
  its assertions are recorded in the spec's SC-001/SC-002 as inspection +
  pins instead.
- **Provenance**: owner decision 2026-12-13; research (pin precedents:
  scrollbar/CSS string tests in `test_obs_dock.py`).

## Open

(empty — Phase 0 exits at zero unknowns)
