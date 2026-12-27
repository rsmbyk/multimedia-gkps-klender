---
id: ITEM-307
status: done
title: 'Share online fails for local files the server has never registered'
type: fix
priority: P1
effort: S
created: 2026-12-13
updated: 2026-12-13
spec: specs/285-share-unregistered-media
branch: fix/285-share-unregistered-media
pr: 730
issue: 728
closed_at: 2026-12-13
closed_reason: merged into develop (PR #730)
bump: patch
release_version: 1.52.0
---

# ITEM-307: Share online fails for local files the server has never registered

## Summary

The Media Library's Share online button fails with the alert `Unexpected token '<',
"<!DOCTYPE "... is not valid JSON` for any companion file Django has no `MediaIdentity` for.
Identities are created only when a media entry is saved, but files also reach the companion
without a save (slides preview-import, direct import), so on the reporting machine 6 of 15
library files — every unused one, including `sample.pptx` at the top — cannot be shared at
all. The begin endpoint 404s with an HTML page and the client's unconditional
`response.json()` turns it into a parse error that hides the cause.

## Notes

- Root cause: `POST /media-library/cloud/<sha>/begin/` (`media_share`) does
  `get_object_or_404(MediaIdentity)`; `static/web/media-handoff.js::json()` then parses the
  HTML 404 as JSON. Verified live 2026-12-13: valid-CSRF POST for an unregistered sha →
  HTTP 404 `<!DOCTYPE html>`; for a registered sha → HTTP 200 JSON. R2 is configured and
  CSRF passes on that stack.
- Precedent: the entry dialog registers identity metadata before begin on the
  companion-free path (spec 273, `media-entry.js::uploadOnline`), and `media_register`
  already validates/conflict-checks metadata — begin-share is the one caller that assumed
  the identity exists.
- Spec 112 scoped Share to each local Media Library file; its acceptance scenario only
  exercised identity-bearing files.
- Open at Specify (Clarify): registration seam (at begin vs register-first) and hardening
  scope beyond `media_share` + the handoff reader.

## Acceptance sketch

- Given a local file with no server identity, when the operator clicks Share online, then
  its identity is registered from the file's metadata and the upload begins.
- Given metadata that conflicts with a stored identity, when Share is clicked, then the
  share is refused naming the fingerprint conflict and no upload starts.
- Given a refusal the share view controls, then the answer is JSON `{"error": …}` — never
  an HTML page; given a refusal below the view, the alert names the HTTP status.
- Given a registered file, Share, CSRF enforcement and the R2-unconfigured refusal behave
  as before.

## Links

- Spec: [285](../../specs/285-share-unregistered-media/spec.md)
- Related: spec 112 (`specs/112-temporary-media-handoff/spec.md`), spec 273
  (`specs/273-upload-media-without-companion/spec.md`), ITEM-112, ITEM-113
