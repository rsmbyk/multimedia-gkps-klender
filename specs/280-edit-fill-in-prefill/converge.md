# Convergence: Editing a settled fill-in reopens its form filled

**Spec**: `specs/280-edit-fill-in-prefill/spec.md`
**Passes**: 1 of 3

## Pass 1 — 2026-12-12

Checked every traceability row in `plan.md` by its declared method, against the code in this
tree (base `32bd7909`):

| Requirement | Checked by | Evidence |
| --- | --- | --- |
| FR-001 (all kinds + heading), FR-002, FR-005, SC-001…SC-003, SC-005 | `test` | Server: 6 new `SlotEndpointTests` + 3 generate-contract tests pass (bound text/song/scripture incl. SIM edition/media/guard, `Edit text` heading). Browser: `tests/e2e/test_generate_fill_in_edit_prefill.py` 4/4 pass (settle→Edit per kind, restored-draft preseeds, unchanged re-saves, filled-form cancel leaving the record identical) |
| FR-003, FR-004 | `test` | Same e2e (revise replaces `data.text`; first Set blank) + server guard test |
| US2/AC3 (different file paths) | `inspection` | `static/web/media-entry.js` diff: upload/register branches untouched; the only new path keys on the seeded item (`item.initial && !item.sourceFile`), which a picked/uploaded file never carries |
| US3/AC5 (error re-render) | `inspection` | Bound initial rendering and `entry_validate`'s 400 fragment are the same `_entry_form.html` bound-form path (`books`/`song_label` from the bound form in both views) |
| FR-006 | `inspection` | Changed-file list: no model, migration, URL or `tatib_generate` change; the route change is the additive `initial__*` parameters in `contracts/slot-form.md` |
| SC-006 (neighbours) | `test` | Template neighbours 2/2 pass. Progress lane (`test_use_template_progress` + `_persist`): 33/34 pass on the slice; the one failure (`…leave_confirm` how='escape') fails identically on an unmodified base worktree at `32bd7909` (same hidden-layer assertion) and is already tracked as ITEM-294 — not a gap in this slice |
| Base comparison (red before green) | `test` | On base `32bd7909` with only this slice's test files copied in: the 4 bound-rendering server tests fail (guard passes by design) and the e2e text test fails on the empty textarea — the new tests fail for the missing behaviour, then pass here |

**Outcome**: Converged — no `missing`, `partial`, `contradicts` or `unrequested` findings
against the traceability table; no convergence tasks appended. The single neighbour failure is
base-identical and owned by ITEM-294.

## Accepted gaps

None.

## Cap reached

Not reached.
