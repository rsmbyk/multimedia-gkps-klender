# Analysis: Share a local file that has no server identity yet (spec 285)

**Date**: 2026-12-13 · **Run**: 1
**Artifacts read** (SHA-1 of working-tree files at analysis time):

- `spec.md` `460218bc795c8ec89f3939d2d8f8bd51cb0a33b7`
- `plan.md` `162312c2094a5380fbf2fe51e05df6bc860a6c6a`
- `tasks.md` `f8e231b135b68f715089bfa23f6e41555acef140`
- `checklists/requirements.md` `50121fddbb64ed8a018d66e3c976901bab39d88a`
- candidate `multimedia/web/reading/views.py` `6ad6fbee97276e2d386123b6bd883c5983e98986`,
  `multimedia/media_handoff.py` `4704b43e4b602e5de873a8b7e91f66c0693eea82`,
  `static/web/media-handoff.js` `51369687c1cb9d3b4eaacce33d7aac8b987440fe`,
  `static/web/media-library.js` `6e1f4a950a044c47063e8daf7257d387c0ec40a0`
  (`static/web/media-entry.js` is unchanged so far — T006)

**Metrics**: coverage 18/18 traced rows (7 FR · 3 SC · 6 story scenarios); verification
split 16 test · 1 inspection · 1 manual (per `plan.md`); CRITICAL 0.

## Findings

| # | Severity | Finding | Disposition |
| --- | --- | --- | --- |
| A1 | MEDIUM | Shared `_register_media` changes one register-response field for a reused identity: `filename` now names the stored canonical filename instead of the name submitted with the duplicate request (`research.md` D2). Downstream readers use `sha256`/`size`/`family` and the entry's own chosen name (`media-entry.js` submit), and `MediaRegistrationTests` pins the DB's first-name-wins rule, not this field. | Accepted, declared in D2 and `contracts/http.md`. Not silent: if Gate 2 prefers the old field, it is a one-line intent fix recorded here. |
| A2 | MEDIUM | FR-005's entry-dialog half has inspection-only verification: the alert-status E2E drives the handoff reader; the entry dialog's reader shares the shape but has no dedicated browser case (its begin parse feeds the Upload tab, which spec 273's suite covers for success paths). | Accepted in the declared split (16/1/1, `plan.md`); the inspection is explicit in T006, not assumed green. |
| A3 | LOW | The candidate pre-dates Plan (gate-1 preview practice): unit cases were written and ran red before it existed (404 `<!doctype html>` bodies), but the two new E2E cases have not yet run in either state. | Planned proof: T004/T006 stash the candidate source files, confirm red, restore, confirm green — recorded in `converge.md`, not asserted here. |
| A4 | LOW | `quickstart.md` test commands carry `DJANGO_DEVELOPMENT_MODE=true` because the worktree has no `.env`; the server command already did. | Runnability re-verified when T007 runs them exactly as written. |
| A5 | LOW | The 405 JSON answer drops the `Allow: POST` header `HttpResponseNotAllowed` used to send. No client reads it; the contract names status + body only. | Accepted as declared in `contracts/http.md`. |

No requirement lacks a task, no FR duplicates another, terminology follows
`docs/GLOSSARY.md` ("Media Library" surface; "Share online" is the shipped control's
existing label), and every path named in plan/tasks exists or is created by its task.
Mechanical fixes this run: none required — no duplicate requirement/statement, no stale
path or ID found; A1/A5 are declared deltas, not drift.

## History

- 2026-12-13 — Run 1: 0 CRITICAL, 100% coverage, findings A1–A5 above; no mechanical
  fixes needed. Gate 2 may open.
- 2026-12-13 — Gate 2 accepted by the owner (checklist ticked by that acceptance;
  the checklist file itself stays unticked in-tree, per spec 282's merged precedent).
  Bump declared at this gate: patch. A1 and A5 stand as declared.
- 2026-12-13 — Delivery rebase onto the merged spec 283 renumbered this slice's card
  ITEM-306 → ITEM-307 and capability R10 → R11 (both claimed by 283 the same day);
  Run 1's SHAs above predate that mechanical renumber and are stale by design.
