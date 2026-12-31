# Contracts: the projector remembers where each PDF, deck, text, song, and passage entry was left

**Spec**: `specs/322-projector-entry-position-memory/spec.md` (Accepted — gate 1, 2026-12-31)

## Interfaces exposed by this slice

**none** — no HTTP endpoint, URL, template, CSS class, storage key or dependency is added or
changed. The behaviour is internal to the `projector.js` closure.

## Internal helpers (not public interfaces)

Defined in `static/web/projector.js` (research D001–D008): `positions` (closure map),
`positionKind`/`landingForEntry`/`entryLanding`, `rememberCurrent`, `rememberedPdfPage`,
`rememberPdfPage`, `clearEntryPosition`, and the trailing-rest completion check inside `move`.
They are private to the page script; no other file calls them.

## Unchanged contracts the plan relies on

- **Entry and screen islands** (`#projectorEntryData`, `#projectorScreenData`): `entries[]` carries
  `key`, `pk`, `version`, `title`, `content`, `type`, `label`, `untitled`, `start`, `end`, `baits`,
  `translation`, `verse_start`, `verse_end`; screens carry `entry_index`, `entry_key`, `blank`,
  `verse`, `split`, `split_total`, `bait`, `bait_rest` and media keys. No field is added or
  renamed (viewer `_projector_data` stays untouched).
- **Projector screen DOM** (`projector.html`): `data-screen`, `data-entry`, `data-entry-key`,
  `data-verse`, `data-split`, `data-split-total`, `data-bait`, `data-bait-rest`,
  `data-media-pdf`, `data-media-slides` stay as rendered. No template edit.
- **Display state** (`localStorage['gkps-display']`, `display-session.js`): fields and stamping
  unchanged; `gkps-display` keeps `{service, screen, on, translation, at, goto, session}`. The
  slice writes no new keys and reads `gkps-display` exactly as before (FR-004, FR-012).
- **BroadcastChannel messages** (`gkps-service-display`): `show`, `hide`, `release`, `flip`,
  `goto`, `update` keep their shapes; `show` adoption still calls `adoptService` and settles on
  the sent screen, now resolved through the remembered position (D008).
- **PDF loader** (`window.GKPSMediaPDF.load`, `.loadSlides`, `.paint`): called with the same
  arguments; the page passed to `paint` is the remembered page instead of always 1 (D006).
- **Display transitions** (`window.GKPSDisplayTransitions.decide`): pure function unchanged; the
  projector still calls it with old/new entries and screens, then reconciles page memory (D004).
- **Go To state** (`gkps-display.goto`, detour payloads): unchanged; `stepGoto`/`gotoBoundary`
  rules untouched (D008).
- **CSS/tokens and preview**: no selector, token, animation or markup change; the accepted static
  preview (`preview/index.html`) remains the visual reference only.
