# Quickstart: projector media loading indicator

**Slice**: `specs/280-projector-media-loading` · **Card**: ITEM-304

Links: [plan.md](plan.md) (traceability) · [data-model.md](data-model.md) ·
[contracts/README.md](contracts/README.md) (none).

## Run the slice's evidence

From the repo root, on a throwaway database (the repo's e2e convention), after
implementation lands:

```bash
python manage.py test tests.e2e.test_projector_media_loading
python manage.py test tests.e2e.test_image_display tests.e2e.test_pdf_display \
    tests.e2e.test_powerpoint_display tests.e2e.test_audio_display \
    tests.e2e.test_video_display tests.e2e.test_projector
```

Status: runnable; results recorded in `converge.md` (new suite 6/6 green;
neighbours base-compared — pre-existing reds identical with and without this slice).

## See the pending state by hand

1. Open `specs/280-projector-media-loading/preview/index.html` — six stage panels
   (four loading kinds, missing, ready) on the real projector stylesheet, with the
   reduced-motion specimen toggle.
2. On the running app, open `/projector?service=<media service>` with the media
   companion unreachable or slow: step onto a media entry and read the centred ring;
   step onto its rest screen and confirm the ring is gone.
