# Research: dependency versions on supported releases

Date: 2026-12-16 · Slice 305 · Artifacts: `requirements.txt` (base), PyPI release metadata, `manage.py check` probe

## Decision 1 — Target Django 5.2.17, not 6.1
- **Rationale**: 5.2 is the newest LTS and carries every fix the 24 Django advisories name (4.0.4 → 5.2.17). 6.1 is current but is a second major jump from 4.0 and would double the compatibility surface for no advisory gain.
- **Alternatives**: 4.2 LTS — rejected, its support ended April 2026, so it would still be EOL. 6.1 — deferred to a later slice.
- **Provenance**: `security_vulnerability.first_patched_version` on each Django alert; PyPI release list.

## Decision 2 — Take the fixed version, not the newest, for pypdf
- **Rationale**: 6.21.4 is the highest fixed version across the 67 pypdf advisories and is one major from the installed 5.9.0. 7.4.0 is newer but sits on the far side of that major, and the app's use is `PdfReader(path, strict=True)` plus `len(reader.pages)`.
- **Alternatives**: 7.4.0 — rejected for this slice; it would need its own API review.
- **Provenance**: pypdf alerts GHSA-42gh-23hr-vphw … GHSA-5hx5-vpf9-5wcv; `multimedia/local_media.py:567`.

## Decision 3 — Latest patch on the DRF/gunicorn/sqlparse/Pygments/Markdown lines
- **Rationale**: the advisories name 3.18.2 / 22.0.0 / 0.6.0 / 2.20.0 / 3.8.1 as fixed; the newest patch on each line (3.18.3, 27.0.1, 0.6.1, 2.21.0, 3.11.4) carries those fixes without a further major.
- **Alternatives**: the bare fixed versions — rejected: they leave later patches unapplied for no benefit.
- **Provenance**: PyPI release lists; alert `first_patched_version`.

## Decision 4 — `asgiref` 3.14.0 as a direct pin
- **Rationale**: Django 5.2 requires asgiref ≥ 3.8.1; the installed 3.4.1 cannot satisfy it. Pinning it makes the requirement explicit instead of relying on a transitive bump.
- **Alternatives**: leave it transitive — rejected: the lock would be implicit and the next resolver could pick differently.
- **Provenance**: Django 5.2 release requirements; installed version probe.

## Decision 5 — Supporting pins only if the suite forces it
- **Rationale**: `django-filter` 21.1, `django-guardian` 2.4.0 and `drf-dynamic-fields` 0.3.1 are not advised against. `manage.py check` with the target set and those three untouched reports no issues. They still get exercised by the suite; FR-003 bumps any of them only when a test fails, to the oldest release that restores it.
- **Alternatives**: pre-emptively bump all three — rejected: unrequested version changes, and django-filter 26.2 requires Python ≥ 3.11 (we have 3.12) but also Django ≥ 5.2, so it is available if needed, not necessary yet.
- **Provenance**: PyPI `requires_dist` for django-filter 26.2 / django-guardian 3.5.3; `manage.py check` output.

## Unknowns
None. The only open question — whether the suite passes with the untouched supporting pins — is a verification task (T-S1), not a research unknown; its outcome is recorded in `analysis.md` and, if a bump is needed, folded into FR-003 before implementation continues.