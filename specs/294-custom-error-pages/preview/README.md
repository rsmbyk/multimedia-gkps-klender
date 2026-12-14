# Static preview — spec 294

Open `index.html` directly in a browser (no server). It assembles the
maintenance notice's real markup and classes from
`static/styles/design/components.css` + `tokens.css` — the exact materials
the shipped template will use (spec 003 precedent) — with this slice's two
proposed additions (`.error__code`, `.error__home`) shown inline in a
labelled preview-only style block until Plan lands them in
`components.css`.

Reachable by hand: the 404 and 500 cards in full, the home link's hover,
focus-visible and active states (tab to it), and reduced-motion (the link
transition drops). The 403/400 cards are the same markup at their own
copy, tabled in `../spec.md` §UI/UX. What a static page cannot show —
which template answers which real error, and the JSON detail for machine
requests — is behaviour the tests carry, not pixels.
