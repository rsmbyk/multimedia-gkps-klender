# Feature Specification: A page that changed elsewhere updates itself in place instead of going stale

**Slice**: `specs/324-freshness-in-place`
**Branch**: `feat/324-freshness-in-place`
**Created**: 2026-12-31
**Status**: Accepted at gate 1, 2026-12-31 (after four Clarify rounds)
**Input**: "i want to change (revamp) the behavior of the freshness. instead of invalidating the page, i want it to update the contents of the current page in-place with the new one" — owner, 2026-12-31
**Demand**: `ITEM-360` (new card)
**Capability**: `reading` — modified `reading/R72`, `reading/R74`; sentences about the stale badge in `reading/R96` and `reading/R100` reviewed

An open service, template or song reading page polls `/freshness/page/` every 10 s (reading/R72).
When the server's version moves ahead — another computer or another tab saved — the page is
**invalidated**: `document.documentElement.dataset.pageStale = 'true'`, every open dialog closes,
every enabled button inside `#read` is disabled, and a top-centre badge says the page was edited
elsewhere with a Reload button (reading/R72, R74). The Reload button re-fetches the current URL
`no-store` and swaps the fresh page into the stage in place without a browser reload — the
machinery already exists (`gkpsNavigate(url, {kind: 'refresh'})` → `applyPage`), and the bfcache
restore path already calls it quietly (`{kind: 'refresh', quiet: true, skipHistory: true,
forceServer: true}`).

The owner wants the page to **update its own contents in place with the new page** instead of
going stale: the operator keeps working on the current page and sees the new content arrive by
itself. Clarified by the owner (2026-12-31): while the page updates it shows a badge saying the
page was edited elsewhere **and is being updated**; when the update cannot be fetched (offline,
server error) **today's invalidation** (badge, disabled controls, dialogs closed) applies
meanwhile and is retried on the next poll until the update is fetched or the operator reloads it
by hand.

The slice changes the freshness behaviour of the reading pages only: the `/freshness/*` endpoints,
the sidebar reconciliation (reading/R73), the in-page navigation and the save refreshes stay as
they are.

## User Scenarios & Testing

### US1 — An open page updates itself in place when it changed elsewhere (P1)

**Why this priority**: this is the owner's whole request — the page stops going stale and updates
its own content.

**Independent Test**: a service page open in a browser while another client saves the service —
within one poll the stage shows the new content, a badge said the page was edited elsewhere and
was being updated and then hid itself, no control was ever disabled, and the document was not
reloaded.

**Acceptance scenarios**

1. **Given** an open service page whose `#read[data-page-version]` is behind the server's version,
   **When** the 10 s `/freshness/page/` poll returns the newer version, **Then** the page
   re-fetches its own URL (`no-store`) and swaps the fresh content into the stage in place: the
   new entry text shows, the old one is gone, no browser reload happened.
2. **Given** the same page while that update runs, **When** the update lands, **Then**
   `#freshnessBadge` showed a notice that the page was edited elsewhere and is being updated
   while the fetch was in flight, then hid when the fresh content was in place;
   `document.documentElement.dataset.pageStale` was never set, no button inside `#read` was
   disabled and no open dialog was closed.
3. **Given** an open template page (`kind=template`) or song page whose version moved ahead,
   **When** the poll returns the newer version, **Then** the same in-place update happens there.
4. **Given** the server's version still matches the baseline, **When** the poll runs, **Then**
   the page, its content and its controls are untouched, no badge shows, and no fetch of the
   page is made.
5. **Given** the poll returns a malformed payload or the request fails, **When** it returns,
   **Then** the page changes nothing and the next poll recovers.

### US2 — The operator's place and work survive the in-place update (P2)

**Why this priority**: an update that resets the place or destroys typing would be worse than a
badge the operator can ignore.

**Independent Test**: while standing on entry 2 of the open service with a dialog open, an edit
arrives from elsewhere — the badge shows and the page behind the dialog updates in place while
the dialog stays open with its typed text untouched; a save from that dialog is refused as a
conflict and the entry re-opens with the fresh content still carrying the typed text, so one
more Save applies it.

