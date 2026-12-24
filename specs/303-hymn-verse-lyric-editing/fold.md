# Fold: Edit hymn-book verse lyrics for the signed-in owner

**Spec**: `specs/303-hymn-verse-lyric-editing/spec.md`
**Converged**: pass 1 (`converge.md`), 14/14 rows, zero slice gaps.

## Capabilities touched

| Capability | Operation | Requirement |
| --- | --- | --- |
| `reading` | modified | `R40` — complete replacement block: the hymn page's "no verse control" rule gains the owner-session exception (pencil-only, lyric-only modal, `lyric` alone mutable), add/delete/reorder stay refused for everyone, and the songs API refuses every hymn-corpus write (verses, hymn songs, hymn books/`is_hymn_book`) for every caller; scenarios gained *the owner's hymn lyric edit*. |
| `reading` | modified | `R90` — one sentence: at ≤720px a hymn verse tap opens the lyric-only modal under a valid owner session (hold still never reorders); otherwise inert as before. |

Header: `last folded` 2026-12-16, `303-hymn-verse-lyric-editing` prepended to `slices`.

**Counts**: reading requirements unchanged in number (R40 and R90 modified
in place; no `R<n>` added, removed or renumbered). `app-settings/R5` is
not edited: its 403-writes-zero-rows limb already states this slice's API
refusal consequence (FR-007).

## Operations

- **Number retake (2026-12-16, before push)**: this slice was drafted as spec 302 / `ITEM-324`. While it was in flight, spec 302 (stale-page false positives, #763) merged to `origin/develop` claiming spec 302, `ITEM-324` and `VERSION` 1.49.1. Retaken in place before push: spec 302 → **303**, card `ITEM-324` → **`ITEM-325`**, branch `feat/302-hymn-verse-lyric-editing` → `feat/303-hymn-verse-lyric-editing`; every artifact reference updated in the same pass and `analysis.md` hashes refreshed (History, renumber entry). The declared `minor` bump now targets `1.50.0` from the advanced `origin/develop` (`VERSION` 1.49.1).
- **Board**: `ITEM-325` created at `speccing`, moved to `in-progress` at
  Fold with its row; `branch: feat/303-hymn-verse-lyric-editing` recorded
  at creation. Anchor issue: not yet created — per BRD-10 it is owed once
  the card is past `Speccing` and is reported in the closing report as
  backfill-pending (issue creation rides on the owner's go-ahead to
  deliver, same as the push).
- **Version/changelog**: not in the Fold commit. The declared `minor`
  bump (`1.49.0` → `1.50.0`) and its `[Unreleased]` line land in the
  pre-merge delivery commit that closes the card, per `VER-04` /
  `C-SDD-VER`; `release_version:` stays empty until release.
- **Not folded — accepted gaps**: none for this slice's behaviour. The
  two recorded baseline reds (analysis F1/F2) predate the slice and are
  not folded behaviour.
