# Fold: Show service media in the OBS media scenes

**Capability**: `docs/spec/overlay.md`
**Folded at**: 2026-12-12

## Delta

| Type | Requirement | Change |
| --- | --- | --- |
| `added` | `R9` | The media source: holds the dock's last media entry across non-media entries, per-entry page/position/fit/pan memory, no auto-resume on return, scene-entry restart, contain-only decks/video, conditional joystick pad row, transparent-on-missing, replaced-file takeover, and the dock's playing-video switch guard (spec 276). |
| `modified` | `R6` | Gains one scope sentence: the paint-nothing rule governs the caption overlay; media paints on the separate media source (R9). Behaviour of R6 itself is unchanged. |

Counts: overlay 8 → 9 requirements. Header `last folded` moved to
2026-12-12 and slice `276-obs-media-source` prepended.

Not folded — accepted gap: none for behaviour. The site verification of
FR-008's legs (SC-001/SC-003 manual) is tracked as ITEM-302 and does not
change what R9 states; if the spike fails a leg, a follow-up slice folds
the FR-008 fallback as a modification then.

## Drift guard

- **Files changed in this capability**: `multimedia/urls.py`,
  `multimedia/web/reading/views.py` (obs_media view; islands gain `pk`),
  `multimedia/web/templates/reading/obs_media.html` (new),
  `multimedia/web/templates/reading/obs_dock.html` (transport rows,
  prompt, keysheet line), `static/web/obs-media.js` (new),
  `static/web/media-fit.js` (new), `static/web/obs-dock.js` (media
  transport + guard), `static/styles/design/obs-media.css` (new),
  `static/styles/design/obs-dock.css` (media transport styles),
  `docs/GLOSSARY.md` (Media source / Held entry terms).
- **Declared no behaviour change**: no — this is a behaviour-adding slice;
  every changed file above is covered by the R9 addition or the R6 scope
  sentence. The islands' additive `pk` field changes no existing surface's
  behaviour (projector and overlay ignore it; verified by their suites).
