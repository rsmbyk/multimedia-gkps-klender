# Research: Media Library row buttons hide again after the preview closes

**Spec**: `specs/304-media-row-preview-focus/spec.md`
**Unknowns remaining**: 0

## D001 — Restore focus to the row, not its hidden opener

- **Decision**: In `preview.js`'s dialog `close` handler, when the trigger
  carries `data-row-opener`, the restoration target becomes the enclosing
  `.media-library__file` row: `restoreQuietly(row)` for a pointer-opened
  preview, a plain `row.focus()` for a keyboard-opened one. Every other
  trigger restores exactly as today.
- **Rationale**: Measured on the real page, the pointer case ends with
  `document.activeElement` = the row (non-quiet), `row.matches(':hover')`
  false, buttons at opacity 1 / `pointer-events: auto`. The row's opener is
  `hidden` (`display: none`), so both `restoreQuietly(opener)` and the
  keyboard path's `opener.focus()` are no-ops; the browser's own
  dialog-close restoration then lands focus on the row the click had
  focused, without the quiet marker the paint rule needs to ignore it. The
  row is the list's real Tab stop (spec 282), so restoring there is both
  the honest target and the only focusable one.
- **Alternatives considered**:
  - CSS only, excluding quiet focus — measured insufficient: no element in
    the row ever receives `.focus-restore-quiet` today (the hidden opener
    cannot be focused to receive it), so the exclusion would never fire
    and the pointer case stays red.
  - Blur the row/opener on close — rejected: it discards DOM focus the
    keyboard model depends on, contradicting spec 058 ("keeps DOM focus
    without impersonating hover") and breaking US2's arrow-key walk.
  - Make the opener focusable-but-visually-hidden — rejected: it keeps
    focus on a shim with no visual identity, still breaks the row's
    Arrow-key handling after a keyboard-opened preview (the keydown
    handler branches on `target === row`), and adds a new visually-hidden
    pattern for one call site.
  - Fix inside `media-library.js` with its own `close` listener — rejected:
    listener order against `preview.js`'s handler becomes load-order
    dependent, and the keyboard/pointer distinction (`keyboardOpened`)
    lives in `preview.js`.
- **Provenance**: Playwright probe of the shipped page (spec 304 diagnosis
  run): pointer case state `{opacity: '1', pointerEvents: 'auto',
  hovered: false, activeIsRow: true, activeQuiet: false}`; keyboard case
  already ended on the row via native restoration, which this decision
  makes explicit and deterministic.

## D002 — Reveal on non-quiet focus, mirroring the Tata Ibadah rows

- **Decision**: Replace the row rule's plain `:focus-within` with the pair
  the entry rows use (spec 058): `.media-library__file:focus:not(.focus-restore-quiet)`
  for the row itself and
  `.media-library__file:has(:focus:not(.focus-restore-quiet))` for
  descendants (action buttons, service-use links, the keyboard-restored
  opener). Hover and the `hover: none` outright paint are untouched.
- **Rationale**: With D001 the row carries `.focus-restore-quiet` exactly
  when a pointer-opened modal hands focus back, so the exclusion fires for
  the reported path and only there: Tab/arrow focus, button focus, and
  keyboard-opened restoration carry no quiet marker and still paint. This
  is the treatment `.tatib__item`/`.tatib__eos` and `.entry__acts`
  already ship, so the Media Library row finally implements the
  ".entry__acts contract" its own comment claims.
- **Alternatives considered**:
  - `:focus-visible`-based reveal — rejected: it redefines R9's "holds
    keyboard focus" for every focus path (programmatic focus, restored
    focus) and the existing focus cases assert on plain focus; the repo's
    established signal for "restored, don't paint" is the quiet marker,
    not focus-visible heuristics that vary by input modality at close time.
  - A media-row-specific class toggled by `media-library.js` on close —
    rejected: a second signalling channel duplicating `gkpsFocus`, with
    the same load-order fragility as the rejected listener in D001.
- **Provenance**: `static/styles/design/components.css` spec 058 rules for
  `.tatib__item`/`.entry__acts`; `static/web/focus.js` marker lifecycle
  (cleared on Tab, so a following Tab into the row's buttons paints again
  through real button focus).

## D003 — Answer `/transfers` in the E2E companion mock

- **Decision**: The mock companion in `tests/e2e/test_media_row_actions.py`
  answers `GET /transfers` with `{"transfers": [], "retrying": []}`
  alongside its existing `/status` and `/files` answers.
- **Rationale**: Without it, every 2-second handoff poll fails on
  `/transfers`, dispatches `media:status` with `files=[]`, and the library
  exits every row — which is what made the pre-existing focus cases race
  (their comments already work around "a background status poll re-renders
  the list and can take the focus with it"). The real companion answers
  `/transfers` 200 with that shape, so the mock now mirrors the service it
  stands in for. Production code is untouched by this decision.
- **Alternatives considered**:
  - Leave the mock and shorten the new tests to beat the 2-second poll —
    rejected: it encodes the harness bug into every future case and keeps
    the existing focus cases flaky on slow machines (measured locally:
    the glyph case fails its 10s wait identically on unmodified code).
- **Provenance**: `static/web/media-handoff.js` poll (`local('/transfers')`
  in `Promise.all`, catch sets `files=[]`); local probe showing the photo
  row acquiring `row-exit` and leaving the DOM on the failed poll.
