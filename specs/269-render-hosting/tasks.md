# Tasks: Render Free hosting for production and staging

**Spec**: `specs/269-render-hosting/spec.md`
**Plan**: `specs/269-render-hosting/plan.md`
**Verification split**: 0 test · 13 inspection · 7 manual

## Phase 1 — Setup

- [ ] T001 [P] Create/configure the two Render services (production on `main`, staging on `develop`) with `Dockerfile.cloudrun`, free plan, auto-deploy off, separate env/databases; record the service IDs and default hostnames. `manual` — dashboard/API/CLI.
- [x] T002 [P] Add the two GitHub Actions workflows (production/staging) with the migration-before-deploy order, Render deploy trigger, smoke step and usage report. `inspection` — YAML/order (done; the three workflow files are added and validated); `manual` — one dry run if available (blocked by Render auth).
- [ ] T003 [P] Add GitHub Secrets for the Neon target URLs, Render API key and app migration secrets; add the scheduled cleanup workflow. `inspection` — secret references/no values; `manual` — configure.
- [ ] T004 [P] Prepare the rollback/backup record: previous Render revision target, Neon backup/restore steps, reversible-migration note. `inspection` — record; `manual` — one backup/restore dry run if available.

## Phase 2 — Foundational

- [ ] T005 [P] Confirm the workflow uses the deploy commit's migration/requirements and the target Neon URL; the deploy step is conditional on migration success. `inspection` — workflow.
- [ ] T006 [P] Confirm Render auto-deploy is off and the workflow is the only deploy trigger; the service is configured with the app env and no pre-deploy assumption. `inspection` — Render settings/workflow.
- [ ] T007 [P] Confirm the smoke checks `/` and `/api/songs/books/` on the live URL with a bounded cold-start retry. `inspection` — workflow; `manual` — staging run.

## Phase 3 — US1 (P1) 🎯 Production and staging on Render Free

**Goal**: both environments are live, separate, and serving; the free plan/usage is understood.
**Independent test**: staging and production each return 200 on `/` and `/api/songs/books/`; the services use the default hostnames.

- [ ] T008 [US1] Run the staging workflow; verify the migration/deploy/smoke order and the staging 200s. `manual` — live staging.
- [ ] T009 [US1] Run the production workflow; verify the migration/deploy/smoke order and the production 200s. `manual` — live production.
- [ ] T010 [US1] Verify the default Render hostnames and the old DuckDNS/Cloud Run retirement plan; record the exact URLs. `manual` — DNS/HTTP; `inspection` — retirement records.

## Phase 4 — US2 (P1) Migrations before the deploy

**Goal**: a commit reaches the service only after its migration; a failed migration prevents the deploy.
**Independent test**: a throwaway migration reaches the service after the migration step; a broken migration leaves the old revision serving.

- [ ] T011 [US2] Run a staging migration-before-deploy check with a throwaway migration; verify the workflow log order. `manual` — staging.
- [ ] T012 [US2] Run a broken-migration negative test on a non-production branch; verify no Render deploy and the previous revision 200. `manual` — negative run.
- [ ] T013 [US2] Run the production migration-before-deploy check with a real/no-op migration; verify the order and production 200. `manual` — production.

## Phase 5 — US3 (P1) Reviewable, reversible pipeline

**Goal**: the pipeline is visible in the repo; rollback and schema backup/restore are documented and tested.
**Independent test**: inspect the workflow/settings; roll back the staging revision and smoke-test.

- [ ] T014 [US3] Inspect the workflow/service settings and record the build/migration/deploy/smoke/rollback path. `inspection` — files/settings.
- [ ] T015 [US3] Roll back the staging revision and smoke-test; record the result and any schema backup/restore need. `manual` — staging rollback.
- [ ] T016 [US3] Document the reversible migrations and the Neon backup/restore procedure; retire the old Cloud Run workflows/URLs only after the Render smoke passes. `manual` — retirement; `inspection` — records.

## Phase 6 — US4 (P1) Agreed URL

**Goal**: the live service uses the accepted default Render hostnames; the old DuckDNS names are retired.
**Independent test**: DNS/HTTP checks on the chosen URLs; the old DuckDNS names are not serving the app.

- [ ] T017 [US4] Verify the default production/staging hostnames and DNS/HTTP responses; record the exact hostnames. `manual` — DNS/HTTP.
- [ ] T018 [US4] Retire/redirect the old DuckDNS names and Cloud Run URLs per the cutover order; verify no old URL serves the app. `manual` — DNS/HTTP; `inspection` — records.

## Phase 7 — Polish

- [ ] T019 [P] Add/report the free-plan usage and a pre-exhaustion warning; confirm no paid plan is assumed. `inspection` — workflow/report (done: the workflow prints the service/plan; the full usage is on the Render dashboard); `manual` — one staging run (blocked).
- [ ] T020 [P] Run one cleanup schedule dry run against the safe target; verify the cleanup route. `manual` — dry run.
- [ ] T021 [P] Update the board/version/changelog/docs as the delivery requires; re-check `origin/develop:VERSION` before the pre-merge stamp. `inspection` — records (version/changelog/docs done in the Fold commit; board/card status remains the owner's until the push/PR).
- [ ] T022 [P] Run the repo's relevant suite/full suite at the push step (deferred; no app code change expected). `test` — the repo's suite, if the push step requires it.

## Phase 8 — Convergence

<!-- written by Converge only; absent until it runs -->

- Repo-reviewable implementation is converged: three workflow files are added and YAML-parsed; the deploy workflows assert the migration-before-deploy order and the deploy/wait/smoke/plan steps; the cleanup workflow targets the cleanup route; the quickstart, tasks and analysis reflect the implementation; VERSION is `1.38.3` and the changelog has the hosting entry.
- Live verification is not run and not claimed: T001/T008–T020 need the owner's Render auth/API key/service IDs/GitHub Secrets. The workflows and commands are the repo-reviewable part; the live service creation, migration/deploy/negative/rollback/cleanup dry runs remain open.
- Converge status: repo parts converged; live parts blocked by credentials. The card/board status stays with the owner until the push/PR.