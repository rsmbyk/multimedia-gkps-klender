# Preview: one consistent target highlight cue

**Spec**: `specs/320-consistent-target-cue/spec.md`
**Shape**: `static`
**Open**: `http://127.0.0.1:8137/specs/320-consistent-target-cue/preview/index.html`

## Run

Serve the repo root on loopback, so the relative `../../../static/styles/design/`
links resolve:

```
python -m http.server 8137 --bind 127.0.0.1 --directory .
```

Then open `http://127.0.0.1:8137/specs/320-consistent-target-cue/preview/index.html`.
Opening the file directly (`file://`) also works because the relative links resolve
on disk.

## States to click through

| State | How to reach it | What to look for |
| --- | --- | --- |
| defaults | open the file | Six demos: contents row → stage entry, entry header → Bible passage, entry header → song, item search result, in-place save flash, new flash during active flash(es) |
| old cue (each demo) | press each "Replay old" button | Today's cue: `tatib__flash` 1.3 s hold with ignored second click, persistent `data-search-target="true"` tint, no song stage cue, contents row `row-flash` 2.6 s, save hints 2.6 s / 1.3 s |
| new cue (each demo) | press each "Replay new" button | One soft 1.8 s flash: fade in to `--active-flash` by ~150 ms, hold to ~720 ms, fade clear by 1.8 s with the product ease curve; no persistent tint or leftover class |
| retarget | in demo 1, choose "Replay new" then click two contents rows quickly; compare with "Replay old" | New: the first flash releases at once and the second entry gets the full cue. Old: the second click is ignored. |
| retarget during active flashes | in demo 6, press "Replay new" (or click rows 1 and 2 / the Pick buttons quickly) and compare with "Replay old" | New: a save flash is running on the sidebar row, contents row 3 and stage entry 3; pick e101 starts a target flash; pick e102 at 1100 ms releases e101 at once and gives e102 the full 1.8 s cue; the save flash is not cut short and ends at ~1.8 s. Old: the 1.3 s hold flash on e101 blocks the e102 pick, and the save cues run 2.6 s linear / 1.3 s hold. |
| song target | press "Replay new" in demo 3 | Verses 4 and 6 flash together, verse 4 scrolls into view, verses 1–3 and 5 and 7–8 stay clear, sidebar song row keeps `aria-current="true"` |
| item result | press "Replay new" in demo 4 | Stage entry flashes soft 1.8 s; contents row is centred with no flash and never gets `aria-current` |
| save flash | press "Replay new" in demo 5 | Changed sidebar row, contents row and stage entry flash with the same soft cue; unchanged neighbours stay calm |
| reduced motion | tick "Simulate reduced motion" (or OS `prefers-reduced-motion: reduce`) | Target demos reveal instantly with no flash and no lock; save demo keeps the flash colour with no travel per `reading/R85` |
| hover / focus | hover or Tab to `.entry__jump` and `.songrow` | Existing hover underline and focus states are unchanged |

## Live or static

**Static** is one HTML page assembled from the product's real tokens `tokens.css`,
`components.css`, real row/verse/entry classes and markup, opened directly. The proposed
1.8 s cue is defined in a preview-only style block using the product's tokens; the final
class names and CSS are decided in Plan.

**What this page cannot show:** the real same-page save response, server target
resolution, route navigation between service/chapter/song routes, and the production
animation bindings. Those are verified by E2E tests after gate 2.
