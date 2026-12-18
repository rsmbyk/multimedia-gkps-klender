# Data Model: Faster Playwright E2E suite

**Spec**: `specs/306-e2e-suite-speed/spec.md`

n/a — no domain entities, schema, or stored data change. The test harness holds three in-memory objects per worker process: the shared Playwright driver, the shared Chromium browser, and per-test `BrowserLease` handles that track contexts/pages and close them at test end. No migrations.

## Not modelled

- Application models, views, templates, static assets and database schema are untouched by this slice (FR-008).
