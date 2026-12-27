# Feature Specification: Edit hymn-book verse lyrics for the signed-in owner

**Slice**: `specs/316-hymn-verse-lyric-editing`
**Branch**: `feat/316-hymn-verse-lyric-editing`
**Created**: 2026-12-16
**Status**: Accepted (gate 1: owner approved the consolidated plan in the
planning session on 2026-12-16 and answered "proceed" to build it)
**Input**: "when im signed in to the admin/settings page, i can edit the
hymn-book song verses (only edit the lyrics, not reorder)" — clarified with
the owner: the edit surface is the hymn song's reading page (not new
settings screens), available only while a valid `/settings/` owner session
exists in that browser; and the unauthenticated hymn writes the songs API
currently accepts are closed in the same slice.

## User Scenarios & Testing

### US1 — The signed-in owner corrects a hymn lyric (P1)

**Why this priority**: It is the request itself — a typo in a published hymn
verse currently cannot be fixed anywhere in the product.
**Independent Test**: Sign in at `/settings/`, open a hymn song in Kidung,
edit one verse's words in the existing *Edit verse n* modal, save, and see
the corrected words on the page after reload with the verse numbers and
order unchanged.

**Acceptance scenarios**

1. **Given** a valid owner session in the browser and a hymn song with live
   verses, **When** its song page renders, **Then** each verse row draws the
   edit (pencil) control only — no grip, no *Add verse* — and the pencil
   opens the existing *Edit verse n* modal prefilled with that verse's
   lyric, with no *Delete verse* control.
2. **Given** that modal, **When** the owner saves changed, non-blank words,
   **Then** only `Verse.lyric` changes: the verse keeps its number and its
   song keeps its verse order; the verse, song and referencing services'
   versions bump and one `song_verse` edit activity row is written.
3. **Given** that modal, **When** the words are blank or unchanged, **Then**
   blank answers 400 with no write and no log row, and unchanged is a no-op
   with no bump and no log row (the ordinary-song behaviour, limb for limb).

### US2 — Everyone else still sees a locked hymn (P1)

**Why this priority**: The lock is the feature's boundary; without it this
slice would simply un-read-only the hymn corpus.
**Independent Test**: Without an owner session (anonymous, ordinary Django
login, or an expired/revoked owner session), open the same hymn song page:
no verse controls, and direct save/add/delete/reorder requests for its
verses are refused without writes.

**Acceptance scenarios**

1. **Given** no valid owner session, **When** a hymn song page renders,
   **Then** it is pixel-for-pixel today's page: no pencil, grip, *Add
   verse* or empty-state invitation.
2. **Given** a valid owner session, **When** any add, delete or reorder
   request names a hymn song or verse, **Then** the server refuses (403)
   and nothing is written or logged — the modal's create form for a hymn
   song likewise never renders.
3. **Given** an ordinary (non-hymn) song, **When** anyone uses it as today,
   **Then** add/edit/delete/reorder behave exactly as before this slice.

### US3 — The songs API cannot bypass the lock (P2)

**Why this priority**: `VerseViewSet` previously accepted unauthenticated
writes — including `number` and `song` changes — to hymn verses; leaving
that open would void US1/US2.
**Independent Test**: Send create/update/delete requests to
`/api/songs/verses`, `/api/songs/songs` and `/api/songs/books` naming hymn
rows (and the same requests naming ordinary rows as controls): every hymn
write answers 403 with the row unchanged and zero activity rows; reads and
ordinary writes are unchanged.

**Acceptance scenarios**

1. **Given** any caller, owner session or not, **When** a verse write
   creates into, updates (including `lyric`, `number` or `song` changes)
   or deletes a hymn-book verse, **Then** the API refuses with 403, the
   stored verse is unchanged, and no activity row is written.
2. **Given** any caller, **When** a song write updates/deletes a hymn song
   or creates a song in a hymn book, or a book write updates/deletes a
   hymn book or creates/changes `is_hymn_book`, **Then** the API refuses
   with 403 and no activity row is written.
3. **Given** the same endpoints, **When** the target is an ordinary book,
   song or verse, **Then** writes behave exactly as before this slice,
   including their activity rows.

### Edge Cases

- **When** the owner session expires or its credential rotates mid-edit,
  **Then** the next save is refused (403) and the page re-renders locked;
  the checker is `get_owner_session`, the same gate every `/settings/`
  page uses.
- **When** `SIDEBAR_EDITORS_REQUIRE_LOGIN` is on and the owner signed in by
  TOTP (no Django user), **Then** the owner session alone authorizes the
  hymn lyric save and modal open; it authorizes nothing else.
- **When** a hymn song has no live verses, **Then** the owner sees no
  invitation and no Add control — there is still no way to add a hymn verse.
- **When** a hymn verse is named by a Tata Ibadah entry, **Then** lyric
  editing still works (references name verse IDs, and the words are what
  the entry displays); deletion stays impossible for hymns regardless.
