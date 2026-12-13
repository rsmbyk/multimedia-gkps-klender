# Requirements Checklist: a same-song re-pick keeps the verses, and Save follows the ticked set

Items are reviewer-owned. The agent generates them and never ticks them. Each carries a
quality dimension and a traceability marker to the spec section it questions.

- [ ] CHK001 Are the two reports stated as one cause — a programmatic render that neither carries the
  operator's selection nor re-runs the form gate — rather than two unrelated bugs? [Consistency,
  Spec §What the product does today]
- [ ] CHK002 Is the same-song rule scoped to the hidden song ID, with a different song still starting
  at verse 1, so the rule cannot be read as "always keep"? [Completeness, Spec §FR-286-01/02, §Assumptions]
- [ ] CHK003 Are the three kept-set outcomes explicit — keep all, drop missing, stay empty — with no
  fallback to verse 1 when the kept set is empty? [Clarity, Spec §FR-286-01, §Edge Cases, §Assumptions]
- [ ] CHK004 Is the Edit case distinguished from the New case: saved IDs on open, kept on a same-song
  re-pick, reset only on a different song? [Coverage, Spec §FR-286-05, US1 scenario 2, US2 scenario 4]
- [ ] CHK005 Is the Save gate tied to the ticked set rather than to the pick event, so a cleared
  checklist disables it and a single tick enables it? [Measurability, Spec §FR-286-03, US2 scenarios 2–3]
- [ ] CHK006 Is the "enabled immediately" claim measurable without a timing race — the assertion after
  the verse response lands, not a fixed delay that could hide a late gate? [Measurability, Spec §SC-286-02]
- [ ] CHK007 Are the string/number ID normalization and the missing-ID filter stated as implementation
  hazards with the observable result, not as a requirement on JS types? [Clarity, Spec §Assumptions, §Superseded]
- [ ] CHK008 Is the verse-less summary state and its refusal explicitly left unchanged from spec 235?
  [Consistency, Spec §Out of scope, §Superseded / notes]
- [ ] CHK009 Is the stored payload still a list of verse IDs and the summary still numbers, so spec
  189/210/235's storage and display contracts are not quietly changed? [Traceability, Spec §FR-286-04, §R43]
- [ ] CHK010 Is the no-backend/no-template/no-CSS claim supported by the file list in the plan, not by
  intent alone? [Traceability, Spec §FR-286-06, Plan §Technical Context]
- [ ] CHK011 Are the success criteria each mapped to a runnable test and the exact numbers asserted
  (`1, 2, 4` / `1, 3, 5` / `Bait 1–2, 4` / `Bait 1, 3, 5`)? [Traceability, Spec §SC-286-01..05]
- [ ] CHK012 Is the different-song reset covered as a scenario, not only the same-song keep?
  [Coverage, Spec §US2 scenario 4, §SC-286-04]
- [ ] CHK013 Is the failed-fetch edge distinguishable from a successful empty list, so a failed re-pick
  does not apply an empty kept set? [Robustness, Spec §Edge Cases]
- [ ] CHK014 Is there a `[Gap]` for any question a reviewer could still ask about the server-rendered
  Edit fragment or a stale kept set after a refused save? [Gap, Spec §Edge Cases, §Assumptions]