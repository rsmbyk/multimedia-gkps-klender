# Research: Media Library file-row actions and click-to-preview (spec 282)

## D1 — Open the file in the existing entry Preview dialog, fed a per-file payload

**Decision.** A row click (or Enter/Space on the focused row) dispatches a click on a hidden
`[data-preview-open]` opener carrying the file's SHA-256; the row builder also emits a
`.entry__preview-src` template for that SHA whose markup mirrors the media branches of
`reading/_preview_src.html` (filename as title). `static/web/preview.js` then does everything
it already does for a service entry: copies the payload, sizes the image dialog, loads bytes
through `GKPSMediaImage` / the audio, video and PDF/slides loaders, paints the family's
unavailable state on failure, and closes on Escape/backdrop with playback teardown.

**Rationale.** `#previewModal` and `preview.js` already ship on the Media Library page via
`reading/base.html` (`_preview_modal.html` is included there and `preview.js` is loaded), and
preview.js early-returns only when the dialog is absent. A library file is the same identity
the entry payload consumes (SHA-256, family, filename), so one payload shape serves both.

**Alternatives rejected.** A new media-only dialog in `media-library.js` would duplicate five
loaders, sizing, unavailable states and close behaviour. Showing bytes through a bare `<img>`/
`<object>` would lose the PDF/slides page machinery and the audio/video players entirely.

**Provenance.** Source: `static/web/preview.js:497-534` (the `[data-preview-open]` delegated
handler), `multimedia/web/templates/reading/_preview_src.html:2-58` (per-family payloads),
`multimedia/web/templates/reading/base.html:472,505` (dialog + script on this page). Measured
working in the gate-1 preview probe (dialog opens, `is-image-preview`, mocked PNG loads).

## D2 — Repair the grid around the drawn group, with explicit placement

**Decision.** The row grids as `42px minmax(0,1fr) auto` (40px at ≤600px): icon, main, and
the `.media-library__acts` group as one flex row (`gap: 8px`). Every cell also carries an
explicit `grid-column` and `grid-row: 1`, and the script appends icon, actions, main so the
DOM (Tab) order is row → actions → service-use links while the columns place the cells
visually.

**Rationale.** The shipped defect is a four-column grid (`42px … 66px 42px`) against three
children with an unstyled group: the group lands in the 66px column, its buttons stack
(measured 76px tall, centres 38px apart vertically), and the last column stands empty. During
the preview an intermediate candidate (explicit columns, auto rows, reordered DOM) split into
two implicit grid rows — icon+actions above main, 151px rows — measured and fixed by pinning
`grid-row: 1` on all three cells; that is why placement is fully explicit.

**Alternatives rejected.** Splitting the group back into two grid children (cloud column +
remove column) would undo the spec 276 grouping the script deliberately drew, and would fight
the hover reveal (one group, one opacity contract). Keeping DOM order icon/main/actions and
accepting links before buttons in Tab order contradicts the owner's stated keyboard path.

**Provenance.** Source: `static/web/media-library.js` `row()` (three children),
`components.css` `.media-library__file` rules (base and the later handoff override — both
updated so no cascade layer keeps the four-column shape). Probe before/after boxes in
`spec.md §UI/UX`.

## D3 — Buttons reveal on hover/focus-within, always on touch; the glyph stays

**Decision.** `.media-library__acts :is(.media-library__cloud-button, .media-library__remove)`
paints at `opacity: 0` with `pointer-events: none` at rest, space reserved; row `:hover` and
`:focus-within` restore opacity 1 and pointer events; `@media (hover: none) and (pointer:
coarse)` shows them outright. The available-online glyph and days are not buttons and are
never hidden (Clarify answer). The row's hover fill is `var(--icon-hover-bg)` with
`background-color var(--ease)`; on an unused row the fill replaces the tint while the 3px
left border stays.

**Rationale.** This is verbatim the `.entry__acts` contract the Tata Ibadah entries ship
(opacity 0 at rest, item hover / `:has(:focus…)` reveals, touch always shows), and the hover
fill is the token spec 239 already bound to this page's controls. Reserving the seats means
the reveal moves no box — measured identical row/acts/button boxes rest → hover in both
themes. The protected remove button keeps its inline `visibility: hidden`, which the opacity
reveal cannot resurrect.

**Alternatives rejected.** `visibility`/`display` hiding would collapse the reserved seats and
shift rows on reveal, and would also drop the buttons from the Tab order the keyboard model
needs. Hiding the glyph too was the Clarify alternative the owner declined.

