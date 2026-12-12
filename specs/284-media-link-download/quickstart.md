# Quickstart: Add a media file from a link

**Spec**: `specs/284-media-link-download/spec.md`

## Prerequisites

- The slice worktree at `../multimedia-gkps-klender-284` on branch `feat/284-media-link-download`.
- Docker Compose with the project stack (the companion image installs yt-dlp + ffmpeg), or the usual local web service plus a companion from the stack.
- Playwright's Chromium for the browser lane (`playwright install chromium` and its system libraries inside the test container).

## Setup

```sh
docker compose build media        # companion image: yt-dlp + ffmpeg beside LibreOffice
docker compose up -d              # stack, companion included
```

## Run

Open the Media Library page (`/media-library/`), connect the companion, record the app origin on the companion page at `http://127.0.0.1:63174/` if asked, then use the Add from link button beside Transfers.

## Verify

| Check | Command | Expected |
| --- | --- | --- |
| Companion unit lane (link parse/choice/download/import, transfers) | `python manage.py test multimedia.test_local_media multimedia.test_link_downloads --noinput -v 1` | All pass, including oversize-abort, unsupported-signature, SSRF-refusal, and YouTube-choice cases over mocked fetchers |
| Media Library browser lane | `python manage.py test tests.e2e.test_media_library --noinput -v 1` | Existing cases unchanged apart from the pre-existing develop failures; new link-modal cases (preview, begin, transfers row, imported file listed) pass |
| Django sanity | `python manage.py check && python manage.py makemigrations --check --dry-run` | No issues; no migrations (this slice changes no Django model) |
| Image contents | `docker compose run --rm --entrypoint sh media -c 'command -v yt-dlp ffmpeg'` | Both paths printed |

## Not yet runnable

- A live YouTube download against youtube.com: `not-yet-runnable in the automated lane — the extractor and stream hosts are external services; verified with fixture extractions, mocked streams, and a live manual check recorded in converge.md.` Drive/direct paths are exercised against mocked fetchers in the unit lane.
