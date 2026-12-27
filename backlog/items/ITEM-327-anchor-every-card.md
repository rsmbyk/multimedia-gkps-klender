---
id: ITEM-327
status: done
title: 'Anchor every card, tie PRs to it, and close on merge'
type: chore
priority: P2
effort: S
created: 2026-12-16
updated: 2026-12-16
spec:
branch: chore/anchor-all
pr: 965
issue: 768
closed_at: 2026-12-16
closed_reason: merged into develop (PR #965)
bump: none
release_version: 1.52.0
---

# ITEM-327: Anchor every card, tie PRs to it, and close on merge

## Summary

Give every board card a GitHub anchor issue, including the history that predates the anchor rule; require every PR to reference its anchor issues and cards in both directions; and close the anchor when the PR merges. This card carries all three rules from the owner's 2026-12-16 request: backfill, PR references, and closure on merge.

## Notes

- Scope: all 329 card files in `backlog/items/` on the slice worktree, including Backlog, Done, superseded and duplicate-ID files.
- Rule #1 is in the vexbook grammar at vintage 2026-12-16; ADR 0005 carries the amendments for all three rules.
- Rule #2: the PR template has a `## Refs` section with `Issues:` and `Cards:`; `scripts/check_pr_anchors.py` and `.github/workflows/pr-anchor.yml` enforce both directions and reject `Closes`/`Fixes`/`Resolves`.
- Rule #3: `scripts/close_anchor_issues.py` and `.github/workflows/close-anchor-issues.yml` close each referenced `board:item` issue when a PR merges to `develop` or `main`. PRs still say `Refs`; the workflow does the closing.
- Existing issues stay canonical. Cards with an issue but no `board:item` label get the label. Cards whose issue title drifted get the title/body normalized to the current card. Cards with no issue get one.
- The backfill is a chore, not a slice: no spec, no bump, no code.

## Acceptance sketch

- Every card file has a non-empty `issue:` that resolves to a GitHub issue labelled `board:item` and titled `ITEM-XXX — <title>` for its card ID.
- The backfill created 196 issues, corrected 18 drifted titles and 18 stale bodies, and added the missing label to 8 issues.
- The PR check passes for a valid two-way reference and fails for a missing card, an unlisted anchor, an unlabeled issue, or a closing keyword.
- The close workflow closes referenced anchors on merge to `develop` or `main`; the historical backfill closed 305 anchors (304 done cards with merged PRs plus the orphan #525) and left 25 open for the 25 nondone cards.
- `docs/PROCESS.md` is generated from the grammar at vintage 2026-12-16.
- The closing report states how many cards were backfilled, relabeled, retitled, and closed.

## Links

- Spec: —
- Related items: —