# Research: Day/night theme mode

**Spec**: `specs/267-daynight-theme/spec.md`
**Unknowns remaining**: 0

## D001 — One resolver, loaded synchronously in the document head

- **Decision**: a new `static/web/theme.js` is loaded as a plain blocking
  `<script src="{% static 'web/theme.js' %}"></script>` in `reading/base.html`, before the stylesheets. It
  boots itself at parse time and exposes `window.GKPSTheme` for the controller and the tests.
- **Rationale**: the mode and palette must be on `<html>` before the first stylesheet is applied
  (FR-004). A classic script in the head blocks parsing, so it runs before the body and before paint;
  `{% static %}` under `CompressedManifestStaticFilesStorage` gives the file a hashed, immutable URL,
  so the blocking request is cached after the first page. One file is the single source shared by the
  pre-paint boot, the runtime, and the E2E tests — the spec's "the head script and the runtime share
  one resolver".
- **Alternatives considered**: an inline copy in `base.html` plus a runtime copy (two resolvers drift
  apart; the current inline script is already the only theme logic, and duplicating it is worse);
  `type="module"` or `defer` (executes after parsing, so a first frame can paint the authored
  palette); a dynamic `import()` (asynchronous by definition); a server-round-trip resolver (the
  server cannot see the browser clock and the page must work offline).
- **Provenance**: research.

## D002 — Sun state is the solar altitude now, against the −0.833° horizon

- **Decision**: `sunAltitude(instant, lat, lon)` implements the NOAA solar-position equations
  (mean longitude, mean anomaly, equation of centre, apparent longitude, obliquity, declination,
  equation of time, hour angle) and returns the geometric altitude in degrees. Day/night is
  `altitude ≥ −0.833°`.
- **Rationale**: one altitude evaluation answers "is the sun up" at any instant, so sunrise, sunset,
  and the polar cases fall out of the same function with no root-finding and no special case. A
  Python port of the same equations reproduces published times within a minute for the test
  locations: Jakarta on 2026-06-21 06:02/17:48 WIB, Reykjavík on 2026-12-21 11:22/15:31 UTC, and
  Tromsø on both solstices has no crossing at all.
- **Alternatives considered**: solving sunrise/sunset instants and comparing (more code, and polar
  day/night needs its own branch); the SunCalc library (a third-party dependency for ~60 lines of
  arithmetic, and another script before paint); a fixed 06:00/18:00 day (the owner replaced it with a
  real position on 2026-12-06).
- **Provenance**: research.

## D003 — IP coordinates come from the hosting platform's request headers

- **Decision**: a context processor reads `x-vercel-ip-latitude` and `x-vercel-ip-longitude` from
  the incoming request, validates and rounds them to one decimal degree, and exposes them as
  `ip_position`; `base.html` writes them onto `<html data-ip-lat data-ip-lon>` only when both are
  valid.
- **Rationale**: Vercel derives these headers from the **reader's public IP** at its edge, so they
  are available to the first byte of HTML with no client fetch, no third-party service, and no
  JavaScript before the boot script. Local development and non-Vercel hosts omit them, which is the
  specified fallback to the timezone baseline. Verified against Vercel's documented headers; a proxy
  in front of the deployment strips them, which is the documented degradation.
- **Alternatives considered**: a client call to a free IP-geolocation API (adds a third-party
  request, a privacy leak, and cannot run before paint); the server process's own location (every
  reader would share it — a bug, not a fallback); no IP step at all (the owner asked for it on
  2026-12-06).
- **Provenance**: research.

## D004 — The week marker is the local Monday date; absence records, it does not reset

- **Decision**: `localStorage['gkps-theme-week']` holds the local Monday of the last reset check as
  `YYYY-MM-DD`. On boot: absent → write the current Monday and keep the saved mode; earlier than the
  current Monday → set the mode to `daynight`, write the new Monday; later (clock moved back) →
  re-base to the current Monday without a reset; equal → nothing. The same sequence runs on the
  60-second tick, visibility change, and `pageshow`, and it re-reads `gkps-theme` afterwards, so a
  reset or choice written by another tab is adopted on this tab's next check.
- **Rationale**: "at most once per local week" (FR-007) needs a value that is stable across reloads
  and DST. A local calendar date is invariant under offset changes within the week, and comparing
  two `YYYY-MM-DD` strings is exact. Keeping the marker separate from `gkps-theme` (FR-008) is what
  lets a choice made on Monday survive the rest of the week while the next Monday still fires.
  Re-reading the preference on every check is what makes the spec's cross-tab edge case true: the
  tab that did not win the reset adopts the stored `daynight` instead of keeping its old mode until
  a reload. Only a successful, valid read is adopted; a throwing or invalid read leaves the
  in-memory mode alone, so a reader with blocked storage keeps a click.
- **Alternatives considered**: a timestamp of the last reset (DST can make the same wall-clock week
  look 167 or 169 hours long); writing the marker only when the mode is written (cannot distinguish
  "first load after shipping" from "already checked this week"); comparing ISO week numbers (the
  year boundary and locale rules add failure modes for no benefit).
- **Provenance**: research.

## D005 — The location prompt waits for load, asks once, and never blocks the page

- **Decision**: after the `load` event (and only while the document is visible), if the selected
  mode is `daynight`, `theme.js` queries `navigator.permissions` when available and calls
  `navigator.geolocation.getCurrentPosition` at most once with
  `{enableHighAccuracy: false, timeout: 10000, maximumAge: 21600000}`. A denied permission or a
  `PERMISSION_DENIED` error ends the attempt for that load; a success is rounded, cached, and
  repaints once only if the palette changes and the mode is still `daynight`. A page that loads
  hidden defers the request to its first visible moment.
