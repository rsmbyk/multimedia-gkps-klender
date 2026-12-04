# Research: Copy as template works again

## Decision: move the version lock inside `transaction.atomic()`

- **Decision**: Call `version_guard.locked()` (select_for_update) inside the `with transaction.atomic():` block in `tatib_copy_as_template`, not before it. Keep name validation before the lock.
- **Rationale**: Django raises `TransactionManagementError` when `select_for_update()` runs outside a transaction. `ATOMIC_REQUESTS` is not enabled, so real requests have no outer transaction. The copy endpoint acquired the lock before opening its atomic block (a regression from spec 254 / commit `2aeadbbd`, which added the version guard). Moving the lock inside the atomic block matches the pattern used by `editor_save` and other guarded write paths.
- **Alternatives**:
  - Wrap the whole view in `@transaction.atomic` / move the existing atomic block up to include validation: workable, but widens the transaction to cover name parsing; keeping validation outside is slightly tighter and matches the minimal fix.
  - Remove the version guard: would contradict spec 254's intent and weaken conflict detection.
  - Only add JS-visible error feedback: hides nothing; the endpoint would still 500.
- **Provenance**: code inspection (`views.py` lines 1147-1192; `versions.py::locked/guard`; `editor_save` for the correct pattern); git blame (`2aeadbbd` introduced the misplaced lock); Django behaviour (select_for_update requires a transaction); confirmed by existing tests passing under TestCase's wrapping transaction and by a `TransactionTestCase` regression that fails/passes around the fix.
