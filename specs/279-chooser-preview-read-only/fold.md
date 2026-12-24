# Fold: a chooser text preview is read-only

**Date**: 2026-12-12 · **Slice**: `specs/279-chooser-preview-read-only` · **Card**: ITEM-303
**Spec**: spec 279 · **Capability**: `reading` (R36, spec 167)

## Capabilities touched

- `reading` — R36, a template creates a dated service in two steps: the text option preview and
  the ordinary single-screen read-only rule are folded into R36.
- The preview behaviour documented in spec 069/079 is unchanged in structure; the slice spec
  and its pack carry the detail.

## Operations

| Operation | File | Before | After |
| --- | --- | --- | --- |
| Modified paragraph | `docs/spec/reading.md` R36 | template creation text, no read-only preview rule | + the read-only option preview, ordinary multi-line editable, ordinary single-screen read-only, and save refusal; dated modification note |
| Added scenarios | `docs/spec/reading.md` R36 | 6 scenarios | 8 scenarios (a text option preview is view-only; an ordinary single-screen entry preview is read-only) |
| Slices list | `docs/spec/reading.md` header | 278 … 135 | 279 prepended; `last folded` remains 2026-12-12 |
| Version | `VERSION` | 1.41.2 | 1.41.3 |
| Changelog | `CHANGELOG.md` Unreleased/Changed | 4 Changed bullets | 5 (the read-only preview line) |
| Preview README | `specs/279-chooser-preview-read-only/preview/README.md` | 4 read-only states listed, `item.option_of` source | 5 read-only states (Doa Dua `[1,3]`), view-supplied flag, Doa Dua measured |
| Pack | `specs/279-chooser-preview-read-only/converge.md`, `tasks.md` | no Converge record; T009 stale FR-013/FR-015 | `converge.md` pass 1 with accepted gap F5; T009 corrected to R36 and card/board stay until the PR |

No removals. No old-dated sections. Every new/changed record carries `spec 279 / ITEM-303`.

## Counts

- R36 paragraphs: 1 modified (no new paragraphs).
- R36 scenarios: 6 → 8.
- `reading.md` slices list: +1 (`279-chooser-preview-read-only`).
- `VERSION`: 1.41.2 → 1.41.3 (patch).
- `CHANGELOG.md`: +1 line under Unreleased/Changed.
- `fold.md` / `converge.md`: 2 new records.

## Accepted gaps / not folded

- F5 — the slice spec's Key Entities still describes the page-level option source as
  `preview_readonly=item.option_of`; the implementation supplies the flag from the view. The
  behavior and traceability rows are correct. Accepted documentation gap; not folded; no code
  change. The Fold folds the behavior, not the stale description.

## Delivery

- VERSION 1.41.3 and the CHANGELOG line are in the working tree. The card (`ITEM-303`) is
  prepared (`bump: patch`, summary/notes) but not moved; the board row is prepared but not
  moved. The PR number does not exist yet, so `In review`/`Done` and `closed_reason` wait for
  the PR. `release_version` stays empty until release.
- Nothing is pushed; the owner approves the push when ready.

## Post-fold defect (2026-12-12)

- D1 | contradicts | The read-only gap still drew its hover marker/label after the Fold; the
  Folded test asserted `editableGaps == 0` but did not hover. The owner's review saw the prompt.
  | Suppressed the gap hover affordance in a read-only split (`border-top: 0; background: none;
  cursor: default`) and added the e2e hover assertion; `base.html` bumps the CSS to `?v=6`. The
  owner's second review saw the red hover line on a set read-only break with no click effect, so
  the gap is now also non-interactive: the template gives read-only gaps `pointer-events: none`
  and the CSS does the same, so the hover never fires; the test asserts the real gap's
  `pointer-events` is `none` and the forced CSS hover is clean; `base.html` bumps to `?v=7`. |
  The read-only preview still answered the pointer as if a break could be added/removed. |
  Fixed; 6/6 targeted. VERSION stays 1.41.3 (same slice, unreleased); no spec/capability
  change; F5 remains the only accepted gap.