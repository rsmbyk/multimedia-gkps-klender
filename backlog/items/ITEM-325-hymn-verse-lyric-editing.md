---
id: ITEM-325
status: done
title: 'Edit hymn-book verse lyrics when signed in to settings'
type: feat
priority: P1
effort: M
created: 2026-12-16
updated: 2026-12-16
spec: specs/303-hymn-verse-lyric-editing
branch: feat/303-hymn-verse-lyric-editing
pr: 764
issue: 765
closed_at: 2026-12-16
closed_reason: merged into develop via #764
bump: minor
release_version: 1.52.0
---

# ITEM-325: Edit hymn-book verse lyrics when signed in to settings

## Summary

When the owner is signed in at the hidden `/settings/` console (TOTP or
superuser password, same browser), a hymn-book song's verses on its reading
page gain the existing per-verse edit control — lyric text only. No add, no
delete, no reorder, for anyone. The songs REST API, which today accepts
unauthenticated writes to hymn verses (including renumbering), refuses every
hymn-corpus write — verse writes, hymn song writes, and hymn book or
`is_hymn_book` changes — so the reading page is the only path that can change
a hymn lyric.

## Notes

- Surface decision (owner, planning session 2026-12-16): reading page only;
  no new `/settings/` screens. `/settings/hymn-books/` stays a read-only
  directory.
- API decision (owner, 2026-12-16): refuse API hymn writes for everyone,
  owner included, rather than a lyric-only owner API path.
- Contracts and seams: specs/303-hymn-verse-lyric-editing/.

## Acceptance sketch

- Owner-signed-in browser: hymn song page draws the verse pencil (no grip,
  no Add verse); saving changes only `Verse.lyric`, bumps versions and logs
  activity; number/order unchanged.
- Anonymous, ordinary Django login, and expired owner session: hymn page
  and modal unchanged (no controls, saves refused).
- Owner add/delete/reorder of hymn verses: refused on web and in the modal.
- API: hymn verse/song/book writes 403 for everyone; reads and ordinary
  writes unchanged; refusals log zero activity rows.

## Links

- Spec: specs/303-hymn-verse-lyric-editing/spec.md
- Related items: ITEM-320 (spec 298, the settings console and activity log),
  ITEM-193 (spec 189, song-verse editing)
