# Data model: freshness updates the page in place (spec 324)

**Spec**: `specs/324-freshness-in-place/spec.md`

No persisted entity. No model field, migration, endpoint payload or storage key changes.
The slice touches only browser-side view state.

## Browser-side state (no storage)

| State | Where | Lifetime | Notes |
| --- | --- | --- | --- |
| `#read[data-page-version]` baseline | the live `#read` element | the page | updated by `applyPage` after the swap and by `freshness:baseline`; unchanged from spec 258 |
| `updating` flag | `freshness.js` closure | one update | true while the quiet refresh promise is unsettled; blocks a second poll or Reload update |
| `#freshnessBadge` text | the shipped badge's span | while shown | being-updated notice during an update; the original sentence in the fallback invalidation; restored when hidden |
| `html[data-page-stale]` | `<html>` dataset | fallback only | set **only** by the failed-fetch fallback (FR-006), never by a successful update; cleared by the next successful update, a stage-swap `shell:page`, or Reload |
| dialog ↔ entry | the open editor dialog's `form[data-entry-form][data-entry-id]` vs `#read [data-entry-pk]` | one swap check | decides whether an open dialog closes (entry removed) or stays |
| captured typed values | `editors.js` `submit()` local | one 409 | field-name → value map written back into the re-opened form; never stored, never sent with the old version |

## Invariants

- **I1** — A successful update sets no `pageStale`, disables no `#read` button and closes no
  dialog unless that dialog's own entry is gone from the fresh stage (FR-001, FR-005).
- **I2** — The being-updated notice shows only while the update is in flight; the badge is
  hidden once the fresh content is in place and before any poll difference existed.
- **I3** — `pageStale` and the disabled buttons appear only in the failed-fetch fallback and
  are cleared by the next successful update or the Reload button (FR-006, FR-007).
- **I4** — The version baseline never moves backwards: `freshness:baseline` still ignores a
  lower version; an update adopts the server's version only through the fresh page's own
  `data-page-version` written by `applyPage`.
- **I5** — One update at a time: no poll and no Reload starts a second navigation while the
  first promise is unsettled (edge case, D006).
- **I6** — Fences unchanged: pending writes, save refreshes and an unsettled poll/generation
  token stop a poll from starting an update; malformed or failed poll answers change nothing
  (FR-004).
- **I7** — A conflict-refused save never resubmits on its own: the captured text is restored
  into the fresh form and the operator presses Save again (FR-012).
- **I8** — No entry-change count, names, or flash is added; the stage's existing no-flash rule
  for a same-target freshness re-render (reading/R100) is not weakened (owner skipped the
  changed-entries question).
