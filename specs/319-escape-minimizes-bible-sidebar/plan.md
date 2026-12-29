# Implementation Plan: Escape minimizes the Bible book sidebar

**Spec**: `specs/319-escape-minimizes-bible-sidebar/spec.md` — **Accepted** at gate 1,
2026-12-28 (owner).
**Branch**: `fix/319-escape-minimizes-bible-sidebar`
**Bump**: `patch` — a behaviour fix: Escape on the Alkitab first list minimizes it instead
of closing it. `VERSION` and the changelog line land in the pre-merge delivery commit
(C-SDD-VER).
**Preview**: `specs/319-escape-minimizes-bible-sidebar/preview/index.html` (static
keyboard specimen, gate 1 accepted, 9/9 probe checks).

## Technical Context

| Field | Value |
| --- | --- |
| Language / version | vanilla JS (ES5-style, existing `reading.js` conventions) in `static/web/reading.js`; no build step |
| Primary dependencies | none added; no new package |
| Storage | none; no migration, no model change |
| Testing | Playwright (Python) E2E through Django `StaticLiveServerTestCase`, in `tests/e2e/test_drawer_shell.py` and `tests/e2e/test_reading.py`; the static preview for inspection |
| Target platform | reading shell, above 1272px (columns); below 1272px unchanged |
| Project type | server-rendered templates + vanilla JS + CSS |
| Performance goals | none; one `keydown` listener, no layout work beyond the existing close functions |
| Constraints | R14's whole-stack rule stays below 1272px; an open `<dialog>` still owns Escape; the contents list stays open when the first list changes state (owner decision); no visual change; the from-`mini` answer is close (Clarify skipped, recorded) |
| Scale / scope | one branch in the document Escape handler, four E2E cases (three new + one book-index edge), one updated existing search-rail case, one preview specimen; no CSS/template/endpoint changes |

## Constitution Check

The repository's `CONSTITUTION.md` was ratified 2026-12-18; each principle is checked, not
waived.

| Principle | Result | Note |
| --- | --- | --- |
| 1. Each document has one job | pass | The spec states the behaviour, the plan the work, the tests the evidence, the capability tree the durable requirement; the plan does not duplicate the spec's scenarios. |
| 2. The owner approves; the agent never grants itself an approval | pass | Gate 1 was accepted by the owner. The card stays in `Backlog` until the owner promotes it; the checklist is generated unticked; no commit exists before Fold; the push awaits the owner's word. |
| 3. Evidence beats assertion | pass | Every traceability row names a component and a method; the preview probe is 9/9; the base behaviour was measured; the new tests are red-first. |
| 4. The record keeps what it retracts | pass | The skipped Clarify is recorded with its recommendation; the earlier draft (spec 318 / ITEM-349) is noted in the card as set aside, not silently rewritten; the Fold will record the R20 modification. |
| 5. Reversible by default | pass | No force-push, branch/worktree deletion or retag; the worktree/branch remain; the bump is applied pre-merge only; the push awaits the owner. |
| 6. No names, no secrets | pass | Roles only in every artifact; no credentials; the anchor issue #1021 is a pointer. |
| 7. The smallest honest thing | pass | One handler branch, four E2E cases, one updated expectation, one preview; no new dependency, abstraction or layer; the filter handlers already exist and are not changed. |

Quality bars and refusals:

| Bar / refusal | Result | Note |
| --- | --- | --- |
| Every traceability row names a component and a verification method | pass | 12 rows below, each `test` with file/function or `inspection` with what to look for |
| Every visible change ships with a preview; every state reachable by hand and measured | pass | The static preview and its 9/9 probe; the state table in its README; no visual change |
| Every checklist item reviewed and ticked by the owner at gate 2 | pending — gate 2 | The checklist is generated after this plan, unticked, and ticked only by the owner |
| Every commit green, none before Fold | pass | No commits exist; the Fold commit comes only after the suite is green |
| Every behaviour change folded into `docs/spec/` with a typed delta before reported | pending — Fold | The Fold stage modifies `reading/R20` with a typed `modified` block |
| No push without the owner's word | pass | Nothing is pushed |
| No commit before Fold, no red commit | pass | No commits exist |
| No skipped/quarantined/rewritten failing test | pass with note | The search-rail expectation changes with the accepted ladder (first Escape `mini`, second `closed`); the delta is reported in analysis, not used to hide a failure. The new tests are red-first. |
| No retag, released-changelog edit, force-push, branch/worktree deletion | pass | None |
| No names/credentials in any artifact | pass | None |
| No hand edit to a generated file, no spec change after gate 1, no second spec pack on one branch | pass | The spec is Accepted and unchanged since; one spec 319 on one branch; the abandoned spec 318 is on a separate branch and not part of this one |

## Phase 0 — Research

See `research.md` (D001–D004). **Unknowns remaining: 0.**

## Phase 1 — Design

- `data-model.md` — the shell's DOM state (`data-nav`, `data-ch`, `data-section`, the
  preview's `data-narrow` stand-in), the focus authority, the filter and dialog guards; no
  schema change.
- `contracts/README.md` — `none`: no external interface changes.
- `quickstart.md` — dev server, the preview probe, the targeted E2E commands, `manage.py
  check` and the migration check; the new test names are marked not-yet-runnable before
  Implement, with the reason.

