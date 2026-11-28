# Self-review — 259 live display transitions (Draft)

**Status**: PASS with zero gaps.

## Notes by checklist group

- **Completeness** — FR-001/002 name the payload additions; CHK001, CHK006, CHK010, CHK014 and CHK015 are answered in the spec or preview README.
- **Clarity** — both detection paths are stated without a new push channel; the title-only rule is a field comparison, not a heuristic (CHK002, CHK004).
- **Consistency** — legacy rows get stable keys; the two cards are on one spec with ITEM-274 as delivery card (CHK003, CHK012, CHK014).
- **Coverage** — passage and song cases are separate scenarios; failed poll, in-flight, empty service and Go To exception are explicit (CHK005, CHK008, CHK009, CHK015).
- **Measurability** — dock mirroring is measured by comparing entry key and screen index; SC-002 and SC-005 name both surfaces (CHK007, CHK013).
- **UI/UX** — the preview names every state and adds per-frame readouts and keyboard/deep-link controls (CHK010, CHK011, CHK016).

## Internal coverage map

| ID | Spec section | Preview state | Planned test |
| --- | --- | --- | --- |
| FR-001 | Requirements | all | Django payload test |
| FR-002 | Requirements | title, passage, song | Django payload test |
| FR-003 | Requirements | all | Playwright projector + dock |
| FR-004 | Requirements | add, entry-deleted | Playwright projector + dock |
| FR-005 | Requirements | add | Playwright projector |
| FR-006 | Requirements | title | Playwright projector |
| FR-007 | Requirements | content | Playwright projector |
| FR-008 | Requirements | passage-keep, passage-reset | Playwright projector |
| FR-009 | Requirements | song-lyric, song-deleted | Playwright projector |
| FR-010 | Requirements | entry-deleted | Playwright projector + dock |
| FR-011 | Requirements | all | Playwright dock |
| FR-012 | Requirements | n/a | request log assertion |
| FR-013 | Requirements | n/a | poll failure assertion |
| FR-014 | Requirements | n/a | Go To detour assertion |

No unresolved ambiguities; no unowned gaps.