**Acceptance scenarios**

1. **Given** the operator is on a screen of the open page and another client edits elsewhere,
   **When** the update lands, **Then** the stage still shows the same entry/screen (the in-place
   refresh keeps the place), the target cue does not flash (reading/R100) and the undo/redo
   history is kept (reading/R96).
2. **Given** a dialog is open (editing, confirming, picking), **When** the version moves ahead,
   **Then** the badge shows and the page behind the dialog updates in place; the dialog stays
   open with the operator's typed text untouched — unless the dialog's own entry was removed by
   the update, in which case the dialog closes immediately (FR-005).
6. **Given** a dialog opened before the other computer's change is still open, **When** the
   operator presses Save and the server refuses it as a conflict (409), **Then** the dialog
   keeps the typed text and re-opens the entry with the fresh content (the newer version), so
   one more Save applies the text (FR-012).
3. **Given** a save from this browser is in flight (`editor:saved` view update, or a reorder write
   with `freshness:write` pending), **When** the poll would fire, **Then** the poll is skipped as
   today and no update interrupts the write.
4. **Given** the operator navigates away to another page while the update fetch is in flight,
   **When** the fetch answers, **Then** the answer is discarded (the current page is not
   overwritten).
5. **Given** a page was restored from the back/forward cache (`pageshow` persisted), **When** it
   returns, **Then** the same quiet in-place refresh runs as today.

### US3 — When the page cannot be updated in place (P3)

**Why this priority**: the update needs a network; the fallback must not leave the operator on a
page that still looks current while it is not.

**Independent Test**: with the page fetch failing when the version moves ahead, today's
invalidation applies at once (badge, controls disabled); a later poll that fetches succeeds
applies the fresh content and undoes the invalidation; so does pressing Reload.

**Acceptance scenarios**

1. **Given** the version moved ahead and the page fetch fails (offline, 5xx), **When** the
   attempt fails, **Then** today's invalidation applies meanwhile: `dataset.pageStale = 'true'`,
   open dialogs close, the enabled `#read` buttons are disabled, `#freshnessBadge` stays shown —
   and the next poll tries the in-place update again.
2. **Given** the fetch keeps failing, **When** a later poll's update fetch succeeds, **Then**
   the fresh content is swapped in place, the invalidation is undone (buttons re-enabled, badge
   hidden) — no browser reload.
3. **Given** the page is invalidated as a fallback, **When** the operator presses the badge's
   Reload button, **Then** the page re-fetches in place and clears the invalidation as today
   (reading/R74).
4. **Given** the open page no longer exists on the server (deleted; the fetch answers 404),
   **When** the poll sees it, **Then** it is treated as a failed update: today's invalidation
   applies and the next poll retries.

### Edge Cases

- **When** the version moves ahead again while an update is in flight **Then** the next poll sees
  the newer version and updates again; the newest content wins.
- **When** the fresh page is identical to what is shown (a version bump without a visible change)
  **Then** the swap is harmless and the baseline moves.
- **When** a save from this browser lands at the same time as the poll **Then** the existing
  `editor:saved` / `freshness:write` fences keep the poll from racing the save.
- **When** the operator presses the badge's Reload while an update is already running **Then**
  only one update applies.
- **When** the page is in a `lists`-only sidebar switch **Then** the update behaviour of the open
  stage page is unchanged from today (the sidebar reconciliation is reading/R73, untouched).
- **When** two tabs show the same page **Then** both update in place from their own polls.
- **When** a dialog for another entry is open while the update lands **Then** it stays open
  untouched; only a dialog whose own entry was removed closes.
