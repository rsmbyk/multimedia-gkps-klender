# Feature Specification: Centre the custom error card on the page

**Slice**: `specs/301-error-page-centering`
**Branch**: `fix/301-error-page-centering`
**Created**: 2026-12-16
**Status**: Accepted (gate 1, 2026-12-16; revised pack accepted after the FR-004 revision below)
**Input**: Owner report: "the custom error page is not centered on the page".

## User Scenarios & Testing

### US1 — The error card sits in the middle of the viewport (P1)

**Why this priority**: The custom error pages (spec 294) are the answer for every
wrong address, refusal and crash in production; a card hugging the left edge
reads as broken on exactly the page meant to reassure.
**Independent Test**: With DEBUG off, open an address that does not exist in a
desktop-sized browser window and measure the card's box against the viewport:
the card's centre coincides with the viewport's centre on both axes.

**Acceptance scenarios**

1. **Given** DEBUG is off and a browser navigation (`Accept: text/html`) that no
   view answers, **When** the error card renders at 1440×900, **Then** the
   card's centre is the viewport's centre (measured offset 0px on both axes),
   at the card's existing size.
2. **Given** the same page at 390×844, **When** it renders, **Then** the card is
   likewise centred on both axes (it already fills the width minus the 32px
   page padding, so this pins the phone case against regression).
3. **Given** a machine request for the same address, **When** it is answered,
   **Then** the JSON `{"detail": …}` answer is unchanged — this slice moves the
   HTML card only.
4. **Given** an error on the home page itself (request path `/`, e.g. a 500
   while serving `/`), **When** the card renders, **Then** no "Back to home"
   link appears — it would only reload the page already being viewed — and
   the card remains centred at its reduced height.

### Edge Cases

- **When** the viewport is shorter than the card plus page padding, **Then**
  the page still scrolls from the top as today (`min-height: 100vh` unchanged);
  centring applies whenever the viewport can hold the card.
- **When** the card is taller than wide screens' height allows at phone width,
  **Then** no new breakpoint or padding rule appears; the existing behaviour is
  inherited unchanged.
- **When** a CSRF refusal answers (Django's `403_csrf.html`, rendered without
  a request or path in its context), **Then** the home link keeps rendering as
  spec 294 shipped it, at every path including `/` — that template receives
  no path to decide by (FR-004's boundary).

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | The custom error card SHALL be centred in the viewport on both axes at desktop and phone widths, restoring the centred layout spec 294's UI/UX states ("a centred card on `--canvas`, flex-centred in the viewport"). | `routing/R4` (modified) |
| FR-002 | The fix SHALL live in the shared `.maintenance` rule in `static/styles/design/components.css`, so the maintenance notice and the settings sign-in screen — the other standalone pages with the same `body > main.maintenance` shape — gain the same horizontal centring. No card size, padding, title/lead copy or token change is in scope; the home link's conditional rendering is FR-004. | `routing/R4` (modified) |
| FR-003 | The shell's `body { display: flex }` rule and every non-standalone page SHALL be unchanged; status routing and the JSON error branch SHALL be unchanged. | `routing/R4` (modified) |
| FR-004 | When the errored request's path is `/` itself, the card SHALL NOT render the "Back to home" link (gate-1 revision, 2026-12-16); at every other path it renders as spec 294 shipped it. `errors._respond` passes `error_home=request.path != '/'` and the template renders the link unless that is explicitly `False` — undefined on the CSRF include, which therefore keeps the link (see Edge Cases). This supersedes routing/R4's folded wording "a link back to `/`" for the at-home case only. | `routing/R4` (modified) |

### Key Entities

- **`.maintenance` standalone shell** — the flex container that centres
  `.maintenance__card`; today it shrink-wraps to the card because `body` is a
  flex row (for the reading shell) and the `main` child defaults to
  `flex: 0 1 auto`. The fix gives it `flex: 1` so it spans the viewport width
  its `justify-content: center` already assumed.

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | Card centre offset from viewport centre is 0px on both axes at 1440×900 and 390×844 on the real served 404 page. | Playwright probe against the live DEBUG-off server (preview README) |
| SC-002 | Card box is unchanged by the fix (473.75×361.59px at 1440×900); only its position moves. | Same probe, before/after boxes |
| SC-003 | The settings sign-in screen (`/settings/`, same `.maintenance` shape) is horizontally centred after the fix, with its existing 88px bottom padding asymmetry (28px above centre) unchanged. | Same probe on `/settings/` |
| SC-004 | An error answered for path `/` renders no "Back to home" link; the same error at any other path renders it; the link-less card is still centred (dx/dy 0px) at its reduced height 473.75×293.59px (1440×900). | Handler-level check (`errors.server_error` at `/` vs `page_not_found` off-home) + centred probe of the link-less card markup |

## UI/UX

Live preview at `http://127.0.0.1:8767/no-such-page-300` (preview README for
the run command). Numbers measured in Chromium at the owner's review sizes,
before → after:

- **Layout / position**: card centre offset from viewport centre at 1440×900:
  dx −467.125px → 0px (card x 16px → 483.125px), dy 0px → 0px. At 390×844 dx/dy
  0px before and after. `main.maintenance` width at 1440×900: 505.75px
  (shrink-wrapped) → 1440px (full viewport width).
- **Size / spacing**: unchanged for the linked card — 473.75×361.59px at 1440×900, `max-width:
  34rem`, padding `48px 32px`, page padding `32px 16px` (spec 294 values).
  At-home variant (FR-004): no link, card 473.75×293.59px at 1440×900
  (358×319.09px at 390×844), still centred dx/dy 0px on both axes.
- **Colour / typography**: unchanged tokens and copy at every status.
- **States**: home link hover / focus-visible / active unchanged and reachable
  by hand on the live page (off-home paths); at `/` the link does not render.
- **Motion**: none added.
- **Responsive**: no breakpoint rules; the phone case (card = viewport minus
  32px) is pinned by SC-001.

## Assumptions

- The one-line preview edits (the `flex: 1` centring fix and, after the
  gate-1 revision below, the conditional home link) were applied in the slice
  worktree before this spec's revision was written, per the
  live-preview-first order for visible changes; they stay uncommitted until
  Fold. The before/after numbers above are those previews' measurements,
  frozen here for gate 1.
- Fixing the shared `.maintenance` class (FR-002) rather than the error
  template alone — the maintenance notice (spec 003) and settings sign-in
  (specs 298/299) carry the identical defect by the identical mechanism, and a
  template-only override would leave two of the three standalone pages
  off-centre. The sign-in screen's `padding-bottom: 88px` asymmetry is
  existing design and is not touched.
- Bump is `patch` (declared formally at Plan): a fix restoring routing/R4's
  stated centred card, no new behaviour.
- Zero `[NEEDS CLARIFICATION]` markers remain: the mechanism is measured
  (body flex row → shrink-wrapped main), and the only scope question — shared
  class vs error-template-only — is decided by FR-002 above and put to the
  owner at gate 1 rather than asked piecemeal.

## Clarifications

### Session 2026-12-16

- Q: Gate 1 presentation (shared-class scope) → A (owner, at the gate-1
  question): "when you are on the home page, just remove the back to home
  button. that button is useless there" — recorded as FR-004 (revision
  re-entering at Specify; gate 1 re-presented on the revised pack). The
  earlier assumption that the link renders at every status and path (routing/R4
  as folded by spec 294) is superseded for the at-home case only and kept
  here as the superseded wording.
- None further required — root cause verified by measurement before drafting;
  zero `[NEEDS CLARIFICATION]` markers remain.
