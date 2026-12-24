# Research: undo/redo on the open service and song reading stage

Phase 0 (SDD-11). Each decision: **Decision / Rationale / Alternatives / Provenance**.
Exit condition: zero unknowns — every open question below is decided, with the
residual risks named as verification duties in `plan.md`, not carried as gaps.

## D1 — Capture seam: instrument the existing save sites, record in one module

**Decision.** A new `static/web/history.js` owns the stack, the cluster UI and
replay. Recording happens through small synchronous dispatches from the save
sites that already know before/after state:

- `editors.js` `submit()` — the one path every modal form save takes (sidebar
  records, entries, old items, slots). At form-load time the initial
  `FormData` is snapshotted (edit = before-values; create = empty); at submit
  the submitted `FormData` is the after-values. On JSON success the site
  dispatches `history:record` with `{saveUrl, kind, id, before, after,
  deleteUrl, label}`; `history.js` decides recordability (D5) and pushes.
- `entries.js` `confirmDelete()` and `editors.js` record-delete — before the
  delete POST, fetch the record's edit-form fragment (the GET endpoints the
  modals already use), snapshot its fields as before-values, and capture the
  stage seam (predecessor `data-anchor` marker / `start`). Success records a
  `delete` entry.
- `reorder.js` — `settled` (order before the write) and `sentOrder` (posted)
  bracket one write; success records `reorder` with before/after id lists.
  Coalesced queued writes are one entry per settled POST, matching the
  server's own write granularity.
- `songs_verse.js` — verse modal open captures the lyric textarea's initial
  value; submit success records verse create/edit; delete confirm captures the
  lyric text and the full live id order from the stage DOM before posting.
  Verse reorder records like `reorder.js` (`drag.order` → posted `ordered_ids`).
- `preview.js` `saveBreaks()` — before = current `{breaks, defaultMode}` at
  call time, after = `{next, nextMode}`; success records `screen-breaks`.

**Rationale.** Every save site already holds both states at the moment of the
write; no site has to guess. One recorder keeps stack/redo/cluster rules in one
home (Constitution 7, smallest honest thing that still has one home).

**Alternatives.** Recording from `editor:saved` alone — rejected: its detail
carries only `{ok, id, kind}`; the before-values are gone by then, and several
sites (reorders, screen-breaks) never dispatch it. A fetch interceptor —
rejected: worse than the disease, hides the seam from every reader.

**Provenance.** `editors.js:373-442` (`submit`), `entries.js:2318-2392`
(`confirmDelete`), `reorder.js:205-269` (`send`, `settled`/`sentOrder`),
`songs_verse.js:228-283,457-505`, `preview.js:459-514` (`saveBreaks`).

## D2 — Replay: inverse writes through the same endpoints, fresh guards

**Decision.** Undo/redo replay in `history.js` posts to the very endpoints the
original save used, with guard values refreshed at replay time:

- *edit* — GET the edit form, take its hidden `expected_version` /
  `expected_parent_version`, then POST the captured before/after fields with
  those values overwritten in. (Captured fields carry the version the form
  opened with, which is stale by replay time; `versions.guard` refuses on
  mismatch, `multimedia/web/reading/versions.py:46-50`.)
