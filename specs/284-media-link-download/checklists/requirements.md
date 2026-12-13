# Media Library Checklist: Add a media file from a link

**Spec**: `specs/284-media-link-download/spec.md` · **Created**: 2026-12-13 · **Depth**: Standard

- [ ] CHK001 Is the parse-before-download preview present for every service, with unknown values shown as unknown rather than invented? [Completeness, Spec §FR-002, FR-003]
- [ ] CHK002 Is each requirement stated so its outcome can be observed from the modal, the Transfers dialog, or the library list alone? [Clarity, Spec §Requirements]
- [ ] CHK003 Are the refusal states (oversize known, oversize streamed, unsupported signature, folder link, private/non-HTTPS destination, extraction failure, companion unavailable) each given a named, reachable outcome? [Coverage, Spec §Edge Cases]
- [ ] CHK004 Is "best" for the automatic YouTube choice quantified once Clarify closes the format-choice marker, rather than left an adjective? [Ambiguity, Spec §FR-003]
- [ ] CHK005 Is the 200 MB limit stated identically at parse preview, streaming abort, and import, with no second-tier limit anywhere? [Consistency, Spec §FR-006]
- [ ] CHK006 Does every scenario name what is *not* saved on failure, so a failed transfer can never half-import? [Coverage, Spec §US1–US3]
- [ ] CHK007 Are declared-type and estimated-size values labelled as preliminary wherever they appear, distinct from the signature-verified result? [Clarity, Spec §FR-002, FR-007]
- [ ] CHK008 Is the no-entry-created boundary (library only) stated as a requirement, not left to implementation habit? [Completeness, Spec §FR-012]
