# Feature Specification: Share a local file that has no server identity yet

**Slice**: `specs/285-share-unregistered-media`
**Branch**: `fix/285-share-unregistered-media`
**Created**: 2026-12-13
**Status**: Accepted (Gate 1, 2026-12-13)
**Input**: "can you check the media library sharing? i got this error when trying to upload a file through the share button" — alert `Unexpected token '<', "<!DOCTYPE "... is not valid JSON` at `localhost:63404/media-library/` (2026-12-13); owner then directed "please follow the repo docs and conventions"
**Demand**: `ITEM-306` (new card)
**Capability**: `media-library/R10` (new)
**Preview**: live preview at `http://127.0.0.1:8768/media-library/` — run
`DJANGO_DEVELOPMENT_MODE=true ../multimedia-gkps-klender/.venv/bin/python manage.py runserver 127.0.0.1:8768 --noreload`
from this worktree, open `/`, click the Media Library rail, and record
`http://127.0.0.1:8768` on the companion's own page (`http://127.0.0.1:63174/`) if the list
says unavailable. The candidate change sits in the worktree for the preview (repo practice,
spec 282); nothing is committed before Fold. See `preview/README.md`.

Share (`static/web/media-handoff.js::share`) POSTs `/media-library/cloud/<sha>/begin/`, whose
view resolves the file with `get_object_or_404(MediaIdentity, pk=sha)`. A file can sit in the
companion's library with no `MediaIdentity`: identities are created only when a media entry is
saved (`/editor/media/register/`, called from the entry dialog), while the companion also
accepts files that never reach a save — the entry dialog imports a chosen file into the
companion for slides preview before any save (`media-entry.js::ensureInLibrary`), and direct
imports land there too. On the reporting machine (companion `/v1/files` × Django identities,
2026-12-13): 15 local files, 11 identities; the 6 without an identity (`sample.pptx`,
`order3.pdf`, `demo.webm`, `360_F_…jpg`, `Slide Ujung Tahun Kuria 2026.pptx`,
`Slide Warta Jemaat GKPS Klender Tgl 22 November 2026.pptx`) are exactly the unused ones, and
Share on any of them answers Django's HTML 404 page. The client's `json()` helper calls
`response.json()` unconditionally, so the HTML page's `<!DOCTYPE` surfaces as the reported
alert. Browser-equivalent reproduction (valid CSRF, direct page visit): unregistered sha →
HTTP 404 `<!DOCTYPE html>`; registered sha → HTTP 200 JSON presigned URL. R2 is configured on
that stack and CSRF passes, so neither explains the report. Spec 112 scoped the Share action
to *each local Media Library file*; this slice makes that true.

## User Scenarios & Testing

### US1 — Share any local library file (P1)

**Why this priority**: Share is the only path that makes a computer-local file available to
another computer. Today it works only for files a saved entry once referenced, and fails with
an unreadable alert for the rest — including the top row of the reporting machine's library.

**Independent Test**: a companion file with no `MediaIdentity` is shared from the Media
Library (companion mocked at the route layer, begin-share's R2 call stubbed); the identity
exists afterwards with the file's metadata and the row leaves the Share state without an
alert.

**Acceptance scenarios**

1. **Given** a local file with no server identity **When** the operator clicks Share online
   **Then** the file's identity is registered from its own metadata and the signed upload
   permission is issued.
2. **Given** a local file whose identity exists **When** the operator clicks Share online
   **Then** behaviour is unchanged; metadata sent with the request agrees with the identity.
3. **Given** metadata that disagrees with a stored identity (different size or family)
   **When** Share is clicked **Then** the share is refused naming the fingerprint conflict
   and no upload starts.

### US2 — Share failures say what happened (P1)

**Why this priority**: the reported alert was a JSON parse error. It destroyed every fact
needed to act — which layer refused, and why — on the one action an operator takes exactly
when another computer needs the file.

**Independent Test**: drive the share-begin endpoint into each refusal (unknown sha without
metadata, unknown operation, conflicting or invalid metadata, R2 unconfigured) and read the
response; then stub an HTML refusal below the view and read the client's alert.

**Acceptance scenarios**

1. **Given** a refusal the share view controls **When** it answers **Then** the body is JSON
   `{"error": …}` at the matching status (400/403/404/405/409/503) — never an HTML page.
2. **Given** a refusal produced below the view (the CSRF middleware, a proxy, a 500)
   **When** the client reads it **Then** the error names the HTTP status instead of a
   body-parse complaint.
3. **Given** R2 unconfigured **When** Share is clicked **Then** the existing refusal
   ("Online sharing is not configured.", HTTP 503 JSON) reaches the operator unchanged.

### Edge Cases

- The click target is the row's existing Share button (spec 282's hover/focus reveal); this
  slice changes no geometry, styling or keyboard behaviour of the rows.
- Registration seam (Clarify 2026-12-13): begin registers the identity from supplied
  metadata itself; the entry dialog's register-first sequence keeps working because begin
  treats matching metadata as agreement and no-body requests as before.
- A stored share row with `expires_at` null (available in name only) must not crash
  begin-share; it is treated as not live, exactly as `live_share()` already treats it.
