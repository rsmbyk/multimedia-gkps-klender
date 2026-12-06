# Contracts: Day/night theme mode

**Spec**: `specs/267-daynight-theme/spec.md`

## Interfaces exposed by this slice

| Interface | Kind | Defined in | Consumed by |
| --- | --- | --- | --- |
| `window.GKPSTheme` | browser module | `contracts/theme-api.md` | `reading/base.html`, `tests/e2e/test_daynight_theme.py` |
| `<html data-ip-lat data-ip-lon>` | server-rendered payload | `contracts/theme-api.md` | `static/web/theme.js` |
| `ip_position` template variable | Django context | `contracts/theme-api.md` | `reading/base.html` |
| `x-vercel-ip-latitude`, `x-vercel-ip-longitude` | HTTP request headers (read) | `contracts/theme-api.md` | the context processor |
| `Cache-Control: private, max-age=0, must-revalidate` | HTTP response header (write) | `contracts/theme-api.md` | shared caches |
| `gkps-theme`, `gkps-theme-week`, `gkps-position` | `localStorage` records | `contracts/theme-api.md` | the module and the OBS dock (the first key only) |

## Not exposed

- No new HTTP route, API endpoint, or Django model. The preference never leaves the browser.
- No server-side storage, logging, or forwarding of coordinates.
- No change to the OBS dock's head script, cycle, default, or palette.
- No third-party geolocation or IP-lookup service.
