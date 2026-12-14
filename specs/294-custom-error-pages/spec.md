# Feature Specification: Site-wide custom error pages

**Slice**: `specs/294-custom-error-pages`
**Branch**: `feat/294-custom-error-pages`
**Created**: 2026-12-14
**Status**: Accepted (Gate 1, 2026-12-14)
**Input**: "can you add site-wide custom error page to handle errors?"

## User Scenarios & Testing

### US1 — A wrong address answers a friendly page, not Django's (P1)

**Why this priority**: Stale bookmarks, mistyped links, deleted records
opened from an old tab, and retired addresses that escaped spec 194's
redirect table all land on Django's default 404 today — a bare technical
page in production that speaks neither the site's language nor its design.

**Independent Test**: With DEBUG off, a browser navigation to an unknown
address answers 404 in the maintenance card's design language, naming the
problem and offering the way home, with no Django technical text.

**Acceptance scenarios**

1. **Given** DEBUG is off **When** a browser opens `/no-such-page/` **Then**
   the answer is 404 carrying the custom page (status code shown, English
   heading and lead, home link) and no Django technical text.
2. **Given** a page address whose record no longer exists **When** it is
   opened in a browser **Then** the same custom 404 answers, at the same
   status the view raises today.
3. **Given** a retired address from routing R1 **When** it is opened
   **Then** it still answers its one 302 to the successor — a redirect is
   not an error and this slice does not touch it.

### US2 — A crash answers a calm page and leaks nothing (P1)

**Why this priority**: An unhandled exception in production currently
answers Django's plain 500. The visitor (or the operator mid-service)
gets no apology, no way forward, and — were DEBUG ever mis-set — a
technical page. The custom page must also be safe to render when the
site itself is what failed.

**Independent Test**: A view that raises answers 500 with the custom page;
the body contains no traceback, exception message or settings, and leaves
the site shell, session and database out of the render entirely.

**Acceptance scenarios**

1. **Given** DEBUG is off **When** a view raises an unhandled exception
   **Then** the answer is 500 carrying the custom page at its own copy.
2. **When** that 500 body is inspected **Then** it contains no traceback,
   exception text, settings values or Django technical-page markers.
3. **Given** the failure is in the reading shell's own machinery **Then**
   the error page still renders, because it depends only on static assets
   and a standalone template — no shell, nav, script or query.

### US3 — Refused requests answer with their own copy (P2)

**Why this priority**: A write that arrives with an expired or missing
CSRF token, a permission refusal, or a malformed request currently meet
the same bare Django pages. The congregation-facing surface is the same
site; the refusal should read as part of it.

**Independent Test**: A POST without a CSRF token answers the custom 403
page; a `PermissionDenied` answers the same design at 403 with its own
copy; a bad request answers at 400 with its own copy; a `Gone` answers
410 with its own copy.

**Acceptance scenarios**

1. **Given** a write request with no valid CSRF token **When** Django
   refuses it **Then** the custom 403 page answers (Django's `403_csrf`
   template hook), at status 403.
2. **Given** a view raises `PermissionDenied` **When** it is opened in a
   browser **Then** the custom 403 page answers with the permission copy.
3. **Given** a malformed request Django answers 400 (including a
   disallowed host) **When** DEBUG is off **Then** the custom 400 page
   answers with the bad-request copy.
4. **Given** a view raises `Gone` **When** it is opened in a browser
   **Then** the custom 410 page answers with the gone copy — the fifth
   status Django's handler surface routes, added when the owner asked
   after 400/403 and "any other 4xx and 5xx" at Gate 1.

### US4 — Machine requests keep machine-readable errors (P2)

**Why this priority**: "Site-wide" cannot mean HTML everywhere. The API
answers JSON (DRF), and reading-shell fetch endpoints raise `Http404` for
JavaScript (`goto.py`, `verses.py`) — handing those callers an HTML page
would break them for no human's benefit.

**Independent Test**: An unmatched `/api/` address and a fetch-style
request to an unknown address answer the same status with a JSON
`{"detail": ...}` body; a matched API view's own error answers are
byte-for-byte what DRF sends today.

**Acceptance scenarios**

1. **Given** an unmatched `/api/…` address **When** it is requested
   **Then** the answer is 404 with a JSON `detail`, never HTML.
2. **Given** any address requested without `text/html` in `Accept` (a
   fetch, `curl`) **When** it errors **Then** the answer carries the
   status with a JSON `detail`.
3. **Given** a matched API view raising a validation/permission/not-found
   error **When** it answers **Then** DRF's response is unchanged.

### Edge Cases

- **When** DEBUG is on **Then** Django's technical pages answer exactly as
  today; the custom pages exist only for DEBUG off (the production shape).
