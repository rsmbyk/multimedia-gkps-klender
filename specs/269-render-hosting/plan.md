# Implementation Plan: Render Free hosting for production and staging

**Spec**: `specs/269-render-hosting/spec.md` — Accepted at gate 1, 2026-12-10.
**Branch**: `feat/269-render-hosting` (cut from `develop` at `b3354555`).
**Bump**: `patch` — `VERSION` reads `1.38.2` at Plan, so the target is `1.38.3`. Re-check `origin/develop:VERSION` immediately before the pre-merge stamp; a sibling slice may take the next patch while this pack is open.
**Preview**: `n/a — no visible UI change; no preview file.`

## Technical Context

| Field | Value |
| --- | --- |
| Language / version | Python 3.12, Django 4.0; GitHub Actions YAML; Render service/API configuration; no application code change expected |
| Primary dependencies | existing repo requirements; Neon PostgreSQL; Cloudflare R2 via `multimedia/media_handoff.py`; GitHub Actions; Render API/CLI |
| Storage | Neon PostgreSQL per environment; R2 media bucket; no new product storage |
| Testing | workflow/schema inspection; live smoke HTTP checks; negative migration and rollback tests; full app suite deferred to push (no app code change expected) |
| Target platform | Render Free web services (production on `main`, staging on `develop`); GitHub Actions; Neon; R2 |
| Project type | deployment/platform change for a Django/DRF app; no UI change |
| Performance goals | production/staging serve within the free plan's 512 MB/<1 CPU; cold start acceptable for staging; production awake during services via the 10 s polls; build/deploy within the free build minutes |
| Constraints | Render Free has no pre-deploy/cron/one-off jobs; auto-deploy off; migrate-then-deploy; no secrets in the repo; old Cloud Run/DuckDNS retired after smoke; no commit before Fold; no push without a separate word |
| Scale / scope | two Render services; two workflows (production/staging); two GitHub secret sets; one cleanup schedule; one rollback/backup record; board/version/closeout |

## Constitution Check (before Phase 0)

No `CONSTITUTION.md` at the repo root — nothing to check. The repo's `AGENTS.md` and `docs/PROCESS.md` govern; Complexity Tracking stays empty unless a conflict is found.

## Phase 0 — Research

See `research.md`: D001–D010, each with decision, rationale, alternatives and provenance. **Unknowns remaining: 0.** The host, migration order, auto-deploy, URL, rollback, cleanup, secrets and free-plan limits were all closed at gate 1 or by research; no later stage changes the accepted spec.

## Phase 1 — Design

