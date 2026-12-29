# Data Model: the projector page and the reading page select only the texts the owner named

**Spec**: `specs/318-projector-selection/spec.md`

## Entities

n/a — no persisted entity, model, migration, template or API change. The
slice changes two stylesheets (`projector.css`, `components.css`).

## Invariants

- Outside an editable text field, every word painted on the projector page
  resolves to `user-select: none`; the two search fields
  (`#entry-list-search`, `#projectorFindInput`) resolve to `text` (FR-001,
  FR-003, FR-004, FR-005).
- On the reading pages, the shell (`aside.rail`, `aside.panel`,
  `aside.chapters`), the Filter sheet dialog (`dialog.search-sheet`), the
  reading header's controls, the service add-row and entry-action labels and
  the entry preview modal's break and mode labels resolve to `none`; the
  header's eyebrow and title, the reading text, the desktop filter panel
  (`aside.search-aside`) and the fields `#bookFilter`, `#songFilter`,
  `#searchQuery` resolve to `text` or `auto` (FR-007 to FR-015).
- The existing unselectable verse number (`.v__n`), the existing rail rule
  (`.rail, .topbar, .drawer-backdrop`, spec 138) and the ≤720px
  `#readBody .v, #readBody .v__text` rule are unchanged (FR-010, FR-016).

## Not modelled

- Selection ranges, clipboard contents and keyboard shortcuts: browser
  behaviour over the computed `user-select`, not state this slice owns.
- `.entry__empty-actions`, `.entry__plus` and `.sheet__title`: deliberately
  outside the unselectable set (research D003).