- **When** the owner opens the page on a phone (coarse pointer), **Then**
  tapping the verse opens the same lyric modal (the existing `.v__acts`
  tap rule), and no hold-to-reorder gesture exists because no grip renders.

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | A hymn song page SHALL render, per live verse, the existing edit control and only that control (no grip, no Add verse, no empty invitation) exactly when a valid owner session is present; the control opens the existing *Edit verse n* modal with the lyric field and no delete control. | `reading/R40` (modified) |
| FR-002 | The verse save verb SHALL accept a hymn verse's lyric change only under a valid owner session, changing `lyric` alone (any `number`/`song` payload is ignored, as today), with blank → 400, unchanged → no-op, and the ordinary save's version bumps and activity row on a real change. | `reading/R40` (modified) |
| FR-003 | Verse add, delete and reorder verbs, and the verse editor's create form and delete control, SHALL refuse/exclude hymn songs and verses for every caller, owner included. | `reading/R40` (modified) |
| FR-004 | Without a valid owner session — anonymous, ordinary Django-authenticated, or expired/revoked owner — hymn pages, modal and saves SHALL behave exactly as before this slice. | `reading/R40` (modified) |
| FR-005 | The songs API SHALL refuse (403) every write that creates, updates (any field) or deletes a hymn-book verse, for every caller; reads and ordinary-book verse writes SHALL be unchanged. | `reading/R40` (modified); `app-settings/R5` (403 limbs hold) |
| FR-006 | The songs API SHALL refuse (403) every write that updates/deletes a hymn song, creates a song in a hymn book, updates/deletes a hymn book, or creates/changes `is_hymn_book`; ordinary book/song writes SHALL be unchanged. | `reading/R40` (modified); `app-settings/R5` (403 limbs hold) |
| FR-007 | Refusals under FR-003/FR-005/FR-006 SHALL write zero `ActivityLog` rows and change no stored row; a real owner lyric edit SHALL write exactly one (FR-002). | `app-settings/R5` (modified wording only) |

### Key Entities

- **`Verse.lyric`** — the mutable text this slice touches; `number` and
  `song` become immutable for hymn verses on every HTTP path.
- **Owner session** (`app_settings_owner` session payload, `auth.py`) — the
  credential-bound session `/settings/` establishes; `get_owner_session`
  is the sole new gate, checked per request so expiry/rotation applies
  immediately. It is not a Django login and confers no other editor rights.
- **`Book.is_hymn_book`** — the corpus boundary every rule keys on; the API
  may no longer create or flip it.

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | Owner lyric edit changes only `lyric`: verse number, sibling order and song identity byte-identical before/after; versions bump once. | Domain test in `multimedia/web/reading/test_verses.py` + E2E stage text after reload |
| SC-002 | Locked states are indistinguishable from today: no controls rendered, saves 403, stored rows and log count unchanged. | Domain/API tests + E2E pencil count 0 without session |
| SC-003 | Every hymn-corpus API write in the FR-005/FR-006 matrix answers 403 with zero row changes and zero new activity rows; ordinary controls stay 201/200/204. | API tests in `multimedia/api/songs/tests.py` |
| SC-004 | Ordinary-song web editing (add/edit/delete/reorder) and the existing activity-log API lane stay green. | Existing `test_verses.py`, `app_settings` API activity test (baseline red in §Assumptions is the one named exception) |

## UI/UX

Live preview at the hymn song route on a dev server from this worktree
(see `preview/README.md` for the run command and fixture). Numbers are the
existing editor's, unchanged by this slice except where a control appears
or disappears:

- **Layout / position**: the pencil joins today's `.v__acts` gutter
  (absolute, `left: 0`, `top: 8px`, width `2.6rem` desktop / `1.7rem`
  ≤720px) above the verse number, which fades out on hover/focus exactly
  as on ordinary songs; the lyric column never moves.
- **Size / spacing**: pencil 20×20px, 16px icon (15px ≤720px), 6px radius;
  no grip means no 2px gutter gap to align — the single control sits at
  the gutter's top. No new elements elsewhere on the page.
- **Colour / typography**: unchanged tokens; hover/focus/active washes are
  the existing `.v__edit` rules verbatim.
- **States**: hover reveal (opacity 120ms, 90ms delay) and focus-within
  reachable by hand on desktop; on coarse pointers the verse tap opens the
  modal (spec 296 rule, keyed on `.v__acts`); disabled/empty/error states
  are today's — a hymn song with no verses renders no invitation for
  anyone, owner included.
- **Motion**: none added.
- **Responsive**: ≤720px gutter narrows to `1.7rem` per the existing rule;
  the modal is the existing large editor (`data-editor-size="large"`).

## Assumptions

- The owner manages hymns from the same browser they signed in at
  `/settings/` — the session is browser-close, 24h-inactivity and
  credential-bound (spec 298), so a second browser/profile sees the locked
  page. This is the requested behaviour ("when I'm signed in").
- Gate 1 is the owner's approval of the consolidated plan in the planning
  session (surface and API decisions recorded in Clarifications); the spec
  was written from that approved plan.
- Bump is `minor` (declared formally at Plan): new owner capability in an
  existing capability, plus a closing of API writes that the capability
  never sanctioned.
- Baseline lane note: on untouched develop, `multimedia.api.songs.tests`
  has one pre-existing failure (`test_current_song_endpoints_…` expects the
  book payload without `version`, which the payload now includes). It is
  not this slice's to fix and is recorded in Plan's traceability as the
  known baseline.
- Zero `[NEEDS CLARIFICATION]` markers remain: surface, API strictness and
  the song/book guard rails were each decided by the owner in the planning
  session (Clarifications below).

## Clarifications

### Session 2026-12-16

- Q: Where should hymn verse lyric editing live — new settings screens,
  reading page too, or reading page only? → A (owner): reading page only,
  gated on the settings owner session; `/settings/` screens unchanged.
- Q: The songs API accepts unauthenticated hymn verse writes (including
  renumbering) — separate card or this slice? → A (owner): fold it into
  this slice.
- Q: How strict should the API be for hymns? → A (owner, after a plain-words
  explanation of the options): refuse hymn writes via the API completely,
  for everyone; the reading page is the only hymn lyric path.
- Q: Include the song/book API guard rails (moving a hymn song to an
  ordinary book, flipping `is_hymn_book`) in the same tightening?
  → A (owner): "proceed" on the consolidated plan that included them.
