# Fold: Centre the custom error card on the page

**Spec**: `specs/301-error-page-centering/spec.md`
**Converged**: pass 1 (`converge.md`), 12/12 rows, zero gaps.

## Capabilities touched

| Capability | Operation | Requirement |
| --- | --- | --- |
| `routing` | modified | `R4` — complete replacement block: centred card at every width; way-home link omitted when the errored request is for `/` itself (CSRF refusal keeps it, template receives no path); scenarios gained the at-home case. Header: `last folded` 2026-12-16, `301-error-page-centering` prepended to `slices`. |

**Counts**: routing requirements 6 before → 6 after (R4 modified in place; no `R<n>` added, removed or renumbered — this fix restores R4's stated centred card, per the modified-block rule for regression fixes).

## Operations

- **Number retake (2026-12-16, before any commit)**: this slice was cut and drafted as spec 300 / ITEM-322 / bump target 1.48.2. While it was in flight, spec 300 (totp-qr-label, #758) merged to `origin/develop` claiming spec number 300, card ITEM-322 and VERSION 1.48.2. Retaken in place before the first commit: spec 300 → **301**, card ITEM-322 → **ITEM-323**, bump target 1.48.2 → **1.48.3** against the advanced `origin/develop` (VERSION 1.48.2). Branch renamed `fix/300-error-page-centering` → `fix/301-error-page-centering` with its worktree directory; every artifact reference updated in the same pass; `analysis.md` hashes refreshed (History, renumber entry). Anchor issue created under the final ID: #759 (verified from the creation URL).
- **Board verification**: `verify-board-card.py … ITEM-323 --refs` passes every card check (one file, key order, one In-progress row). Its single FAIL — Backlog priority/ID ordering (ITEM-184 above ITEM-156) — reproduces identically on `origin/develop`'s board and is pre-existing; not repaired in this slice.
- **Version/changelog**: not in the Fold commit. The declared `patch` bump (1.48.3) and its `[Unreleased]` line land in the pre-merge delivery commit that closes the card, per VER-04 / C-SDD-VER and this repo's practice; `release_version:` stays empty until release.
- **Not folded — accepted gaps**: none. The CSRF home-link boundary is folded behaviour (stated in R4), not a gap.
