# Static preview: song entry verse states after a re-pick

`index.html` presents the project's real verse-panel markup and CSS (the dialog, label,
summary, quick row, tiles, readout and Save come from `_entry_form.html` and
`components.css`). It is a static states page, not a second app: the verse fetch and the
picker's keep/filter logic live in `static/web/entries.js` and are pinned by the E2E tests,
so this page renders the resulting states instead of re-implementing the fetch.

## States

| Chip | Panel | Summary | Ticks | Save |
| --- | --- | --- | --- | --- |
| Fresh pick | visible, full grid | `Bait 1` | 1 | enabled |
| Re-pick same song | visible, full grid | `Bait 1–2, 4` | 1, 2, 4 | enabled |
| Edit 1, 3, 5 | visible, full grid | `Bait 1, 3, 5` | 1, 3, 5 | enabled |
| Different song | visible, full grid | `Bait 1` | 1 | enabled |
| Cleared all | visible, full grid | `No verses: keep at least one` | none | disabled |
| No verses | visible, summary-only (`data-empty="true"`) | `This song has no verses` | none | disabled |
| No song | hidden (`hidden`, 0 px) | `Pick a song first` (not painted) | none | disabled |

Use the chips in the top bar or the side panel, or keys `1`–`7`; the theme button toggles
dark/light. The readout shows the ticked count and the `Bait` form; the submitted values show
the checkbox values (verse IDs).

## Files

- `index.html` — the page, loading the product's `tokens.css` and `components.css`.
- `preview.css` — preview-only page/chrome rules; it does not restyle the editor.
- `preview.js` — renders the 12 tiles and applies the states; the summary formatting follows
  the product's `Bait` + collapsed-range form.
- `song-verse-picker-preview.html` — portable single file built by `build_standalone.py`
  (all CSS/JS inlined).

## Verify

```sh
node --check specs/286-song-verse-picker-reset-and-save-gate/preview/preview.js
python3 specs/286-song-verse-picker-reset-and-save-gate/preview/build_standalone.py
# open song-verse-picker-preview.html directly; every chip above must render its row
```

The live path — clicking the same song in the real picker, the missing-ID filter, and the
Save-gate rerun — is pinned by
`tests/e2e/test_song_entry_pickers.py::test_repicking_same_song_keeps_the_selection`,
`::test_edit_repicking_same_song_keeps_the_selection`,
`::test_different_song_starts_at_verse_one` and
`tests/e2e/test_required_save_gate.py::RequiredSaveGateE2ETests::test_song_save_disabled_after_clearing_all_verses`.