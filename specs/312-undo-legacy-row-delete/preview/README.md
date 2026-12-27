# Spec 311 preview — undo a deleted legacy Tata Ibadah row

Open `index.html` over `file://` (it links the real `tokens.css` and
`components.css`; the pill's own rules come from components.css — no new visual
rules are proposed by this slice).

States (the buttons at the foot drive the specimen only):

| State | What it shows |
| --- | --- |
| Before | The service stage with a legacy text row (`data-old-item-pk="501"`) and an end-of-section note (`data-old-item-pk="502"`); the undo pill is hidden. |
| After delete | The text row is gone; the pill appears top-centre with "Undo delete row" (Undo enabled, Redo disabled) — the existing pill, the existing label. |
| Undone | The text row is back at its seam; the pill shows "Redo delete row" with Redo enabled. |

No new visual state: the slice only makes the existing pill record a legacy-row
delete (the label `delete row` already exists in `history.js`
`recordLabelFor()`).
