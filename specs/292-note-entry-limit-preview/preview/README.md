# Preview: note entry limit, note modal preview removal, untruncated reading stage (spec 292)

This is the **live** preview, not a static page: the dev server runs the 292 worktree
(`feat/292-note-entry-limit-preview`) and serves its own templates and JavaScript.

- **Route**: `http://127.0.0.1:8771/tatib/1/`
- **Server**: `manage.py runserver 0.0.0.0:8771 --noreload` in the worktree, with
  `DATABASE_URL` pointing at the throwaway `gkps292_dev` database.
- **Fixture**: service `id=1`, dated 2026-12-20, with four entries: a long
  four-paragraph text (`pk=4`, the text-Preview case), a long single-paragraph
  note (`pk=5`, the edit case), a four-paragraph note with a unique tail (`pk=6`,
  the stage case), and a short text "Penutup / Amin" (`pk=7`).
- **Viewport**: 1440×900, default theme. The change is behavioural; no visual state is
  being judged.

## What to check

1. **Reading stage, pk6 note row** — hover the four-paragraph note row. Its action
   row carries **Edit** and **Delete** only; there is no **Preview**. Its body is
   all four paragraphs, ending in the unique tail, with no trailing `…` and no clamp.
2. **New-note modal** — click `+ Note` in the start bar. The form has one text field
   with `maxlength="64"`. The action row has **Save** and **Cancel** only; no
   **Preview**. With empty text, Save is disabled; after typing, Save is enabled.
   Typing 65 characters leaves 64 in the field.
3. **Edit-note modal** — hover the pk5 single-paragraph note row, click **Edit**.
   The same modal shape: no Preview, `maxlength="64"`, and the long single-paragraph
   value loaded in the field.
4. **Text entries** — hover the pk4 long text row; it still carries **Preview**
   and is still clamped (the fourth paragraph's tail is absent), while the short
   pk7 row is unchanged.

The `probe.py` beside this file drives the same checks with Playwright and prints a
JSON object; it exits 1 if any expectation fails. It is a check, not the preview.

## Tests

- Unit: `python manage.py test multimedia.web.tests.OperatorNoteEntryTests`
- E2E: `python manage.py test tests.e2e.test_operator_note`
- Test database: `eval "$(python specs/292-note-entry-limit-preview/tests_env.py)"`
  prints a shell-quoted `DATABASE_URL` for the throwaway test DB (`/gkps292` by
  default; `--db /gkps292_dev` for the live fixture). It reads the 8771 dev
  server's URL and changes only the database path, so the password never appears
  in the command output.

## Reproduce the fixture

```bash
cd /path/to/multimedia-gkps-klender-292
export DATABASE_URL='.../gkps292_dev'   # host port from `docker compose port db 5432`
.venv/bin/python manage.py migrate --noinput
.venv/bin/python manage.py shell -c "
from datetime import date
from multimedia.tatib import models as m
s = m.TataIbadah.objects.create(name='Preview Catatan', date=date(2026,12,20))
m.ServiceEntry.objects.create(tatib=s, order_number=1, kind=m.ServiceEntryKind.TEXT, text='Text paragraph one.\n\nText paragraph two.\n\nText paragraph three.\n\nText paragraph four is the text tail.')
m.ServiceEntry.objects.create(tatib=s, order_number=2, kind=m.ServiceEntryKind.NOTE, text='Display KJ 255 after the prayer ends, wait for the amen before pressing anything, then check the screen and return to the operator cue with a long single-paragraph value')
m.ServiceEntry.objects.create(tatib=s, order_number=3, kind=m.ServiceEntryKind.NOTE, text='Paragraph one.\n\nParagraph two.\n\nParagraph three.\n\nParagraph four is the unique tail.')
m.ServiceEntry.objects.create(tatib=s, order_number=4, kind=m.ServiceEntryKind.TEXT, title='Penutup', text='Amin')
"
```

Then run:

```bash
.venv/bin/python preview/probe.py
```

Expected output includes `stage_note.full_text: true`,
`stage_note.preview_button: false`, `new_note_modal.preview_controls: 0`,
`edit_note_modal.preview_controls: 0`, `typed_value_length: 64`, and
`"failures": []`.

## States reachable by hand

- note stage: full text, Edit/Delete, no Preview;
- new-note modal: empty (Save disabled), 64 typed (Save enabled, input holds 64),
  65 attempted (input holds 64), no Preview;
- edit-note modal: long single-paragraph existing value, no Preview, `maxlength="64"`;
- text stage: still Preview, unchanged.

No state in this list is unimplemented; the live page is the implementation.