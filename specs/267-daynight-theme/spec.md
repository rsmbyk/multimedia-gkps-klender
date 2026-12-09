# Feature Specification: Day/night theme mode

**Slice**: `specs/267-daynight-theme`
**Branch**: `feat/267-daynight-theme`
**Created**: 2026-12-05
**Status**: Accepted (Gate 1, 2026-12-06 — the owner read the revised spec, the static preview at
`specs/267-daynight-theme/preview/`, the measured `## UI/UX` values and every assumption, then
answered "accept"; permission to plan only)
**Input**: "Add a theme mode that follows local sunrise/sunset — light at sunrise, dark at sunset — make it the default, cycle day/night → light → dark → system, reset the theme every Monday at 00:00. What would be the most suitable name for the new theme mode?"
**Clarified**: the name **Day/night** stands; the position comes from browser geolocation with a fallback derived from the reader's public IP (2026-12-06), superseding the 2026-12-05 timezone-only answer.
**Demand**: `ITEM-287` (card opened at Specify)
**Capability**: `reading` — this slice creates `reading/R75` (the rail's appearance behaviour), folding the System/Light/Dark behaviour from specs 062 and 063 into it at Fold.

## Scope

### In scope

- A fourth appearance mode, **Day/night**, that resolves to Light while the sun is above the
  horizon at the reader's position and to Dark otherwise.
- The reader's position, chosen in order from a fresh browser geolocation fix, the coarse
  coordinates the hosting platform derives from the reader's public IP and carries in the page, and
  the device timezone's standard meridian at latitude 0°.
- The browser's native location prompt while Day/night is selected, with its granted, denied,
  dismissed, timed-out, unsupported, and insecure-context paths.
- A client-only position cache, rounded to one decimal degree and expiring after 30 days.
- Day/night as the default when the saved preference is missing, invalid, or unreadable.
- The four-mode cycle: Day/night → System → Dark → Light → Day/night.
- A weekly reset to Day/night at Monday 00:00 in the device's timezone.
- The mode's label, glyph, and selected-mode states in the public reading rail.
- Pre-paint resolution from the best synchronous source, the asynchronous correction when a browser
  fix arrives, live boundary changes while a page is open, and the week marker that makes the reset
  happen at most once per week.
- The E2E coverage that replaces the old default and cycle expectations.

### Out of scope

- The two palettes and every design token: the light and dark colours do not change.
- Server-side preferences, accounts, cross-device sync, and server-side storage or logging of
  coordinates.
- A third-party IP-geolocation service or any client request to one; the page uses the coordinates
  the hosting platform derives from the reader's IP, and the timezone baseline is the floor when
  they are absent.
- Reverse geocoding, maps, city names, and location as an analytics dimension.
- A page-level location settings screen, status banner, error toast, retry control, or timezone
  picker; the browser's native permission prompt is the only location surface.
- The editor and any surface that does not use the public reading shell.
- The OBS dock and projector: they keep their own dark default, three-mode cycle, and palettes.

## User Scenarios & Testing

### US1 — Day/night is the default and follows the sun at the reader's position (P1)

**Why this priority**: this is the requested mode; without it the cycle and the weekly reset have
nothing to point at.

**Independent Test**: clear the stored preference, mock the browser fix at Jakarta (−6.2, 106.8),
set the device timezone to `Asia/Jakarta`, and open a public reading page with the clock set before
sunrise, after sunrise, before sunset, and after sunset there; confirm the mode is Day/night with the
matching palette each time, then click the button four times and confirm the cycle. Repeat one state
at Reykjavík (64.1, −21.9) to show the window follows latitude, not a fixed 06:00/18:00.

**Acceptance scenarios**

1. **Given** no saved preference, a fresh cached fix, and the sun above the horizon there, **When** a
   public reading page opens, **Then** the mode is Day/night, the palette is Light at the first
   paint, and the button reads `Day/night mode` with the day/night glyph.
2. **Given** no saved preference, a fresh cached fix, and the sun below the horizon there, **When**
   the page opens, **Then** the mode is Day/night, the palette is Dark at the first paint, and the
   button still reads `Day/night mode` with the day/night glyph.
3. **Given** no saved preference, no cached fix, and a granted browser fix that differs enough from
   the page's IP coordinates to cross the horizon, **When** the page opens, **Then** the first paint
   uses the IP coordinates and the palette corrects within 5 seconds of the fix, keeping the mode.
4. **Given** a saved Light, Dark, or System preference, **When** the page opens, **Then** that mode
   is honoured until the next Monday 00:00 reset.
5. **Given** Day/night is selected, **When** the button is clicked four times, **Then** the modes
   are Light, Dark, System, and Day/night in that order, and each click updates the glyph, tooltip,
   and accessible name to the selected mode, not to the resolved palette.
6. **Given** the stored preference is `unknown`, **When** the page opens, **Then** the mode is
   Day/night.
7. **Given** browser storage is unavailable, **When** the page opens, **Then** the page is usable in
   Day/night mode and no script error is visible.

### US2 — An open page crosses a boundary (P1)

**Why this priority**: "follows sunrise and sunset" is only true if a page that stays open changes
when the sun does; otherwise the mode is a load-time snapshot.

**Independent Test**: open a page one minute before sunset in Day/night mode, keep it visible, and
confirm the palette becomes Dark within 60 seconds without a reload; repeat at sunrise.

**Acceptance scenarios**

1. **Given** Day/night is selected and the page is open and visible, **When** sunrise at the
   reader's position passes, **Then** within 60 seconds the palette is Light and the mode remains
   Day/night.
2. **Given** Day/night is selected and the page is open and visible, **When** sunset at the
   reader's position passes, **Then** within 60 seconds the palette is Dark and the mode remains
   Day/night.
3. **Given** the tab is hidden across sunrise or sunset, **When** it becomes visible, **Then** the
   palette is corrected immediately on the next visibility check.
4. **Given** Day/night is selected and the user chooses Light before sunset, **When** sunset passes,
   **Then** the palette stays Light; Day/night no longer applies.
5. **Given** Day/night is selected, **When** the operating system theme changes, **Then** the
   palette does not change; only the sun boundary, the weekly reset, or a user choice moves it.
6. **Given** the page is restored from the back/forward cache, **When** it is shown, **Then** the
   mode and palette are re-resolved before the restored page is presented as current.

### US3 — Monday 00:00 returns the preference to Day/night (P2)

**Why this priority**: the weekly reset is a policy on top of the mode; the mode and its live
resolution can ship without it, but the owner asked for the policy.

**Independent Test**: set the saved mode to Light on Sunday 23:59, cross Monday 00:00 with the page
open, and confirm Day/night; then choose Dark on Monday, reload, confirm Dark survives; cross the
next Monday and confirm Day/night again.

**Acceptance scenarios**

1. **Given** any saved mode on Sunday 23:59 in the device's timezone and the page is open, **When**
   Monday 00:00 passes, **Then** within 60 seconds the mode is Day/night and the palette matches the
   sun at that moment.
2. **Given** the page is closed at Monday 00:00 in the device's timezone and opened later that
   Monday, **Then** the first paint is Day/night, with no frame of the old mode.
3. **Given** the reset happened, **When** the user chooses Dark at Monday 10:00 and reloads later
   that day, **Then** Dark remains; the reset does not fire again in the same week.
4. **Given** the first load after this ships and no week marker exists, **When** the page opens,
   **Then** the current week is recorded without changing the saved mode; the next Monday 00:00 is
   the first reset.
5. **Given** browser storage is unavailable, **When** Monday 00:00 passes, **Then** the page remains
   usable in Day/night mode and no script error is visible.

### US4 — A missing or refused position degrades in order (P1)

**Why this priority**: the mode is only trustworthy if each source fails into the next one without a
broken page or a repeated interruption.

**Independent Test**: mock the permission as prompt, granted, denied, dismissed, timed out,
unsupported, and insecure; open a reading page with Day/night selected for each, and record the
prompt count, the palette source, and any console or page error.

**Acceptance scenarios**

1. **Given** Day/night is selected and the permission state is `prompt`, **When** the page has
   painted, **Then** the browser's native prompt appears at most once for this page load and the page
   stays usable behind it.
2. **Given** the reader allows the prompt, **When** the fix arrives, **Then** the position replaces
   the IP or baseline one, the palette changes at most once, and the fix is cached.
3. **Given** the reader denies the prompt, **Then** the IP or baseline palette stays, no error is
   shown, and the same page load does not ask again.
4. **Given** the fix takes longer than 10 seconds, **Then** the current palette stays and the next
   load tries again.
5. **Given** Light, Dark, or System is selected, **Then** no prompt is requested while that mode
   stays selected.
6. **Given** geolocation is unsupported or the page is not a secure context, **Then** the IP or
   baseline palette is used and no error appears.

### Edge Cases

- **When** the sun is exactly at the −0.833° horizon **Then** it resolves to Light; the instant after
  the crossing resolves by the new side, inside the 60-second tolerance.
- **When** the position is polar and the sun neither sets nor rises **Then** the palette stays Light
  or Dark for that local day, with no error.
- **When** a cached fix is older than 30 days **Then** it is ignored, the next source is used, and a
  granted browser fix refreshes it.
- **When** the reader travels after a fix was cached **Then** the first paint may use the previous
  fix and a granted fix corrects it within 5 seconds of the next load.
- **When** the page is offline **Then** the IP coordinates arrived with the page and the baseline
  needs no network, so resolution still works; a failing browser fix is silent.
- **When** the mode changes while the prompt or fix is still pending **Then** the late fix is cached
  but does not repaint the page.
- **When** the device's timezone or daylight-saving offset changes **Then** the baseline and the
  weekly reset re-resolve on the next 60-second check or visibility change; a real fix is unaffected
  and needs no reload.
- **When** the device clock jumps forward or backward across a boundary **Then** the next 60-second
  check or visibility change re-resolves the mode; no stale palette is kept indefinitely.
- **When** the week marker is in the future (clock moved back) **Then** it does not trigger a reset;
  the marker is re-based to the current week.
- **When** another tab has already reset the preference **Then** this tab may keep its current
  palette until its next check, visibility change, or load; no corrupt state is written.
- **When** storage is full or private-mode storage throws **Then** the default remains Day/night and
  the reset is a no-op.
- **When** the user has reduced motion enabled **Then** the glyph and palette do not add motion
  beyond the existing reduced-motion rules.
- **When** the OBS dock reads a stored `daynight` value **Then** it shows its dark default, does not
  crash, and does not overwrite the value on load; its own theme click keeps writing the shared key
  as it does today.

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | The appearance control SHALL offer four modes — Day/night, System, Dark, Light — and a click SHALL advance `daynight → system → dark → light → daynight`, based on the selected mode, not the resolved palette. | `reading/R75` (new) |
| FR-002 | Day/night SHALL resolve to Light while the sun's centre is at or above −0.833° — the standard refracted horizon — at the reader's position, and to Dark while it is below. When the sun stays above or below that horizon for the whole local day (polar day or polar night), the palette SHALL remain Light or Dark respectively, with no error. | `reading/R75` (new) |
| FR-003 | A missing, invalid, or unreadable stored preference SHALL resolve to Day/night. This supersedes the System default of specs 062 and 063. | `reading/R75` (new — supersedes 062/063) |
| FR-004 | The selected mode and the best-known palette SHALL be written to the document root before the first stylesheet is applied, using the synchronous source chain — cached fix, then page IP coordinates, then timezone baseline — so no painted frame shows a different mode; a later browser fix MAY repaint once, and only when it changes the palette while Day/night is still selected. | `reading/R75` (new) |
| FR-005 | While Day/night is selected, an open and visible page SHALL re-resolve at sunrise and sunset at the current position and apply the new palette within 60 seconds, without a reload; a hidden page SHALL re-resolve on its next visibility check. | `reading/R75` (new) |
| FR-006 | At the first moment the page is open at or after Monday 00:00 in the device's timezone, the saved preference SHALL become Day/night, overriding Light, Dark, or System, and SHALL remain Day/night across reloads until the user chooses another mode. | `reading/R75` (new) |
| FR-007 | The reset SHALL happen at most once per local week: a reload or a later visit in the same week SHALL NOT undo a choice made after the reset. | `reading/R75` (new) |
| FR-008 | The app SHALL remember the local week of the last reset separately from the selected mode, so it can tell "already reset this week" from "not yet". | `reading/R75` (new) |
| FR-009 | The reader's position SHALL be chosen in this order: a fresh browser geolocation fix, the coarse coordinates for the reader's public IP embedded in the page, the device timezone's standard meridian at latitude 0°. A position SHALL be used only when both values are finite, latitude is within −90…90 and longitude within −180…180; otherwise the next source is used. | `reading/R75` (new) |
| FR-010 | System SHALL continue to follow `prefers-color-scheme` live; Light and Dark SHALL ignore operating-system changes. | `reading/R75` (062/063 folded in) |
| FR-011 | The button's glyph, tooltip, and accessible name SHALL show the selected mode. The mode is named **Day/night**: label `Day/night mode`, id `daynight`, with the new day/night glyph; Light, Dark, and System keep their existing glyphs and labels. | `reading/R75` (062/063 folded in) |
| FR-012 | The stored preference SHALL remain `gkps-theme`, now accepting `daynight`; the reset marker SHALL use a separate storage key. | `reading/R75` (062/063 folded in) |
| FR-013 | If storage is unavailable, the page SHALL behave as Day/night and SHALL NOT throw; the reset is a no-op. | `reading/R75` (062/063 folded in) |
| FR-014 | When the device's IANA timezone cannot be read, the timezone baseline SHALL fall back to the device's current UTC offset, and to UTC if neither is available, and SHALL still resolve without surfacing an error. | `reading/R75` (new) |
| FR-015 | Day/night SHALL apply to the public reading site only. The OBS dock and projector SHALL keep their current dark default, three-mode cycle, and palettes; a stored `daynight` SHALL be ignored on load without error, and an operator's own theme click SHALL keep writing the shared key exactly as today. | `reading/R75` (new) |
| FR-016 | The mode SHALL be operable by pointer and keyboard, keep the existing 44 × 44 px hit area (40 × 40 px at 560 px and below), and respect `prefers-reduced-motion`. | `reading/R75` (063 folded in) |
| FR-017 | A page restored from the back/forward cache SHALL re-resolve Day/night and the weekly reset before showing a stale mode or palette. | `reading/R75` (new) |
| FR-018 | An operating-system theme change while Day/night is selected SHALL NOT change the palette; only the sun boundary, the weekly reset, or a user choice moves it. | `reading/R75` (new) |
| FR-019 | The theme control SHALL show the same 2 px `--focus` ring with 3 px offset as the rail menu tiles on keyboard focus (today only `.rail__menu .rail__btn` carries it), and its tooltip SHALL stay fully inside the viewport from 320 to 1440 px, flipping to the button's left at 720 px and below. | `reading/R75` (new — preview finding) |
| FR-020 | The browser's native location prompt SHALL be requested only on a page load, only while Day/night is the selected mode, only after the first paint, and never while the document is hidden — a page that loads hidden defers the request to its next visibility change. It SHALL NOT be requested by a mid-session mode change or the Monday reset. A granted fix SHALL replace the painted position. Denial, dismissal, a 10-second timeout, unavailable, unsupported, or an insecure context SHALL resolve silently from the next source, with no error UI and no retry in the same page load. A fix that arrives after the mode changed SHALL be cached but SHALL NOT repaint. | `reading/R75` (new) |
| FR-021 | A browser fix SHALL be cached client-side, rounded to one decimal degree, with its capture time and a 30-day expiry, and SHALL be re-requested on a later load when the browser reports the permission as granted; the cache SHALL never be sent to the server. | `reading/R75` (new) |
| FR-022 | The server SHALL pass only the hosting platform's coarse coordinates for the **reader's public IP** into the page — never the server's own location (Vercel's `x-vercel-ip-latitude` and `x-vercel-ip-longitude` today). It SHALL NOT store, log, or forward them, a page carrying them SHALL NOT be stored in a shared cache, and the app SHALL NOT call a third-party IP lookup; when the headers are absent, the timezone baseline is used. | `reading/R75` (new) |