- *create* — undo POSTs the captured delete URL (no guard fields, exactly as
  today's confirm-delete does, `entries.js:2350-2352`); redo re-POSTs the
  captured create `FormData` to the create save URL (`?tatib=` plus the
  captured `after` seam), with `expected_parent_version` refreshed from the
  live stage's `data-page-version`.
- *delete* — undo re-POSTs the captured before-fields to the create URL with
  the captured seam marker (`after=e<pk>` / `l<pk>` / `start`, honoured by
  `entry_save`, `views.py:948-979`; slot options ride the parent marker).
  Redo POSTs delete on the recreated id.
- *reorder* — POST the before/after `{tatib, entries:[{entry}]}` /
  `{song, ordered_ids}` payloads to the same reorder endpoints.
- *screen-breaks* — POST `{breaks, default_screen_mode, text_signature,
  screen_state_signature}` to the entry's `screen-breaks` URL, signatures
  read fresh from the stage's own preview fragment for that entry
  (`_preview_src.html` script templates carry the split's data attributes);
  a stale text signature after an intervening text edit yields the server's
  409, which is FR-008's failure path by design.
- *verse delete* — undo is two-step: `verse/new/save/` with the captured
  lyric (appends), then `verse/reorder/` with the captured full order with
  the new id spliced into the captured index. Undo-create of a verse is the
  verse delete endpoint; redo-create is `verse/new/save/` again.

Id remapping: replay resolves every recorded id through an old→new map each
time (e.g. redo-create mints a new pk; a later redoable edit/reorder naming
the old pk resolves to the new one). Stack order (LIFO) means targets exist
when replayed; the map covers the create/delete churn.

Success refreshes the stage in place through the same `editor:saved`
mechanism the sites use (`reading.js:2835` handler; `detail.viewUpdate`
awaited where the sites await it). Replay never dispatches `history:record`;
it moves the pointer only after the write succeeds (FR-008).

**Rationale.** The server stays the only content store; no new endpoint, no
stored snapshot a second tab could replay against a moved-underneath record.
The version guard remains the stale-write referee, now with fresh values.

**Alternatives.** A server-side undo verb holding snapshots — rejected for
this slice: it needs a storage/lifetime design the request explicitly refuses
(history dies with the tab), and every inverse above already exists.
Omitting guards at replay — rejected: would silently overwrite another tab's
edit, the exact failure spec 254 exists to stop.

**Provenance.** `views.py:897-997` (`entry_save`: `after` seam, parent
marker, responses `{ok, id, kind}`), `views.py:1056-1083` (`entry_delete`),
`views.py:1398-1472` (`entry_reorder`), `verses.py:71-239` (verse verbs;
delete is soft-delete + renumber, responses carry `verse`/`number`),
`views.py:1000-1053` (`entry_screen_breaks` signatures), `versions.py:30-56`.

## D3 — Verse saves stop reloading the tab

**Decision.** `songs_verse.js` create/edit/delete success paths replace
`location.reload()` with dispatching `editor:saved` (kind `verse` plus the
affected song id) so `reading.js` refreshes the stage in place, as entries
already do. Failure paths toast through the existing feedback surface instead
of reloading.

**Rationale.** A full reload destroys in-memory history by construction
(FR-001's tab-close rule), so US2 is unbuildable while verse saves reload.
The in-place refresh mechanism exists and is the house pattern (spec 293).

**Alternatives.** Recording verse history server-side so it survives reload —
rejected: contradicts the request's lifetime rule. `gkpsNavigate` refresh
directly — equivalent; `editor:saved` is the established seam, so use it.

**Provenance.** `songs_verse.js:483-484,500-501` (reload on both paths today);
`reading.js:2835ff` (in-place refresh handler); spec 293 (in-place lists).

**Risk.** If the `editor:saved` refresh does not repaint a song stage from
some entry point, the fallback is an explicit `gkpsNavigate(...,
{kind:'refresh'})` at those sites. Covered by the US2 E2E row, not left open.

## D4 — Choice-delete cascade replays as a group

**Decision.** Deleting a choice entry cascades to its options server-side
(`entry_delete` → `current.delete()`, `views.py:1071`). Its history entry
captures the choice's fields plus each option's edit-form fields in order.
Undo replays creates in order — choice first (at the captured seam), then
each option with the parent marker rewritten to the recreated choice's id
(D2's remap covers the marker value). First failure stops the replay,
refreshes the stage to whatever the server holds, and reports failure with
the pointer unmoved (FR-008's honest partial state).

**Rationale.** The alternative — silently excluding choice deletes — breaks
the accepted "every successful stage save" scope. Group replay is the same
mechanism as single recreates, sequenced.

**Alternatives.** Server-side transactional restore verb — rejected with D2's
no-new-endpoint decision; the blast radius (snapshot storage) is out of the
request's lifetime rule.

**Provenance.** `views.py:912-915,964-971` (parent marker handling);
`tatib.html:106-121` (options render under their choice).

## D5 — What records: identity match to the live page

**Decision.** `history.js` records an entry only when, at success time, the
live `#read` identity (normalized kind + id; `tatib`→`service`) equals the
page the save was captured on, and the save is one of D1's kinds. Creates
that navigate to a newborn record (sidebar create, spec 209/225) therefore
record nothing on the origin page, and the arriving page starts empty
(FR-001). Edits of records other than the open one (sidebar edit from another
section, spec 134) record nothing. Generate (`tatib_generate`) and copy-as-
template create *other* records and navigate — same rule, not recorded.
Deletions of the open record swap the stage to nothing-open (spec 221): the
identity no longer matches, the stack clears, and there is nothing to undo
to — you cannot undo into a deleted record's page.

**Rationale.** The request binds history to "the current page"; identity
matching is that sentence made mechanical, and it falls out at one place
(the recorder) instead of per site.

**Alternatives.** Recording everything and clearing on navigation — rejected:
a sidebar rename of a non-open song would enter the open service page's stack
and replay against the wrong page.

**Provenance.** `reading.js:2843-2878` (born-record navigation),
`freshness.js:5-38` (trackable kinds, identity normalization),
`docs/spec/reading.md` R-spec 134/221/225 behaviours.

## D6 — Lifetime: identity-keyed clearing on `shell:page`

**Decision.** `history.js` listens to `shell:page`. On each event it reads
the live `#read` identity *after* the swap: if it differs from the history's
key (or the stage is gone/empty-kind), the stack clears and the cluster
morphs out; same-identity refreshes (post-save in-place refreshes, list-only
swaps) keep the stack. A full reload/tab close needs no code — the module
state dies with the document, and nothing is written to any storage.

**Rationale.** Clearing on every stage-reset kind would wipe the entry just
recorded, because post-save refreshes ride the same navigation (`kind:
'refresh'`); identity is the only signal that distinguishes "same page,
repainted" from "another page". This also honours spec 302's list-only-swap
preservation for free.

**Alternatives.** Clearing on the `STAGE_RESET_KINDS` set (`freshness.js:5`)
— rejected for the refresh reason above. Keying on URL — rejected: in-page
navigation doesn't always change location (`reading.js:2879`), and stage
identity is already the shell's own currency.

**Provenance.** `freshness.js:92-98` (the same event, coarser rule),
`reading.js:2835ff` (refresh rides), spec 302 (list-only preservation).

## D7 — Freshness badge hides the cluster; nothing else changes

**Decision.** `history.js` observes `#freshnessBadge`'s `hidden` attribute
(`MutationObserver`). While shown: cluster morphs out fast (120ms, spec
UI/UX) and is `hidden` — regardless of stack — and pointer movement does not
move. Badged cleared without identity change: cluster re-morphs in with its
prior pointer state. The stale lock itself (`freshness.js:67-79`, spec 258)
is untouched; the cluster lives inside `#read`, so the lock's
`[data-page-stale]` button rule also covers it defensively during the morph.

**Rationale.** The request's exact words; the badge is the page's one
top-centre pill and the cluster must never compete with the reload offer.

**Alternatives.** CSS sibling selectors — rejected: the badge is a child of
`body`, the cluster of `.read__head`; no sibling relation exists, and the
observer is six lines.

**Provenance.** `base.html:26-29` (badge in shell), `freshness.js:55-79`
(`clearStale`/`invalidate`), `components.css:684-699` (badge pill + stale
lock), spec 258.

## D8 — Cluster component: shell markup, morph states in CSS

**Decision.** Markup added once in `reading/base.html` inside `.read__head`
(after `.read__head-top`): `#readingHistory` group, Undo/Redo buttons with
glyph + visible label, `aria-label`/`title` naming the pending edit, and
`disabled` per pointer position. Visibility states are classes: default (morph-in on
unhide), `.is-hiding` / `.is-hiding-fast` (morph-out, then `hidden` set by
the module after 180/120ms; rapid toggles cancel the pending hide).
`prefers-reduced-motion` disables both keyframes and the module's delays
fall back to instant (the preview's exact rules, frozen in spec UI/UX).

**Rationale.** The head exists on every reading page (Bible included, where
FR-009 keeps it permanently hidden because no site ever records there). One
component, one CSS home beside the freshness pill it mirrors.

**Alternatives.** Per-template blocks in `song.html`/`tatib.html` — rejected:
duplication across templates for a shell-level concern, and the Bible/search
pages would need guarding anyway.

**Provenance.** `base.html:460-477` (`.read__head` anatomy),
`components.css:1291-1320` (action-line measures), spec 310 preview
(`specs/310-reading-stage-undo-redo/preview/`).

## D9 — No shortcuts, no storage, no cross-tab anything

**Decision.** Buttons only (Clarify). No keydown handler is added anywhere;
FR-010 is satisfied by absence and covered by a regression assertion that
Ctrl+Z inside a stage textarea still performs native undo (no listener
intercepts). No `localStorage`/`sessionStorage` keys; no `BroadcastChannel`.

**Rationale.** The owner's answers, verbatim. Absence is also the cheapest
correct implementation.

**Alternatives.** — none; decided at Clarify.

## D10 — Failure surface: existing feedback, pointer unmoved

**Decision.** Replay runs under `gkpsEditFeedback.beginAction` (the surface
every save site uses): pending "Undoing…/Redoing…", success names the edit,
failure shows the server's `message` when the refusal carried one (409
conflict body, `versions.py:25-27`) else the generic line. On failure the
stage refreshes in place (server state is truth), the pointer does not move,
and the cluster re-renders from the pointer — a retry is one press away.

**Rationale.** FR-008's contract with the machinery that already speaks it.

**Provenance.** `feedback.js` (`beginAction`), `editors.js:380-385` (usage
shape), `versions.py:16-27` (conflict message).

## Risks carried into verification (decided, not unknown)

- R1: `editor:saved` refresh repainting a song stage after D3 — proven or
  fallback-switched by the US2 E2E row.
- R2: screen-breaks signature source in the stage preview fragment — proven
  by its E2E row; failure mode is a clean FR-008 toast, never a wrong write.
- R3: choice-group replay ordering with the seam markers after
  intervening reorders — stack order (LIFO) is the argument; the
  delete-then-undo-after-reorder E2E scenario is the proof obligation.
- R4: media-entry create replay after undo-delete where the file was removed
  from the Media Library in between — the create POST refusing is FR-008;
  the happy path (entry delete never touches the library file) is the E2E row.

Zero unknowns remain for Plan Phase 1: every surface above has a decided
mechanism, and each risk names the test that retires it.
