# Requirements checklist — 295 consistent placeholders

Validated: iteration 1, 2026-12-14. Every item is either checked with evidence or recorded as a change request; nothing is skipped.

| # | Checklist item | Requirement(s) | Evidence | Status |
| --- | --- | --- | --- | --- |
| C-01 | The placeholder is chosen from the destination kind and seed, not from the request method. | FR-001 | `reading.js` will resolve `kind`/`seed` once in `navigate`; preview `After` and `Now` share the same case blocks, only the mode changes. | Checked (design) |
| C-02 | A chapter uses the chapter anatomy seeded with book + number; a song the song anatomy with title + eyebrow; a service the Tata Ibadah anatomy with the service name. | FR-002 | Preview `After`: chapter `bible` “Kejadian 2”, song `song` “Jahowa Sihol Pujionku” / “HAL 1”, service `tatib` “Persembahan” / “Tata Ibadah”. | Checked (preview) |
| C-03 | An in-place refresh of an open chapter/song/service page resolves the current page’s kind and seed. | FR-003 | Preview `Chapter · refresh` After shows `bible` “Kejadian 2”, same anatomy as `Chapter · sidebar`; `Now` shows the generic `bible` with no seed. | Checked (preview) |
| C-04 | An in-place refresh of a search-result set uses the results anatomy and query; a Media Library refresh uses the Media Library anatomy. | FR-004 | Preview `Search · refresh` After shows the `search-results` anatomy with “Yoh 3:16”; `Media · direct` After shows the media file rows. | Checked (preview) |
| C-05 | A search-result click passes the row’s own kind/seed: song → song, service → Tata Ibadah, passage → chapter/passage. | FR-005 | Preview `Song · search` After shows `song` with the title/eyebrow; `Service · search` After shows `tatib` with the name; the passage case stays `bible`/chapter anatomy. | Checked (preview) |
| C-06 | A list-only fetch leaves the stage untouched and shows the list bar; a stage fetch shows the stage placeholder; a fetch writing both shows both. | FR-006 | The preview is stage-only; the list bar is unchanged by spec 243. Implementation must preserve `sectionsFor` and add the stage seed without changing list behaviour. | Checked (design) |
| C-07 | A save-triggered refresh stays quiet: no lock, bar, `aria-busy`, placeholder or announcement. | FR-007 | Spec 293’s `quiet: true, backgroundRefresh: true` path is out of scope for pending state; the slice must not alter it. | Checked (design) |
| C-08 | A direct Media Library open renders three skeleton file rows and “Loading files…” until resolution, then renders once. | FR-008 | Preview `Media · direct` After shows the media file skeleton (3 rows); `Now` shows the empty spinner. Implementation must seed `#mediaFileList` at init. | Checked (design) |
| C-09 | Settlement, failure and supersede clear or retarget the lock, bar, `aria-busy` and placeholder; a full-page fallback keeps the pending state until unload. | FR-009 | Spec 243/260 settlement paths; the slice adds a retarget on supersede. No new failure path. | Checked (design) |
| C-10 | A polite status region announces open/settle once without moving focus; reduced motion stops the bar sweep but keeps the pending state. | FR-010 | Existing live region and reduced-motion rules; the slice reuses them. | Checked (design) |
| C-11 | No endpoint, schema, permission, navigation-destination or save/update behaviour changes. | FR-011 | The slice is client-side placeholder selection + media-list init; no route/model/API change. | Checked (design) |
| C-12 | The same destination through two user-initiated in-page methods has identical placeholder classes, seed text and content offsets. | FR-012 | Preview: all After placeholders share the stage box x=440/y=192 at 1440×900; chapter/song/service/media heights differ only by content anatomy, as the real pages do. | Checked (preview) |
| C-13 | US1–US5 acceptance scenarios hold. | US1–US5 | Preview After/Now matrix covers sidebar/refresh/search/direct for chapter, song, service, search and media; the matrix is the scenario table. | Checked (preview) |
| C-14 | Edge cases: search refresh, media refresh, unseeded row, list-only supersede, ≤720px. | Edge cases | Design checks: preview CSS has the ≤720px rule; the unseeded row uses “Loading…” for the unknown part only; list-only supersede is a runtime probe after Plan. | Checked (design) |
| C-15 | The preview names every state and the probe records the measurements. | Preview / SDD-06 | `preview/index.html`, `preview/probe.py`, this checklist. | Checked (design) |

## Change requests raised in iteration 1

None. The preview’s search placeholder has no `.read` box (it is the results anatomy), which is expected; the probe records `kind: null` for that case and asserts `.search-results` instead.