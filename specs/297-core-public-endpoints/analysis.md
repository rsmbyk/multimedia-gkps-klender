# Analysis: core public operational and discovery endpoints

**Date**: 2026-12-15 (run 2 of 2)
**Artifacts read** (SHA-256):

| Artifact | SHA-256 |
| --- | --- |
| `spec.md` | `39eafabe3d69778178d82bd99dd086180892a7d3db3790dd977fac42ebfd0ebe` |
| `plan.md` | `1e3496513b7a3ab7e4ad60f9ff0d239aa9ae56083b32e3ebaf80118f41701889` |
| `research.md` | `bdad489e47e00748c07f58d962ea981fa8ff24bbc850a0bb0edcfc66050c581d` |
| `data-model.md` | `9652f67cf5d68b75fc0f1221b196b780fa9a0045eca2391959035055b6ed9d64` |
| `quickstart.md` | `515b9d175cad32f1bedda725b223c6edd3a24e74c62bda93951e028de14b6848` |
| `tasks.md` | `ecc792c5a563988556bd6bd3d263be68a465ad28e4bad853fc4603cddee138c1` |
| `contracts/endpoints.md` | `05407b7ddd769b415981d0d244285e11167dea6e9ca50282e246b6d366e2e8c` |
| `checklists/requirements.md` | `fef1de0f6740b3e6c247333d28049c58a705fb4002144198562e56068d395731` |

**Metrics**: coverage 8/8 FR · 7/7 SC (Plan traceability, not re-derived) ·
0 CRITICAL · 0 HIGH · 4 LOW/info · checklist 11 items, 0 ticked (reviewer-owned) ·
tasks 17, all unticked · open `[NEEDS CLARIFICATION]` markers 0 (the single grep hit
is the closing confirmation line in §Clarifications).

## Findings

| ID | Severity | Finding | Disposition |
| --- | --- | --- | --- |
| A1 | LOW (environment) | Host Python is 3.14.6 (which removed `cgi`, required by Django 4.0.1) and `docker` is unavailable in this shell; `py -3.11` with `DJANGO_DEVELOPMENT_MODE=True` runs the baseline suite cleanly (`ErrorPageTests` + `MaintenanceModeTests`: 13/13 green) | Recorded in `research.md` D7 and `quickstart.md`; local verification uses `py -3.11` SQLite lane while full/Postgres matrix stays for Compose/CI |
| A2 | LOW (numbering) | `ITEM-318` / `spec 296` was concurrently claimed on GitHub by anchor issue `#750` (`feat/296-mobile-reading-layout`); slice renumbered to `ITEM-319` (`#751`) / `spec 297` per `SDD-02`, and `../multimedia-gkps-klender-296` kept untouched per `GIT-08` | Recorded in `ITEM-319-core-public-endpoints.md`; no code or spec conflict |
| A3 | info | `docs/ARCHITECTURE.md` still references Vercel in its older stack/hosting sections; `T016` only adds the new core public endpoints paragraph without rewriting unrelated hosting sections | Intentional scope boundary — leave unrelated hosting doc edits out of this slice |
| A4 | info | `checklists/requirements.md` `CHK005` reflects the pre-revision `gkps.png`/`image/png` wording; `CHK011` was appended per `SDD-15` (append-only checklist) to cover the revised `static/assets/favicon.ico`/`image/x-icon` requirement | Left `CHK005` intact (append-only rule); reviewer verifies against `CHK011` and updated `spec.md` |

Gate 2 opens: **0 CRITICAL, 100% coverage**. LOW/info findings stand as reported above for the owner's disposition.

## History

- 2026-12-15 run 1 — 0 CRITICAL, 100% coverage; A1–A3 reported. Gate 2 presented with this report.
- 2026-12-15 run 2 — 0 CRITICAL, 100% coverage; updated for Gate 2 `favicon.ico` revision (`spec.md`, `research.md`, `data-model.md`, `contracts/endpoints.md`, `plan.md`, `tasks.md`, `CHK011`, `ITEM-319`), A4 added. Gate 2 re-presented with this report.
