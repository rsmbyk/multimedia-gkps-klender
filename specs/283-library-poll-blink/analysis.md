# Analysis: idle-poll redraw guard (spec 283)

**Date**: 2026-12-13 · **Run**: 1
**Artifacts read** (SHA-1 of working-tree files at analysis time):

- `spec.md` `afde366561944c7803990e62ef5ce7fb361c6065`
- `plan.md` `77a737d6b37644de7b40ae8c705fff3d9823f50e`
- `tasks.md` `acebbe3bc47313637155125caab5493910ff0076`
- `checklists/requirements.md` `d65799adf6553f45c46a49275f093eaaae84b881`
- candidate `static/web/media-library.js` `371ed8caf4584c4c7a7275eadbb9be8259f698ea`

**Metrics**: coverage 14/14 traced rows (4 FR · 4 SC · 6 story scenarios); verification
split 12 test · 2 inspection · 0 manual (per `plan.md`); CRITICAL 0.

## Findings

| # | Severity | Finding | Disposition |
| --- | --- | --- | --- |
| A1 | MEDIUM | During an active transfer the payloads differ every cycle, so the list still redraws every 2s mid-upload (ring progress needs it). The idle blink — the report — is fixed; the mid-transfer cadence is today's behaviour, recorded in spec Assumptions. | Accepted as scoped. A targeted ring update would be its own slice if wanted. |
| A2 | LOW | Serialized equality depends on stable key order in both JSON sources. Both are server-serialized each cycle (companion transfers, Django online map), so order is deterministic; a hypothetical reordering source would redraw once and then hold still, never stale. | Accepted; failure mode is the status quo, not a new bug. |
| A3 | LOW | The handoff's own renders (transfer rail, service-media rows on other pages) still repaint every poll — the same unconditional dispatch, other consumers. | Out of scope by FR-004 (one-surface report; producer guard rejected at research D1 with gate-1 visibility). Noted for a future slice if those surfaces blink visibly. |

No requirement lacks a task, no duplicates, terminology matches `docs/spec/media-library.md`
(`cloud`/`jobs` are the module's existing names), and every path named exists or is created
by its task. Red was proven pre-fix in-session (identical dispatches replaced nodes; probe
4 replacements/5s with focus lost) and green after (0, focus survives).

## History

- 2026-12-13 — Run 1: 0 CRITICAL, 100% coverage, findings A1–A3 above, no mechanical fixes
  needed. Gate 2 may open.
