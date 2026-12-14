# Contract: error answers

The interface this slice establishes. Everything not listed here is
unchanged (matched routes, DRF answers, R1/R2 redirects, the
maintenance 503).

## Handler statuses (DEBUG off only)

| Status | Reached when | HTML answer | JSON `detail` |
| --- | --- | --- | --- |
| 400 | `handler400` — bad request, suspicious operation, disallowed host | "Bad request" card | `Bad request.` |
| 403 | `handler403` — `PermissionDenied`; CSRF refusal via `403_csrf.html` | "Access denied" card | `Forbidden.` |
| 404 | `handler404` — unmatched address, view-raised `Http404` | "Page not found" card | `Not found.` |
| 410 | `handler410` — view-raised `Gone` | "Gone" card | `Gone.` |
| 500 | `handler500` — unhandled exception | "Something went wrong" card | `Internal server error.` |

With `DEBUG` on, Django's technical pages answer at every status.

## Audience rule

- `Accept` contains `text/html` → the HTML card (status code line,
  heading, lead, "Back to home" link to `/`, `noindex`).
- Otherwise (`application/json`, `*/*`, absent) → JSON
  `{"detail": "<text above>"}` at the same status, `application/json`.

The CSRF refusal always answers the HTML card (Django's
`403_csrf.html` hook has no negotiation); a machine write that fails
CSRF is answered by its own caller contract, as today.

## Explicitly out of the contract

- View-constructed error responses anywhere in the codebase (the
  shell's JSON 400/403/404/405/409, plain-405 method guards) — returned
  exactly as today, whatever their status.
- DRF exception answers on matched API views.
- Any status Django's handler surface cannot route (401, 405-as-view,
  409-as-view, 502/503 from the platform).
