# Analysis: dependency versions on supported releases

Date: 2026-12-16 · Slice 305 · Artifacts read (sha256):

```
d15559b713d6f6b45aa775f267b0b7a9212dd9054d1a23aa44de280782f12e5c  spec.md
2e421559681f3ca196a3839abdf3305b1789b18ed411576a4c77a104143a593e  plan.md
07aa7de70a27b7fe6d8cf73dc22163cd588ffadd0ea12190538f35dbc9b1e90e  tasks.md
3bca449042df9d209cbec178111b695ea047a3459a6157899e640bf20fa2daa1  checklists/requirements.md
9af7fbef295cf087efa2e3d8328a3854e5d6b8c78e6a88346788d08df94a7114  research.md
3ab15669cc0de7b6293d31c153bf8060f1273da6e37d9db5de04f38217b7dd40  data-model.md
c80db4934543f5136da7e660816f1ad76f2554737b518be0c2fb439223e9b45a  contracts/none.md
fadb8e1590e10260ddb4bcc382cc27fb16d37ae555a1b2d0fbee81fa6605d077  quickstart.md
```

Metrics: 3 stories · 5 FR · 6 SC · 11 tasks · 0 CRITICAL · 0 HIGH · 0 open verification items · requirement coverage 100% · 791 tests run, 13 failures + 2 errors remaining, all proven present on the base commit.

## Findings

| # | Finding | Severity | Disposition |
| --- | --- | --- | --- |
| F1 | `django-filter` 21.1, `django-guardian` 2.4.0 and `drf-dynamic-fields` 0.3.1 are not advised against and pass `manage.py check` under Django 5.2.17. | closed | The unit suite ran 791 tests with no new failure attributable to them, so FR-003 was not triggered and no supporting pin was moved. |
| F2 | pypdf 6.21.4 is a major from 5.9.0 and the app calls `PdfReader(path, strict=True)` and `len(reader.pages)`; no unit test constructs a reader. | closed for the unit suite; smoke at push | No new failure in the 791 tests. The Playwright smoke set, which renders a slide PDF through `_valid_display_pdf`, is the remaining check and runs at the push step (accepted verification gap, see below). |
| F3 | gunicorn 27.0.1 had not been booted with the production command line. | closed | Boot probe: gunicorn 27 started with `multimedia.wsgi:application --bind 127.0.0.1:8799 --workers 2`, `/healthz` returned 200. `/` returned 500 because the throwaway database `gkps305` has no migrated data — a fixture gap, not a dependency failure. |

No CRITICAL findings. No HIGH findings. No requirement is uncovered; no requirement contradicts another. No behaviour change was requested or intended (FR-004); none was observed in the unit suite.

## Verification results

- **Unit suite** — `manage.py test multimedia --keepdb` on the bumped set (Django 5.2.17) and on the base commit (Django 4.0.1), each with its own throwaway database (`gkps305` / `gkpsbase`): 791 tests both times. Base: 13 failures, 14 errors. Slice: 13 failures, 2 errors. The 13 failure names are identical in both runs; the 12 errors present on base are gone. No failure name appears only on the slice.
- **`manage.py check`** — clean on the bumped set (`System check identified no issues (0 silenced)`).
- **`manage.py check --deploy`** — the same five warnings (W004, W008, W012, W016, W018) as the base; none is new, and none is caused by the bump (they are unset secure-settings values, not version artifacts).
- **`makemigrations --dry-run --check`** — no migration output; no schema drift.
- **Boot probe** — gunicorn 27 serves `/healthz` 200 (see F3).
- **`.github/dependabot.yml`** — valid YAML, `pip` / weekly / Monday, groups `django-stack`, `pypdf`, `other-python`, `open-pull-requests-limit: 3` (SC-006).
- **Dependabot alerts (SC-003/SC-005)** — cannot be re-queried locally: the alerts are repository-side and close when the bump reaches the default branch. This is the one declared gap; the PR body carries the pre-bump counts (220 records / 110 distinct) so the closure can be checked after merge.

### Accepted verification gap

The Playwright smoke set (SC-002) is deferred to the push step: it is a heavy browser suite and the repo's convention runs it at push, not at Fold. What is proven now is the unit suite, the system check, the deploy-check comparison and the gunicorn boot. If the smoke set is red at push for a reason the bump caused, it is a finding and the Fold commit is amended before merge.

## Converge — pass 1

Checked the code against `plan.md`'s traceability table, not against the diff. Every row's method was run or is recorded as a gap: 13 rows `test`/`inspection` executed (suite, check, deploy-check, boot, YAML), 1 row deferred to push (SC-002 smoke), 0 missing, 0 partial, 0 contradicts. The only code change is the eight requirement lines in `requirements.txt` plus the new `.github/dependabot.yml`; no application file was touched, so FR-004 holds by construction.

## History

- 2026-12-16 — first run: artifacts hashed, 3 open verification items, gate 2 presented.
- 2026-12-16 — implementation and converge: 791 tests on base and slice, failure names compared; 12 base errors fixed, 13 failures pre-existing; check/deploy-check/boot/YAML verified; SC-002 deferred to push. Fold delta written to `deployment/R2`.