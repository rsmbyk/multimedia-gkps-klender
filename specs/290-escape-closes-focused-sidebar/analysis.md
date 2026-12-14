# Analysis: Escape closes the focused sidebar

**Date**: 2026-12-14
**Artifacts read** (working tree, uncommitted; base HEAD `f3e985c9`):

| Artifact | SHA-256 |
| --- | --- |
| `spec.md` | `f1bd250f75c0b69003b2a8a3dce80806b246880e14b41e1febe01c0c4ea1a3af` |
| `plan.md` | `4c904de38fabf48a8ea9425edf4727f8f64bcb55747c873ec6999f08a1d1948e` |
| `research.md` | `e9a837851aff2601346918d53cfcd421980a51616ab8739702d3240bd0b533d0` |
| `data-model.md` | `f7d2ebf43effc1cddf1280b306df2fb46f78d2354240bd8ccd56c3b3e740ef44` |
| `quickstart.md` | `473a38464b72d133bd9ca37b2d48f40a3684c44780bec5e5a4f393687a21c2dc` |
| `contracts/none.md` | `8be899a34af6f197595d0ca39af68472d4ac48e408bd5ac3fcbe7980697cc898` |
| `checklists/requirements.md` | `e85ab2f01a087353845aceba22c4e5fe1c847be7514edd4ad02cb0860ad7e7b3` |
| `preview/index.html` | `370da3ed51ef586bded35b3e3c6e15306d05d447f4d9cac827f0924825c92e67` |
| `preview/README.md` | `31fd976d8b78f72c3e70068f4efef6b24193f97ecfaac4f326916bdbb2cc39db` |
| `tasks.md` | `442499d71d42d7a8a821579eca61afded0acbe920ce564a3c6582d19ecc25cc5` |

**Metrics**: 19 traceability rows · 5 test · 3 inspection · 0 manual · 0 CRITICAL · 0 HIGH ·
2 LOW · 2 INFO.

## Findings

| # | Finding | Severity | Disposition | Cost of leaving |
| --- | --- | --- | --- | --- |
| 1 | AC7 (rail tile → nothing closes) has no E2E; it rests on the preview inspection and the tooltip edge case. | LOW | Accepted — the rail is navigation and the outcome is a no-op; add an E2E only if the rail handler changes | A future rail-handler change could alter it unnoticed |
| 2 | The filter delegation depends on the document handler running after the input's `keydown`; a future edit that adds `stopPropagation()` in the empty branch would silently stop the close. | LOW | Accepted with a code comment at the dependency in `reading.js` | A future edit could regress without failing a test |
| 3 | The preview is a specimen, not the app; the four app states are covered by E2E and the preview by inspection. | INFO | No action | None |
| 4 | The below-1272 branch is covered only by the existing 1024px test, not a new one. | INFO | No action — the existing test is the guard and must stay green | None |

Coverage reads the plan's traceability table, not the tasks: all 19 rows carry a method, and the
four new E2E cases map to AC1–AC4/SC-001–SC-005.

## History

- **2026-12-14** — initial analyze. Zero CRITICAL, full coverage; two LOW findings reported,
  neither fixed (analysis is read-only); the owner decides at gate 2.