- **When** the conflict re-open loads the entry's fresh content but the typed text is empty
  **Then** nothing is saved on its own — the operator still presses Save.

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | On a service, template or song page, when `/freshness/page/` reports a version different from `#read`'s baseline, the page SHALL re-fetch its own URL (`cache: 'no-store'`) and apply the fresh page content in place through the existing in-place refresh path (`gkpsNavigate` `kind: 'refresh'` → `applyPage`) — without a browser reload, without setting `pageStale`, without disabling any control in `#read` and without closing any dialog. | `reading/R72` |
| FR-002 | While that update is in flight the page SHALL show `#freshnessBadge` with a notice that the page was edited elsewhere and is being updated; the badge SHALL hide when the fresh content is in place. The update itself is quiet: no pending bars, no history entry (`skipHistory`), no announcement beyond the badge. | `reading/R72` |
| FR-003 | The update SHALL keep the operator's place: the same target identity (entry/screen) stays on the stage, the target cue does not flash (reading/R100), the undo/redo history is kept (reading/R96). | `reading/R72`, `reading/R96`, `reading/R100` |
| FR-004 | The existing fences SHALL hold: in-flight polls are fenced by the generation token, pending writes (`freshness:write`), save refreshes (`editor:saved`), reorder baselines (`freshness:baseline`) and live `(kind,id,version)` checks; non-2xx, failed or non-numeric poll responses change nothing. | `reading/R72` |
| FR-005 | While a dialog is open the update SHALL still apply to the page behind it (the badge shows, the content swaps in place), leaving the dialog open and its typed content untouched — except when the dialog's own entry was removed by the update: then the dialog SHALL close immediately. | `reading/R72` |
| FR-006 | When the in-place update fetch fails (offline, non-2xx, 404), today's invalidation SHALL apply meanwhile — `dataset.pageStale = 'true'`, open dialogs closed, enabled `#read` buttons disabled, `#freshnessBadge` shown (reading/R74) — and the next poll SHALL try the in-place update again; a later successful update SHALL swap the content in place and clear the invalidation (buttons re-enabled, badge hidden) without a browser reload. | `reading/R72`, `reading/R74` |
| FR-007 | The badge's Reload button SHALL stay the manual path: it re-fetches the current URL in place and clears the invalidation (reading/R74), available while the being-updated notice shows and while the fallback invalidation is up. | `reading/R74` |
| FR-008 | A page restored from the bfcache (`pageshow` persisted) SHALL keep its quiet in-place refresh (now the same path as FR-001). | `reading/R72` |
| FR-009 | A `shell:page` stage-swapping navigation SHALL keep clearing the freshness state as today; a `lists`-only sidebar switch SHALL NOT touch it. | `reading/R72`, `reading/R74` |
| FR-010 | The `/freshness/page/`, `/freshness/services/`, `/freshness/songbooks/`, `/freshness/songs/` endpoints, the sidebar reconciliation (reading/R73), in-page navigation and save refreshes SHALL be unchanged. | `reading/R72`, `reading/R73` |
| FR-011 | The sentences in `reading/R96` and `reading/R100` that name the stale badge SHALL be reconciled with the new behaviour: the undo pill's hide rule and the target cue's no-flash rule. | `reading/R96`, `reading/R100` |
| FR-012 | When a save from an editor dialog opened before the change is refused as a conflict (HTTP 409, the version guard), the dialog SHALL keep the operator's typed text and re-open the entry with the fresh content (the entry's new version), so one more Save applies the text — no retyping, no silent loss (owner, 2026-12-31). | `reading/R72` |

### Key Entities

- **The open page's baseline** — `#read[data-page-kind]`, `[data-page-id]`, `[data-page-version]`,
  updated by the in-place refresh and by `freshness:baseline` events; nothing new is persisted.
