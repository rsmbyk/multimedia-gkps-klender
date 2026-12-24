# Research: the Media Library list must not redraw on an unchanged poll (spec 283)

## D1 — Guard at the library's media:status listener, by serialized payload equality

**Decision.** In `media-library.js`'s `media:status` listener, compare
`JSON.stringify(event.detail.online)` and `JSON.stringify(event.detail.transfers)` against
the `cloud`/`jobs` the rows were last drawn from; return early when both serialize
identically, otherwise adopt the new payloads and render as today.

**Rationale.** The listener is the only place that turns a poll into a library redraw, and
its inputs are exactly the two payloads that change what a row paints (cloud glyph/days and
transfer ring). Idle polls carry byte-identical payloads (the handoff re-parses the same
companion/Django JSON each cycle; `online` itself only refreshes every 60s), so equality is
stable idle and breaks the moment anything real moves — a deadline appears, bytes advance.
Measured: 4 replacements/5 idle seconds → 0, focus survives.

**Alternatives rejected.** Guarding in the handoff's `poll()` (skip its `render()` dispatch
when its whole state is unchanged): also steadies the transfer rail and the service-media
views, but changes three surfaces' repaint cadence for a one-surface report, and its
fingerprint must cover `files` too. Owner accepted the listener guard at gate 1 with this
fork named in the spec's Assumptions. Skipping render by timing (throttle to N seconds):
still blinks, just slower, and delays real updates.

**Provenance.** Source: `static/web/media-handoff.js:116-130,176` (2s poll → unconditional
dispatch), `static/web/media-library.js` listener + `render()` (`replaceChildren()` first).
Reproduced red/green in `tests/e2e/test_media_library_poll.py` and the live probe
(`preview/probe.py`).

## D2 — Verification: new E2E module + spec 148 neighbours

**Decision.** New `tests/e2e/test_media_library_poll.py` (node identity + focus survival on
identical dispatches; redraw on a changed `online`). Neighbours that must stay green:
spec 148's drawn-once/never-moves cases in `test_media_library.py`, spec 282's
`test_media_row_actions.py` (its glyph-arrival test exercises the same listener through the
real poll route), and the stage-keyboard media case.

**Rationale.** The behaviours are DOM-identity and focus facts — Playwright ground truth,
same harness as spec 282's module. Red was proven before the fix existed (identical
dispatches replaced nodes); the changed-payload test is the control that the guard is not
simply deleting the listener.

**Alternatives rejected.** Counting `render()` calls via a counter global: node identity is
the user-visible fact (blink = replacement) and needs no instrumentation in product code.

**Provenance.** Source: spec 148 (`specs/148-media-library-refresh-flicker/`), spec 282
testing pattern, probe numbers in `spec.md §UI/UX`.

**Unknowns remaining: 0.**
