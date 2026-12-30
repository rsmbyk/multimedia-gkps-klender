# Contracts: upload progress and control (spec 321)

**Spec**: [`spec.md`](../spec.md) (Accepted — gate 1, 2026-12-29) — **Slice**:
`specs/321-upload-progress-and-cancel`

**No external interface changes.** The companion's `/v1/*` endpoints, the Django cloud endpoints
(`media-library/cloud/status/`, `manifest/`, `cleanup/`, `<sha>/download/`, `<sha>/complete/`,
`<sha>/begin/`), the register and validate endpoints keep their paths, methods and payloads
(FR-016). One **new internal JSON endpoint** is added; it is the only interface the plan adds.

## New — `GET /media-library/cloud/config/` (FR-013, D009)

| | |
| --- | --- |
| Method | `GET` only (`405` otherwise) |
| Auth | same-origin page request, no CSRF, no media token (read-only, no state) |
| Response `200` | `{"configured": true}` when the server has online sharing configured (`media_handoff.config()` succeeds: `GKPS_R2_ACCOUNT_ID`, `GKPS_R2_BUCKET`, `GKPS_R2_ACCESS_KEY_ID`, `GKPS_R2_SECRET_ACCESS_KEY` all set); `{"configured": false}` when any is missing (`media_handoff.CloudUnavailable`) |
| Body | never names a variable, value or secret |
| DB | none |
| URL name | `web-media-cloud-config` |

The dialog calls it once after the companion's `/files` request fails (D010) and not on the
reachable path (FR-015).

## Unchanged contracts the plan relies on

- `DELETE /v1/transfers/<id>` → `200 {"cancelled": <bool>}` — sets the job's cancel event and
  answers at once (D008); the row's return to the Share button does not depend on it waiting.
- `GET /v1/transfers` → `{"transfers": [...], "retrying": [...]}` — `transfers[]` rows carry `id`,
  `sha256`, `name`, `size`, `bytes_done`, `status`, `direction`, `automatic`.
- `POST /v1/transfers` → `{"job_id": <int>}` (upload starts from the `begin` payload).
- `POST /v1/import` with `X-GKPS-Media-Token`, `X-GKPS-Filename` and the `File` body → the
  library item JSON (`sha256`, `name`, `family`, `size`, `reused`, `library`, …) — now sent by
  `XMLHttpRequest` instead of `fetch` (D002), same bytes, same response.
- `POST /v1/inspect` → the inspection JSON; body errors are JSON `{"error": …}` as today.
