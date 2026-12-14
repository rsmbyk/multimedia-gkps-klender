# Converge: custom error pages

## Pass 1 — 2026-12-14

Checked every row of Plan's traceability table against the code as
implemented, by the method the row declared. Evidence is the named
test, run via `docker compose run` (sqlite development mode) this
session; per-story red runs preceded each implementation step
(404 → 500 → 400/403/410+CSRF → JSON negotiation).

| Row | Checked | Evidence |
| --- | --- | --- |
| FR-001 | by test | `test_unknown_address_answers_custom_404_to_a_browser_navigation` (real URLconf, DEBUG off) + `test_page_not_found_handler_answers_custom_404_for_a_view_raised_404` — green; mutation: unregistering `handler404` fails the integration test on Django's plain page, registration restored (A3's wiring proof) |
| FR-002 | by test (declared scope) | `test_server_error_handler_answers_custom_500_without_leaking` — green. **Partial** by the strict reading: the handler is verified directly, Django's `handler500` routing is not client-verified because no route raises on demand. This is A2 from Analyze, declared in Plan's row and accepted at Gate 2 — recorded here, not re-litigated |
| FR-003 | by test | `test_csrf_refusal_answers_custom_403` (enforced-checks client through the real middleware — the hook's identity was confirmed against the installed Django 4.0 source, `CSRF_FAILURE_TEMPLATE_NAME == '403_csrf.html'`) + direct 400/403/410 handler tests — green |
| FR-004 | by test | `test_unmatched_api_address_answers_json_detail_not_html`, `test_non_browser_request_answers_json_detail` — green |
| FR-005 | by test | `test_debug_on_still_answers_djangos_technical_404` — green. The DEBUG on/off pair in one suite (custom card off, technical page on, same address) is the evidence the gate selects; no mutation is injectable into Django's own gate, and none was faked |
| FR-006 | checked by inspection | `multimedia.web.tests` + `multimedia.api` run (391 tests, with `collectstatic`, sqlite): 4 failures — scripture placeholder (ITEM-261), shortcuts sheet / slot badge / API song fields (ITEM-217) — and 3 sqlite-environment errors (2 Postgres pk-validator reads, 1 Postgres `@` operator in API search). None in retirement, maintenance or error handling; the failing names predate this slice on the board. No full-suite claim (SC-005) |
| SC-001…SC-005 | by test / inspection | Mirror the FR rows above, per Plan |

Story-scenario spot checks beyond the rows: US1.3 (retired addresses
still 302) — routing retirement tests inside the full web run, no
failure; US2.3 (standalone render) — `errors._respond` renders via the
loader with no request, verified by reading the code and by the direct
500 test rendering through it; US4.3 (matched API answers unchanged) —
the `multimedia.api` run's only failure is ITEM-217's pre-existing
field-set assertion, no error-shape failure.

### Findings by type

- **missing**: none.
- **contradicts**: none. One implementation delta from Plan, resolved
  at Converge: a `403.html` template was added beside the planned
  `403_csrf.html` while the CSRF hook's identity was still empirical;
  the installed source settled it (`403_csrf.html`), and `403.html` was
  removed before folding. Net tree vs Plan: only the planned hook.
- **partial**: FR-002 as declared above (handler-level verification,
  accepted at Gate 2 as A2).
- **unrequested**: none. `docs/ARCHITECTURE.md` + `docs/GLOSSARY.md`
  touches were T012 in Plan.

### Outcome

**Converged** (pass 1 of 3). One partial-by-declaration (FR-002,
owner-accepted at Gate 2); no missing, contradicts or unrequested
work. Fold proceeds on the converged behaviour; the FR-002 note rides
in `fold.md` as the accepted verification scope, not as folded text.
