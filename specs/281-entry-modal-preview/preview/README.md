# Preview: Preview the current value in a service entry's new/edit modal

**Spec**: `specs/281-entry-modal-preview/spec.md`
**Shape**: `live`
**Open**: `/tatib/<pk>/` → an entry's **Edit** or **Add …** → the entry modal's action row → **Preview**

## Run

```bash
cd /home/rsmbyk/.hermes/worktrees/multimedia-gkps-klender/281-entry-modal-preview
export DATABASE_URL=$(docker exec multimedia-gkps-klender-web-1 printenv DATABASE_URL \
  | python3 -c 'import sys; from urllib.parse import urlsplit, urlunsplit; p=urlsplit(sys.stdin.read().strip()); p=p._replace(netloc=p.netloc.replace("db:5432","127.0.0.1:59075"), path="/gkps146"); print(urlunsplit(p))')
/home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python manage.py runserver 127.0.0.1:8765 --noreload
```

Then open `/tatib/100/` (or any service) and edit/add an entry. The preview is the live
`#previewModal`; no static page is needed. After editing `static/web/preview.js` or
`static/web/entries.js`, run `collectstatic` and restart the server, or use the E2E (it serves the
source through `StaticFilesStorage`).

## Live preview chronology

| When | Build / URL | What was done | Result |
| --- | --- | --- | --- |
| 2026-12-12 (slice session) | worktree `281-entry-modal-preview`, dev server `127.0.0.1:8765` | `probe_slides.py` on the media modal: action-row geometry, left/right ends, notice centring, uploaded and library slides | 10 assertions passed; Preview left edge 326px, Save 1114px, notice dx=dy=0, uploaded/library slides painted 1/2 |
| 2026-12-12 (slice session) | same server | `probe_icon.py`: modal Preview SVG vs the row's preview eye, then opens the preview | SVG equal; preview text rendered |
| 2026-12-13 | the same `8765` server (predates the slice; `/tatib/` is the service list) | re-ran `probe_slides.py` and `probe_icon.py` | Both stopped at the first step (`FAIL no entry form` / `FAIL no media form`): no `data-entry-preview` on the list page and no current build. The recorded 2026-12-12 results stand; a clean re-run needs a restarted server on the worktree with a seeded service page and current static |
| 2026-12-13 | `gkps146` | 9 app tests + 2 new E2E tests (`--keepdb`) | 9/9 OK (6.3 s); 2/2 OK (26.3 s) |

## Probe results (`probe_slides.py`, 10 assertions)

| # | Assertion | Recorded result |
| --- | --- | --- |
| 1 | The media modal has an action row and a Preview control | present |
| 2 | Preview is at the row's left end | left edge = actions left (within 1px) |
| 3 | Save is at the row's right end | right edge = actions right (within 1px) |
| 4 | Preview's measured left edge | 326px at 1440×900 |
| 5 | Save's measured left edge | 1114px at 1440×900 |
| 6 | The media notice is horizontally centred | dx = 0 |
| 7 | The media notice is vertically centred | dy = 0 |
| 8 | An uploaded slides file previews | slides painted (1) |
| 9 | A library slides file previews | slides painted (2) |
| 10 | No probe failure | `FAILURES: none` |

`probe_icon.py` additionally confirmed the modal Preview SVG equals the entry row's preview-eye SVG
and that clicking it opens the dialog with text.

## States to click through

| State | How to reach it | What to look for |
| --- | --- | --- |
| default — new Text | Add text, type words, choose a mode | Preview enabled; dialog shows the words under the mode, read-only, no editable gap |
| edited Text — unsaved | Edit a text entry, change the textarea, Preview | The new words appear; the stage still shows the old text |
| reset split | Edit a text with custom breaks, change the text so the line shape changes, Preview | Default-mode split, no custom breaks, the reset notice |
| Passage | Add/edit a passage with book/chapter/start (and end) | Reference and every verse in the range; 400/invalid state if incomplete |
| Song | Add/edit a song, tick verses | Heading and the selected verses under their tabs; follows a changed selection |
| Media — chosen image/audio/video/PDF | Add media, choose a file | The media renders from the browser's bytes; Preview enables when a file is chosen |
| Media — library file | Edit media, choose a library item | Renders by sha256; the library filename is shown |
| Slides — unsaved | Add media, choose a PPTX | The file is imported and the slides render; if the import fails, identity + post-save note |
| disabled | New Text with empty text; Passage without book/chapter/start; Song with no song/verses; Media with nothing chosen | Preview disabled, as is Save; no request on click |
| close/focus | Open Preview, press Escape / click the overlay | Only the preview closes; the entry modal stays open with its values; focus returns to Preview |

## Live or static

**Live** is served from the project: its own route, components and tokens, running. The probes are
measurements against that live page, not a substitute for it.

**What a static page cannot show:** anything that fetches — the preview endpoint, uploaded media,
the Media Library import. This slice is therefore previewed live, with the E2E and probes as
evidence.

## What is not a preview

A screenshot, a static image and a recording are not previews.