- **The freshness poll** — `GET /freshness/page/?kind=&id=` → `{version: int}`; unchanged.

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | On a service page open in one browser and edited in another, the new content appears in the stage within one poll interval, with no browser reload. | E2E: the page poll interval forced to 100 ms; the edited text visible within 5 s; `performance.navigation` untouched. |
| SC-002 | While the update is in flight the badge shows the being-updated notice and hides when the fresh content is in place; no control was disabled, `dataset.pageStale` was never `'true'`; an open dialog for an entry that still exists stays open with its typed text (per FR-005), and a dialog whose entry was removed closes at once. | E2E: probes over the update window (route-delayed page fetch): badge visible with the notice text during, hidden after; controls enabled throughout; dialog text unchanged; removed-entry dialog closed. |
| SC-003 | The operator's stage place is unchanged after the update — the same entry/screen stays on the stage; the target cue did not flash; the undo pill history survives. | E2E: the active screen's `data-entry-key` / `data-screen` equal before and after; no `targetFlash` class; the undo button still enabled after an undoable edit. |
| SC-004 | The same for a template page (`kind=template`) and a song page. | E2E: version moved ahead → the content updates in place; no badge. |
| SC-005 | A failed poll or a malformed payload changes nothing; a failed update fetch applies today's invalidation and the next successful poll (or Reload) swaps the content and clears it. | E2E/unit: route-faked 500/malformed responses; after a 500 the page is stale with disabled controls and the badge; a later 200 updates in place and re-enables them. |
| SC-006 | The existing freshness behaviour the owner did not ask to change stays green: sidebar reconciliation (reading/R73), save refreshes, reorder baselines, in-page navigation, the bfcache refresh. | The updated freshness modules and the guard suites. |
| SC-007 | A save from a dialog opened before the change is refused with 409; the dialog then shows the entry with the fresh content and still carries the typed text; saving once more succeeds. | E2E: open the editor, change the entry from another client, press Save → the conflict response → the form re-opened with the new version and the typed text; a second Save returns 200 and the stage shows the text. |

## UI/UX

`n/a for new drawing — the existing #freshnessBadge and its shipped CSS are reused: shown while an update is in flight with a notice that the page was edited elsewhere and is being updated (proposed wording: "This page was edited elsewhere — updating…"), shown in the fallback (failed update) exactly as today (reading/R74), hidden otherwise. The exact notice wording is settled at Implement.`

## Assumptions

- "The contents of the current page" means the reading page's stage content as the in-place
  refresh already swaps it (the fresh document's `#read` and header), not a merge of individual
  fields; the sidebars keep reconciling independently (reading/R73).
- Only the three versioned page kinds that poll `/freshness/page/` today — service, template,
  song — are in scope.
- The poll cadence (10 s), the endpoints' payloads and the fences stay as they are.
- No new visible control or new wording is introduced beyond the Clarifications answers.
- Which individual entries changed inside an update is NOT shown: the owner skipped the
  changed-entries question, so no per-entry count, names or flash is added and the target cue's
  no-flash rule (reading/R100) stays as it is. The badge is the plain being-updated notice.

## Clarifications

### Session 2026-12-31

- Q: What should the operator see when the page updates itself? → A: "show a badge that it was
  edited elsewhere and it is being updated" — the badge shows the being-updated notice while
  the update is in flight and hides when the fresh content is in place (FR-002).
- Q: When the in-place update cannot be fetched (offline, server error) or the open page is gone
  (404), what should happen? → A: "retry next poll; in the mean time, show today's invalidation
  until the update is fetched or it is manually reloaded" — today's invalidation applies
  meanwhile and a later successful update or the Reload button clears it (FR-006, FR-007).
- Q: Is there a way to know which entries were changed? → answered: the fresh page can be
  compared with what is on screen by entry identity (changed/added/removed lists, no server
  change). The follow-up — what the update should show about them — was SKIPPED by the owner
  (`skipped: true`), so: assumed the plain badge only, no count, names or flash.
- Q: When a dialog is open and the page changed elsewhere, what should the in-place update do?
  → A: "show the changed and updating badge, and update the page behind the dialog. if the
  current open dialog's entry was removed, close the dialog immediately. otherwise, leave it
  open. when the save is refused as a conflict, keep the typed text and re-open the entry with
  the fresh content so one more save applies it" — FR-005, FR-012.
