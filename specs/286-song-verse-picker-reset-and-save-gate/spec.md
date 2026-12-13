# Feature Specification: a same-song re-pick keeps the verses, and Save follows the ticked set

**Slice**: `specs/286-song-verse-picker-reset-and-save-gate`
**Branch**: `fix/286-song-verse-picker-reset-and-save-gate`
**Created**: 2026-12-13
**Status**: Accepted — preview built; converged; folded; delivery commit pending
**Input**: the owner's two reports — (1) changing a song in the song dropdown picker resets the
verse checklist to verse 1 when the chosen song is the one already selected; (2) in the New song
modal, picking a song auto-ticks verse 1 but the form still treats the entry as invalid and Save
stays disabled, and the operator has to pick another verse or remove and re-add verse 1 to enable
it; editing a song does not show either fault.
**Demand**: `ITEM-308` (new card)
**Capability**: modifies `reading/R30`; `reading/R43` is unchanged (IDs and numbers, the summary
form and the stored list all stay as they are).
**Preview**: `specs/286-song-verse-picker-reset-and-save-gate/preview/index.html`

## What the product does today

The song picker's `choose` handler always calls the verse endpoint for the chosen song and
re-renders the checklist with only the first verse ticked. A re-pick of the song already selected
therefore throws away the ticks the operator made; the summary drops back to `Bait 1`. The same
render does not re-run the form's required-field gate, so a New song entry that has just received
its auto-ticked verse 1 can still show Save disabled until the operator ticks another verse or
clears and re-adds verse 1. An Edit entry does not show the fault because its checkboxes arrive
server-rendered and the gate runs when the form is wired; a re-pick there also resets to verse 1
because the same `choose` path is used.

The two faults share one cause: a programmatic render of the verse checkboxes must carry the
selection the operator had (or the fresh first verse for a genuinely new song) and must look like
a change to the form, not just replace the DOM.

## User Scenarios & Testing

### US1 — Re-picking the selected song keeps the ticked verses (P1)

**Why this priority**: the operator's selection is the content of the entry. A re-pick that looks
like a harmless reselect discards it, and the loss is silent except for the summary dropping to
`Bait 1`.

**Independent Test**: from the app's home URL, open a service, choose Add Song, pick a multi-verse
song, tick verses 1, 2 and 4, then choose that same song again through the picker. The tiles 1, 2
and 4 remain ticked, the summary reads `Bait 1–2, 4`, and the hidden song input is unchanged. The
same check on an Edit entry whose saved verses are 1, 3 and 5 keeps 1, 3 and 5 after a re-pick.

**Acceptance scenarios**

1. **Given** a New song entry with a multi-verse song picked and verses 1, 2 and 4 ticked
   **When** the operator picks that same song again **Then** 1, 2 and 4 remain ticked and the
   summary reads `Bait 1–2, 4`.
2. **Given** an Edit entry with saved verses 1, 3 and 5 **When** the operator picks that same song
   again **Then** 1, 3 and 5 remain ticked and the summary reads `Bait 1, 3, 5`.
3. **Given** a same-song re-pick whose verse list no longer carries one of the ticked IDs
   **When** the new list arrives **Then** the missing ID is dropped and the remaining ticked IDs
   stay ticked; if none remain, the section reads `No verses: keep at least one` and Save is
   disabled.
4. **Given** the operator cleared every verse of a song and then re-picks that same song
   **When** the new list arrives **Then** the kept set is empty, no verse is ticked, and Save stays
   disabled. An empty kept set is not replaced by verse 1.

### US2 — Picking a song in a New entry enables Save through the auto-ticked verse 1 (P1)

**Why this priority**: the picker already satisfies the form's one-verse requirement the moment it
ticks verse 1. A disabled Save that only a second tick can clear makes the operator do work the
form has already accepted and looks like a bug in the Save gate.

**Independent Test**: from the app's home URL, open a service, choose Add Song, pick a multi-verse
song and wait for the verse list. Save is enabled immediately, with verse 1 ticked and no second
action. Clearing every verse disables Save; ticking any one verse enables it again.

**Acceptance scenarios**

1. **Given** a New song entry with no song picked **When** a song with verses is picked
   **Then** verse 1 is ticked and Save is enabled without a second action.
2. **Given** that entry **When** every verse is cleared **Then** Save is disabled and the summary
   reads `No verses: keep at least one`.
3. **Given** the cleared entry **When** any verse is ticked **Then** Save is enabled.
4. **Given** an Edit entry with saved verses **When** it opens **Then** the saved verses are
   ticked and Save is enabled; re-picking a different song starts at verse 1 and keeps that
   fresh tick, not the saved set.

### Edge Cases

- **When** the verse request fails after a re-pick **Then** the existing failure notice is shown and
  the checklist keeps the state it had; the kept set is not applied from a failed response.
- **When** the same song is re-picked and the server returns a different verse list (verses added
  or removed) **Then** the kept IDs are filtered to the returned list; the new verses are not
  auto-ticked; an empty result leaves the section empty with the keep-at-least-one summary.
- **When** the operator picks a different song **Then** the fresh pick starts at verse 1 only,
  never at the previous song's selection.
