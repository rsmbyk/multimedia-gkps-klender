# Preview — live display transitions

Open `index.html` directly. It runs as one page with the projector stage and OBS dock side by side; no sub-pages or network assets.

## States

| Button / hash | Decision shown | Live place |
| --- | --- | --- |
| `base` / `#base` | unchanged | e1 / screen 1 |
| `add` / `#add` | keep current; next is e4 | e1 / screen 1 |
| `title` / `#title` | title only — keep screen | e1 / screen 1 |
| `content` / `#content` | content changed — restart entry | e1 / screen 1 |
| `passage-keep` / `#passage-keep` | verse 2 still in range — keep | e2 / verse 2 |
| `passage-reset` / `#passage-reset` | verse 2 left the range — restart | e2 / verse 1 |
| `song-lyric` / `#song-lyric` | lyric changed — start bait 2 | e2 / bait 2 |
| `song-deleted` / `#song-deleted` | bait 2 deleted — previous bait | e2 / bait 1 |
| `entry-deleted` / `#entry-deleted` | current gone — previous entry e1 | e3 / screen 1 |

Each state updates both surfaces and logs a decision in the readout. The stage uses the real `.screen.is-active` rule and a 180 ms opacity/translate swap; the readout samples computed opacity and transform each animation frame for 240 ms.

## Controls

- Click any state button; the selected one stays lit and the hash is replaced.
- `ArrowRight` and `ArrowLeft` step to the next/previous state, wrapping at the ends.
- Load `index.html#<state>` to deep-link a state. Because a fragment-only navigation does not re-run scripts, reload after changing the hash by hand.

## Measured by `probe.py`

Nine states report the expected current place, decision, dock order and live row. The computed stage animation duration is 0.18 s in every state. Keyboard from `#base` reaches `#add`; a full reload of `#song-lyric` reports “lyric changed — start bait 2”.
