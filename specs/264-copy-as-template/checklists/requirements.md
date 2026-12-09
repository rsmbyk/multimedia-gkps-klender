# Requirements checklist: Copy as template works again

Reviewer-owned. The agent generates and never ticks.

- [ ] CHK001 Is the defect stated as a break of an existing accepted behaviour (`reading/R37`) rather than a new capability? [Traceability, Spec §Input/Assumptions]
- [ ] CHK002 Does FR-001 restate the R37 outcome (name, undated template, entries/order preserved, source unchanged, landing URL) without changing it? [Consistency, Spec §FR-001]
- [ ] CHK003 Is the root-cause condition ("normal request, no outer transaction") explicit enough to distinguish this from a TestCase-only pass? [Clarity, Spec §FR-002/SC-001]
- [ ] CHK004 Does FR-003 preserve both sides of the version contract (nameless request accepted; stale expected_version refused)? [Completeness, Spec §FR-003]
- [ ] CHK005 Are the non-changes bounded (name rules, refusals, 403/405, redirect payload) so the fix cannot silently widen behaviour? [Completeness, Spec §FR-004]
- [ ] CHK006 Is the out-of-scope JS feedback note clearly separated from the defect being fixed? [Clarity, Spec §Out of scope]
- [ ] CHK007 Are the assumptions honest about why existing tests missed the defect (TestCase transaction wrapping)? [Assumption, Spec §Assumptions]
