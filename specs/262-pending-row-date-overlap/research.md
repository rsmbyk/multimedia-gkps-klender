# Research: Hide pending sidebar controls

**Spec**: `specs/262-pending-row-date-overlap/spec.md`
**Unknowns remaining**: 0

## D001 — Where the pending reveal is decided

- **Decision**: one CSS declaration in the spec 243 pending block of `static/styles/design/components.css`
  (the selector list on `li.gkps-pending-row`), changing the control opacity from `.45` to `0`.
- **Rationale**: `setRowControls()` in `static/web/reading.js` already adds the class and disables the
  controls with `disabled`, `aria-disabled` and `tabindex=-1`. Only the visual reveal is wrong; the
  lock logic and the disabled semantics are correct and measured.
- **Alternatives considered**: changing `PENDING_CONTROLS` in JS (would change the lock, not the
  look), removing `gkps-pending-row` entirely (would drop the lock), hiding the date marks instead
  (rejected by the owner in this session).
- **Provenance**: research — live measurements on the unmodified app and the worktree.

## D002 — Selector scope

- **Decision**: keep the existing generic `li.gkps-pending-row …` selector; do not add per-panel rules.
- **Rationale**: `setRowControls()` applies the class to the `li` closest to the clicked source, in
  `#panelBody` and in `#chList`; one rule therefore covers services, templates, songbooks, songs and
  second-level rows. Verified by reading the JS and by clicking rows in both lists.
- **Alternatives considered**: scoping to `#panelBody` only (would leave the second-level sidebar
  inconsistent with the owner's instruction); duplicating the rule per section (same effect, more drift).
- **Provenance**: research — `static/web/reading.js` lines 1733–1747 and live checks on `/songs/book/32/`.

## D003 — What stays unchanged

- **Decision**: keep the row's `opacity: 0.58` dim, the rail icon's `.45` dim, the section bars, the
  stage placeholder, the status announcement and the rest/hover/focus reveal rules.
- **Rationale**: spec 243 / `reading/R61` owns those and the owner accepted them; this slice only
  changes what the row's controls do while locked. A design-only change, already presented at gate 1.
- **Alternatives considered**: removing the row dim (would hide the lock), dimming the row's marks
  (not requested).
- **Provenance**: research — `docs/spec/reading.md` R61 and the accepted spec 243.

## D004 — The second-level drag grip

- **Decision**: leave `.toc__grip` as it is; it is not in `PENDING_CONTROLS`, it is not disabled by
  the lock, and it sits in a reserved 30px seat, so it never covers row content.
- **Rationale**: the owner's Clarify question on this point timed out; the recommendation is recorded
  as an assumption in the accepted spec. Research confirms there is no overlap to fix.
- **Alternatives considered**: hiding it too (a behaviour change outside the accepted scope).
- **Provenance**: `owner decision; research inconclusive` — the question was skipped, the recorded
  assumption stands.

## D005 — Verification method

- **Decision**: one Playwright E2E module with a held fetch, exercising a service row, a songbook row
  and a song row; the full browser suite stays deferred to the push step.
- **Rationale**: the acceptance is computed style under a live fetch state, which a unit test cannot
  produce; the owner's standing preference defers heavy suites until push.
- **Alternatives considered**: only a static CSS assertion (would not prove the state is reachable),
  running the full E2E suite now (against the owner's preference).
- **Provenance**: research — repo E2E convention and the standing verification preference.

## D006 — Version level

- **Decision**: `patch`.
- **Rationale**: a visual correction to existing behaviour, no schema, route or API change; the repo
  bumps `VERSION` once per slice.
- **Alternatives considered**: `none` (a behaviour fix is a release), `minor` (no new capability).
- **Provenance**: research — semver per slice, declared at Plan; re-check `VERSION` before stamping.

## D007 — No second implementation surface

- **Decision**: no template, JS, Python, schema or dependency change.
- **Rationale**: the controls and row content already exist in the DOM; the accepted behavior is a
  different computed value on the same elements.
- **Alternatives considered**: adding a new class from JS (duplicates state already carried).
- **Provenance**: research — DOM and CSS inspection in the live preview.

## Open

None.
