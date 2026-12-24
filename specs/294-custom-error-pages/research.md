# Research: site-wide custom error pages

Phase 0 for spec 294. Each decision: Decision / Rationale / Alternatives
considered / Provenance. Unknowns after this file: **0**.

## D1 — Where handlers are registered

**Decision**: Define the five handler views in a new
`multimedia/web/errors.py` and assign `handler400`, `handler403`,
`handler404`, `handler410`, `handler500` in `multimedia/urls.py`
(importing the module, as `urls.py` already imports
`multimedia.retirement`).

**Rationale**: Django looks `handler404` et al. up on the root URLconf
module — registration anywhere else is inert. The `web` app owns the
design-language templates (maintenance included), so the views live
beside it rather than in the project package; `retirement.py` is the
precedent for a urlconf-imported cross-surface module.

**Alternatives rejected**: handlers in `multimedia/web/views.py` (that
module is the root-view shim for spec 003; error views are a distinct
concern with five entry points); defining them inside `urls.py` itself
(URLconf as logic container — `retirement.py` shows the repo's split);
a middleware rewriting ≥400 responses (breaks DRF/JSON contracts — spec
Edge Cases).

**Provenance**: Django 4.0 handler mechanics (root-URLconf attributes);
repo precedent `multimedia/retirement.py`, `multimedia/web/views.py`.

## D2 — One parameterized template, rendered without a request

**Decision**: One standalone template, `reading/error.html`, takes
`error_status` / `error_title` / `error_lead` from the handler's copy
pack (defaults: the 404 pack). Handlers render it with
`loader.get_template(...).render(context)` — **no request** — and wrap
the result in an `HttpResponse` at the status.

**Rationale**: FR-002 requires the 500 answer to render when the site
itself failed. Rendering without a request skips the context processors
(session/auth/messages can touch the DB); the template itself uses only
`{% load static %}` and the passed context, so nothing else can fail.
One template also keeps the maintenance card single-sourced across all
five statuses.

**Alternatives rejected**: `render(request, ...)` (runs context
processors — the very machinery a 500 may be escaping from); a base
template extended by `400.html`/`403.html`/`404.html`/`410.html`/
`500.html` (five files to keep in lock-step for zero presentational
difference; inheritance failure would also take the 500 page down with
the base); the Django-default file names at the template root as the
primary mechanism (our handlers are explicit; only `403_csrf.html`
needs the magic name, D4).

**Provenance**: spec FR-002; `reading/maintenance.html` as the
standalone-template precedent (spec 003).

## D3 — Audience is decided from `Accept`, at answer time

**Decision**: The single `_respond(request, status)` helper answers HTML
iff `text/html` appears in the request's `Accept` header; otherwise it
answers `JsonResponse({"detail": …})` at the same status. No path
list anywhere.

**Rationale**: Browser navigations always send `text/html`; the API's
clients and the shell's `fetch()` calls do not (they send `*/*` or
`application/json`). One header check therefore separates congregation
from caller across every surface — reading, editor, admin, OBS,
projector, `/api/` — and survives new surfaces automatically. The JSON
shape mirrors DRF's default `detail` so unmatched `/api/` answers read
the same as matched ones.

**Alternatives rejected**: path-prefix rules (`/api/` → JSON, else HTML)
— whack-a-mole: the shell's fetch endpoints (`/projector/goto/…`,
verse/fragment routes) live outside `/api/` and raise `Http404` for
JavaScript (`goto.py:115`, `verses.py`), so a prefix rule hands HTML to
callers parsing data; requiring `application/json` explicitly (a plain
`fetch()` sends `*/*` and would fall through to HTML); HTML everywhere
with JSON nowhere (breaks curl/API clients and the fetch contracts the
spec's US4 exists to protect).

**Provenance**: codebase read — `multimedia/web/reading/goto.py`,
`verses.py`, `reading/views.py` error responses; DRF default error
shape. Settled by research at Specify; the owner may overturn at Gate 1
(spec Assumptions) — not overturned.

## D4 — CSRF refusals ride Django's `403_csrf.html` hook

**Decision**: Ship `multimedia/web/templates/403_csrf.html` containing
one `{% include "reading/error.html" with … %}` pinned to the 403 pack.
No middleware change.

**Rationale**: Django's CSRF failure view looks up a template named
`403_csrf.html` before falling back to its plain response — the
documented hook for exactly this page, and the only 403 a browser
visitor routinely meets (an expired-token write). The `include … with`
pins the 403 copy so the base template's defaults stay the 404 pack
(the commonest error).

**Alternatives rejected**: subclassing `CsrfViewMiddleware` to route
through `handler403` (touches the request path for every write to fix
one template lookup); leaving Django's plain CSRF text (the commonest
refusal stays bare while rarer ones get the card).

**Provenance**: Django 4.0 `django.views.csrf.csrf_failure` hook;
spec US3.

## D5 — DEBUG keeps Django's technical pages, untouched

**Decision**: No code. Django itself serves technical pages when
`DEBUG` is on and the custom handlers only when it is off; the slice
adds no setting.

**Rationale**: The technical page is the better local tool, and FR-005
makes the split a requirement. Verified against the codebase: `DEBUG`
defaults `True` locally (`settings.py:31`), production sets it off —
the handlers change production answers only.

**Alternatives rejected**: a custom setting forcing the card in
development (hides tracebacks from the developer for no user benefit);
middleware sniffing `settings.DEBUG` (re-implements Django's gate).

**Provenance**: `multimedia/settings.py`; Django handler behaviour.

## D6 — Copy pack is English only (owner decision)

**Decision**: Headings/leads in English (spec §UI/UX table); home link
"Kembali ke beranda" becomes "Back to home".

**Rationale**: Owner selection at the first Gate 1 presentation
(2026-12-14), superseding the bilingual recommendation. Recorded here
so Plan carries provenance, per SDD-11.

**Alternatives rejected**: bilingual Indonesian-first (the recommendation
— rejected by the owner); Indonesian only (not chosen).

**Provenance**: *owner decision* (Gate 1, first presentation);
`research inconclusive` does not apply — the owner was asked through
Clarify and answered.

## D7 — Scope is Django's five handler statuses; no catch-all

**Decision**: Ship 400, 403, 404, 410, 500 (+ CSRF via D4). No response
middleware, no rewriting of view-constructed error responses.

**Rationale**: Those five are the whole of Django's handler surface.
The codebase's remaining error answers are deliberate machine contracts
— JSON 400/403/404/405/409 from the shell's fetch endpoints
(`verses.py`, `reading/views.py`), plain-405 method guards, DRF's own
JSON, the maintenance 503 view — and a catch-all would break them to
dress errors no browser navigation produces. 410 joins because the
handler exists and a future gone-retirement gets its page for free.

**Alternatives rejected**: 404/500 only (leaves the commonest refusal —
CSRF 403 — and 400/410 bare); a ≥400 response-rewriting middleware
(above).

**Provenance**: *owner decision* (Gate 1: selection, then the "any
other 4xx and 5xx?" follow-up answered with this grounding and accepted
with the 410 widening); codebase read of every `status=` error response
under `multimedia/web`, `multimedia/api`, `multimedia/obs`.

## Unknowns

None. Handler signatures (`handler404(request, exception)`,
`handler403(request, exception)`, `handler400(request, exception)`,
`handler410(request, exception)`, `handler500(request)`), the DEBUG
gate, and the `403_csrf.html` hook are Django 4.0's documented surface
for the pinned version; D3's header behaviour is verifiable in the
tests themselves (explicit `Accept` in every client call).
