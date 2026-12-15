# Preview: Hidden authenticated app settings page

**Spec**: `specs/298-app-settings/spec.md`
**Shape**: `static`
**Open**: `specs/298-app-settings/preview/index.html`

## Run

```sh
none: open the file directly
```

## States to click through

| State | How to reach it | What to look for |
| --- | --- | --- |
| default | Open `preview/index.html` (`TOTP default` on `Sign in`) or switch to `General` / `Bible translations` / `Hymn books` / `Activity logs` / `Security` | Centred `384px` sign-in card defaulting to the 6-digit TOTP field + `Sign in with password` toggle (no `superuser` or `Django` text); two-column `248px` sidebar (`General`, `Bible translations`, `Hymn books`, `Activity logs`, `Security`, footer `Sign out`) + empty overview `General` card + seeded rows (`—` added) on `Bible translations` and `Hymn books` + chronological `Activity logs` table (`Time` in `Asia/Jakarta` `YYYY-MM-DD HH:MM`, `IP address`, `Object`, `Action`, `Target`) with action badges |
| password fallback | On `Sign in`, click `Sign in with password` (or `Password mode` / `Password invalid` in the preview bar) | `Username` + `Password` fields with `Sign in` button and `Use authenticator code instead` toggle back to TOTP |
| dated rows | Switch to `Bible translations` or `Hymn books` → click `With dated row` in the preview bar | Seeded rows with `—` beside a sample newly added row showing a formatted `Asia/Jakarta` timestamp (`2026-12-15 21:20` / `2026-12-15 21:35`), monospace short-code/short-name pills, right-aligned tabular `Songs` and `Total verses` counts, and hover row tint |
| filters / pagination | Switch to `Activity logs` → click `Filtered` or `Paginated` (or click the `IP address`, `Object`, or `Action` column header to open its multi-select checkbox popover in place, check items, click `Apply` / `Reset` or top-bar `Clear filters`, and use top or bottom `Previous` / `Next`) | Multi-select `IP address` (populated strictly from the distinct IPs on the current page, unioned with any active selections and updating as you step between pages 1, 2, and 3, plus `— (Unknown)` when present or `No IPs on this page.` when empty), `Object` (`Songbook`, `Song`, `Song verse`, `Service`, `Service entry`, `Choice option`), and `Action` (`Created`, `Edited`, `Deleted`) checkbox popovers opening directly from their `<thead>` column headers (with active count badge), `Apply` + per-column `Reset`, top-bar `Clear filters`, `Created`/`Edited`/`Deleted` token badges, monospace IP addresses, and synchronized top + bottom `Showing 51–100 of 125 logs (Page 2 of 3)` pagination bars |
| empty | Switch to `Bible translations`, `Hymn books`, or `Activity logs` → click `Empty` or `Filtered empty` in the preview bar | Centered `No Bible translations available yet.`, `No hymn books available yet.`, `No activity logs recorded yet.` (table & pagination hidden), or `No activity logs match the selected filters.` (`<thead>` column filters + top-bar `Clear filters` kept visible and unclipped above the empty message) |
| qr popup | Switch to `Security` → click `Show QR code` (or `QR popup` in the preview bar) | Native modal `<dialog>` (`440px` max-width, `var(--backdrop)` scrim) showing white `#FFFFFF` `16px` quiet-zone frame around `192×192` QR SVG (`#111111` modules), selectable monospace `Manual setup key`, and `Close` button (closes via `Close`, `Escape`, or backdrop click) |
| not configured | Switch to `Security` → click `Not configured` in the preview bar | `TOTP status: Not configured`, `Show QR code` hidden, and concise helper note naming `manage.py generate_settings_totp` and `APP_SETTINGS_TOTP_SECRET` |
| error | `Sign in`: `TOTP invalid`, `Password invalid`, `Rate limited`; `Security`: `QR error` | Red `--danger` border / `role="alert"` message (`Invalid code. Please try again.`, `Invalid credentials. Please try again.`, `Too many attempts. Try again in a few minutes.`, or `Unable to load QR code. Please try again.`) |
| loading | Click `Submitting` (`Sign in`) or `QR loading` (`Security`) | Disabled submit button (`Verifying…` / `Signing in…`) or `<dialog>` showing `Loading QR code…` |
| hover / focus / active | Hover, Tab onto, and press inputs, `Verify`/`Sign in`, mode toggle, sidebar links, table rows, `Show QR code`, modal `Close`, and `Sign out` | Token-based hover (`--p-hover`, `--icon-hover-bg`, `--danger-wash`), `--focus` focus-visible rings, and `--p-press` / `--row-press-wash` active fills |
| theme | Click `Light` / `Dark` in the preview bar | Full `tokens.css` light/dark palette switch across card, table, badges, `<dialog>`, sidebar, inputs, alerts, and buttons (QR frame keeps `#FFFFFF` quiet zone) |
| responsive | Resize viewport to `<= 720px` and click the `40×40` hamburger icon | Fixed `52px` topbar, `248px` slide-in sidebar drawer with `var(--backdrop)` scrim (closes via backdrop click or `Escape`), compact `IP address`, `Object`, and `Action` filter header strip above stacked `Activity logs` cards (with card-bounded popover menus) and stacked top/bottom pagination controls, stacked mobile `Bible translations` and `Hymn books` table cards with column labels, stacked `Security` rows, full-width responsive modal |

## Live or static

**Live** is served from the project: its own route, components and tokens, running.

**Static** is one or more HTML pages assembled from the project's real templates, class names, stylesheets, tokens and assets, opened directly. It is a preview, not a fallback — no reason sentence, and no server of its own.

**What a static page cannot show:** RFC 6238 TOTP code verification, Django superuser credential verification (`is_active and is_superuser`), rate limiting, `HttpOnly` 24-hour inactivity session expiry and credential-rotation invalidation, `Cache-Control: no-store` / `X-Robots-Tag: noindex, nofollow` headers, on-demand CSRF-protected `POST /settings/security/totp-qr/` SVG generation from `APP_SETTINGS_TOTP_SECRET`, `MAINTENANCE_MODE` bypass, `/admin/` returning 404, persistent create/edit/delete activity logging across web editors and REST API endpoints for songbooks, songs (plus `verse_reorder`), song verses, services, service entries, and choice options (plus reverse-proxy IP resolution), and live database queries + migrations (`bible.Version` backfill, `songs.Book.created_at` + active song/verse aggregations, and `ActivityLog` table).
