# Data Model: Day/night theme mode

**Spec**: `specs/267-daynight-theme/spec.md`

## Entities

### Appearance preference

| Field | Type | Constraints | From |
| --- | --- | --- | --- |
| value | string | one of `daynight`, `light`, `dark`, `system` | FR-001, FR-003 |

**Storage**: `localStorage['gkps-theme']`, same key as specs 062/063 (FR-012).
**Relationships**: exactly one per browser origin; shared with the OBS dock, which accepts only the
three older values (FR-015).
**Validation**: any other value, a missing key, or a throwing storage read resolves to `daynight`
(FR-003, FR-013).
**State transitions**: `daynight → light → dark → system → daynight` on a click (FR-001); any mode →
`daynight` at the weekly reset (FR-006).

### Week marker

| Field | Type | Constraints | From |
| --- | --- | --- | --- |
| value | string | local Monday date, `YYYY-MM-DD` | FR-006, FR-007, FR-008 |

**Storage**: `localStorage['gkps-theme-week']`, separate from the preference (FR-008).
**Relationships**: one per browser origin; compares against the local Monday of "now" on boot and on
every 60-second check, visibility change, and `pageshow`, then the preference is re-read so a write
from another tab is adopted.
**Validation**: a value that is not `YYYY-MM-DD` is treated as absent; a value later than the current
Monday is re-based without a reset (edge case, clock moved back).
**State transitions**:
`absent → current Monday` (first load after this ships, no reset) · `earlier Monday → current Monday`
with the preference set to `daynight` · `later Monday → current Monday` with no reset · `equal → no
change`.

### Position fix

| Field | Type | Constraints | From |
| --- | --- | --- | --- |
| `lat` | number | finite, −90…90, at most one decimal | FR-009, FR-021, FR-022 |
| `lon` | number | finite, −180…180, at most one decimal | FR-009, FR-021, FR-022 |
| `src` | string | `geo` (stored browser fix) or `ip` (document-only) | FR-009, FR-021 |
| `at` | integer | epoch milliseconds, not in the future; `src=geo` only | FR-021 |

**Storage**: `src=geo` → `localStorage['gkps-position']` as JSON, written only by a granted browser
fix. `src=ip` → no storage: rendered into the response as `<html data-ip-lat data-ip-lon>` and gone
with the document.
**Relationships**: the first two sources of the position chain (FR-009); a newer fix supersedes, and
a `geo` record older than 30 days is ignored.
**Validation**: a `geo` record is used only when every field passes; an `ip` pair only when both
values pass and the document carried them; otherwise the next source is used. Rounding happens before
the write and before rendering, so no finer coordinate is stored or served (FR-021, FR-022).
**State transitions**: `geo: absent → cached` on a granted fix · `cached → expired` at 30 days
(ignored, not deleted) · `expired → cached` on the next granted fix. `ip: absent` on a host without
the headers · `present` only for the response carrying that reader's request.

### Resolved appearance

| Field | Type | Constraints | From |
| --- | --- | --- | --- |
| `data-theme-mode` | string | the selected mode, one of the four | FR-001, FR-011 |
| `data-theme` | string | `light` or `dark` | FR-002, FR-004 |

**Storage**: none — attributes on `<html>`, written before the first stylesheet and on every later
resolution.
**Relationships**: `daynight` maps to the daylight state; `system` maps to `prefers-color-scheme`;
`light` and `dark` map to themselves.
**Validation**: the mode is never replaced by the resolved palette; the palette is always one of the
two known values.
**State transitions**: repainted at most once by a granted fix (FR-004, FR-020), on every sun
boundary while open (FR-005), on the weekly reset (FR-006), and on a click (FR-001).

### Position source

| Field | Type | Constraints | From |
| --- | --- | --- | --- |
| `source` | string | `geo`, `ip`, or `baseline` | FR-009 |

**Storage**: none — recomputed on every `position()` call.
**Relationships**: `geo` reads the position fix, `ip` reads the page payload, `baseline` is computed
from the timezone.
**Validation**: the first source whose values pass the range check wins; a failed source is skipped
without an error.
**State transitions**: `geo → ip → baseline` on fallback; a later granted fix moves the source back
to `geo` for the next resolution.

### Daylight state

| Field | Type | Constraints | From |
| --- | --- | --- | --- |
| `daylight` | boolean | `sunAltitude(now, lat, lon) ≥ −0.833` | FR-002 |

**Storage**: none — derived per resolution.
**Relationships**: `daynight` maps `true → light` and `false → dark`; polar day and polar night are
the constant `true` and `false` cases of the same comparison.
**Validation**: the comparison is inclusive at the horizon; no error path exists for a polar result.
**State transitions**: `false → true` at sunrise and `true → false` at sunset, noticed on the
60-second tick or a visibility change.

### Surface

| Field | Type | Constraints | From |
| --- | --- | --- | --- |
| `theme.js` loaded | boolean | true only for the public reading shell | FR-015 |

**Storage**: none — a template fact.
**Relationships**: the reading shell loads the module; the OBS dock and projector keep their own
three-mode script.
**Validation**: the dock's script accepts only `light`, `dark`, and `system`; `daynight` resolves to
its dark default without overwriting the shared key.
**State transitions**: none — a page either is the reading shell or is not.

## Invariants

- The selected mode and the resolved palette are different values; a stored `light` or `dark` never
  means "the palette day/night happened to resolve" (FR-011).
- `data-theme` is always `light` or `dark`, in every state and at every breakpoint (FR-002, FR-010).
- A stored coordinate has at most one decimal degree and an age of at most 30 days when used
  (FR-021).
- No coordinate is written to a cookie, a session, the database, a log line, or an outbound request
  (FR-021, FR-022).
- The week marker and the preference are written independently, so a reset cannot be mistaken for a
  user choice or the reverse (FR-007, FR-008).
- The dock's three-mode script and dark default are untouched by anything this slice writes
  (FR-015).

## Not modelled

- No database table, migration, or Django model: the preference, week marker, and fix are browser
  facts.
- No account, cross-device sync, or server-side preference (out of scope in the spec).
- No location history, reverse geocoding, city name, or analytics dimension (spec Assumptions).
- No per-request cache entry for the coordinates; the response header forbids shared storage and the
  values are not persisted server-side.
