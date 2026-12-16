# Preview: Edit hymn-book verse lyrics for the signed-in owner

**Spec**: `specs/303-hymn-verse-lyric-editing/spec.md`
**Shape**: `live`
**Open**: a hymn song's reading page — seeded fixture below — in two
browser profiles: anonymous, and signed in at `/settings/`

## Run

From this worktree root (the slice worktree; static files must be
collected for the manifest storage):

```sh
~/Projects/multimedia-gkps-klender/.venv/bin/python manage.py collectstatic --noinput
DJANGO_DEVELOPMENT_MODE=True \
  ~/Projects/multimedia-gkps-klender/.venv/bin/python manage.py runserver 127.0.0.1:8768 --noreload
```

Seed a hymn book, song and verses, then open the song page
(`/songs/<song_id>/` — the route the Kidung sidebar links):

```sh
~/Projects/multimedia-gkps-klender/.venv/bin/python manage.py shell -c "
from multimedia.songs.models import Book, Song, Verse
b = Book.objects.create(name='Preview Hymns', short_name='PH', is_hymn_book=True)
s = Song.objects.create(book=b, number=1, title='Preview Hymn')
Verse.objects.create(song=s, number=1, lyric='first stanza words')
Verse.objects.create(song=s, number=2, lyric='second stanza words')
print(s.pk)"
```

Sign in at `http://127.0.0.1:8768/settings/` (superuser password, or TOTP
when `APP_SETTINGS_TOTP_SECRET` is set in the server environment), then
open the song page in the **same browser**.

## States to click through

| State | How to reach it | What to look for |
| --- | --- | --- |
| locked (default) | anonymous profile opens the song page | verses inert: no pencil, grip or Add verse — identical to today |
| owner | signed-in profile opens it, hovers verse 1 | pencil only in the gutter (20×20px, number fades); no grip, no Add verse in the header |
| owner modal | click the pencil | *Edit verse 1* modal, lyric prefilled, Save/Cancel only — no Delete verse |
| saved | change a word, Save, reload | new words on the page; numbers and order unchanged |
| signed out again | `Sign out` in `/settings/`, reload the song page | pencil gone; page locked as in row 1 |
| responsive | resize to 390×844 with the owner session | gutter 1.7rem; tap a verse to open the same modal; no drag grip |

## Live or static

**Live** — served from this worktree's own code at its own routes,
components and tokens, running. The slice changes server-rendered
context (the owner flag) and the API, which a static page cannot show
(`SDD-06`), so the preview is the real song page with and without the
owner session.

The E2E lane (`tests/e2e/test_hymn_verse_owner_edit.py`) automates rows
1–5 against a `LiveServerTestCase` instance of the same routes.
