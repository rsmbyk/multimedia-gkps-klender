# Research: Edit hymn-book verse lyrics for the signed-in owner

**Spec**: `specs/316-hymn-verse-lyric-editing/spec.md`
**Unknowns remaining**: 0

## D001 — Reading page surface, settings screens unchanged

- **Decision**: The hymn lyric editor lives on the hymn song's existing
  reading page, reusing its pencil and *Edit verse n* modal; no new
  `/settings/` routes, templates or drill-downs.
- **Rationale**: Owner decision in the planning session. The song page
  already owns verse rendering, the modal, version guards and freshness;
  a settings drill-down would have to re-derive song search/pagination
  over hymn books with hundreds of songs and duplicate the save contract.
- **Alternatives considered**: Settings-only drill-down (book → song →
  verses); reading page too. Both rejected by the owner in favour of
  reading-page-only.
- **Provenance**: owner decision (planning session, 2026-12-16).

## D002 — Gate on `get_owner_session`, not on Django login or editor settings

- **Decision**: Hymn lyric editing is authorized by
  `multimedia.app_settings.auth.get_owner_session(request)` being valid —
  the same check `/settings/` uses — in `SongDetailView` context,
  `editors.build_form` / `editor_form`, and `verses.verse_save`. For the
  modal/save paths the owner session is an alternative to
  `editors_allowed`, scoped to the verse-edit case only.
- **Rationale**: The owner session is a session payload
  (`OWNER_SESSION_KEY`) in the ordinary session store, shared by reading
  routes in the same browser; it is credential-bound, so TOTP-only owners
  (no Django user row in play) work, and rotation/expiry invalidates
  immediately. A Django-login gate would exclude TOTP sign-ins and admit
  staff/superusers who never authenticated to settings — the opposite of
  the request ("when I'm signed in to the admin/settings page").
  `editors_allowed` defaults to open and only optionally requires staff
  login; letting it veto a TOTP owner would make the feature depend on an
  unrelated deployment flag.
- **Alternatives considered**: `request.user.is_staff` (above); a new
  settings endpoint checked by `owner_required` (rejected with D001).
- **Provenance**: research — `auth.py` (`get_owner_session` expiry and
  fingerprint behaviour) and `editors.editors_allowed` read in full.

## D003 — Reuse `verse_save` and the editor modal; keep every other hymn refusal

- **Decision**: `verse_save` gains a hymn branch: hymn + valid owner
  session → proceed with the existing lyric-only body (blank 400,
  unchanged no-op, version bumps, activity row); hymn without → 403 as
  today. `verse_new`/`verse_delete`/`verse_reorder` keep `_ordinary_song`
  untouched. The modal path (`editor_form` → `build_form` (verse, pk) →
  `_editor_form.html`) admits an existing hymn verse under the same
  condition and hides its delete control; create (no pk) still refuses
  hymn songs.
- **Rationale**: `verse_save` already ignores every payload field except
  `lyric`, so "lyric only, never reorder" falls out of the existing verb;
  its bumps/activity match spec 254/298. Threading the owner check into
  the three `_ordinary_song` verbs guarded by a shared helper would risk
  widening add/delete/reorder by accident.
- **Alternatives considered**: A dedicated settings POST endpoint
  duplicating the save (rejected, D001); parameterizing `_ordinary_song`
  with an `allow_hymn` flag used by all four verbs (rejected — one flag
  away from owner reorder/delete).
- **Provenance**: research — `verses.py`, `editors.py`, `views.py`
  (`editor_form`, `_editor_fragment_context`, `SongDetailView`) and
  `songs_verse.js` (the live modal submits JSON to `verse_save`) read in
  full.

## D004 — API: refuse hymn writes for everyone; no lyric-only owner API path

- **Decision**: `VerseViewSet` (and the FR-006 song/book guards) refuse
  every write whose target or payload lands in the hymn corpus, raising
  `PermissionDenied` before save, regardless of caller or session. Reads
  and ordinary writes are untouched.
- **Rationale**: Owner decision after the alternatives were explained.
  The only first-party verse writer through this API was the legacy
  management screen (`/manage/…`, retired to a 302 in spec 194); OBS and
  reading code only GET. Accepting owner-lyric PATCHes would need
  owner-session plumbing into DRF plus lyric-only validation, to serve a
  path no live client uses. Refuse-all keeps one sanctioned hymn path.
- **Alternatives considered**: Owner-session lyric-only PATCH (rejected
  by owner); owner session required for *all* verse writes (rejected —
  breaks the codified open ordinary-write behaviour and the spec-298
  activity-lane tests for no hymn benefit).
- **Provenance**: owner decision (planning session, 2026-12-16); consumer
  census by grep over `multimedia/obs`, `multimedia/web`, `scripts`.

## D005 — Close the two circumventions with the verse lock

- **Decision**: The same refusal covers `SongViewSet` writes on hymn
  songs / into hymn books, and `BookViewSet` writes on hymn books or
  creating/changing `is_hymn_book`. Ordinary book/song writes unchanged,
  including creating an ordinary book and renaming it.
- **Rationale**: Without these, the verse lock is bypassable in two API
  calls (move the song to an ordinary book; flip the flag off) after
  which the web editors treat the corpus as ordinary. The web editors
  already refuse both moves (spec 005/189); the API guards mirror them.
- **Alternatives considered**: Verses-only tightening (leaves both
  bypasses live — rejected as theatre); locking all book/song API writes
  behind login (rejected, D004).
- **Provenance**: research — `multimedia/api/songs/{views,serializers}.py`
  field writability read in full; owner approved the consolidated plan
  containing this scope.

## Open

<!-- empty when Phase 0 is finished; anything here blocks Phase 1 -->