## Traceability

| Requirement | Component / file | Verified by | Notes |
| --- | --- | --- | --- |
| US1/AC1 (Alkitab open + book row → mini, chapter stays, focus rail) | `static/web/reading.js` document Escape `panel` branch; `#panel`/`#chapters` | `test` → `test_escape_minimizes_the_bible_book_sidebar` (`tests/e2e/test_drawer_shell.py`) | red on base (`closed`), green after the branch |
| US1/AC2 (Alkitab mini + mini row → closed, chapter stays, focus rail) | same branch (`nav === 'mini'` → `closePanel()`) | `test` → `test_escape_closes_a_minimized_bible_sidebar` | ladder |
| US1/AC3 (book-index page: chapter list open, Escape minimizes) | same branch; the book index page | `test` → `test_escape_minimizes_the_bible_book_index` | a page that opens contents behaves like a chapter page |
| US1/AC4 (empty filter → mini; filter with text clears and closes nothing) | filter keydown handlers + document branch | `test` → `test_escape_with_an_empty_bible_filter_minimizes` and `test_escape_with_a_filter_clears_it_first` | text path existing; empty path new |
| US2/AC5 (Kidung/Tata Ibadah open → closed, contents stays) | same branch (else `closePanel()`) | `test` → `test_escape_closes_the_first_list_and_leaves_contents_open` | those sections have no mini |
| US2/AC6 (contents row → only contents closes) | `sidebar === 'chapters'` branch, unchanged | `test` → `test_escape_closes_only_the_focused_sidebar` | separate sidebar |
| US2/AC7 (stage/body/rail → nothing) | `focusedSidebar()` returns null | `test` → `test_escape_does_nothing_when_focus_is_in_the_stage` | `#read` focused |
| US2/AC8 (open dialog owns Escape) | `dialog[open]` guard first | `test` → `test_escape_inside_the_modal_does_not_also_close_the_sidebar` | guard preserved |
| US2/AC9 (≤1272px whole stack) | `mqOverlay` branch, unchanged | `test` → `test_escape_closes_the_stack` | R14 |
| Search-rail consequence: first Escape `mini`, second `closed` | the same branch; `#railSearch`/search rail | `test` → `test_search_icon_exclusive_to_closed_sidebars` (`tests/e2e/test_reading.py`, updated expectation) | the first Escape no longer closes; the second does |
| Preview states / no visual change | `preview/index.html`, `preview/probe.py`, the repo tokens/class names | `inspection` — the preview probe's 9/9 checks; the no-visual-change CSS/tokens | the mini state is the existing one |

**Verification split**: 11 test · 1 inspection · 0 manual

## Plan exit gate (SDD-14)

| Check | Result |
| --- | --- |
| Requirement coverage — every FR/SC/story scenario traced | pass — 12 rows above; FR-001…008, SC-001…006 and the US scenarios |
| Entity coverage — shell state and focus authority named | pass — `data-model.md` |
| Interface coverage — none declared with reason | pass — `contracts/README.md` (`none`) |
| Decision provenance — every D has rationale, alternatives, provenance | pass — `research.md` D001–D004 |
| Constitution conformance — no violations | pass — the table above; no principle is reinterpreted |
| Zero unknowns | pass — `research.md` ends at 0 |
| Verification declared — every row has a method and runnable path | pass — split 11/1/0; `quickstart.md`; the new test names are not-yet-runnable before Implement, with the reason |
| Quickstart runnability | pass — the preview probe and the existing E2E/check/migration commands run; the new test commands are marked not-yet-runnable before Implement |

## Complexity Tracking

| Violation | Why needed | Simpler alternative rejected because |
| --- | --- | --- |
| | | |

No violations.

## Project Structure

### Documentation

```
specs/319-escape-minimizes-bible-sidebar/
  spec.md plan.md research.md data-model.md quickstart.md
  contracts/README.md
  preview/README.md index.html preview.css preview.js probe.py
  checklists/requirements.md          (next stage, owner-ticked at gate 2)
  tasks.md analysis.md converge.md fold.md        (later stages)
```

### Source

```
static/web/reading.js                    # document Escape panel branch: Alkitab open -> mini, mini -> closed
tests/e2e/test_drawer_shell.py            # three new cases + book-index edge; existing cases stay
tests/e2e/test_reading.py                 # search-rail expectation updated to mini -> closed
specs/319-escape-minimizes-bible-sidebar/  # this pack
backlog/board.md, backlog/items/ITEM-350-*  # card moves with the slice (owner promotes to Ready)
docs/spec/reading.md                       # R20 modified at Fold (typed delta)
VERSION, CHANGELOG.md                      # patch bump + line at delivery (pre-merge)
```

### Structure Decision

The rule belongs in the one document-level Escape handler that already owns "Escape closes
the shell": it is the only place that sees the key before any list's own handler. The
`panel` branch checks `activeSection === 'alkitab' && nav === 'open'` and minimizes;
otherwise it closes. The filter handlers are not changed — their text branch already clears
and stops, and their empty branch already delegates to the document handler. A
focus-tracking variable was rejected because every re-render and focus restore would have
to maintain it; `document.activeElement` is the authority the keyboard navigation uses.