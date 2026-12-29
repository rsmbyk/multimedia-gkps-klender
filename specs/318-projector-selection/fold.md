# Fold: the projector page and the reading page select only the texts the owner named

**Capabilities**: `docs/spec/projector.md`, `docs/spec/reading.md`
**Folded at**: 2026-12-29

## Delta

| Type | Requirement | Change |
| --- | --- | --- |
| `added` | `projector/R23` | The projector page selects nothing outside its two search fields: no drag, double-click, triple-click, `Ctrl+A` or context-menu Select all selects page text; a copy with the selection empty leaves the clipboard unchanged; `#entry-list-search` and `#projectorFindInput` keep selection and copy; the rule holds in every projector state (service screen, entries panel, Go To, shortcuts sheet, Go To loading, empty notice, media screen); existing shortcuts, mouse zones, cue and field focus unchanged |
| `added` | `reading/R99` | The reading page selects only the owner's texts: the shell (rail, sidebar list, chapter rail, phone Filter sheet) selects nothing while `#bookFilter`/`#songFilter` keep selection; the header selects only its eyebrow and title; search selects everything except the Filter sheet; the reading text selects except the service's add-row and entry-action labels (and the phone action sheet's actions); the entry preview modal selects except its break and screen-mode labels (and the read-only footer); `.v__n`, the ≤720px verse rule and the existing shell behaviours stay unchanged |
| — | `projector/R13`, `projector/R19` | Preserved verbatim (guards) |
| — | `reading/R50`, `reading/R79`, `reading/R80`, `reading/R97` | Preserved verbatim (guards) |

## Drift guard

- **Files changed in these capabilities**: `static/styles/design/projector.css` (the `body.projector` rule and the `input, textarea` re-allow), `static/styles/design/components.css` (the marked spec 318 block), `tests/e2e/test_projector_selection.py` (new), `tests/e2e/test_reading_selection.py` (new)
- **Declared no behaviour change**: no — a user-visible selection change, declared as `projector/R23` and `reading/R99` above; every changed file is covered by the delta
- Counts: `projector` requirements 22 → 23; `reading` requirements 98 → 99

## Collision recheck (analysis A1)

At Fold (2026-12-29) `git for-each-ref` shows only `feat/318-projector-selection` for this slice, and
`origin/develop`'s `docs/spec/projector.md` ends at `R22` and `docs/spec/reading.md` at `R98` — no
branch or requirement number collides. Rechecked again in the closing report before any push.
