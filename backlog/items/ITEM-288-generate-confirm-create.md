---
id: ITEM-288
status: done
title: 'Generate fails when its confirmation is accepted'
type: fix
priority: P1
effort: S
created: 2026-12-06
updated: 2026-12-06
spec:
branch: hotfix/1.37.24
pr: 688
issue: 956
closed_at: 2026-12-06
closed_reason: merged into main (PR #688)
bump: patch
release_version: 1.37.24
---

# ITEM-288: Generate fails when its confirmation is accepted

## Summary

The generate modal's last step (the confirmation dialog) refuses to create the Tata Ibadah:
accepting **Create** leaves the modal on "The service could not be created." and the page does not
move. `tatib_generate` calls `version_guard.locked()` — which issues `select_for_update()` —
before its `transaction.atomic()` block. On a real request (`ATOMIC_REQUESTS` is off) Django raises
`TransactionManagementError: select_for_update cannot be used outside of a transaction`, the
endpoint answers 500, and the JS only has a generic fallback for a non-JSON failure. The regression
is spec 254's; the copy endpoint hit the same defect in 1.37.23 (ITEM-286) and got the same fix.

## Notes

- The fix moves the lock and the kind check inside the `transaction.atomic()` block that creates the
  service, and catches `VersionConflict` there so a stale template still answers 409. Name, date and
  slot-set validation stay outside the transaction, unchanged.
- `GenerateTransactionTests` covers the real non-atomic request path; `TestCase` masks the defect
  because it wraps every test in a transaction.
- No spec pack: this is a restore of the pre-254 generate behaviour (no requirement added, changed
  or removed); the record is this card plus the commit.
- A fresh worktree needs `collectstatic` before `manage.py test multimedia.web.test_tatib_templates`:
  without the built `_static` manifest three unrelated slot tests answer 400. Present in the main
  checkout, absent in a new worktree.

## Acceptance sketch

- Fill every slot in the generate modal, open the confirmation, accept Create: the service is
  created and the app lands on it.
- Generate from a service (not a template) still answers the existing 400.
- The module and the E2E create flow are green.

## Links

- Related items: [ITEM-286](./ITEM-286-copy-as-template-fix.md) (same defect, copy endpoint)