# Preview — spec 293

**Tier**: static preview at `specs/293-in-place-list-updates/preview/index.html`
(open the file directly; it links the product's real
`static/styles/design/tokens.css` and `components.css` by relative path).

**Why static**: the change is client-side motion over markup the server already
renders. The preview shows the four row states with the product's real classes —
edited (`row-flash`), entered (`freshness-row-in` 180ms), exited (150ms
fade/scale, then removal, neighbours FLIP-slide), and a Media Library file row
leaving alone. The one proposed CSS addition, `.row-exit`, is inline in the
preview until Plan lands it in `components.css`.

**Why not live**: the live behaviour (no placeholder frame during a save's
refresh) can only be shown by the implemented `navigate()` path; the preview
demonstrates the motion, and the E2E frame sampler will prove the no-placeholder
claim at Converge.