### Key Entities

- **Appearance preference** — the selected mode, one of `daynight`, `light`, `dark`, `system`, stored
  in `localStorage['gkps-theme']`; it is the mode, never the resolved palette.
- **Week marker** — the local Monday date (in the device's timezone) of the last reset check, stored
  separately from the preference; its presence and value decide whether a reset is due.
- **Position fix** — latitude and longitude rounded to one decimal degree, their source (`geo` or
  `ip`), and a capture time; a browser fix lives 30 days in `localStorage`, while an IP position
  exists only for the page it arrived with.
- **Position source** — one of a fresh cached fix, the coordinates for the reader's public IP, or
  the timezone baseline (latitude 0°, longitude 15° × the timezone's standard UTC offset); the first
  valid one is used.
- **Daylight state** — whether the sun is at or above −0.833° at the position now; polar day and
  polar night are the constant states, and the resolver maps the state to `light` or `dark`.
- **Surface** — a page that paints the appearance control; the public reading shell is in scope, and
  the OBS dock/projector is out.

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | A first visit with no saved preference and a fresh cached fix shows Day/night and the correct palette at four simulated sun states: before sunrise, after sunrise, before sunset, after sunset. | 4/4 browser runs with a fixed clock, timezone, and mocked position |
| SC-002 | Four clicks from Day/night produce exactly System, Dark, Light, Day/night. | 4 assertions on `data-theme-mode` and the label |
| SC-003 | A page held open across sunrise and sunset at the mocked position changes palette within 60 seconds without a reload. | 3/3 runs at each boundary with a fixed clock and position |
| SC-004 | A page opened after Monday 00:00 with any previous mode paints Day/night before first paint, with no frame of the old mode. | 3/3 simulated weeks in a fixed timezone; the root attribute is correct at first paint |
| SC-005 | A choice made after Monday 00:00 survives reloads until the next Monday. | 3/3 simulated weeks in a fixed timezone |
| SC-006 | Position precedence holds: a granted fix overrides the page's IP coordinates within 5 seconds; a denial leaves the IP palette; no headers and no fix leave the timezone baseline. | 3/3 runs with a mocked fix, a denied fix, and no headers; the root palette is checked |
| SC-007 | The dock theme tests remain green unchanged; the reading theme tests are updated for the new default and cycle, with no unrelated E2E regression. | Targeted suites plus the full theme module |
| SC-008 | At 320–1440 px, the theme button keeps its 44 × 44 px / 40 × 40 px hit area and the day/night glyph is fully visible. | Bounding boxes and computed opacity at 1440, 1280, 560, 500, 320 px |
| SC-009 | At 320 px the open tooltip is fully inside the viewport, and keyboard focus shows the 2 px `--focus` ring. | Tooltip and button bounding boxes plus computed outline at 320 px |
| SC-010 | With Day/night selected the resolver calls the Geolocation API at most once per page load; a denied permission makes no further call that load; Light, Dark, and System make zero calls; denial, timeout, and unsupported produce no error UI. | Stubbed Geolocation API call counts, console and page errors; ≤1, 0, 0 calls, 0 errors |
| SC-011 | Polar day resolves to Light and polar night to Dark for the whole simulated day, without error. | 2/2 runs at 69° N with a fixed clock |
| SC-012 | The resolver sends no coordinate off the device and makes no network request, and the stored fix is rounded to one decimal degree with an expiry. | Network log after load and a `localStorage` dump; 0 requests, values at most one decimal |

## UI/UX

The approved preview is built before gate 1 at `specs/267-daynight-theme/preview/`; the numbers
below are measured there with the repo's Playwright (`preview/probe.py`). It is static: the visible
change is the rail control, and the page reuses the real markup, glyphs, tokens, and stylesheets. The
resolver's server-rendered part is a coordinate payload that adds no element, and the permission
prompt is the browser's own surface, so neither is drawn.

- **Layout / position**: above 720 px the theme button stays the sole child of the rail footer,
  centred horizontally and 20 px above the viewport bottom; no visible text beside the glyph. At
  720 px and below the rail collapses and the footer is fixed into the phone topbar's right end,
  8 px from the edge and vertically centred in the 58 px bar.
- **Size / spacing**: 44 × 44 px hit area by default; 40 × 40 px at 560 px and below; 24 × 24 px
  glyph centred in it. The new day/night glyph is a sun over a horizon inside the same 24 × 24
  viewBox: horizon `M3 17.5h18`, sun circle `cx=12 cy=10.8 r=3.6`, rays at top, upper-left,
  upper-right, left, and right, all `stroke-width: 1.7`, round caps and joins.
- **Colour / typography**: transparent button, `--icon` stroke, existing hover
  `--icon-hover-bg`, existing tooltip tokens, and the menu tiles' 2 px `--focus` ring with 3 px
  offset, extended to the theme button by this slice. No new palette values.
- **States**: Day/night selected shows the `.daynight` glyph at opacity 1 and the other three at
  opacity 0; tooltip and accessible name `Day/night mode`; Light, Dark, and System keep their
  current glyphs and labels. The tooltip is 121.9 px wide and opens after a 600 ms hover or
  immediately on keyboard focus; above 720 px it opens to the button's right, and at 720 px and
  below it flips to the button's left so it stays fully on screen (x 140.1–262 at 320 px).
- **Location prompt**: the browser's native prompt is the only location surface — no custom dialog,
  banner, spinner, or error message. It is requested once per page load, no earlier than the `load`
  event; while it is open the page is fully usable, and a denial, timeout, or unsupported browser
  changes no control. A fix that changes the palette repaints once, with no added transition.
- **Motion**: glyph opacity and rotation reuse `var(--ease)` (200 ms); no new page-wide morph for an
  automatic sunrise or sunset change; reduced-motion rules cut the transition to .01 ms.
- **Responsive**: 1440 and 1280 px keep the button in the rail foot; 720, 560, 500, and 320 px move
  it to the topbar's right end. At 1440×360 the menu ends at y 280 and the button runs y 296–340,
  leaving 16 px clear; `scrollWidth` equals the viewport at every tested size.

## Assumptions

- The first load after this ships records the current local week without resetting, so an explicit
  Light, Dark, or System choice made before the feature arrived is not overridden until the next
  Monday 00:00.
- A page that stays open re-resolves on a 60-second check and immediately on visibility; a closed
  tab makes no promise until it is opened again.
- The Monday reset uses the device's timezone, and "Monday 00:00" means the first instant of Monday
  there.
- Cross-tab synchronisation is not required: another tab may keep its palette until its next check,
  visibility change, or load.
- The existing palettes and design tokens do not change; non-theme behaviour and content are
  untouched apart from the control fixes in FR-019. Only the resolver, default, cycle, control
  glyph, focus ring, tooltip placement, location prompt and cache, and reset policy change.
- The OBS dock and projector are out of scope; the dock keeps its dark default and three-mode cycle,
  and a stored `daynight` shows dark there until the operator chooses otherwise.
- The mode's label is English, matching the rest of the public reading UI.
- The production host supplies coarse coordinates for the **reader's public IP** (Vercel's
  `x-vercel-ip-latitude` and `x-vercel-ip-longitude`, derived from the incoming request); where they
  are absent — local development, another host, a proxy that strips them — the timezone baseline is
  used. No third-party IP service is added.
- The browser fix is requested with `enableHighAccuracy: false`, a 10-second timeout, and a
  six-hour `maximumAge`; a fix is cached rounded to one decimal degree for 30 days.
- The prompt appears only while Day/night is selected and after the first paint. The browser decides
  whether a dismissed prompt is asked again, and a reader whose mode is Light, Dark, or System is
  never prompted.
- Sunrise and sunset use the standard −0.833° horizon; the 60-second check is the visible tolerance,
  not a claim of astronomical precision.
- Coordinates are used only to choose a palette: no reverse geocoding, map, city name, analytics
  dimension, or server-side storage.
- Polar day and polar night resolve to a constant Light or Dark for that local day.

## Clarifications

### Session 2026-12-05

- Q: What should the new mode be named? → A: **Day/night** — id `daynight`, label `Day/night mode`.
- Q: Which location defines sunrise and sunset? → A: the **device's timezone only**; no geolocation
  or permission prompt. *(Superseded 2026-12-06.)*
- Q: With only a timezone, which fixed latitude should the calculation use? → A: **the equator,
  0°**, accepting a plain 06:00/18:00 day for readers outside the tropics. *(Superseded 2026-12-06:
  a real position supplies latitude and longitude; the equator remains only in the last-resort
  baseline.)*
- Q: Which surfaces get the mode? → A: **the public reading site only**. The OBS dock and projector
  keep their dark default and three-mode cycle, ignore a stored `daynight` on load, and keep writing
  the shared key on an operator's own theme click.

### Session 2026-12-06

- Q: What should the new mode be named? → A: **Day/night** confirmed — id `daynight`, label
  `Day/night mode`.
- Q: Which location defines sunrise and sunset? → A: the **browser's geolocation, requested through
  its native permission prompt**, falling back to **IP-based location** when it is denied or
  unavailable. This supersedes the 2026-12-05 timezone-only answer.
- Q: What happens to the fixed latitude? → A: a real position supplies latitude and longitude; the
  equator at the timezone's standard meridian remains only the last-resort baseline when neither a
  browser fix nor IP coordinates exist.
- Recorded as assumptions rather than questions: the platform's IP headers as the IP source, the
  one-decimal rounding and 30-day cache, the after-paint prompt, polar handling, and the rule that
  coordinates never reach the server.
- Zero open markers remain; every assumption above is recorded as a default, not a deferral.
