# Preview: Search results layout, filter, and top-bar placeholder

**Spec**: `specs/303-search-results-placeholder/spec.md`
**Shape**: `static`
**Open**: `specs/303-search-results-placeholder/preview/index.html` (responsive comparison archived at `specs/303-search-results-placeholder/preview/responsive-options.html`)

## Run

```sh
none: open the file directly
node specs/303-search-results-placeholder/preview/probe.mjs   # headless Chrome probe (50/50 assertions)
```

## States to click through

| State | How to reach it | What to look for |
| --- | --- | --- |
| default (`#pvPh-results` loading) | open the file directly | two-region layout inside `.search-region`: main column left-shifted & centred beside `240px` `.search-aside` (`32px` gap); compact interactive `.search-home` prefilled with `"kasih"`, 3px `.pv-stagebar`, `Results for “kasih”` + pure skeleton groups, and `.search-aside` filter labels (`All`, `Alkitab`, `Kidung`, `Tata Ibadah`) with `24×12px` skeleton count bars |
| settled results & corpus filter | click **Settled (results)** in the floating dock, then click **All / Alkitab / Kidung / Tata Ibadah** in the right aside (or dock) | toggle between **Loading** and **Settled** — main column input, results column, and `240px` right aside align within `≤1px` (modulo 3px scrollbar delta); clicking a filter enters `#pvPh-results` with the selected filter pressed (`aria-pressed="true"`) and updates settled groups after load |
| origin transitions | click **From landing**, **From results**, or **From reading** while in **Loading** | `#pvPh-results` renders the same two-region top-pinned layout regardless of `html[data-home="landing"]` or `html[data-read="on"]` |
| interactive search bar mid-load | while in **Loading** (or **Simulate 1.2s search**), click clear ×, type a new query, and submit | input is pointer-interactive and clearable under `aria-busy="true"`, submitting mid-load supersedes the active placeholder query while preserving the selected corpus filter, and `.search-results` + `.search-aside` stay inert |
| Show more loading | click **Show more loading** (or click `"Show more"` in Settled mode) | settled results and `.search-aside` remain visible (no `#pvPh-results` / `#pvPh-bible`), 3px `.pv-stagebar` runs, and `.result-more` dims (`0.58`) and locks (`aria-disabled="true"`) |
| empty landing placeholder | click **Landing (#pvPh-search-home)** (or submit an empty query) | `.search-region` / `.search-layout` revert to `display: contents`, `.search-aside` hides (`display: none`), and 96px logo skeleton + empty field stay full-stage centred (`reading/R15` unchanged) |
| narrow / phone Option 3 (`≤820px` container & `390×844`) | resize browser to `≤960px` desktop or `390×844` phone and collapse the floating dock | `.search-aside` hides, `.search-main` takes full container width (`351px` on phone), `"Filter: <active>"` trigger button sits beside `"Results for “kasih”"` preserving `reading/R15` `164px` results top, and tapping it opens the `<dialog>` filter sheet |
| HTML escaping & long query | click **HTML chars** or **120 chars** under **Query preset** | special characters render literally without HTML injection; 120-char query stays within the padded `22px`/`92px` input box |
| theme & reduced motion | toggle **Dark / Light** and **Motion / Reduced** | design tokens switch cleanly; reduced motion stops the `.pv-stagebar::before` sweep while keeping the placeholder visible |

## Live or static

**Live** is served from the project: its own route, components and tokens, running.

**Static** is one or more HTML pages assembled from the project's real templates, class names, stylesheets, tokens and assets, opened directly. It is a preview, not a fallback — no reason sentence, and no server of its own.

**What a static page cannot show:** anything that fetches — server-rendered context, the API, uploaded media. A slice that changes one of those is previewed live.

## What is not a preview

A screenshot, a static image and a recording are not previews.
