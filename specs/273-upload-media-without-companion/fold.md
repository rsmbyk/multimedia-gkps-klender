# Fold: upload a media entry file without the companion

**Capability**: `docs/spec/media-library.md`
**Folded at**: 2026-12-11

## Delta

| Type | Requirement | Change |
| --- | --- | --- |
| `added` | `R8` | A media entry's file can be uploaded when the companion is unavailable: in-browser identification mirroring the companion's checks, bytes to the temporary online store under a signed URL, seven-day expiry, refusal when online sharing is unconfigured. |

Requirement count for `media-library`: 7 → 8 (R1–R7 untouched).

**Not folded — accepted gaps** (from `converge.md` pass 1):

- US1/AC3's live manual re-check (a companion computer acquiring and projecting the file end to end) — pending the owner-operated R2 CORS rule (analysis A2). The behaviour itself is R8 as written; only its live re-verification is outstanding.
- FR-005's 200 MB literal bound is inspection-verified (shared pre-branch guard), not exercised end to end. The behaviour is folded in R8; the verification depth is recorded here.

## Drift guard

- **Files changed in this capability**: `static/web/media-identify.js` (new), `static/web/media-entry.js`, `multimedia/web/templates/reading/base.html`, `tests/e2e/test_media_library.py`, `docs/local-media-companion.md` — every changed file is accounted for by R8 above or by the test harness that proves it.
- **Declared no behaviour change**: no — this slice adds behaviour (the companion-free path); the companion-present flow is unchanged by FR-006 and proven by the existing suites.
