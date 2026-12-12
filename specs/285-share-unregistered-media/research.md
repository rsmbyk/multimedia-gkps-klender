# Research: Share a local file that has no server identity yet (spec 285)

## D1 — Begin-share registers the identity from caller-supplied metadata

**Decision.** `POST /media-library/cloud/<sha>/begin/` accepts an optional JSON body
(`sha256`, `size`, `family`, `name` — the register endpoint's shape). When no identity
exists and metadata is supplied, the endpoint validates and stores it, then issues the
permission as today. The URL's sha is authoritative (a body `sha256` is overwritten with
it). No-body requests keep today's shape exactly, so spec 273's register-then-begin
sequence (`media-entry.js::uploadOnline`) works unchanged.

**Rationale.** One endpoint owns the share contract; a caller cannot forget a prerequisite
step and land back on the 404. The metadata is not new trust: the caller is the operator's
own browser describing a file its companion verified, and the server validates it under
exactly the register rules (D2) and later verifies the uploaded object's size against the
stored identity at completion (`media_handoff.complete_share`), so a lying size fails
completion rather than corrupting state.

**Alternatives rejected.** Browser registers first via `/editor/media/register/`
(Clarify option B): smaller begin contract, but splits the share precondition across two
endpoints in every caller — the entry dialog already carries that sequence, and the
library did not, which is this bug. Hiding Share for unknown files: the client cannot
distinguish "registered but unused" from "never registered" (the references payload lists
only used identities), and spec 112 scoped Share to each local file. Companion-side
registration: the identity is a Django record with Django-side validation; a new
companion→Django registration route would still need this same metadata and validation.

**Provenance.** Owner decision at Clarify (2026-12-13), both options explained against the
reported `sample.pptx` case; accepted at Gate 1. Source: `multimedia/web/reading/views.py`
`media_register`/`media_share`, `specs/112-temporary-media-handoff/spec.md` domain rule 2,
`specs/273-upload-media-without-companion/research.md` (register→begin sequence).

## D2 — One validation path for register and begin

**Decision.** Extract `_register_media(payload)` from `media_register`: build the
identity, `clean_fields()` + `clean()`, `get_or_create`, fingerprint-conflict check —
returning `(identity, None)` or `(None, error response)`. `media_register` and
`media_share` both call it. Its one visible change: a reused identity's register response
now names the stored canonical filename rather than the name submitted with the duplicate
request (nothing downstream reads that field; the DB already kept the first name).

**Rationale.** Two copies of the validation/conflict sentences would drift — the same
class of accident that produced this bug. The errors map 1:1 onto the contract:
400 invalid metadata, 409 fingerprint conflict.

**Alternatives rejected.** Duplicating the block inside `media_share` (shorter diff,
guaranteed drift). Calling the register view internally (response-shaping and
method/editor checks would double-apply and obscure who refuses what).

**Provenance.** Source: `multimedia/web/reading/views.py::media_register` (pre-slice),
`multimedia/tatib/models.py::MediaIdentity.clean`.

## D3 — JSON refusals at the view, tolerant readers in both JS clients

**Decision.** Every refusal `media_share` controls answers `{"error": …}` JSON
(405/403/404/400/409; 503 already did). Both browser JSON readers — `media-handoff.js`'s
`json()` and `media-entry.js`'s `responseJson()` plus its direct begin parse — read the
body as text, `JSON.parse` tolerantly, and raise the server's `error` or
`… unavailable (HTTP <status>)`. The download/complete endpoints keep their shapes
(Clarify, extended scope).

**Rationale.** A JSON API under an HTML-producing stack (Django error pages, CSRF
middleware, proxies) must not let the parse of an error page become the user-facing
error. The server half fixes everything the view controls; the client half covers what
no view can — middleware and infrastructure answers — at the exact seam `poll()` already
catches for the companion calls.

**Alternatives rejected.** Server-only JSON (leaves the CSRF-403 HTML the investigating
loop also reproduced as a parse error). Broad conversion of download/complete (Clarify:
widens the slice into endpoints this report did not touch; their browser caller already
reads through the hardened handoff reader).

**Provenance.** Owner decision at Clarify (2026-12-13). Source: `static/web/media-handoff.js:19-23`
(pre-slice), `static/web/media-entry.js:82-86,367-376`, live loop 2026-12-13 (valid-CSRF
404 HTML vs no-CSRF 403 HTML, both `<!DOCTYPE`).

## D4 — A share row with no expiry is not live

**Decision.** `begin_share`'s live check gains the same `share.expires_at and` guard
`live_share()` already has, so an `available` row with `expires_at = None` falls through
to a fresh pending share instead of raising `TypeError` (a 500 HTML page — the same alert
class as this bug).

**Rationale.** `live_share` (spec 112's availability read) already encodes "null expiry
is not available"; begin-share disagreeing is an inconsistency, not a policy.

**Alternatives rejected.** A DB constraint forcing expiry when available (migration,
backfill question, and pending rows legitimately carry null — the guard is the smaller
truth).

**Provenance.** Source: `multimedia/media_handoff.py:57-59` vs `:73` (pre-slice).

**Unknowns remaining: 0.** The two questions research could not decide alone — registration
seam and hardening scope — were decided by the owner at Clarify and accepted at Gate 1.
