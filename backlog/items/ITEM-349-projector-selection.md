---
id: ITEM-349
status: done
title: 'The projector page and the reading page select only the texts the owner named'
type: feat
priority: P2
effort: S
created: 2026-12-28
updated: 2026-12-29
spec: specs/318-projector-selection
branch: feat/318-projector-selection
pr: 1024
issue: 1023
closed_at: 2026-12-29
closed_reason: merged into develop via #1024
bump: patch
release_version:
---

# ITEM-349: The projector page and the reading page select only the texts the owner named

## Summary

On the projector page a drag, a double-click or `Ctrl+A` highlights the page's own
text — the screen head and lines, the corner cue, both panels' labels and rows, the
shortcuts sheet, the empty notice — and `Ctrl+C` puts that text on the clipboard.
Make the page unselectable, leaving only the search fields inside the Service entries
and Go To panels selectable and copyable.

On the reading page the same gestures sweep up the shell around the stage: the
sidebar list's headings and rows, the chapter rail's numbers and titles, the header's
controls and the service's button labels. The owner's full selection map (2026-12-29)
names what stays selectable region by region: the reading header's eyebrow and title
(everything else in the header not), search (everything selectable except the Filter
sheet dialog — the desktop filter panel stays selectable), the reading content (Bible
and songs all texts; service all texts except the add-row button labels and the entry
action button labels), and the entry preview modal (everything selectable except the
Add break / Remove break labels and the break-mode switch labels). The main rail
already carries `user-select: none` (the long-press rule on `.rail, .topbar,
.drawer-backdrop`); the search fields inside the shell (`#bookFilter`, `#songFilter`)
keep selection and copy.

## Notes

- Owner instruction (2026-12-28), naming the first surface for selection control:
  "the easiest one: projector page. nothing is selectable or copiable here, except
  the fields inside the entry list and go to panels".
- Owner instruction (2026-12-28), after gate 1 asked for the whole set:
  "everything on the main rail, sidebars, and chapter rail are not selectable,
  except for the texts inside search fields" — the reading page's shell.
- Owner instruction (2026-12-29 01:22), the full selection map: "reading header:
  eyebrow, title. everything else is not selectable / search everything is selectable
  except the filter sheet / reading content: - bible: all the texts - songs: all the
  texts - service: all the texts, except the add row button's labels and the service
  entry action button's labels / preview modal: the add break and remove break label
  are not selectable, the break mode switch labels are not selectable".
- Measured in headless Chromium 159 against the real projector stylesheets,
  1440×900: today `Ctrl+A` selects 157 / 245 / 237 / 355 / 93 characters in the
  service / entries / Go To / shortcuts / empty states and `Ctrl+C` copies them;
  with the proposal every state reads 0 and the clipboard is unchanged. The two
  fields select and copy identically before and after.
- Measured against the real reading stylesheets on the rewritten preview, 1440×900:
  `Ctrl+A` outside a field selects 684 / 400 / 640 / 427 characters in the Bible
  chapter / song list / Tata Ibadah / search results states and 506 / 198 / 207 / 427
  after — the stage's text alone on the first three (the search results unchanged:
  the desktop filter panel stays selectable, "Semua" in both). A drag from the sidebar
  heading to the last book name selects 82 characters before and 0 after; a
  double-click on the heading `PERJANJIAN ` (11) → 0. The header's eyebrow and title
  still select (`ALKITAB `, `Matius `); a drag from the eyebrow across the title
  takes 24 characters after where 36 included the Undo/Redo history. The service's
  texts still select (`Haleluya`, `Nyanyian `, `DOA`); its add-row and entry-action
  labels (`+ Text`, `+ Song`, `+ Add option`, `Preview`, `Edit`, `Delete`) are in the
  640 characters before and gone from 207 after; the phone action sheet 51 → 17
  ("Nyanyian Pembuka" alone). The entry preview modal 194 → 145 editable ("Remove
  break", "Add break", "Multi-line", "Single-screen" gone), 183 → 145 with the
  read-only "Custom breaks" footer; double-clicks `Remove `, `Add `, `Multi`,
  `Single`, `Custom ` → 0. The Filter sheet open: `Ctrl+A` 64 → 0 (77 copied → the
  clipboard's 8-character sentinel), drag 62 → 0, double-clicks `Filter ` / `Semua`
  → 0. Phone 390×844: Bible 143 → 73, Tata Ibadah 378 → 207. `#bookFilter`,
  `#songFilter` and `#searchQuery` still select and copy by drag and `Ctrl+A`;
  typing replaces a selection as before.
- The projector's two fields are the only text inputs on that page
  (`#entry-list-search`, `#projectorFindInput`).
- Defaults recorded for gate 1: "the filter sheet" is the phone Filter sheet dialog
  and the desktop filter panel (`aside.search-aside`) stays selectable; the read-only
  footer "Custom breaks" is included with the break-mode labels; the phone action
  sheet's actions are included with the entry-action labels; `.v__n` and the ≤720px
  verse rule stay unchanged.
- Gate 1: owner answered "Changes needed — I'll say what" twice (2026-12-28, then
  2026-12-29 01:22 with the full selection map). The map was folded into spec 318 at
  Specify (2026-12-29); the owner then accepted gate 1 ("Accept — go on to plan it"),
  with the defaults recorded above standing uncorrected (the phone Filter sheet alone
  unselectable, the read-only "Custom breaks" footer, the phone action sheet, the
  header's "everything else", `.v__n` and the ≤720px rule). Spec 318 is Accepted
  (gate 1, 2026-12-29); the card stays in Backlog until the owner moves it to Ready
  (BRD-04); Plan begins.

## Acceptance sketch

- Drag, double-click and `Ctrl+A` select nothing in every projector state; a copy
  after that leaves the clipboard unchanged.
- On the reading page, `Ctrl+A` outside a field selects the stage alone on Bible,
  song and Tata Ibadah pages; the header's eyebrow and title still select while its
  buttons, edition switch and edit history do not; the search results (with the
  desktop filter panel) still select while the Filter sheet does not; the reading
  text selects as today except the service's add-row and entry-action labels; the
  entry preview modal's break and mode labels do not select.
- The search fields inside the shell (`#bookFilter`, `#songFilter`) and
  `#searchQuery` still select by drag and `Ctrl+A` and copy exactly what is selected;
  typing replaces a selection as before.
- Every existing projector shortcut and click, and every reading Tab stop, arrow walk
  and filter, behaves as today.

## Links

- Spec: specs/318-projector-selection/spec.md
- Related items: —