- **When** the form is re-rendered server-side after a refusal **Then** the server-rendered verse
  IDs and numbers are unchanged, and the gate follows the ticked server state as today.

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-286-01 | A re-pick of the song already selected SHALL keep the ticked verse IDs, after dropping any ID the returned verse list does not carry. An empty kept set SHALL stay empty. | `reading/R30` (modified) |
| FR-286-02 | A pick of a different song, including the first pick of a New entry, SHALL start at the first verse only. | `reading/R30` (modified) |
| FR-286-03 | After any programmatic render of the verse checklist — a fresh pick, a same-song re-pick or a filtered re-pick — the form's required-field gate SHALL re-evaluate, so Save is enabled exactly when at least one verse is ticked and the song has verses. | `reading/R30` (modified) |
| FR-286-04 | The verse checkboxes SHALL remain the form's verse carriers: their values stay verse IDs, the summary stays numbers, and the saved payload stays a list of IDs. | `reading/R43` (unchanged) |
| FR-286-05 | The Edit path SHALL keep its saved verse IDs on open and on a same-song re-pick; a different-song pick still starts at verse 1. | `reading/R30` (modified) |
| FR-286-06 | No endpoint, model, template, CSS or request-payload change is required; the fix is in the picker's render and gate-rerun logic. | — |

### Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-286-01 | A same-song re-pick preserves the operator's ticked set | New entry: pick, tick 1/2/4, re-pick, assert checked `[1, 2, 4]` and summary `Bait 1–2, 4`. Edit: saved 1/3/5, re-pick, assert `[1, 3, 5]`. |
| SC-286-02 | Save is enabled by the auto-ticked verse 1 with no second action | New entry, pick a multi-verse song, assert Save enabled and one tick. |
| SC-286-03 | An empty checklist still disables Save | Clear all, assert Save disabled and the keep-at-least-one summary; tick one, assert enabled. |
| SC-286-04 | A different song still starts at verse 1 | Pick song A, tick several, pick song B, assert only verse 1 ticked. |
| SC-286-05 | Missing kept IDs are dropped, and empty stays empty | Same-song re-pick after removing a verse from the song's list (or a simulated returned list) asserts the remaining ticks and no resurrection of verse 1 when the kept set was empty. |

## UI/UX

- **Unchanged visual design**: the tiles, the summary line, the helper/All–Clear row, the 200 ms
  reveal and the muted one-verse state keep their current geometry, type and motion.
- **States the operator sees**:
  - fresh/different pick: `Bait 1`, one tick, Save enabled;
  - same-song re-pick: the previously ticked numbers, e.g. `Bait 1–2, 4`, the same ticks, Save
    enabled if the set is non-empty;
  - cleared: `No verses: keep at least one`, no ticks, Save disabled;
  - verse-less song: `This song has no verses`, no ticks, Save disabled with the named refusal;
  - Edit: the saved numbers, e.g. `Bait 1, 3, 5`, those ticks, Save enabled.
- **Save affordance**: the button's disabled state follows the ticked set immediately after the
  picker's render, with no second operator action and no flash of an enabled then disabled button
  once the verse response lands.
- **Motion**: none added; the existing reveal and the summary's settlement are unchanged.
- **Themes**: dark and light, as the existing picker; no new colours.

## Assumptions

- The song already selected is identified by the hidden `#id_song` value, not by title or number.
- The kept IDs are the checkbox values (strings) and the verse list's IDs may be numbers; the
  comparison normalizes both to strings. This was a live defect in the first implementation and is
  pinned by the re-pick test.
- A new entry starts with the Verses section hidden until a song is picked; the "empty" state in
  FR-286-01/03 is the cleared checklist of a picked song, not the no-song state.
- An empty kept set after a same-song re-pick stays empty rather than falling back to verse 1; the
  owner confirmed this twice.
- Missing verse IDs are dropped, not resurrected; if none remain the section is empty.
- The verse endpoint keeps returning `{id, number}` pairs and the form keeps submitting IDs.
- No backend change, migration, new endpoint, new template or CSS change is needed.
- The Edit entry's saved IDs arrive server-rendered and are the kept set on a same-song re-pick.

## Out of scope

- The song picker's search, ordering, 200-result cap and menu geometry (spec 210).
- The verse-less summary state and its refusal wording (spec 235).
- The drag preview/commit, All/Clear labels and the tile grid geometry.
- Other entry kinds (text, passage, media) and the projector/OBS surfaces.
- Any server-side validation change; the client gate follows the same ticked set the server checks.

## Clarify

Closed. The owner's answers recorded here are decisions, not open items:

- A same-song re-pick keeps the ticked verses, including an Edit entry's saved 1, 3 and 5.
- Missing verse IDs are dropped; if none remain, the kept set is empty.
- An empty kept set stays empty rather than falling back to verse 1.
- A New entry's section is hidden until a song is picked; a picked song starts at verse 1 only on a
  fresh or different-song pick.

No `[NEEDS CLARIFICATION]` markers remain.

## Superseded / notes

- No earlier spec's answer is reversed by this slice. Spec 210's fresh-pick rule (verse 1 only) is
  unchanged for a different song; spec 235's verse-less summary is unchanged.
- The first implementation compared kept checkbox IDs (strings) with API verse IDs (numbers) and
  dropped every kept verse; that is a defect of the implementation, not of this spec, and is fixed
  by normalizing both sides. The spec pins the observable result, not the comparison's types.