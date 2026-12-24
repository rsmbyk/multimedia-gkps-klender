# ADR 0005: Anchor board cards on GitHub Issues

## Status

Accepted

## Context

The board lives in the repository and nothing on GitHub points at it. A pull request cites a
spec and a card, but neither the card nor the spec can be followed from the pull request, and a
card cannot be followed to the work that served it without searching. The process grammar's
board part answers this with a **tracker mirror** that is an anchor, not a sync target: one
issue per card, carrying a stable number the pull request references.

## Decision

- **One GitHub issue per card, and no card at all without one.** The issue is created when
  the card enters `Ready` — the point at which the work is authorised and a pull request can
  exist — and is backfilled by the agent when it works with a card in any state that has no
  `issue:`, and again in a Fold sweep over the whole board that covers history predating the rule.
- **The issue holds a number, a title carrying `ITEM-XXX`, and one line pointing at the card.**
  No status, no priority, no assignee, no spec or branch field: each of those would be a second
  place to be wrong.
- **`Refs #NNN` in the pull request, never `Closes`.** Under Git Flow `Closes` fires on a merge
  to the default branch, which would close the anchor at release rather than at `Done`. `Done`
  stays the board's word.
- **The card stores the number** in its `issue:` field, written in the same commit that moves
  the card, so the link survives renames on either side.
- **`board:item` is the only label**, so the issue list can be filtered to anchors.
- **The in-repo board remains the only source of truth.** Nothing is ever read back from the
  issue, and a closed or drifted issue breaks nothing.
- **No deviation from the grammar**: this adopts the board part's mirror as written. The only
  repo-specific choice is the starting point in the consequences below.

## Consequences

- The issue list is not a board; nobody can work from GitHub alone.
- Anchors begin with ITEM-128, created alongside the wiring itself on the owner's word. The
  2026-10-25 and 2026-12-16 amendments widen the backfill; the Fold sweep covers every card,
  including history that predates the rule.
- Pull request bodies carry a real `Refs #NNN` instead of the template's placeholder.
- An issue that arrives from outside is a report, not an anchor: it becomes a card through the
  board first, and only then gets mirrored.

## Amendment — 2026-10-25

The decision above read, until this date:

> **One GitHub issue per card**, created when the card enters `Ready` — the point at which the
> work is authorised and a pull request can exist.

That wording made the **transition** the trigger, and a card can reach `Ready` or beyond without it:
`ITEM-132` was written at Fold, entered the board as `In progress`, and so never had an issue — the
first card to expose the gap. The grammar's rule (BRD-10) was widened on the owner's instruction:
every card past `Speccing` carries one anchor, the agent creates it whenever it works with a card
that lacks one, and the rule itself — not the owner's `Ready` act — is the authorisation. Nothing
else moved: still one issue per card, still `board:item` only, still `Refs` never `Closes`, still
nothing read back from the issue.

## Amendment — 2026-12-16

The decision above read, until this date:

> **One GitHub issue per card, and no card past `Speccing` without one.**
> Cards that predate the rule keep an empty `issue:` until an agent works with one: the widening
> below backfills per card, never as a sweep of the board's history.

That wording left **coverage** open: a card in `Backlog`, or one written after the work, could stay
unanchored, and the pre-rule history was explicitly not swept. The owner's instruction widens
BRD-10 to every card in every state and adds a Fold sweep over the whole board, so the history
that predates the rule is covered once. What did not change: one issue per card, still
`board:item` only, still `Refs` never `Closes`, still the number in `issue:`, still nothing read
back from the issue. The 2026-10-25 entry stands as the earlier widening; this one supersedes its
scope, not its trigger.

## Amendment — 2026-12-16: PR references and closure

The owner's three rules are now settled. The first is the 2026-12-16 entry above; this one adds
the other two and the historical closure.

**Rule #2 — every PR references its issues and cards.** The PR template has a `## Refs` section:

    - Issues: #412
    - Cards: ITEM-301

`scripts/check_pr_anchors.py` and `.github/workflows/pr-anchor.yml` enforce it on every PR. The
check fails when a card's anchor is missing, when a listed anchor is not a `board:item` issue, when
an anchor belongs to a card not listed, when a card's anchor is not listed, or when the body uses
`Closes`/`Fixes`/`Resolves` instead of `Refs`. The link is both ways: the PR must reference every
anchor of its cards, and every anchor it references must be an anchor of a listed card.

**Rule #3 — anchors close when the PR merges.** `scripts/close_anchor_issues.py` and
`.github/workflows/close-anchor-issues.yml` close each referenced `board:item` issue when a PR is
merged to `develop` or `main`. The PR still says `Refs`, never `Closes`; the workflow does the
closing, so the PR text keeps the repo's convention and the closure is still tied to the merge.

The repo's PRs target `develop`; `main` is the release branch. A `main`-only trigger would never
fire for a normal PR, so the workflow accepts `develop` or `main`. That is the one place this
implements the owner's "merged to main" more broadly than the words; it is the branch where PRs
actually land.

**Historical backfill.** 329 cards, 196 new anchors, 18 drifted titles corrected, 18 stale bodies
corrected, 8 missing labels added, and 305 anchors closed: 304 done cards whose PR is merged, plus
orphan #525 (ITEM-206 has no card file). The 25 anchors left open belong to the 25 nondone cards —
21 backlog, 3 superseded, 1 in progress. No done card has an open anchor, and no nondone card has a
closed one.

What did not change: one issue per card, still `board:item` only, still the number in `issue:`,
still nothing read back, and the card remains the authority. The 2026-12-16 all-cards entry stands;
this amendment adds PR references and closure, it does not widen the anchor scope again.
