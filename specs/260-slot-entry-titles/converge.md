# Convergence: Generated entries carry the slot's title

**Spec**: `specs/260-slot-entry-titles/spec.md`
**Passes**: 2 of 3

## Pass 1 — 2026-11-29

Checked every row of Plan's traceability table by its declared method: nine Django tests (seven red
on unmodified base, all nine green on the slice), the named existing template module (50 tests
green), the new E2E module (one test green, run as targeted verification), both live probes, the
generate comparison on both worktrees, the two TEXT/MEDIA guards, the diff scope and the frozen
`UI/UX` table. The three behaviour files are the ones from the gate-1 preview.

| Gap | Type | Requirement | Evidence |
| --- | --- | --- | --- |
| Three existing E2E helpers still filled the Title on the fill-in Set path, pinning the title the new rule locks. | `partial` | FR-003 | `tests/e2e/test_use_template_progress.py:98`, `tests/e2e/test_use_template_progress_persist.py:98`, `tests/e2e/test_tatib_templates.py:850` — `page.fill('…input[name="title"]', …)` on the Set form |
| The change-scope row was worded as behaviour files only; four test modules also carry the updated pins and the new E2E acceptance case. | `partial` | traceability scope row | `git diff --name-only 335e82dd` lists the three behaviour files plus four test modules |

**Outcome**: two findings appended as `T032` and `T033` in `tasks.md`; both completed in pass 2.

## Pass 2 — 2026-11-29

The three helper sites now assert the slot's prefilled title and `readOnly` instead of typing a
different title; their label assertions read the slot's own title. The new E2E module passes as a
targeted run. The scope row is read as "behaviour files plus their test pins" in the Fold record;
no product file outside the three named in Plan changed.

| Gap | Type | Requirement | Evidence |
| --- | --- | --- | --- |
| none | — | — | 18/18 traceability rows checked by their declared method; zero `missing`, `partial`, `contradicts` or `unrequested` gaps remain |

**Outcome**: Converged — nothing remains. T029 (production manual) stays open by design for the
deployed surface; T031 (delivery) waits for a separate owner word.

## Accepted gaps

None. The E2E suites other than the new targeted module are deferred to the push step by the
owner's standing preference; this is timing, not an accepted requirement gap, and the push step
runs the declared browser suite and reports the result.

## Pre-existing reds (not this slice)

| Check | Evidence on the target branch |
| --- | --- |
| `verify-board-card.py` "Backlog sorted by priority then id" reports `ITEM-184` above `ITEM-156` | Reproduced from `origin/develop`'s own `backlog/board.md` (`git show origin/develop:backlog/board.md`, lines 19–20); the slice's board diff adds one `Speccing` row and moves nothing. Carded as board hygiene, not a spec-260 change |
| Push-step browser suite: 70 tests, 4 errors — `test_a_fill_in_and_a_choice_settle_then_create` and `test_copy_as_template_asks_and_copies` (`tests.e2e.test_tatib_templates`), `test_a_successful_create_clears_that_templates_progress` (`tests.e2e.test_use_template_progress`), `test_the_mark_is_gone_after_create` (`tests.e2e.test_use_template_progress_persist`) | All four re-run on the detached base worktree `335e82dd` with the same command and a throwaway database (`gkps260base`): the same four fail with the same `playwright._impl._errors.TimeoutError: Timeout 30000ms exceeded`. Four separate runs on the base reproduce them one-for-one, so they are pre-existing navigation timeouts on this loaded machine, not this slice. The new `tests.e2e.test_slot_title_field` passes. |

## Cap reached

Not reached — pass 2 was clean.
