---
id: ITEM-286
status: done
title: 'Copy as template fails when its confirmation is accepted'
type: fix
priority: P1
effort: S
created: 2026-12-04
updated: 2026-12-04
spec: 264-copy-as-template
branch: fix/264-copy-as-template
pr: 682
issue: 681
closed_at: 2026-12-04
closed_reason: merged into develop (PR #682)
bump: patch
release_version:
---

# ITEM-286: Copy as template fails when its confirmation is accepted

## Summary

The Edit modal's **Copy as template** opens its confirmation, but accepting it does not create the copy.
The version guard added by spec 254 locks the source with `select_for_update()` before the copy's
`transaction.atomic()` block; on a real request (no `ATOMIC_REQUESTS`) Django raises
`TransactionManagementError`, the endpoint returns 500, and the JS reports it only to its sr-only
status line — so the whole sequence looks inert.

## Notes

- The fix moves the lock inside the transaction, inside `tatib_copy_as_template`; name validation stays
  before the lock and conflict handling is unchanged (restores `reading/R37` exactly, no behaviour change).
- A `TransactionTestCase` regression covers the real non-atomic request path; `TestCase` had masked the
  defect by wrapping each test in a transaction.

## Acceptance sketch

- Open a Tata Ibadah's Edit modal, accept the copy confirmation with a valid name, and land on the new
  undated template with the source's entries in order and the source unchanged.
- A copy request with no `expected_version` still succeeds; a stale one still conflicts.

## Links

- Spec: [264](../../specs/264-copy-as-template/spec.md)
- Related items: [ITEM-229](./ITEM-229-copy-template-dialog.md)