- **Rationale**: the prompt is asynchronous and permission-gated, so it cannot participate in the
  pre-paint chain; running it after `load` keeps the first paint and the page's interactivity
  independent of the browser's chrome. The Permissions API avoids a pointless call when the user has
  already denied the origin. The cache means a returning reader gets their real position before
  first paint, and the six-hour `maximumAge` lets the browser reuse a recent fix without a new
  sensor read.
- **Alternatives considered**: prompting at boot (delays nothing but competes with the page's first
  interaction and can fire while hidden); prompting on a mode switch (the spec forbids it — a mode
  change is not a page load); prompting on every load regardless of permission (nags a reader who
  already denied); `watchPosition` (continuous battery cost for a value that changes a palette twice
  a day).
- **Provenance**: research.

## D006 — A coordinate-bearing page is private to the browser

- **Decision**: a small middleware sets `Cache-Control: private, max-age=0, must-revalidate` on an
  HTML response when the request carried valid platform coordinates.
- **Rationale**: the page now varies by the reader's public IP, which is not a request header the
  app can name in `Vary`. `private` tells shared caches (a CDN, a proxy) not to store it, while
  `max-age=0, must-revalidate` keeps the browser's own copy usable and preserves back/forward-cache
  behaviour, which the spec relies on for `pageshow` (FR-017). FR-022 asks that such a page not be
  stored in a shared cache; this is the smallest header that says so.
- **Alternatives considered**: `no-store` (blocks bfcache in some browsers and throws away the
  browser cache for no privacy gain over `private`); `Vary: X-Vercel-IP-Latitude` (the header is
  consumed at the edge, not sent by the client, so it cannot key a cache); no header (Vercel does
  not cache function responses by default today, but the guarantee would rest on a platform default
  rather than on the response).
- **Provenance**: research.

## D007 — Tests drive the clock, timezone, position, and prompt through Playwright

- **Decision**: the new E2E module uses `browser.new_context(timezone_id=...)` with
  `page.clock.install(time=<aware UTC instant>)` for time, a context `geolocation` plus
  `permissions=['geolocation']` for the granted path, `context.route` to add the two Vercel headers
  to the document request for the IP path, and `context.add_init_script` stubs of
  `navigator.geolocation` / `navigator.permissions` for denial, timeout, unsupported, and call
  counts.
- **Rationale**: every input the resolver reads is a browser input, so the tests control it at the
  browser boundary rather than mocking the app's own functions. The clock accepts an aware instant
  and renders it in the context's timezone (verified: 2026-06-20T22:59Z renders as 05:59 WIB under
  `Asia/Jakarta`). Header routing exercises the real Django context processor and middleware instead
  of injecting attributes into the DOM. Call-count stubs are the only way to observe "at most once"
  without a visible permission bubble.
- **Alternatives considered**: a real external location (nondeterministic and network-dependent);
  Python unit tests of the sun maths only (cannot prove the palette, storage, prompt, or reset);
  editing the served HTML in a route (bypasses the server code under test).
- **Provenance**: research.

## D008 — The timezone baseline is the standard meridian, computed from the two offset extremes

- **Decision**: when neither a fix nor IP coordinates exist, latitude is 0° and longitude is
  15° × the **standard** UTC offset, taken as the larger of the offsets at 1 January and 1 July in
  the device's timezone (`-max(getTimezoneOffset(Jan), getTimezoneOffset(Jul))/60`). If the IANA
  zone or `Intl` is unreadable, the current offset is used; if that is unreadable too, UTC (0°).
- **Rationale**: a device in a DST zone should not have its baseline longitude move by 15° twice a
  year. The two-date probe identifies the standard offset without a timezone database, and the
  fallbacks keep FR-014's "resolve without an error" true on an exotic runtime.
- **Alternatives considered**: the current offset (DST shifts the meridian); parsing the IANA name
  with a library (a dependency for a last-resort fallback); longitude 0° always (ignores the
  timezone entirely and puts the baseline's noon in the wrong place).
- **Provenance**: research.

## D009 — The theme module stays on the public reading shell

- **Decision**: only `reading/base.html` loads `theme.js`; `reading/obs_dock.html` keeps its own
  three-mode head script and its dark default. `theme.js` never runs on the dock or projector.
- **Rationale**: FR-015 keeps the operators' surfaces unchanged, and the dock already ignores a
  stored `daynight` by accepting only `light`, `dark`, and `system`. Loading the module there would
  add a fourth mode and a location prompt to a projected surface, which is out of scope.
- **Alternatives considered**: one module shared by both shells with a surface flag (more branching
  and a new failure path on the dock for no requested benefit); letting the dock read `daynight` and
  paint light at night (changes the projector's appearance, which the owner excluded).
- **Provenance**: research.

## D010 — The fourth glyph is a sun over a horizon

- **Decision**: a 24 × 24 SVG with a horizon at `y = 17.5`, a `r = 3.6` sun centred at
  `(12, 10.8)`, five rays (top, upper-left, upper-right, left, right), `stroke-width: 1.7`, round
  caps and joins, and the existing `--icon` stroke. It is the glyph approved in the preview.
- **Rationale**: it reads as "the sun relative to the horizon" at 24 px, which is exactly the mode's
  meaning, and it is distinguishable from the existing full sun at a glance. The measurements are in
  `preview/index.html` and the probe screenshots.
- **Alternatives considered**: a half-filled circle (reads as a contrast control); a sunrise arrow
  (busy at 24 px); reusing the sun glyph (indistinguishable from Light).
- **Provenance**: preview; approved at gate 1.

## Open

<!-- empty: Phase 0 is finished -->
