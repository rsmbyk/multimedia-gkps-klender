# Converge: upload a media entry file without the companion

## Pass 1 — 2026-12-11

**Checked**: every row of the plan's traceability table (23 rows: 9 FR, 6 SC, 7 story scenarios, 1 preview-parity), each by its declared method. Code compared against `spec.md` as Accepted at gate 1; no spec statement was found contradicted by the implementation.

**Evidence**

- `test` rows: the 7 new companion-down E2E cases pass (`MediaEntryWithoutCompanionTests`, 20.5s OK in the `gkps273` container) — create, content families (PDF/PPTX/JPEG fixtures), unsupported/empty refusal, unconfigured refusal, failed-transfer refusal, Edit replacement, unavailable Library tab. SC-002's byte-integrity assertion compares the captured PUT bytes against an independent Python SHA-256.
- Regression suites, each also run against the unmodified code (tracked changes stashed) to separate pre-existing reds from this slice: `multimedia.web.test_media` 24/26 (2 failures identical on baseline: rest-payload keys, video heading); `tests.e2e.test_media_library` 54/57 (3 identical on baseline: ITEM-156 spacing, two spec-147 transfer-column cases); `tests.e2e.test_projector` + `test_obs_dock` 85/98 (6 failures + 7 errors, identical counts and names on baseline). **No regression attributable to this slice.**
- Supporting `inspection` evidence for FR-001/FR-004: the identification module was executed under Node against known-answer vectors — SHA-256 of `abc`, empty, and a 1 MiB pattern (all matching `crypto`), and family detection for PNG, PDF-as-`.jpg`, JPEG-as-`.png`, a stored-entry PPTX zip, an OLE `.ppt` with the marker, and an OLE header without it (refused). All pass.
- Preview parity (`inspection` row): live note copy asserted in E2E (`shared online for seven days`); dialog geometry covered by the existing created-dialog E2E cases in the full-file run.

**Findings**

| Row | Type | Finding | Evidence / disposition |
| --- | --- | --- | --- |
| FR-005 | partial | The 200 MB literal bound is not exercised end to end (a 201 MB browser payload is impractical in E2E); the empty-file case exercises the same pre-branch guard in `choose()`. | Accepted: guard inspected in shared code before the companion/online branch; companion path has relied on the identical line since spec 103. |
| US1/AC3 | partial | The live manual re-check (companion computer acquires and projects the file) was not performed: it needs the real bucket CORS rule (analysis A2, owner-operated). | Accepted gap: acquisition machinery is spec 112's existing, tested behaviour and SC-002 proves byte integrity into the temporary store. Listed as not folded in `fold.md`; re-check when the CORS rule lands. |

No `missing`, `contradicts`, or `unrequested` findings. No new task was appended: both partials are verification-depth limits recorded here, not code gaps.

**Outcome**: Converged with accepted gaps (pass 1). Fold writes `media-library/R8` for the converged behaviour and lists the two partials as not folded — accepted gaps.

## Pass 2 — 2026-12-11

**Trigger**: owner manual test on the local stack — pressing Cancel during an online upload did not stop the transfer; a retry with the same file appeared to continue the old progress.

**Checked**: the cancel path end to end. Root cause: the dialog closed, but the submit sequence (`putOnline` XHR, then register/begin/complete) ran to completion in the background and could still dispatch the entry save; identification slices likewise had no cancellation check.

**Finding**: `contradicts` (code at fault vs FR-008's "dialog stays open with the chosen file intact" refusal semantics, read with the dialog's own Cancel contract) — now fixed under tasks T014/T015: Cancel and dialog close abort the in-flight XHR and stop identification between slices; a cancelled attempt never saves an entry and shows no error; a fresh attempt starts at 0%.

**Evidence**: new E2E `test_cancel_during_online_upload_aborts_without_saving` went red on the old code (entry created despite Cancel), then green after the fix; the full companion-free class passes 8/8. Node known-answer suites for identification still pass.

**Outcome**: Converged (pass 2). R8's folded text is unaffected — cancellation behaviour sits under its refusal paragraph; pass 1's two accepted gaps stand unchanged.

## Pass 3 — 2026-12-11

**Trigger**: owner request during manual testing — prompt for confirmation when closing the modal while a file is uploading, instead of aborting immediately on Cancel.

**Checked**: every close path of the editor modal (Cancel button and backdrop via `editors.js` `requestClose()`/`close()`, Escape via its document keydown handler, programmatic closes). Media forms bypass the generic leave dialog (`editors.js` media branch), so the prompt lives in the media layer: `mediaCancelUploadDialog` (following the `mediaRemoveDialog` pattern), a busy flag spanning identification and transfer, interception in the dialog `close()` override, and Escape captured before the editor's handler. Confirming aborts and saves nothing (pass 2 semantics); declining leaves the transfer untouched.

**Finding**: `missing` (UX behaviour the owner asked for, absent) — now implemented under tasks T016/T017; FR-008 and R8 amended with the confirmation sentence and scenario. Test-harness note: the first E2E attempt held the PUT inside a Playwright route handler, which blocks the sync API thread and flakes; the hold now lives in a test-only Django slow endpoint (`__slow_put__`, module URLconf override for this test class).

**Evidence**: `test_closing_during_online_upload_asks_for_confirmation` red before the fix (no prompt existed), green after; pass 2's abort test updated to confirm through the prompt and still green; full companion-free class 9/9.

**Outcome**: Converged (pass 3). Pass 1's accepted gaps unchanged; R8 amended in place (not folded — accepted gap list in `fold.md` still stands for AC3/FR-005 verification depth).
