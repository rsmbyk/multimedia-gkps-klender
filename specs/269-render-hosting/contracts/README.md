# Contracts: Render Free hosting for production and staging

**Spec**: `specs/269-render-hosting/spec.md`

## Contract decision

`none` — this slice changes the deployment platform and its automation, not the app's public API, data model, or URL contract. The existing routes and payloads remain the product contract; the production/staging URLs are the new deployment targets, not new product interfaces. The Render API and GitHub Actions endpoints are implementation interfaces for the deploy/migration pipeline, described in the plan/tasks, not product contracts.

No product contract changes, new routes, or API schema changes are proposed.