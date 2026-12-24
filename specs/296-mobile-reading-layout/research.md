# Research — mobile reading layout revamp (296)

Phase 0 (SDD-11). Every design question the plan needs is decided below with
Decision / Rationale / Alternatives / Provenance. Items that remain are
measurements assigned to Tasks (audits with a named probe), not open design
choices — Phase 0 exits at zero unknowns on the questions below.

## D1 — The backdrop sheet is a bottom-anchored native `<dialog>`

- **Decision**: one `<dialog class="sheet">` pattern, `showModal()`, anchored to the viewport bottom by CSS, canvas fill, `--backdrop` scrim, top corners 20px, drag handle zone ≥28px at the top. No drag-to-dismiss physics in this slice: scrim tap, Escape, and choosing an action dismiss it.
- **Rationale**: the app's editors/preview/confirmations are already native dialogs, so stacking order, focus trapping, Escape ownership, and the parent-recede shadow (components.css `.editor:has(dialog[open])`) come for free and behave identically in nested stacks. A sheet that must open over an editor (pickers, preview-over-editor) needs top-layer semantics, which `showModal` provides in sequence.
- **Alternatives rejected**: a `popover` div like the picker menus — works, but has no modal focus contract of its own and would mean a second dismissal model; a routed full-screen page — violates HIG "avoid switching views" and loses the modal context the owner wants kept visible under the scrim.
- **Provenance**: owner direction (backdrop sheets throughout the walk); Material 3 Bottom Sheets component doc — modal bottom sheet "present[s] a set of choices while blocking interaction… an alternative to inline menus and simple dialogs on mobile devices", tap-outside dismisses; Material Dialogs doc — full-screen dialogs are the only dialogs over which other dialogs may appear (our nested stacks stay basic dialogs/sheets).

## D2 — Hold = long-press, 500 ms, cancels into scroll

- **Decision**: hold gestures (list rows, song verses) arm at 500 ms of pointer-down without meaningful movement. Movement beyond ~10px, `pointercancel`, leaving the row bounds, or the list scrolling cancels the hold. After the sheet/gesture opens, the release click is suppressed (no navigation, no edit modal). `contextmenu` is prevented on held rows. No haptics (web platform has no standard API in scope).
- **Rationale**: 500 ms matches Android's long-press convention and Material context-menu behaviour; movement-cancel is what makes hold coexist with list scrolling on the same surface.
- **Alternatives rejected**: shorter holds (300 ms) read as accidental during ordinary slow taps; drag handles or press-and-slide (extra chrome the owner removed by design).
- **Provenance**: Material Menu doc (context menus appear on press-and-hold); owner walk (hold for lists/verses, tap where the row is inert).

## D3 — The stage becomes its own scroller at ≤720px

- **Decision**: at ≤720px `.stage` is the scroll container: fixed below the toolbar (`top: var(--topbar-h)`, `bottom: 0`, `overflow-y: auto`, `overscroll-behavior: contain`), with `scroll-padding-top: var(--topbar-h)` so anchored jumps (verse search targets) land below the toolbar. Document scroll at ≤720px is thereby inert for the stage.
- **Rationale**: the `:root` scrollbar track spans the full viewport height and cannot be inset; padding moves content, never the track (verified in components.css: `:root::-webkit-scrollbar` rules, `.topbar` fixed at 58px). A stage scroller's track naturally starts at the toolbar's bottom edge.
- **Alternatives rejected**: hiding the stage scrollbar on phone (owner asked for containment, not removal; the custom 3px bar is a design-language element, spec 270); keeping document scroll and drawing a fake scrollbar (two scroll truths, breaks anchoring probes).
- **Risks owned by Tasks**: search-home centring (R15 measures against `100svh` and stage paddings — must be re-derived for the scroller), placeholder absolute offsets (specs 243/245 assume document scroll), `scrollbars.js` document-target handling. Each gets a probe in the fit audit.
- **Provenance**: owner request ("scrollbar goes past the toolbar on mobile… fix it")

## D4 — Toolbar identity heights are token-driven per page kind

- **Decision**: single-line identity (Bible) keeps `--topbar-h: 58px`. Two-line identity (Tata Ibadah name+date, song title+songbook) sets `--topbar-h: 66px` (preview measurement) for that page kind; every offset already derived from the token (drawer tops, stage padding, D3 scroller top) follows automatically. Logo is not drawn on identity pages (Clarify, 2026-12-14); ellipsise with the existing one-line rules.
- **Alternatives rejected**: one fixed taller toolbar everywhere (wastes 8px on Bible/search at 320px height); a second sticky title bar under the toolbar (two bars to reason about in every offset).
- **Provenance**: owner walk + Clarify; preview frames 1 and 5.

