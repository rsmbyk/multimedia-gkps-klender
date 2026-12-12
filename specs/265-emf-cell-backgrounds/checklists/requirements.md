# Requirements checklist — spec 265

Reviewer-owned. The agent generated these and does not tick them.

## Scope and completeness (US1–US3)

- CHK001 Is the defect grounded in observable evidence — record counts, fill-operator counts,
  the page diff — rather than asserted? [Completeness] [Spec §What happens today]
- CHK002 Does FR-001 state exactly what changes (`SETBKMODE` values only) and what must not
  (records, offsets, sizes, every other archive part)? [Measurability] [Spec §FR-001]
- CHK003 Is the patch contract written as a condition with its visual-equivalence reason, so a
  reviewer can see *why* flipping is safe rather than that someone promised it? [Clarity]
  [Spec §Key Entities, §Assumptions]
- CHK004 Does US2 state the operator-visible consequence — the already-converted deck keeps
  showing the broken render — rather than only the cache-key detail? [Clarity] [Spec §US2]
- CHK005 Is the fail-safe path specified as behaviour (unparseable EMF, patch step cannot run),
  not left to the implementation? [Completeness] [Spec §FR-002, §US3 AC3, §Edge Cases]
- CHK006 Does the spec say what happens to a deck with no EMF picture, so the slice cannot
  drift into touching every deck? [Coverage] [Spec §US1 AC4]

## Measurability

- CHK007 Can SC-001 be measured without a person judging it — an operator count and a pixel
  fraction, before vs after? [Measurability] [Spec §SC-001]
- CHK008 Does SC-002 name the exact changed set {2, 11, 13, 14}, so the page diff can pass or
  fail? [Measurability] [Spec §SC-002]
- CHK009 Is SC-003 a hash comparison (test) rather than "the file looks unchanged"?
  [Measurability] [Spec §SC-003]
- CHK010 Is every number in §UI/UX traceable to a measurement recorded in the spec
  (103 → 1453, 0 % → 21 %, 25 fills)? [Traceability] [Spec §UI/UX, §What happens today]
- CHK011 Does SC-004 distinguish "converted again" from "converted once", so the revision bump
  cannot over- or under-invalidate? [Measurability] [Spec §SC-004, §US2 AC1–AC2]

## Contradictions and gaps

- CHK012 Is the binary `.ppt` decision made explicit in the spec — the `[NEEDS CLARIFICATION]`
  marker before Clarify, the recorded answer after — rather than a silent default? [Gap]
  [Spec §Edge Cases, §Assumptions, §Clarifications]
- CHK013 Does the contract cover the qualifying EMF that has no TRANSPARENT record to flip, so
  FR-001's byte-identical promise and US3 AC2 cannot read as a conflict? [Conflict]
  [Spec §FR-001, §US3 AC2]
- CHK014 Is the blast radius of the revision bump visible — *every* deck's derivative converts
  again once, not only decks with EMFs? [Consistency] [Spec §FR-003]
- CHK015 Is the old derivative's fate specified (written beside, ages out, never deleted by
  this slice)? [Gap] [Spec §Edge Cases, §US2 AC3]
- CHK016 Does the spec keep the conversion command, limits and profile unchanged, so the slice
  cannot drift into rewriting the converter? [Consistency] [Spec §FR-004, §Edge Cases]

## Vocabulary and traceability

- CHK017 Does every functional requirement name a capability anchor (`new: media-library` → R7,
  `media-library/R2`, `media-library/R3`) so Fold can place it? [Traceability]
  [Spec §Requirements]
- CHK018 Do the requirements use the capability file's vocabulary — deck, derived PDF,
  converter identity — rather than inventing a new one? [Consistency]
  [Spec §Requirements, §Key Entities]
- CHK019 Do the scenarios avoid board words and spec words crossing (no `Ready`, no
  `In review`)? [Consistency] [Spec §US1–US3]
- CHK020 Is R7 the next free number in `media-library` (R1–R6 are taken), so Fold adds rather
  than collides? [Traceability] [Spec §FR-001; `docs/spec/media-library.md`]
- CHK021 Is the `.ppt` path held to the same contract and the same fail-safe as the `.pptx` path
  — same qualification rule, same untouched-on-failure rule? [Consistency] [Spec §FR-001,
  §FR-002, §Edge Cases]
- CHK022 Is the promise for an OLE stream ("unchanged outside the patched records") stated so it
  is measurable — same-length, in-place writes — rather than an impression? [Measurability]
  [Spec §Key Entities, §SC-006]
