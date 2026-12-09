# Contract: theme module and its inputs

**Spec**: `specs/267-daynight-theme/spec.md`

## `window.GKPSTheme`

Loaded by `reading/base.html` as a blocking script before the stylesheets. It boots at parse time and
wires the control on `DOMContentLoaded`; it is not loaded by the OBS dock or projector.

| Member | Signature | Behaviour |
| --- | --- | --- |
| `MODES` | `string[]` | `['daynight', 'system', 'dark', 'light']`, the cycle order |
| `LABELS` | `Record<string, string>` | `daynight` → `Day/night mode`; the others keep their current labels |
| `boot` | `() => {mode, palette}` | Runs synchronously at parse time: applies the weekly reset check, reads the preference (missing, invalid, or unreadable → `daynight`), resolves the position and palette, writes the root attributes. |
| `start` | `() => void` | Runs on `DOMContentLoaded`: labels the button, binds the click, the OS-scheme listener, `sync` on the 60-second check, `visibilitychange`, and `pageshow`, then schedules the location prompt after `load`. No-op when `#themeBtn` is absent. |
| `sync` | `() => {mode, palette}` | Runs on the 60-second check, `visibilitychange`, and `pageshow`: re-runs the week-marker check, adopts a stored mode only when the read succeeds and the value is valid, then re-resolves and repaints. Never applies the load default and never prompts. |
| `setMode` | `(mode, persist = true) => {mode, palette}` | Validates the mode, writes the preference when asked, repaints, and returns the resolved pair. Used by the click handler and available to tests. |
| `cycle` | `() => {mode, palette}` | Advances one step in `MODES` and persists. |
| `current` | `() => {mode, palette}` | Reads the root attributes; never touches storage. |
| `position` | `() => {lat, lon, source}` | Applies the chain: fresh cached fix → page payload → timezone baseline. `source` is `geo`, `ip`, or `baseline`. |
| `sunAltitude` | `(ms, lat, lon) => number` | Geometric solar altitude in degrees at that instant and position. |
| `isDaylight` | `(ms, lat, lon) => boolean` | `sunAltitude(...) >= -0.833`. |
| `weekKey` | `(ms) => string` | The local Monday of that instant as `YYYY-MM-DD`. |

The module never throws into the page: every storage, `Intl`, and geolocation call is guarded, and a
failure resolves to the next source or to the default (FR-013, FR-014). `boot` is the load path;
`sync` is the cheap mid-session check, and it never requests location, because the prompt has its own
after-`load` path. On a check, only a successful read of a valid stored mode replaces the in-memory
mode; a throwing or invalid read leaves it alone, so a reader with blocked storage keeps a click.

## DOM contract

| Selector / attribute | Writer | Reader | Meaning |
| --- | --- | --- | --- |
| `data-theme-mode` on `<html>` | `theme.js` | CSS, `reading.js`, tests | The selected mode, never the palette |
| `data-theme` on `<html>` | `theme.js` | CSS | `light` or `dark` |
| `data-ip-lat`, `data-ip-lon` on `<html>` | the template, only when valid | `theme.js` | The platform's coarse coordinates for the reader's public IP; absent otherwise |
| `#themeBtn` | the template | `theme.js`, `reading.js` (tooltip only) | The appearance control; must keep its id and `.rail__btn` classes |
| `#themeBtn .daynight` | the template | CSS | The fourth glyph, shown by the `data-theme-mode="daynight"` rule |
| `#themeBtn[aria-label]`, `[data-tip]` | `theme.js` | assistive tech, the tooltip | The selected mode's label |

`reading.js` keeps the generic rail tooltip binding (`rail__btn[data-tip]`) and no longer owns any
theme state.

## Storage contract

All values are strings; all access is wrapped in `try`/`catch`.

| Key | Value | Written by | Read by | Rules |
| --- | --- | --- | --- | --- |
| `gkps-theme` | `daynight` · `light` · `dark` · `system` | `theme.js`; the OBS dock on an operator click | `theme.js`, the OBS dock | Missing/invalid → `daynight` here and in the dock's own script → its dark default. The dock ignores `daynight`. |
| `gkps-theme-week` | `YYYY-MM-DD` (local Monday) | `theme.js` | `theme.js` | Absent → record without reset; older → reset to `daynight` + record; newer → re-base; equal → no change. |
| `gkps-position` | `{"lat":number,"lon":number,"src":"geo","at":epoch_ms}` | `theme.js` after a granted fix | `theme.js` | At most one decimal degree, valid ranges, age ≤ 30 days; otherwise ignored. |

## Server contract

### `ip_position` context

`reading.context_processors.reading_position(request)` returns either
`{'ip_position': {'lat': '-6.2', 'lon': '106.8'}}` or `{'ip_position': None}`. The template reads the
pair as `ip_position.lat` / `ip_position.lon`.

- Source: `x-vercel-ip-latitude` and `x-vercel-ip-longitude` on the request.
- Validation: both parse as finite floats, latitude −90…90, longitude −180…180.
- Formatting: rounded to one decimal and rendered as a string, so the page carries no more precision
  than the browser cache.
- One validator: `read_ip_position(request)` serves both this context and the middleware, and caches
  its result on the request, so the two cannot disagree.
- The processor never stores, logs, or forwards the values; it does not call a lookup service.

### Response header

When the request carries valid platform coordinates and the response is `text/html`, the middleware
sets `Cache-Control: private, max-age=0, must-revalidate` unless the response already carries a
`Cache-Control`. Responses without coordinates are untouched.

## Out of contract

- The dock's `gkps-theme` reader, its three-mode cycle, and its palettes.
- Any server-side preference, account, or cross-device sync.
- Any client request carrying a coordinate.
