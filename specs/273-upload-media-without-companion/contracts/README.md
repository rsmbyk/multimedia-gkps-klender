# Contracts: upload a media entry file without the companion

**Spec**: `specs/273-upload-media-without-companion/spec.md`

## Interfaces exposed by this slice

| Interface | Kind | Defined in | Consumed by |
| --- | --- | --- | --- |
| `POST /editor/media/register/` | HTTP endpoint (existing, unchanged) | `contracts/http.md` | `static/web/media-entry.js` companion-free path |
| `POST /media-library/cloud/<sha>/begin/` | HTTP endpoint (existing, unchanged) | `contracts/http.md` | `static/web/media-entry.js` companion-free path |
| `PUT <presigned R2 url>` | Object transfer (existing signing, new browser client) | `contracts/http.md` | `static/web/media-entry.js` companion-free path |
| `POST /media-library/cloud/<sha>/complete/` | HTTP endpoint (existing, unchanged) | `contracts/http.md` | `static/web/media-entry.js` companion-free path |

## Not exposed

Nothing new is exposed: no new endpoint, payload field, model, or companion route. The browser becomes a second client of the spec 112 handoff alongside the companion, which is why the contract is documented rather than added.
