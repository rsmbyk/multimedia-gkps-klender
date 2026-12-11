# Research: Discard Use template progress from the leave confirmation

**Spec**: `specs/274-discard-use-template-progress/spec.md`
**Unknowns remaining**: 0

## D001 — Discard reuses the existing `clearSaved()` seam

- **Decision**: the Discard handler calls `clearSaved()` in `static/web/generate.js` (the same
  removal the successful Create path uses), clears the in-memory `settled` map, hides the leave
  layer and closes through the existing `close()`.
- **Rationale**: `clearSaved()` already removes this template's record from both `localStorage`
  and the legacy `sessionStorage` key and repaints the Use template button's draft mark via
  `paintMark()` — keying, isolation and mark-clearing are one tested seam (spec 255).
- **Alternatives considered**: a fresh removal function — rejected, it would duplicate the key
  construction and could drift from Create's clearing; removing only `localStorage` — rejected,
  `clearSaved()` also sweeps the session-storage key spec 253 left behind.
- **Provenance**: research (code reads of `generate.js` `clearSaved`/`storageKey`/`paintMark`).

## D002 — Filled danger face, following spec 266 P2

- **Decision**: Discard carries `editor__danger editor__danger--confirm`, the filled final-
  confirmation danger face (`--danger` fill, `--danger-ink` text, `--danger-hover`/
  `--danger-press` states).
- **Rationale**: spec 266 P2 assigns the filled face to the final buttons of destructive
  confirmations and the outline face to triggers that merely open one; Discard is final — one
  press removes the record with no further question.
- **Alternatives considered**: outline `editor__danger` alone — the trigger face, too quiet for
  the destructive answer and inconsistent with the delete confirmations; a bespoke red class —
  rejected, tokens exist and `tests/test_design_tokens.py` guards their contrast.
- **Provenance**: research (spec 266 FR-016/FR-017, `generate.css` P2 block).

## D003 — DOM order Discard · Stay · Leave; no CSS reordering

- **Decision**: the button is first in markup inside `.editor__confirm-actions` (a right-aligned
  flex row, `gap: 8px`), so it paints immediately left of Stay with no `order` rule.
- **Rationale**: the row already packs right; DOM order is the order the eye and the tab path
  take. It also matches the older three-answer precedent (spec 006: keep / discard / save — the
  destructive answer is not last, the affirmative takes the final slot).
- **Alternatives considered**: placing Discard between Stay and Leave — rejected, the owner asked
  for left of the cancel button; `order` rules as in `.editor__actions` — unnecessary machinery
  here, and `.editor__confirm-actions` is not an `.editor__actions` row.
- **Provenance**: owner decision for placement; research for mechanism.

## D004 — Enter keeps activating Leave

- **Decision**: no change to `static/web/enter-primary.js`; its generate-leave branch still
  returns `[data-leave-accept]`, and Discard gets no primary or delete-confirmation attribute.
- **Rationale**: the owner clarified Enter stays Leave wherever focus sits; a stray Enter must
  not be the thing that destroys a draft.
- **Alternatives considered**: treating Discard as the destructive primary for Enter (the spec
  256 delete pattern) — rejected by the owner at Clarify.
- **Provenance**: owner decision at Clarify, 2026-12-11.

## D005 — Copy gains one sentence; the seven-day wording stays

- **Decision**: the paragraph becomes "Your progress is saved on this browser for seven days.
  Discard clears the saved progress. Reopen … to pick up where you left off."
- **Rationale**: the owner chose the spelled-out sentence; keeping the seven-day clauses keeps
  the spec 253/255 copy assertions true for the Leave path they describe.
- **Alternatives considered**: label-only (owner's rejected option) — the consequence would rest
  on the word Discard alone; rewriting the first sentence — would falsify the Leave path.
- **Provenance**: owner decision at Clarify, 2026-12-11.

## D006 — No server, endpoint or schema change

- **Decision**: `contracts/none.md`; the change is template markup plus one click branch in
  `generate.js`.
- **Rationale**: the record is browser-local (spec 255 D1); discarding is a local removal. The
  template is never a write target, so R67's byte-identical rule holds by construction.
- **Alternatives considered**: a server "clear draft" call — rejected, there is nothing
  server-side to clear.
- **Provenance**: research.

## D007 — Verification re-runs both progress modules and names any baseline failure

- **Decision**: Implement verifies through the two existing E2E modules plus the new Discard
  tests; if a failure also reproduces on unmodified `develop`, Converge names it as pre-existing
  rather than fixing it silently (SC-003).
- **Rationale**: an abandoned direct attempt's combined run reported 1 failure in 33 with its
  output truncated to the leave-card locator retries, so the failing test's name is unknown;
  only a named baseline comparison can classify it.
- **Alternatives considered**: trusting the new test alone — rejected, Stay/Leave regress silently
  exactly there.
- **Provenance**: research (abandoned attempt evidence); disposition set here, checked at Converge.

## Open

