# Requirements checklist: Hide pending sidebar controls

Reviewer-owned. The agent generates and never ticks these boxes.

| ID | Question | Quality dimension | Traceability |
| --- | --- | --- | --- |
| CHK001 | Does FR-001 state that no locked control paints, naming both `opacity: 0` and `pointer-events: none`? | Clarity | [FR-001] |
| CHK002 | Does FR-002 enumerate every underlying mark — date, Today badge, name, number and title? | Completeness | [FR-002] |
| CHK003 | Does FR-003 name all three reveal states (rest, hover, focus) restored on settlement? | Clarity | [FR-003] |
| CHK004 | Is the accessible-label rule separate from the visual rule? | Consistency | [FR-004] |
| CHK005 | Are SC-001 to SC-003 each tied to a computed-style measurement rather than a visual adjective? | Verifiability | [SC-001, SC-002, SC-003] |
| CHK006 | Does US1/AC5 name both other sidebar shapes rather than saying "elsewhere"? | Coverage | [US1, AC5] |
| CHK007 | Is "all other sidebars" bounded to rows the pending lock touches? | Ambiguity | [Assumptions] |
| CHK008 | Are the UI/UX states expressed as property values instead of adjectives? | Measurability | [UI/UX] |
| CHK009 | Do the edge cases cover cancellation, rows without controls, and a failed fetch? | Coverage | [Edge Cases] |
| CHK010 | Does the capability cite one modified durable rule rather than a list of edited files? | Consistency | [Capability] |

10 of 10 items carry a traceability marker (100%). Focus areas: clarity, completeness,
measurability, verifiability, consistency, coverage, ambiguity — seven, within the cap.

## Validation (agent, before gate 2)

Iteration 1 — checked against the accepted `spec.md`: CHK001 yes (both properties named); CHK002 yes
(all five marks enumerated); CHK003 yes (three states); CHK004 yes (separate FR-004); CHK005 yes
(computed values); CHK006 yes (songbook and second-level song rows); CHK007 yes (bounded to
`li.gkps-pending-row`); CHK008 yes (`opacity`, `display`, `pointer-events` values); CHK009 yes (three
edge cases); CHK010 yes (`reading/R41` modified, with R61's lock untouched). No failing item; no
second iteration needed. Every box is left unticked for the reviewer.
