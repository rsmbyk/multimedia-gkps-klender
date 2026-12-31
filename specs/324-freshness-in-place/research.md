# Research: freshness updates the page in place (spec 324)

**Spec**: `specs/324-freshness-in-place/spec.md`
**Branch**: `feat/324-freshness-in-place`

Decisions taken while planning. `Unknowns remaining: 0.`

## D001 — The update reuses the existing quiet in-place refresh

**Decision**: on a version mismatch the page calls the same in-place refresh the bfcache path
already uses: `window.gkpsNavigate(location.pathname + location.search, {kind: 'refresh',
quiet: true, skipHistory: true, forceServer: true, noLocationFallback: true})`. `reading.js`
fetches the URL `no-store`, swaps the page through `applyPage` (keeping the operator's place,
the undo history, and adding no target flash — reading/R96/R100), dispatches `shell:page` with
`kind: 'refresh'`, and resolves `true` on success, `false` on failure.

**Why**: FR-001 names "the existing in-place refresh path". `gkpsNavigate` is already the
badge's Reload and the bfcache restore path; reusing it keeps one swap implementation and one
set of fences. `flushSync`-style `localStorage` no.

**Alternatives**: a fresh `fetch` + `DOMParser` swap written in `freshness.js` (rejected: a
second swap implementation, it would drift from `applyPage`'s place/focus/cue rules); calling
`location.reload()` (rejected: a browser reload, the opposite of the request).

## D002 — `noLocationFallback: true` on the freshness navigation

**Decision**: the freshness navigation passes `noLocationFallback: true`.

**Why**: `navigate()`'s `fail()` sets `window.location.href = url` when `navigator.onLine` is
true and `noLocationFallback` is unset (reading.js). A failed update fetch (5xx while online)
would then become a full browser reload, bypassing FR-006's invalidation-and-retry rule. With
the flag, a failure resolves `false` and the caller decides.

## D003 — Success and failure are told apart by the promise the navigation returns

**Decision**: `gkpsNavigate(...)` resolves `true` when the swap landed and `false` on any
failure (offline, non-2xx incl. 404, parse error). The update is driven by that promise:
`true` → the `shell:page` handler clears the badge (FR-002); `false` → `invalidate()` runs
(FR-006) and the next poll retries.

**Why**: `reading.js` `finish(success)` already resolves the promise with that boolean; no new
event or flag is needed.

## D004 — The badge's "being updated" notice and the plain fallback notice are both the shipped badge

**Decision**: the shipped `#freshnessBadge` (`base.html`) is reused. Its text span is set to the
being-updated notice while the update is in flight (`This page was edited elsewhere —
updating…`) and to the original sentence (`This page was edited elsewhere.`, read from the
initial markup, not hard-coded) in the fallback invalidation. Its Reload button stays and
calls the same `gkpsNavigate` refresh (FR-007).

**Why**: the owner's answer says "show the badge that it was edited elsewhere and it is being
updated"; the spec's UI/UX leaves the exact wording to Implement.

## D005 — The fences keep their names; a stale fallback is retried

**Decision**: `pollPage()` keeps the generation token, the pending-refresh and pending-write
gates, the live `(kind, id, version)` re-check, the malformed-payload no-op, and the
`editor:saved` / `freshness:write` / `freshness:baseline` listeners unchanged. Two changes:
(a) when the version differs it starts the update instead of calling `invalidate()` directly;
(b) the "page is stale → skip the poll" early return is dropped for the fallback state this
slice sets, so each poll while the fallback is up retries the update (FR-006). `shell:page`
with a stage-reset kind still calls `clearStale()`.

**Why**: FR-004 names the fences; the fallback retry needs the poll to keep running.

## D006 — An update in flight blocks further polls

**Decision**: a module flag `updating` is set before the navigation and cleared when its
promise settles; `pollPage()` returns early while it is set, and the badge's Reload is a no-op
while an update is already running (the spec's edge case: only one update applies).

## D007 — The dialog's entry is found by the editor form's own `data-entry-id`

**Decision**: after a successful swap (`shell:page` refresh), for each open `dialog` in the
page that holds an editor form for a service entry (`#editorModal` with
`form[data-entry-form][data-entry-id]` whose `data-entry-id` is non-empty, or a legacy
`form[data-old-item-form][data-old-item-pk]`), the update checks `#read [data-entry-pk="<id>"]`
(or `[data-old-item-pk="<id>"]`). If absent the dialog is closed immediately (FR-005); any
other dialog (confirm, picker, a dialog for an entry that still exists) stays open, untouched.

**Why**: `_entry_form.html` already renders `data-entry-id="{{ entry.pk }}"` on the form; entry
sections render `data-entry-pk` on the stage (tatib.html). No new attribute is needed.

## D008 — A conflict-refused save keeps the typed text by re-opening the entry with the fresh form

**Decision**: in `editors.js` `submit()`, a 409 response whose JSON body has `error: 'conflict'`
is handled before the generic failure path: the operator's typed field values are captured
from the form by field name (text-like inputs, textareas, selects, checkboxes — never the
hidden `expected_version` / `expected_parent_version`), the entry editor is re-opened for the
same record (reload the edit form for that id), and once it renders the captured values are
written back into the matching fields, with the conflict message shown. The fresh form carries
the entry's new `expected_version`, so the next Save passes the version guard.

**Why**: FR-012; the server already answers 409 `{'error': 'conflict', 'message': 'This record
changed. Reopen it and try again.', 'current_version': N}` (`versions.py`). Today the 409 falls
into the generic `!response.ok → throw` path: the dialog stays open and the text is kept, but
nothing re-opens the entry, so a second Save can never pass the guard.

**Alternatives**: auto-resubmitting the captured text with the fresh version (rejected: the
owner said "so one more save applies it" — the operator presses Save); merging server-side
(rejected: outside this slice).

## D009 — What stays as today

**Decision**: the `/freshness/*` endpoints and payloads, the sidebar reconciliation (R73), the
save refreshes, the reorder baselines and the in-page navigation are untouched. `shell:page`
stage-swaps keep clearing the freshness state; a `lists`-only switch keeps it. No per-entry
changed count, names or flash is added (the owner skipped that question).

## D010 — Existing tests that assert the old invalidation are rewritten, not deleted

**Decision**: the existing freshness E2E tests that assert the stale-page invalidation on a
version mismatch (`test_live_reading_freshness.py`: `test_stale_service_page_shows_badge_and_
disables_controls`, `test_invalidation_closes_open_dialog`, and the template-page stale test)
are rewritten to assert the new rule; the fallback invalidation is asserted by the new module
with a failing update fetch. The sidebar, save-refresh and reorder tests stay as guards.

**Why**: the old expectation is exactly what the owner asked to replace; nothing of the R73 /
R72-fence behaviour is dropped.