**Provenance.** Source: `components.css` `.entry__acts` rules and its touch media query;
spec 239 (`media-library/R6`) for the fill token. Probe: rest opacity 0/`none`, hover and
focus 1/`auto`, touch 1 at rest, both themes.

## D4 — One list stop: roving tabindex on rows, local arrow handling, no new ARIA role

**Decision.** The script owns the list's tabbability: the focused row (`focusedSha`, preserved
across re-renders) carries `tabindex="0"`, other rows `-1`; only the focused row's first
enabled action button is a Tab stop. Row keydown (target is the row itself) handles
Arrow Up/Down and Home/End between rows and Enter/Space to open the preview; inside the
actions group, Arrow Left/Right and Home/End walk the enabled buttons and move the holder
stop. The actions group carries no `role="group"`/`data-nav-group` marking. Rows gain no new
ARIA role.

**Rationale.** This is the owner's Clarify model verbatim. `stage-nav.js` cannot express it:
its groups walk Left/Right/Home/End only, its members are links/buttons/fields (a focusable
row div is not a member), and its observer re-syncs a holder stop into every group it finds —
keeping the spec 276 marking on each row's actions would reinstall one stop per row and fight
the roving writes. A listbox role was rejected because `option` children may not contain
interactive elements and these rows contain links and buttons; `role="button"` on the row
would swallow them the same way. Tabindex + keys, with the filename text as the focused
content, is the honest minimum for this slice.

**Alternatives rejected.** A Preview button in the group (the gate-1 candidate before
Clarify): measured 124px actions column and ~28px taller rows at 390px, and the owner chose
the row model instead. Extending `stage-nav.js` with Up/Down axes: a shared-helper change
affecting every stage group, for one list's benefit, mid-slice.

**Provenance.** Owner decision at Clarify (spec.md §Clarifications), 2026-12-12. Source:
`static/web/stage-nav.js` (group/member/observer semantics), spec 276's keyboard model in
`docs/spec/reading.md`. Probe: row tabindexes `[0,-1,-1]`, Arrow Down, Enter opens, Tab →
cloud button, Arrow Right → remove and back.

## D5 — Payload markup mirrors the template, built with escaping

**Decision.** `previewMarkup(file)` in `media-library.js` returns the same markup shapes as
`_preview_src.html`'s five media branches, with the filename HTML-escaped (`& < > "`) wherever
it is interpolated and the SHA-256 inserted verbatim (the companion/backend only ever mints
64-hex identities; `preview.js`'s loaders validate the same shape).

**Rationale.** `preview.js` reads the payload as `textContent` and copies it into the dialog,
so the script-template element is the correct vehicle; building the nodes as DOM instead
would not survive that copy. Filenames come from the companion's index and can contain
markup-significant characters, hence the escaping the template gets from Django's
autoescaping for free.

**Alternatives rejected.** A new Django endpoint rendering payloads per file: the library
page's data already arrives client-side from the companion, and a server round-trip per row
would add an interface for no new information. Reusing a service entry's payload by SHA
lookup: a file may be unused by any service, and two entries can title it differently — the
library preview names the file itself.

**Provenance.** Source: `_preview_src.html` media branches; `preview.js:508-510` (payload
lookup and copy).

## D6 — Verification: new Playwright module against the mocked companion

**Decision.** User-visible acceptance lands in a new `tests/e2e/test_media_row_actions.py`
(transactional rows in `spec.md`'s traceability become red-first E2E under the repo's TDD
deviation), written against the gate-1 probe's companion-mock pattern: two/three mocked files
(used + available-online, unused + protected, plain), Django references intercepted, bytes
mocked for the image. The spec 276 stage-keyboard media-library case and the existing
media-library click sites are updated in the same slice (hover first), because FR-008
supersedes that grouping for this list and resting buttons no longer take pointer events.

**Rationale.** The probe already proved every number with this harness shape; the E2E module
freezes them as regression tests. Red-first is demonstrable here: stashing the two static
files returns the shipped layout, against which the new tests fail on boxes, opacity and
dialog-open assertions.

**Alternatives rejected.** Extending `test_media_library.py` in place: it is already large
and organised by feature page rather than by row behaviour; a focused module mirrors spec
239's `test_media_filter_pill_hover.py` precedent. DOM-only unit assertions: the behaviours
are computed-style and hit-testing facts, which is exactly Playwright's ground.

**Provenance.** Source: `tests/e2e/test_media_library.py` companion mock, spec 239's plan
(D6-equivalent testing note), repo TDD deviation in `docs/PROCESS.md`.

**Unknowns remaining: 0.**
