# Constitution

This repository's standing principles for how it is built.

**Status**: ratified by the owner — 2026-12-18

**Scope.** This file says how we build — principles, quality bars, refusals and review standards. It never says what the product does. Product behaviour lives in `docs/spec/<capability>.md`; the binding rules live in `docs/PROCESS.md`, generated from the Vex process grammar with this repository's conventions in its `repo:` blocks. A line whose violation leaves the product working as specified is a principle; if violating it breaks the product, it is a requirement and belongs in the capability tree, not here.

**Precedence.** `docs/PROCESS.md` is generated and complete, so it is the authority on what a rule says. A disagreement between this file and it is a defect, not a licence: fix the constitution or the generator and record the amendment. A principle may not be reinterpreted away to satisfy a plan.

## Core principles

**1. Each document has one job.**
This file says how we build; the capability tree says what the product does; `docs/PROCESS.md` says the rules. A behaviour described here is a misplaced requirement, and a rule duplicated here is a second truth. *(SDD-01, ADR 0006)*

**2. The owner approves; the agent never grants itself an approval.**
Only the owner accepts gate 1, accepts gate 2, promotes a card to `Ready` and closes a card. An agent that moves a card to `Ready`, ticks a checklist or declares done has done an approval it is not entitled to do. A word authorises that stage and nothing beyond it. *(SDD-09, SDD-15, SDD-18, BRD-04, BRD-11)*

**3. Evidence beats assertion.**
A checkbox, a green suite or a clean-looking screen is not proof of a behaviour. Every task is re-assessed whatever it says; every requirement names a verification method and something a reader can inspect; a requirement may be untested but never unverifiable. A claim that cannot be checked is reported as a claim. *(SDD-13, SDD-17, SDD-22, TDD-08)*

**4. The record keeps what it retracts.**
Superseded, rejected and skipped items stay visible with their reason; nothing is rewritten into a cleaner history. A spec that changes says how; a card that did not ship says why, in the archive. *(SDD-08, SDD-23, BRD-08)*

**5. Reversible by default.**
No force-push on `main` or `develop`, no branch or worktree deletion, no retag of a released version, no edit to a released changelog section. Every operation that cannot be undone is declared before it happens, with its reason. *(GIT-07, GIT-08, GIT-10, VER-06, VER-08)*

**6. No names, no secrets.**
Repository artifacts — specs, plans, tasks, ADRs, changelogs, commit messages, issues, PR bodies — carry roles, not people's names, and never a credential, token or password. Credentials live outside the repository, in the environment or a mode-600 file. *(SDD-11; standing security rule)*

**7. The smallest honest thing.**
Build the smallest implementation the accepted spec needs. No dependency, abstraction, extension point or layer the slice does not use; a new dependency or pattern is the owner's decision, recorded, not an agent's convenience. Refactor only what the work exposes, and say so. *(TDD-05, SDD-26)*

## Quality bars

A plan is judged against these at gate 2.

- Every traceability row names a component and a verification method: `test` with a file and function, `inspection` with what to look for, `manual` with steps. No row is unverifiable. *(SDD-13)*
- Every visible change ships with a preview, and every UI/UX state is reachable by hand and measured as numbers. A screenshot, a static image and a recording are not a preview. *(SDD-06)*
- Every checklist item is reviewed and ticked by the owner at gate 2. An unticked item is a change request, not a task. *(SDD-15, SDD-18)*
- Every commit is green, and none exists before Fold. The suite runs before the commit, not after it. *(GIT-06, C-TDD-GIT, TDD-09)*
- Every behaviour change is folded into `docs/spec/` with a typed delta before the slice is reported; an undeclared behaviour change is CRITICAL. *(SDD-23)*

## Refusals

- No push — not the first push, not an update to an open PR — without the owner's word. *(GIT-07)*
- No commit before Fold, and no commit of a red tree. *(GIT-06, C-TDD-GIT)*
- No skipped, quarantined or rewritten failing test to make a change pass. *(TDD-07, TDD-09)*
- No retag, no released-changelog edit, no force-push on `main`/`develop`, no local branch or worktree deletion. *(VER-06, VER-08, GIT-08, GIT-10)*
- No person's name or credential in any repo artifact, commit message, issue or PR body. *(SDD-11)*
- No hand edit to a generated file, no spec change after gate 1, no second spec pack on one branch. *(ADR 0006, SDD-25, SDD-26)*

## How a plan uses this

The Constitution Check names each principle, `pass` or `justified`. A `justified` entry carries the rule it rests on and the simpler alternative rejected; the violation itself belongs in Complexity Tracking — why it is needed and what was rejected. An `analyze` finding against a principle is CRITICAL and reopens the cycle at the stage that owns it: never diluted, reinterpreted or silently ignored. A principle that must change is an amendment, not an analysis finding.

## Governance

- Ratified by the owner. Amendments are governed events: explicit rationale, owner approval, a backwards-compatibility assessment, and a dated entry below. No other route changes a principle.
- This file is not a slice. It creates no spec folder and no card; every stage that runs a plan reads it.
- **Version** 1.0.0 | **Ratified** 2026-12-18 | **Last Amended** —

## Amendments

| Date | Version | Change | Rationale |
| --- | --- | --- | --- |
| 2026-12-18 | 1.0.0 | Initial ratification | No constitution existed; plans recorded `n/a` against SDD-01. Ratified by the owner. |