# deployment

**capability**: `deployment`
**last folded**: 2026-12-16
**slices**: `305-dependency-versions`, `251-cloudrun-csrf-origin`

How a deployed instance interprets the requests its platform forwards to Django. Created by spec 251 —
before it, the TLS boundary was recorded in operations notes but not as product behaviour.

### R1 — A forwarded HTTPS request is secure

Django SHALL treat a request whose trusted proxy header says `https` as secure, so that a same-origin
HTTPS write reaches its view instead of failing the CSRF origin check. A request without that header
SHALL keep the WSGI scheme and the existing CSRF behaviour. (spec 251)

**Scenarios**

- **Given** a TLS-terminating proxy request (Cloud Run when this was written, Railway now)
  carrying `X-Forwarded-Proto: https` and a valid CSRF cookie/token,
  **When** a same-origin HTTPS POST reaches a write endpoint, **Then** the origin check accepts it and
  the view runs.
- **Given** the same request on either the production or the staging service, **When** a nonexistent
  record is POSTed to its delete endpoint, **Then** the answer is 404 from the view, not a 403 from
  CSRF.
- **Given** no forwarded header (the local Compose server over http), **When** a POST carries an HTTPS
  Origin, **Then** it is still rejected — the fix is a proxy-header decision, not a CSRF exemption.

### R2 — The app runs on dependency versions upstream still supports

The app SHALL run on Django 5.2.17 with asgiref 3.14.0, djangorestframework 3.18.3, gunicorn 27.0.1,
sqlparse 0.6.1, Pygments 2.21.0, Markdown 3.11.4 and pypdf 6.21.4, and on no release whose upstream
support has ended. A dependency bump SHALL NOT change user-visible behaviour; an observed change is a
defect against this requirement, not an accepted side effect. Dependabot SHALL group pip updates into
weekly, grouped pull requests so one group opens at most one pull request per week.

**Scenarios**

- **Given** the pinned set above, **When** the unit suite and the smoke set run, **Then** they pass except
  for failures that also fail on the previous release.
- **Given** a package at or above an advisory's fixed version, **When** the alert list is queried,
  **Then** that advisory is no longer reported.
- **Given** a new upstream release, **When** the weekly schedule runs, **Then** at most one grouped
  pull request per group opens.