## D5 — Modal fit is repaired by mechanism, chosen by audit probe

- **Decision**: Tasks begin with a fit audit (geometry probes at 320×568 / 390×844, portrait + landscape, keyboard simulated via visual-viewport resize where possible) over the dialog matrix in FR-015. Repairs pick the smallest mechanism per dialog from: `dvh` units instead of `vh` (Preview, date calendar), internal `overflow-y: auto` on the large frame's content (today `overflow: hidden`), a textarea minimum height so the growing field cannot collapse the action row, `interactive-widget=resizes-content` + `viewport-fit=cover` in the viewport meta (with safe-area padding on sheets/dialogs), and nested-child width caps. No mechanism is picked in Plan beyond the candidate list; the audit's failing probe picks it.
- **Rationale**: "large modal is broken" and "nested modals kinda broken" are owner reports without captured symptoms; prescribing CSS here would guess. The candidate mechanisms are the known phone tells from `mobile-native` (100vh vs dvh, keyboard covering pinned actions, overflow-hidden clipping).
- **Provenance**: owner reports; components.css current values (`100vh` in `.preview`, date calendar, video frame; `overflow: clip` + `overflow: hidden` content in the large frame); viewport meta today is `width=device-width, initial-scale=1` only.

## D6 — Picker sheets reuse the existing menu DOM and outcomes

- **Decision**: at ≤720px the existing `.editor__picker-menu` popovers restyle into bottom sheets (same open/commit/cascade/keyboard code paths; only presentation changes). Book/Song: the existing search input node is lifted into the sheet's pinned head while open (the same node-moving pattern `preview.js` already uses for identity), so one input and one filter state exist. Chapter/Verse menus: options render as a number grid; the in-menu filter input is not drawn at ≤720px (grid replaces it; revisit only if Psalm-scale lists probe badly). Date: the existing calendar popover becomes a centred modal card at ≤720px with pending-selection state — day tap highlights, OK commits, Cancel/Escape discards.
- **Rationale**: specs 210/238/273 behaviour (filtering, grouping, cascades, keyboard model) is battle-tested; duplicating it in a second sheet implementation invites drift. Presentation-only divergence matches how the menus already restyle per width.
- **Alternatives rejected**: native `<select>` presentation on phone (already in the DOM hidden): free OS picker, but loses grouping, search, both-names rows, and cascade timing; a second dialog implementation per picker (four behavioural copies).
- **Provenance**: owner-approved direction from the inline picker preview; Material exposed-dropdown + modal bottom sheet docs; Apple HIG (list for large sets, picker only for medium lists — our number sets are grids, not wheels, per the chapter-sidebar decision).

## D7 — Two-tap gaps are a coarse-pointer state in `preview.js`

- **Decision**: when `(pointer: coarse)` matches, the first click on an editable gap arms it (today's hover paint via a class) and returns without saving; a second click on the same gap runs today's save path. Arming clears on any other gap tap (moves), a tap elsewhere in the preview, preview-body scroll, mode change, or dialog close. Pointer-fine behaviour is byte-identical to today.
- **Rationale**: capability media query over width — the defect is "no hover", which is a pointer property, and the same code path then serves touch laptops/tablets consistently. Width would strand coarse-pointer devices above 720px.
- **Alternatives**: width-gated reveal (rejected: splits by viewport instead of capability); always-visible gap labels on phone (rejected: permanent noise between every line, against the owner's reveal-then-confirm ask).
- **Provenance**: owner walk; components.css gap rules are `:hover`/`:focus-visible` only today.

## D8 — Sheet/picker rows are ≥44px, search text ≥16px, at ≤720px

- **Decision**: sheet option/action rows min-height 44px (preview uses 48px for list options); picker search inputs render at 16px text at ≤720px to stop iOS focus-zoom; triggers keep ≥44px tall where restyled. Desktop metrics (34px option rows, 14px inputs) unchanged.
- **Provenance**: Material touch-target/drag-handle guidance (48dp), HIG-consistent 44pt, app `--btn: 44px` token; owner preview approval.

## Open items explicitly assigned (not unknowns)

- Reproduce the large-modal and nested-modal breakage with probes; the failing probe selects the D5 mechanism (Tasks: audit task per dialog family).
- Confirm R15 landing centre under D3's scroller and D4's heights (probe in SC-003).
- Psalm 119 (150) and 176-verse picker grids: probe scroll behaviour; add a filter only if the probe shows targeting pain (D6).
- Real-hardware pass list (keyboard/dvh/sticky-hover/safe-areas) recorded as `manual` rows in `plan.md`, mirroring `mobile-native`'s emulation limits.
