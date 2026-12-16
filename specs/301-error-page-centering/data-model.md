# Data Model: Centre the custom error card on the page

**Spec**: `specs/301-error-page-centering/spec.md`

## Entities

### `.maintenance` standalone shell (CSS layout artifact)

| Field | Type | Constraints | From |
| --- | --- | --- | --- |
| `display` | flex container | `align-items: center; justify-content: center` (unchanged) | FR-001 |
| `flex` | flex item sizing as the body's child | `1` — spans the body width (`body` is a flex row for the shell) | FR-001, FR-002 |
| `min-height` | length | `100vh` (unchanged; short viewports still scroll from the top) | FR-001 |
| `padding` | length | `32px 16px` (unchanged); sign-in variant keeps its `88px` bottom padding | FR-002 |

### `error_home` context flag (template context value)

| Field | Type | Constraints | From |
| --- | --- | --- | --- |
| `error_home` | boolean | `request.path != '/'`, set only by `errors._respond`; absent on the CSRF include | FR-004 |

**Relationships**: `errors._respond` renders `reading/error.html` with `error_status`/`error_title`/`error_lead` (spec 294) plus `error_home`; the template renders `.error__home` unless `error_home is False`.
**Validation**: handler answered at `/` contains no `Back to home`; handler answered off-home contains it (SC-004, tested).
**State transitions**: Stateless per request.

## Invariants

- The card's box (size, padding, tokens, copy) is identical before and after the centring fix; only its position changes (FR-001/SC-002).
- The link-less at-home card differs from the linked card only by the missing link (44px + 24px margin); path, padding and copy are unchanged (FR-004).
- Standalone pages that never set `error_home` (maintenance notice has no link at all; the CSRF include) keep their shipped rendering (FR-002, FR-004 boundary).

## Not modelled

- **Database schema / Django models / migrations**: none added or modified.
- **URL routing / status mapping**: unchanged (FR-003); `request.path` is read, never matched against patterns.
