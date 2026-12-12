# Preview: Editing a settled fill-in reopens its form filled

**Spec**: `specs/280-edit-fill-in-prefill/spec.md`
**Shape**: `live`
**Open**: `/tatib/<seeded pk>/` on the dev server below (the seed prints the path), then **Use template**

## Run

```sh
# from the repo root; throwaway SQLite database for the preview only
DJANGO_DEVELOPMENT_MODE=True /home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python manage.py migrate --noinput
DJANGO_DEVELOPMENT_MODE=True /home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python specs/280-edit-fill-in-prefill/preview/seed.py
DJANGO_DEVELOPMENT_MODE=True /home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python manage.py runserver 127.0.0.1:8766
```

## States to click through

| State | How to reach it | What to look for |
| --- | --- | --- |
| default | open the seeded template page, press **Use template** | every fill-in reads Not set with a **Set** button |
| settled text | **Set** on `Doa Syafaat`, type words, pick **Single-screen**, Save — then **Edit** | the words and Single-screen reopen filled, Title locked, Save enabled |
| settled song | **Set** on `Lagu Pembuka`, search `NKB 152`, pick it, tick verses 1–2, Save — then **Edit** | Song reads `NKB 152 Ada Kuasa`, verses 1–2 ticked, summary `Bait 1–2` |
| settled passage | **Set** on `Bacaan Pertama`, pick Matius 5:13–14, Save — then **Edit** | Book `Matius`, Chapter `5`, From `13`, To `14`; the book filter stays shut |
| settled media | needs the companion at `127.0.0.1:63174` holding `banner.png`: **Set** on `Tayangan`, pick it from Media Library, Save — then **Edit** | the current-file strip names `banner.png`, the library row is selected, Save enabled |
| empty | **Set** on a fill-in never settled | blank form as today (locked Title only, for text/media) |
| error | in a filled text Edit, clear the words and Save | the error fragment keeps the locked Title and shows the field error |
| loading | open any slot form on a slow connection | the editor's existing loading state, then the filled form |
| responsive | narrow the window | the editor dialog follows its existing narrow rules; no new breakpoints |

## Live or static

**Live** is served from the project: its own route, components and tokens, running.

**What a live page shows that a static one cannot:** the picker cascades (chapter verses, song
verses) fetching and painting the settled selections, and the media picker's companion-backed
library selection.

## What is not a preview

A screenshot, a static image and a recording are not previews.
