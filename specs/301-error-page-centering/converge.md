# Converge: Centre the custom error card on the page

**Spec**: `specs/301-error-page-centering/spec.md`
**Plan**: `specs/301-error-page-centering/plan.md` (traceability table)
**Base**: `origin/develop` at cut commit `41146ba5` (spec 299); renumbered 300 → 301 before any commit when spec 300 (totp-qr-label, #758) landed mid-slice — see `fold.md` Operations and `analysis.md` History.

## Phase 1: Convergence (Pass 1, 2026-12-16)

Code assessed against Plan's traceability table, each row by its declared method. No `docs/spec` capability text or git history was used as evidence; the running slice tree (preview edits landed as T003) was measured directly.

| Row | Declared | Evidence | Finding |
| --- | --- | --- | --- |
| `FR-001` | inspection | Live DEBUG-off probe at 1440×900: card x=483.125, w=473.75, centre offset dx/dy 0px/0px; at 390×844 dx/dy 0px/0px. Before (base CSS): dx −467.125px, dy 0px, shell 505.75px wide. | converged |
| `FR-002` | inspection | Same probe on `/settings/` (shared `.maintenance`): dx 0px, dy −28px (its 88px bottom padding, unchanged). Maintenance notice shares the identical `body > main.maintenance` markup and rule; no separate live route with maintenance mode off. | converged |
| `FR-003` | test | `ErrorPageTests` + `MaintenanceModeTests` lane: 15 tests OK (whole classes incl. JSON branch, DEBUG-on technical 404, unmatched-API JSON). Baseline on unmodified source: 13 OK. | converged |
| `FR-004` | test | New `test_error_on_home_path_omits_back_to_home_link` red on base source (link present at `/`, 1 failure, right reason), green after T003; `test_error_off_home_path_keeps_back_to_home_link` green both ways. Handler probe agrees: absent at `/`, present off-home. | converged |
| `US1/AC1` | inspection | 1440×900 probe above (T005). | converged |
| `US1/AC2` | inspection | 390×844 probe: card 358px wide (viewport − 32px), dx/dy 0px. | converged |
| `US1/AC3` | test | `test_non_browser_request_answers_json_detail`, `test_unmatched_api_address_answers_json_detail_not_html` green in the lane. | converged |
| `US1/AC4` | test | New at-home test green; red-first evidence under FR-004. | converged |
| `SC-001` | inspection | Probe offsets 0px/0px at both viewports. | converged |
| `SC-002` | inspection | Card box 473.75×361.59px before and after; only x moved (16px → 483.125px). | converged |
| `SC-003` | inspection | `/settings/` probe dx 0px, dy −28px. | converged |
| `SC-004` | test + inspection | Tests above; link-less card probe 473.75×293.59px at 1440×900, dx/dy 0px. | converged |

**Outcome**: Converged, pass 1 — 12/12 rows checked by their declared method, zero gaps (`missing`/`partial`/`contradicts`/`unrequested`: none). The disclosed CSRF boundary (research D003) is accepted behaviour per FR-004, not a gap.

Red-first record (TDD-01/02): the at-home test failed on the base source for the asserted reason — `'Back to home' unexpectedly found` at path `/` — and passed with the implementation restored from the preview stash. The earlier preview-stage `|default:True` template attempt was likewise caught by measurement (link still rendered at `/`) and replaced by the explicit-`False` test before gate 1 (research D002).
