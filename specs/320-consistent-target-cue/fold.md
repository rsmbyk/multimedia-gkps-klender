# Fold: One consistent target cue (spec 320)

**Capability**: `docs/spec/reading.md`
**Folded at**: 2026-12-29

## Delta

| Type | Requirement | Change |
| --- | --- | --- |
| `modified` | `R85` | Save cues keep their recipients (`row-flash` on a sidebar row, `tatib__flash` on a stage entry and on a contents quicklink) but now run the shared soft flash `targetFlash` — 1.8 s with `var(--ease-timing)`, tint at full by 8% of the cycle, held to 40%, transparent by 100% — in place of the retired 2.6 s linear row flash and 1.3 s stage flash. Enter motion, node identity, exit, slide, reduced-motion rules and the "only changed or appearing rows flash" rule are unchanged. |
| `added` | `R100` | One shared target cue for every reading-shell target: a Tata Ibadah contents row pick, a Bible passage target (`?v=&to=`) from an entry header or search result, a song opened from a song entry at its named verses (`?verses=`), and an item-level Tata Ibadah search result. The target is brought into view and flashes once with `.target-flash` (`targetFlash`, 1.8 s), ending with no class or tint; at most one target cue runs at a time, a new pick releases the old cue at once and gets the full cue; only visible targets cue (hidden edition, stale or missing target opens with no flash or error); the cue runs only on a new target arrival — a freshness poll, unrelated save or same-URL re-render of the same target adds none, while Back/Forward and a fresh load cue again; a song entry carries its named verse IDs (`?verses=<ids>`) or `?verses=all` for a legacy entry, and a song with no active verses opens with no flash; an item-level Tata Ibadah result cues its stage entry only and centres its contents row without a flash; song and whole-service results add no target cue; reduced motion reveals instantly with no class; the cue is background-only with no focus lock, pointer block or overlay. |

Before (on `develop` after the delivery rebase): `R1`–`R99` (99 requirements).
After: `R1`–`R100` (100 requirements; `R100` added, `R85` modified, none removed
or renamed). Header `slices` prepends `320-consistent-target-cue`; `last
folded` moves to 2026-12-29. Only `reading` was touched.

## Not folded

- No accepted gaps.
- `VERSION` / `CHANGELOG.md`: the declared `minor` bump is applied in the
  pre-merge delivery commit (C-SDD-VER), not at Fold; the slice branch carries
  no number change. The next minor from `develop`'s `1.53.3` is `1.54.0`.

## Drift guard

- **Files changed in this capability**: `static/web/reading.js` (one target-cue
  controller `startTargetCue`/`releaseTargetCue`, `visibleTargets` /
  `revealVerseTargets`, arrival gate `targetArrivalKey`/`isNewTargetArrival`,
  `jumpTatibItem` with the `#ti-<anchor>` id, `applyPage` service/result/chapter/
  song branches, `revealCurrent` without a flash),
  `static/styles/design/components.css` (`@keyframes targetFlash`,
  `.target-flash`, rebinding of `.row-flash` / `.tatib__flash` /
  `.songrow.tatib__flash` and the combined enter rules, `.v[data-search-target]`
  reduced to its scroll margin), `multimedia/web/reading/views.py`
  (`_song_target_verse_ids`, `_entry_jump` `?verses=`, `SongDetailView`
  `target_verse_ids`), `multimedia/web/templates/reading/song.html`
  (`data-search-target` on the target verses) — each carries its delta above
  (R100 added, R85 modified). No changed capability file lacks a delta.
- **Declared no behaviour change**: no — every target pick and every save cue
  changes class or timing, and a song entry header now carries `?verses=`,
  folded above.