- **When** `MAINTENANCE_MODE` is on **Then** `/` still answers the spec 003
  503 notice; it matches a view, so it is not an error this slice touches.
- **When** a static asset is missing **Then** the status is still 404; the
  HTML body is irrelevant to an asset fetch and no special case is made.
- **When** the request is a `HEAD` browser navigation **Then** headers and
  status are the custom page's, as Django's handler serves it.
- **When** an OBS browser source or the projector hits an error **Then** a
  browser navigation still gets the custom page; a fetch from those pages
  gets the JSON detail (US4), so their scripts never parse HTML as data.
- **Any other 4xx/5xx** (405, 409, 401, 502, …) **Then** no custom page
  answers, by design: Django offers no generic handler (its surface is
  exactly `handler400/403/404/410/500`), and the codebase's other error
  statuses are view-constructed machine answers — the reading shell's
  fetch endpoints answer JSON 400/403/404/405/409 (`verses.py`,
  `reading/views.py`), method guards answer plain 405s, DRF answers its
  own JSON, and the maintenance 503 is a view response. A middleware
  catch-all rewriting every ≥400 response would break those contracts
  to dress errors no browser navigation produces; FR-003's five
  statuses are the whole handler surface, with 410 included so a future
  "gone" retirement has its page.

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | An unmatched address or a view's `Http404`, opened as a browser navigation with DEBUG off, SHALL answer 404 with the custom error page: the design-language card showing the status code, the heading and lead in English, `noindex`, and a link back to `/`. | new: `routing/R4` |
| FR-002 | An unhandled exception with DEBUG off SHALL answer 500 with the same custom page at its own copy, leaking no traceback, exception text or settings; the template SHALL depend on nothing but static assets (no shell, session, auth or database query), and server-side exception logging SHALL be unchanged. | new: `routing/R4` |
| FR-003 | A `PermissionDenied` (403), a bad request (400, incl. disallowed host), a `Gone` (410) and a CSRF refusal (403 via Django's `403_csrf` hook) SHALL answer the same custom page at the honest status, each with its own copy. These five — 400, 403, 404, 410, 500 — are every status Django's handler surface (`handler400/403/404/410/500`) can route; there SHALL be no generic 4xx/5xx catch-all (see Edge Cases). | new: `routing/R4` |
| FR-004 | A request whose `Accept` does not include `text/html` — including every unmatched `/api/…` address and the reading shell's fetch endpoints — SHALL answer the same status with a JSON `{"detail": …}` body instead of HTML. Matched API views keep DRF's own answers untouched. | new: `routing/R4` |
| FR-005 | With DEBUG on, Django's technical error pages SHALL answer exactly as today at every status above. | new: `routing/R4` |
| FR-006 | No existing route's status SHALL change: matched pages, the R1/R2 retirements' 302s and 301s, and the R3 watermark page answer exactly as before; only the body of an error answer changes, and only for browser navigations. | `routing/R1`, `routing/R2`, `routing/R3` (unchanged) |

### Key Entities

- **Error kind** — one of 400 · 403 · 404 · 410 · 500, each owning its copy set
  (code, Indonesian heading/lead, English line). A presentation fact of
  the response only; nothing is persisted.
- **Audience** — browser navigation (HTML page) vs machine request (JSON
  detail), decided from the request's `Accept` at answer time (FR-004).

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | A bogus browser address answers the custom 404 | Django test client, DEBUG off, `Accept: text/html`: status 404, card copy + home link present, technical text absent |
| SC-002 | A crash answers the custom 500 without leaking | A raising view under DEBUG off: status 500, custom copy present, and no traceback/exception/settings text in the body |
| SC-003 | Refusals answer at their honest status in the same design | CSRF-less POST (enforced checks) → custom 403; permission/bad-request/gone handlers → custom 403/400/410 bodies |
| SC-004 | Machine answers stay machine-readable | Unmatched `/api/` and non-HTML requests → JSON `detail` at the same status; existing API error tests stay green |
| SC-005 | Nothing else regresses | The web + api test modules pass; no full-suite run is claimed from a targeted run |

## UI/UX

Static preview at `preview/index.html`, built from the real maintenance
template's markup and classes. Every number below is shipped today in
`components.css`'s maintenance block or in `tokens.css`; the only proposed
additions are `.error__code` and `.error__home`, shown inline in the
preview until Plan lands them beside the maintenance rules.

- **Layout / position**: identical to the maintenance notice — a centred
  card on `--canvas`, flex-centred in the viewport (`min-height: 100vh`,
  page padding `32px 16px`), card `max-width: 34rem`, padding `48px 32px`,
  `1px solid var(--divider)`, `border-radius: 16px`, `background:
  var(--rail-bg)`, text centred. No shell, nav or script.
- **Size / spacing**: logo `4rem` (64px) round; code line `.9375rem` with
  `16px` above it; title `1.75rem` / line-height `1.2`, `8px` above;
  lead `1.0625rem`, `8px` below; English note `.9375rem` in `--head-ink`;
  home link `min-height: 44px` (`--btn`), `margin-top: 24px`.
- **Colour / typography**: unchanged tokens — `--ink` on `--rail-bg`,
  `--head-ink` secondary. Home link is a filled token button:
  `background: var(--active-bg)`, `color: var(--active-ink)`,
  `border-radius: var(--r-btn)` (8px), weight 600.
- **States**: home link hover (`--p-hover`), focus-visible (`2px` outline
  in `--focus`, `2px` offset), active (`--p-press`) — all reachable by
  hand in the preview. No loading, disabled or empty state exists: the
  page is static.
- **Motion**: none on the card. The link's background transitions
  `200ms var(--ease-timing)`; under `prefers-reduced-motion` that
  transition is removed.
- **Responsive**: no breakpoint rules — the maintenance card's behaviour
  at every width is inherited unchanged (the card takes the viewport
  minus the `32px` page padding).
- **Copy** (English only — owner choice at the first Gate 1 presentation,
  2026-12-14; the maintenance notice's bilingual shape was the rejected
  recommendation):

  | Status | Heading | Lead |
  | --- | --- | --- |
  | 404 | Page not found | The address you opened does not exist on this site. |
  | 500 | Something went wrong | We ran into a problem processing your request. Please try again. |
  | 403 | Access denied | You do not have permission to view this page. |
  | 400 | Bad request | The request sent could not be understood. |
  | 410 | Gone | This page is no longer available on this site. |

  The home link reads "Back to home".

## Assumptions

- **Scope: every status Django's handler surface routes ships** — 400,
  403, 404, 410, 500, plus the CSRF refusal (FR-003 as written). Owner
  selection at the first Gate 1 presentation (2026-12-14), widened by the
  owner's follow-up question after 410 — "any other 4xx and 5xx?" — whose
  grounded answer is: 410 joins, and no generic catch-all exists or is
  proposed (Edge Cases). A 404/500-only slice would leave the site's
  other bare pages standing.
- **Language: English only** — owner selection at the first Gate 1
  presentation, 2026-12-14, replacing the bilingual recommendation. The
  copy table in §UI/UX is the English pack; no Indonesian line ships.
- **Home link: "Back to home" to `/`** — owner selection at the first Gate
  1 presentation, 2026-12-14. An error page is a dead end a visitor must
  be able to leave; the maintenance notice omits the link only because
  its `/` *is* the notice. The href is the literal `/`, so the 500 page
  reverses no URL and renders even if routing is the failure.
- **Audience negotiation is settled by research, not asked**: HTML only
  when `Accept` includes `text/html`; otherwise a JSON `detail` (FR-004).
  Settled by the codebase — `/api/` is DRF JSON, and the reading shell's
  fetch endpoints raise `Http404` for JavaScript, so an HTML answer there
  would corrupt those callers. The owner may overturn it at Gate 1.
- **DEBUG on keeps Django's technical pages** (FR-005): the custom page is
  the production (DEBUG off) answer; locally the technical page is the
  better tool and Django's handler switch already provides this split.
- **The template is standalone** like the maintenance notice: only
  `tokens.css`/`components.css`, the logo static, `noindex`; no reading
  shell, no sidebar context processors in its markup, no script. This is
  what makes FR-002's "renders when the site failed" true.
- **Admin, OBS and projector navigations get the same page** — they are
  browser navigations (FR-001/FR-002); their fetch calls fall under
  FR-004. No per-surface error page is proposed.

## Clarifications

### Session 2026-12-14

- Q: Which errors ship — all four statuses plus CSRF, or 404/500 only?
  → A: All four plus the CSRF refusal (owner selection at the first Gate 1
  presentation; the presentation was sent back for the language revision
  below, the selection stands).
- Q: Which language shape — bilingual Indonesian-first, Indonesian only,
  or English only?
  → A: English only. The bilingual recommendation is superseded; §UI/UX
  carries the English copy pack.
- Q: Home link to `/`, or a dead end like the maintenance notice?
  → A: A "Back to home" link to `/`.
- Q (owner, at the revised Gate 1 presentation): "how about 400 and 403?
  or any other 4xx and 5xx?"
  → A: 400 and 403 were already in FR-003. Django's handler surface is
  exactly 400/403/404/410/500 with no generic hook, and the codebase's
  remaining statuses are view-constructed machine answers (JSON
  400/403/404/405/409, plain 405 guards, DRF JSON, the maintenance 503)
  that a catch-all would break. 410 Gone joins the scope; the catch-all
  is rejected with those reasons (Edge Cases, FR-003).

Zero `[NEEDS CLARIFICATION]` markers remain after this session.