- `data-model.md` — deployment/runtime entities: Render service, workflow, Neon target, secret/env reference, revision, migration; no product data-model change.
- `contracts/README.md` — `none`, with the reason: no product API/URL contract change; the Render API/GitHub Actions are implementation interfaces.
- `quickstart.md` — prerequisites, setup, run, verify, and what is not yet runnable (live service creation/deploy needs the owner's Render auth/secrets; the Neon backup/restore procedure is a Plan/implementation detail).
- The plan follows the accepted spec: Render Free builds `Dockerfile.cloudrun`; auto-deploy off; GitHub Actions migration then deploy; smoke; rollback; cleanup; usage; old Cloud Run/DuckDNS retirement.

## Constitution Check (after Phase 1)

Unchanged: no constitution; no Complexity Tracking entry added.

## Traceability

| Requirement / scenario | Component | Verified by |
| --- | --- | --- |
| FR-001 — separate production/staging Render services, `Dockerfile.cloudrun`, free plan | Render service settings; `render` dashboard/API/CLI; `Dockerfile.cloudrun` | `inspection` — service configs/dashboard show two services, separate envs, free plan, Dockerfile path; `manual` — first deploy |
| FR-002 — workflow migrates the target, then triggers Render deploy | `.github/workflows/render-deploy-*-production.yml` / `-staging.yml` | `inspection` — workflow order/conditions; `manual` — staging run log |
| FR-003 — failed migration prevents deploy; previous revision serves | workflow condition/deploy step; Render revision history | `manual` — broken-migration negative run on a non-production branch; previous revision 200 |
| FR-004 — secrets in GitHub Secrets/Render env, none committed | workflow `secrets`; Render env/secret settings; repo search | `inspection` — secret references/no values; `manual` — missing-secret fail check |
| FR-005 — Render app env, no free pre-deploy assumed | Render service env; Dockerfile/settings; workflow | `inspection` — env vars/no pre-deploy; `manual` — staging boot |
| FR-006 — smoke test after deploy; workflow fails if app not serving | workflow smoke step; live URLs | `manual` — staging/production smoke; negative smoke test |
| FR-007 — rollback to previous revision; Neon backup/restore for schema | Render revision history; Neon backup/restore; workflow rollback notes | `inspection` — revision/backup records; `manual` — rollback test on staging |
| FR-008 — scheduled cleanup without Render cron/one-off | GitHub Actions schedule; cleanup route | `inspection` — schedule/route; `manual` — one dry run |
| FR-009 — free-plan usage reported/warned before exhaustion | workflow usage report; Render dashboard | `inspection` — usage report/limits; `manual` — one staging run |
| FR-010 — agreed URLs; DuckDNS/Cloud Run retirement | Render hostnames; DNS/DuckDNS; old workflows | `manual` — URL/DNS checks; `inspection` — retirement records |
| SC-001 — both URLs return 200 on `/` and `/api/songs/books/` | live smoke | `manual` — HTTP checks on both |
| SC-002 — migration reaches service only after applied | workflow log/order; migration table | `manual` — staging migration run; `inspection` — workflow order |
| SC-003 — failed migration prevents deploy; old revision 200 | negative workflow run; Render revision | `manual` — broken-migration run; `inspection` — no deploy trigger |
| SC-004 — pipeline visible; rollback passes smoke | workflow/settings; rollback run | `inspection` — files/settings; `manual` — staging rollback |
| SC-005 — no secret committed; secret references | repo search; workflow/service settings | `inspection` — search/references; `manual` — missing-secret fail |
| SC-006 — chosen URL serves; old DuckDNS/Cloud Run handled | DNS/HTTP; retirement records | `manual` — URL/DNS; `inspection` — retirement |
| SC-007 — free-plan usage within limits or alert before exhaustion | Render usage; workflow usage report | `inspection` — usage/limits; `manual` — staging run |
| US1/AC1/AC2 — production/staging 200; wake/cold start | live smoke; Render service | `manual` — HTTP/cold-start checks |
| US2/AC1–AC3 — migration order; failed migration; post-deploy routes | workflow; migration table; live smoke | `manual` — staging/production runs; `inspection` — workflow |
| US3/AC1–AC2 — reviewable pipeline; rollback | workflow/settings; revision/backup | `inspection` — review; `manual` — rollback |
| US4/AC1–AC2 — agreed URL; DuckDNS retirement | DNS/HTTP; retirement records | `manual` — URL/DNS; `inspection` — retirement |
| Edge — destructive/non-compatible migration: risk/backup recorded | plan/quickstart; Neon backup | `manual` — backup/restore dry run; `inspection` — records |
| Edge — free-plan exhaustion: report/alert | workflow usage; Render dashboard | `inspection` — report/alert; `manual` — one staging run |
| Edge — cold start: bounded smoke retry | workflow smoke | `manual` — cold-start staging check |
| Edge — missing secret: loud failure | workflow/service config | `manual` — missing-secret negative run; `inspection` — config |

**Verification split**: 0 test · 13 inspection · 7 manual. The full browser/app suite is deferred to the push step per the standing owner preference; the deployment evidence is live smoke, negative runs, and inspection of the workflow/service settings.

## Complexity Tracking

| Violation | Why needed | Simpler alternative rejected because |
| --- | --- | --- |
| — | — | — |

## Plan exit checks

| Check | Result |
| --- | --- |
| Requirement coverage | pass — FR-001…FR-010 and SC-001…SC-007 all appear above |
| Entity coverage | pass — `data-model.md` names Render service, workflow, Neon target, secret reference, revision, migration |
| Interface coverage | pass — `contracts/README.md` declares `none` with the reason |
| Decision provenance | pass — D001–D010 each carry rationale, alternatives and provenance |
| Constitution conformance | pass — no constitution exists at the repo root |
| Zero unknowns | pass — `research.md` ends with no open item |
| Verification declared + quickstart runnable | pass — 0/13/7 split declared; quickstart records the setup/verify commands and marks the live auth-dependent steps not-yet-runnable |

## Project Structure

### Documentation

```
specs/269-render-hosting/
  spec.md  plan.md  research.md  data-model.md  quickstart.md  tasks.md  analysis.md
  contracts/README.md  checklists/requirements.md
```

### Source

```
.github/workflows/render-deploy-multimedia-gkps-klender-production.yml
.github/workflows/render-deploy-multimedia-gkps-klender-staging.yml
(backend: no application code change expected; the Render service settings and GitHub Secrets are external configuration)
```

### Structure Decision

The pipeline belongs in the repo's existing GitHub Actions workflow shape, not a new framework or cloud-specific SDK. The Render service configuration is external (dashboard/API/CLI) because Render's service settings are not fully expressible in the repo without a committed Render config; the workflow is the reviewable ordering point. The old GCP workflows are retired after the Render smoke, not before, so the cutover has a rollback path. No application code or product contract is changed.

## Plan exit checks (re-checked)

The seven checks pass as recorded; the pack is ready for the Checklist/Tasks/Analyze stages and gate 2.