- Hardening scope (Clarify 2026-12-13): extended — both JSON readers (`media-handoff.js`
  and the entry dialog's in `media-entry.js`, which parses the same begin response) become
  tolerant; the download/complete endpoints keep their server shapes, which the tolerant
  handoff reader already covers client-side.

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | When Share online is clicked for a local file, the server SHALL have a `MediaIdentity` for its SHA-256 before issuing the upload permission, registering it from the file's metadata (`sha256`, `size`, `family`, `name`) when none exists, under the same validation and fingerprint-conflict rules as `/editor/media/register/`. | `media-library/R10` |
| FR-002 | Metadata that fails identity validation SHALL be refused HTTP 400 `{"error": "Invalid media metadata."}` and SHALL NOT create an identity; metadata disagreeing with a stored identity's size or family SHALL be refused HTTP 409 `{"error": "Fingerprint metadata conflicts."}`. | `media-library/R10` |
| FR-003 | Every refusal the share-begin endpoint controls SHALL answer JSON `{"error": …}` — 403 editors-only, 404 unknown identity (no metadata supplied) or unknown operation, 405 non-POST — and SHALL NOT answer an HTML error page. | `media-library/R10` |
| FR-004 | The Media Library's Share action SHALL pass the companion file record to the handoff helper, and the helper SHALL send its metadata with the begin request when it has it; callers without metadata keep the previous request shape. | `media-library/R10` |
| FR-005 | The media handoff and entry-dialog JSON readers SHALL tolerate a non-JSON body: a failed response raises an error naming the HTTP status (or the server's `error` when JSON), never a JSON parse error. | `media-library/R10` |
| FR-006 | `begin_share` SHALL treat a share row with no expiry as not live instead of raising. | `media-library/R10` |
| FR-007 | Existing share behaviour SHALL NOT change: live-share idempotence without extending expiry, CSRF enforcement, editors gate, R2-unconfigured 503, completion-token verification, seven-day expiry. | `media-library/R10` |

### Key Entities

- **Companion file record** — as read from the companion's `/v1/files`: `sha256`, `name`,
  `family`, `size`, `uploaded_at`, `delete_at`. This slice newly reads `size`/`family`/`name`
  at Share time.
- **MediaIdentity** — unchanged shape (SHA-256 primary key, byte count, family, display
  filename); begin-share may now create it. No migration.
- **MediaShare** — unchanged shape; the null-expiry guard aligns `begin_share` with
  `live_share`.

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | Sharing an unregistered local file starts the upload | E2E + endpoint tests: identity created from metadata, HTTP 200 JSON permission; live re-run of the original repro loop |
| SC-002 | No share-path refusal surfaces as `Unexpected token '<'` | Endpoint tests assert JSON bodies and statuses; E2E captures alerts on an HTML-refusal stub |
| SC-003 | Registered-file sharing, CSRF rejection and R2-unconfigured refusal behave as before | Existing `test_media` cases green (share offline-until-verified, missing configuration, CSRF) |

## UI/UX

Live preview at `http://127.0.0.1:8768/media-library/` (command in the header), 1440 × 900,
both themes. No layout, geometry, colour, typography or motion change: the Share button is
the existing 36 × 36px control spec 282 shipped, revealed on row hover/focus. The only
visible differences are the failure alerts:

| Surface / state | Before | After |
| --- | --- | --- |
| Share an unregistered file | alert: `Unexpected token '<', "<!DOCTYPE "... is not valid JSON` (HTTP 404 HTML) | identity registered; upload starts, no alert |
| Share-begin refused by the view (unknown sha, no metadata) | same parse-error alert over the HTML 404 | alert: `This file is not registered on the server.` |
| Refusal below the view (e.g. CSRF 403 HTML) | same parse-error alert | alert: `Transfer unavailable (HTTP 403)` |
| Share with R2 unconfigured | alert: `Online sharing is not configured.` | unchanged |

States reachable by hand on the live preview: rest, row hover (Share appears), keyboard
focus into the row's buttons (spec 282), sharing (transfer ring appears in the rail),
failure alert. The dialog-less alert is `window.alert`, as today.

## Assumptions

- The companion file record already carries `size`, `family` and `name` beside `sha256`
  (verified against the live `/v1/files` payload and `media-library.js`'s row builder), so
  the client needs no extra fetch to describe the file.
- Registering an identity at share time is safe without a service entry: an identity is
  content metadata only, and the entry dialog already registers identities for files that
  may never be saved (spec 273 registers before begin on the companion-free path).
- An identity created by a share that then fails (e.g. R2 unconfigured) stays registered;
  that is the same end state the entry dialog's register-then-begin sequence already
  produces.
- The download/complete endpoints keep their current server error shapes (Clarify
  2026-12-13): their only browser caller reads through the handoff reader FR-005 hardens,
  and the companion reads completion errors as transport failures either way.
- `bump: patch` is expected; the level is declared at Plan and shown at gate 2, not fixed
  here.
- The card is new (`ITEM-306`); the owner promotes it to `Ready` after gate 1.

## Clarifications

### Session 2026-12-13

- Q: fix, or report only? → A: owner chose "Fix it: register-on-share + JSON errors" (the
  investigation's direction-setting choice).
- Q: registration seam — begin registers from supplied metadata, or the browser registers
  first via `/editor/media/register/`? → A: begin registers (recommended). Both options were
  explained against the reported `sample.pptx` case before the choice.
- Q: hardening scope — reported path only, extended to the entry dialog's reader, or broad
  (download/complete JSON too)? → A: extended (recommended).

No `[NEEDS CLARIFICATION]` markers remain. No question was skipped.
