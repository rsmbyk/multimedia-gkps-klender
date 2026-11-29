# Requirements checklist: Generated entries carry the slot's title

Reviewer-owned. The agent generates and never ticks these boxes.

| ID | Question | Quality dimension | Traceability |
| --- | --- | --- | --- |
| CHK001 | Does FR-001 name the authoritative title and say the settled form's title is overwritten? | Clarity | [FR-001] |
| CHK002 | Does FR-002 keep the chosen option's content while replacing only its title? | Completeness | [FR-002] |
| CHK003 | Does FR-003 name both kinds (text, media) and the exact opener (fill-in Set)? | Clarity | [FR-003, US2] |
| CHK004 | Is the validation re-render called out as a separate requirement? | Completeness | [FR-004] |
| CHK005 | Does FR-004 state both observables — prefill and non-editable — on the re-render? | Measurability | [FR-004] |
| CHK006 | Does FR-005 enumerate the modals that must stay editable? | Coverage | [FR-005, US3] |
| CHK007 | Do SC-001 to SC-005 each name the test or probe that produces the evidence? | Verifiability | [SC-001, SC-002, SC-003, SC-004, SC-005] |
| CHK008 | Are the `UI/UX` rows expressed as field values and properties rather than adjectives? | Measurability | [UI/UX] |
| CHK009 | Does the edge-case list cover an empty slot title, the missing Title field on song/passage, and an unsettled choice? | Completeness | [Edge Cases] |
| CHK010 | Does the capability target one durable rule (`reading/R36`) rather than a list of edited files? | Consistency | [Capability] |

10 of 10 items carry a traceability marker (100%). Focus areas: clarity/completeness,
measurability, verifiability, consistency — four, within the cap.

## Validation (agent, before gate 1)

Iteration 1 — checked against the now-measured `spec.md`: CHK001 yes (slot title authoritative, form
title overwritten); CHK002 yes (only `title` passed to `_copy_entry`, content untouched); CHK003 yes
(text and media, fill-in Set only); CHK004 yes (FR-004 separate); CHK005 yes (both observables named);
CHK006 yes (ordinary Add/Edit and Add option enumerated); CHK007 yes (Django test module, live probe,
base/slice `check_generate.py`); CHK008 yes (field values and `readOnly` booleans); CHK009 yes
(empty title, song/passage no field, unsettled choice); CHK010 yes (one `reading/R36` rule). No
failing item; no second iteration needed.

**[Gap]** — none identified. The Clarify question timed out; its recommendation is recorded as
assumption 8 and the marker is closed.
