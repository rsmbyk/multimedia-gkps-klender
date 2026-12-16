# Research: Centre the custom error card on the page

**Spec**: `specs/301-error-page-centering/spec.md`
**Unknowns remaining**: 0

## D001 — Grow the `.maintenance` shell instead of restyling the page

- **Decision**: Add `flex: 1` to `.maintenance` in `static/styles/design/components.css`, beside a comment naming the mechanism. Measured in Chromium against the real CSS/markup: at 1440×900 the shell goes from 505.75px wide (shrink-wrapped to card + padding) to the full 1440px, the card moves from x=16px to x=483.125px (centre offset −467.125px → 0px; dy was already 0px), and the card box is unchanged at 473.75×361.59px. At 390×844 the card already filled the width, so offsets stay 0px.
- **Rationale**: `body { display: flex }` exists for the reading shell (rail/panel/stage row). The standalone pages reuse the stylesheet but render `body > main.maintenance` as the body's only flex item, defaulting to `flex: 0 1 auto` — so the shell hugs the card and `justify-content: center` centres the card inside a box the card itself sized. `flex: 1` makes the item span the width the centring rules always assumed. One declaration fixes all three standalone pages (error card, maintenance notice, settings sign-in) by the same mechanism.
- **Alternatives considered**:
  - `width: 100%` on `.maintenance` — also measured-equivalent in a row flex container, but `flex: 1` is the flex-child idiom and cannot be defeated by a future `flex-basis`/`width` interaction; rejected as the less direct statement of intent.
  - Scoping `body { display: block }` for standalone pages (e.g. `:has(> .maintenance)`) — rejected: it edits the shell rule every page depends on, towers over a one-declaration fix, and `:has` on `body` restyles per frame in the shell's render path.
  - `margin: auto` on `.maintenance__card` — rejected: in a shrink-wrapped container there is no free space to distribute horizontally; it cannot centre what has no width to centre in.
- **Provenance**: research (Playwright probe of the shipped CSS/markup at 1440×900 and 390×844, before/after boxes recorded in the spec's UI/UX).

## D002 — Decide the home link in Python; test for explicit `False` in the template

- **Decision**: `errors._respond` passes `error_home = request.path != '/'`; `reading/error.html` renders the link `{% if error_home is not False %}`. Handler-level measurement: `server_error` at `/` → link absent; `page_not_found` at `/no-such-page/` → link present; the link-less card measures 473.75×293.59px at 1440×900, still centred dx/dy 0px.
- **Rationale**: `_respond` deliberately renders without a request context (spec 294 research D2: the 500 answer must render when the machinery around it failed), so the template cannot ask `request.path` itself — the decision belongs in the one Python line that knows the path. The explicit-`False` test keeps the link wherever the flag is absent (the CSRF include, D003) while hiding it exactly where `_respond` decided.
- **Alternatives considered**:
  - `{{ error_home|default:True }}` — **measured wrong**: Django's `default` filter fires on any falsy value, so an explicit `error_home=False` still rendered the link at `/`. Caught by the handler-level check before gate 1; this is why the test is `is not False`.
  - Reading `request.path` in the template — rejected: no request context in `_respond`'s render by design (above); adding one would reopen spec 294's D2 isolation for a conditional link.
  - Inline script removing the link when `location.pathname == '/'` — rejected: the card is script-free by design so the 500 answer survives a broken site; a script on the failure page is the wrong dependency for one conditional.
- **Provenance**: research (handler-level probe of the shipped template/context; the `default`-filter failure measured, then replaced).

## D003 — Keep the CSRF refusal's link (accepted boundary)

- **Decision**: Leave `403_csrf.html` as shipped by spec 294: Django's `csrf_failure` renders it with a plain dict (no `request`, no path, no `error_home`), so the template's explicit-`False` test is undefined there and the link renders at every path, including `/`. This is the boundary FR-004 and the edge cases already disclose.
- **Rationale**: Accepting FR-004 as written — expanding it at Plan would silently change the gate-1 contract. The surface is also near-zero in the product: no HTML form posts to `/` (the shell's writes go to their own endpoints), so a CSRF refusal at exactly `/` is not reachable in normal use.
- **Alternatives considered**:
  - A custom `CSRF_FAILURE_VIEW` rendering the card with `error_home` computed — technically available in Django 4.0.1, but it replaces spec 294's routed CSRF surface and contradicts the accepted FR-004 edge case; rejected for this slice, revisitable only as an owner revision re-entering at Specify.
- **Provenance**: research (Django 4.0.1 `csrf_failure` source — `t.render(c)` with no request; settings inspected for `CSRF_FAILURE_VIEW`).

## Open

<!-- empty when Phase 0 is finished; anything here blocks Phase 1 -->
