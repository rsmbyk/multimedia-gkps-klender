# Reading Checklist: custom error pages

**Spec**: `specs/294-custom-error-pages/spec.md` · **Created**: 2026-12-14 · **Depth**: Lite

- [ ] CHK001 Is the current bare-Django behaviour traced before handlers are proposed — no `handler404`/`handler500` in `multimedia/urls.py`, no `404.html`/`500.html` template, maintenance the only standalone page? [Completeness, Spec §US1–US2]
- [ ] CHK002 Is "custom page answers" measurable per status (404/500/403/400, CSRF included) as status + copy + template, not as a visual adjective? [Clarity, Spec §SC-001–SC-003]
- [ ] CHK003 Is "leaks nothing" measurable as the absence of traceback, exception text and settings strings in the 500 body? [Clarity, Spec §SC-002]
- [ ] CHK004 Are browser and machine audiences separated for every status — HTML page vs JSON `detail` — including unmatched `/api/` and the fetch endpoints that raise `Http404`? [Coverage, Spec §US4, §FR-004]
- [ ] CHK005 Is the DEBUG boundary stated so neither FR-001 nor FR-002 can be read as replacing the local technical pages? [Consistency, Spec §FR-005]
- [ ] CHK006 Are the R1/R2 redirect answers and the R3 watermark explicitly untouched, so no retired address becomes an error page? [Consistency, Spec §FR-006]
- [ ] CHK007 Is the 500 template's independence stated (static only, no shell/session/db, literal `/` href) as a requirement, not an implementation hope? [Completeness, Spec §FR-002]
- [ ] CHK008 Are every UI number tied to a shipped maintenance/token value, with only `.error__code`/`.error__home` proposed as additions? [Ambiguity, Spec §UI/UX]
- [ ] CHK009 Are the three open markers (status scope, language shape, home link) each carried by a recommendation in Assumptions, so Clarify can close them by answer or by recorded default? [Completeness, Spec §Assumptions]
- [ ] CHK010 Is every functional requirement traced to at least one scenario and one success criterion? [Coverage, Spec §Requirements]
