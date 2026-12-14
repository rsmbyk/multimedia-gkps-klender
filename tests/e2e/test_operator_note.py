"""Spec 287 — the operator note entry runs live as a real step.

Stepping onto a note makes it the dock's live entry (its Rest row live), paints
blank on the projector stage and nothing on the OBS overlay, and carries the
note text in the projector corner cue through the untitled-text running-label
treatment — as the next segment before the step and the main label on it. The
dock Next band and every header/item rule follow the generic dock machinery.

Fixtures are created in setUp before the browser starts. One context is one
browser: dock, projector and overlay share the one display state.
Main service screens: 0 text line, 1 its rest, 2 the note's blank, 3 text
line, 4 its rest.
"""

import unittest
from datetime import date

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import override_settings, tag

from multimedia.tatib import models as tatib

try:
    from playwright.sync_api import sync_playwright

    HAS_PLAYWRIGHT = True
except ImportError:  # pragma: no cover - depends on environment
    HAS_PLAYWRIGHT = False

NOTE_TEXT = ('Display KJ 255 after the prayer ends, wait for the amen before '
             'pressing anything, then check the screen and return to the '
             'operator cue; this line exists to make the note clearly longer '
             'than the reading stage clamp and to carry a unique tail')

LONG_NOTE_TEXT = ('Paragraph one for the operator.\n\n'
                  'Paragraph two explains the transition.\n\n'
                  'Paragraph three names the next screen.\n\n'
                  'Paragraph four is the unique tail that the clamp must show.')


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class OperatorNoteEntryE2ETests(StaticLiveServerTestCase):
    def setUp(self):
        super().setUp()
        self.service = tatib.TataIbadah.objects.create(
            name='Ibadah Catatan', date=date(2026, 12, 20), is_active=True)
        tatib.ServiceEntry.objects.create(
            tatib=self.service, order_number=1, kind=tatib.ServiceEntryKind.TEXT,
            title='Salam', text='Kasih karunia')
        tatib.ServiceEntry.objects.create(
            tatib=self.service, order_number=2, kind=tatib.ServiceEntryKind.NOTE,
            text=NOTE_TEXT)
        tatib.ServiceEntry.objects.create(
            tatib=self.service, order_number=3, kind=tatib.ServiceEntryKind.TEXT,
            title='Penutup', text='Amin')

        self.first_note = tatib.TataIbadah.objects.create(
            name='Mulai Catatan', date=date(2026, 12, 27), is_active=True)
        tatib.ServiceEntry.objects.create(
            tatib=self.first_note, order_number=1, kind=tatib.ServiceEntryKind.NOTE,
            text='Cue pembuka')
        tatib.ServiceEntry.objects.create(
            tatib=self.first_note, order_number=2, kind=tatib.ServiceEntryKind.TEXT,
            title='Salam', text='Kasih karunia')

        self.last_note = tatib.TataIbadah.objects.create(
            name='Akhir Catatan', date=date(2027, 1, 3), is_active=True)
        tatib.ServiceEntry.objects.create(
            tatib=self.last_note, order_number=1, kind=tatib.ServiceEntryKind.TEXT,
            title='Salam', text='Kasih karunia')
        tatib.ServiceEntry.objects.create(
            tatib=self.last_note, order_number=2, kind=tatib.ServiceEntryKind.NOTE,
            text='Cue penutup')

        self.consecutive = tatib.TataIbadah.objects.create(
            name='Dua Catatan', date=date(2027, 1, 10), is_active=True)
        tatib.ServiceEntry.objects.create(
            tatib=self.consecutive, order_number=1, kind=tatib.ServiceEntryKind.NOTE,
            text='Cue satu')
        tatib.ServiceEntry.objects.create(
            tatib=self.consecutive, order_number=2, kind=tatib.ServiceEntryKind.NOTE,
            text='Cue dua panjang sekali untuk operator')
        tatib.ServiceEntry.objects.create(
            tatib=self.consecutive, order_number=3, kind=tatib.ServiceEntryKind.TEXT,
            title='Salam', text='Kasih karunia')

        self.note = tatib.ServiceEntry.objects.get(
            tatib=self.service, kind=tatib.ServiceEntryKind.NOTE)

        self.long_service = tatib.TataIbadah.objects.create(
            name='Panjang Catatan', date=date(2027, 2, 1), is_active=True)
        tatib.ServiceEntry.objects.create(
            tatib=self.long_service, order_number=1, kind=tatib.ServiceEntryKind.TEXT,
            title='Salam', text='Kasih karunia')
        self.long_note = tatib.ServiceEntry.objects.create(
            tatib=self.long_service, order_number=2, kind=tatib.ServiceEntryKind.NOTE,
            text=LONG_NOTE_TEXT)

        self._playwright = sync_playwright().start()
        try:
            self.browser = self._playwright.chromium.launch()
        except Exception as error:  # pragma: no cover
            self._playwright.stop()
            raise unittest.SkipTest(f'playwright browser unavailable: {error}')

    def tearDown(self):
        self.browser.close()
        self._playwright.stop()
        super().tearDown()

    # ---------- helpers -------------------------------------------------------

    def _context(self):
        return self.browser.new_context(viewport={'width': 1440, 'height': 900})

    def _dock(self, context):
        page = context.new_page()
        page.goto(self.live_server_url + '/obs/dock', wait_until='domcontentloaded')
        page.wait_for_selector('.servicerow', state='attached')
        return page

    def _open_service(self, page, name):
        page.locator(f'.servicerow[data-name="{name}"]').first.click()
        page.wait_for_selector('.entryrow')

    def _projector(self, context):
        page = context.new_page()
        page.goto(self.live_server_url + '/projector', wait_until='domcontentloaded')
        return page

    def _overlay(self, context):
        page = context.new_page()
        page.goto(self.live_server_url + '/obs/source/overlay',
                  wait_until='domcontentloaded')
        page.wait_for_selector('.obs-overlay__stage', state='attached')
        return page

    def _wait_on(self, page, service, screen, on=True):
        page.wait_for_function(
            """([service, screen, on]) => {
                 const s = JSON.parse(localStorage.getItem('gkps-display') || 'null');
                 return s && s.service === service && s.screen === screen && s.on === on;
               }""", arg=[service, screen, on])

    def _expand(self, page, index):
        page.locator(f'.entryli[data-index="{index}"] .entryrow').click()
        page.wait_for_function(
            """index => { const inner = document.querySelector(
                 '.entryli[data-index="' + index + '"] .entryinner');
                 return inner && inner.classList.contains('is-open')
                     && !inner.classList.contains('is-morph'); }""", arg=index)

    def _project_first_screen(self, page, service):
        self._expand(page, 0)
        page.locator('.entryli[data-index="0"] .screenerow').first.click()
        self._wait_on(page, service.pk, 0, True)

    def _step(self, dock, service, screen):
        dock.keyboard.press('ArrowRight')
        self._wait_on(dock, service.pk, screen, True)

    # ---------- US2: the live step --------------------------------------------

    def test_stepping_onto_a_note(self):
        context = self._context()
        dock = self._dock(context)
        self._open_service(dock, 'Ibadah Catatan')
        self._project_first_screen(dock, self.service)

        projector = self._projector(context)
        projector.wait_for_function(
            "() => { const a = document.querySelector('.screen.is-active');"
            " return a && a.textContent.includes('Kasih karunia'); }")
        overlay = self._overlay(context)
        overlay.wait_for_function(
            "() => document.querySelector('.obs-overlay__stage')"
            " && document.querySelector('.obs-overlay__stage').textContent.includes('Kasih karunia')")

        # Rest, then the note: screen 2 is the note's one blank screen.
        self._step(dock, self.service, 1)
        self._step(dock, self.service, 2)

        # Stage blank, overlay empty.
        projector.wait_for_function(
            "() => { const a = document.querySelector('.screen.is-active');"
            " return a && a.textContent.trim() === ''; }")
        overlay.wait_for_function(
            "() => { const s = document.querySelector('.obs-overlay__stage');"
            " return s && s.children.length === 0; }")

        # Dock: note live, its Rest row live, header carrying the full text and mark.
        dock.wait_for_function(
            "() => { const row = document.querySelector('.entryli[data-index=\"1\"] .entryrow');"
            " return row && row.getAttribute('aria-current') === 'true'; }")
        self.assertEqual(
            dock.locator('.entryli[data-index="1"] .entryrow__t').inner_text().strip(),
            NOTE_TEXT)
        self.assertTrue(dock.locator(
            '.entryli[data-index="1"] .entryicon[data-kind="note"]').is_visible())
        self.assertEqual(
            dock.locator('.entryli[data-index="1"] .screenerow--rest')
                .get_attribute('aria-current'), 'true')

        # Projector cue: the note as the main running label, fitted still, hover scrolls.
        projector.wait_for_function(
            "() => { const i = document.querySelector('#cue-prefix .cue-running');"
            " return i && i.textContent.includes('Display KJ 255'); }")
        still = projector.locator('#cue-prefix .cue-running__still').inner_text()
        self.assertIn('…', still)
        self.assertNotIn('before pressing anything', still)
        projector.locator('#cue-prefix .cue-running').hover()
        projector.wait_for_function(
            "() => document.querySelector('#cue-prefix .cue-running')"
            ".classList.contains('is-running')", timeout=4000)

        # Next step lands on the closing text entry as before.
        self._step(dock, self.service, 3)
        projector.wait_for_function(
            "() => { const a = document.querySelector('.screen.is-active');"
            " return a && a.textContent.includes('Amin'); }")
        context.close()

    def test_a_note_as_the_first_entry(self):
        context = self._context()
        dock = self._dock(context)
        # Its Rest item starts the display shown at screen 0.
        self._open_service(dock, 'Mulai Catatan')
        self._expand(dock, 0)
        dock.locator('.entryli[data-index="0"] .screenerow--rest').click()
        self._wait_on(dock, self.first_note.pk, 0, True)
        context.close()

    def test_a_note_as_the_last_entry(self):
        context = self._context()
        dock = self._dock(context)
        self._open_service(dock, 'Akhir Catatan')
        # Line screen 0, its rest 1, the note 2; no next band after it.
        self._project_first_screen(dock, self.last_note)
        self._step(dock, self.last_note, 1)
        self._step(dock, self.last_note, 2)
        self.assertTrue(dock.locator('.nextband').is_hidden())
        context.close()

    def test_consecutive_notes_are_each_a_step(self):
        context = self._context()
        dock = self._dock(context)
        self._open_service(dock, 'Dua Catatan')
        self._expand(dock, 0)
        dock.locator('.entryli[data-index="0"] .screenerow--rest').click()
        self._wait_on(dock, self.consecutive.pk, 0, True)
        self._step(dock, self.consecutive, 1)
        dock.wait_for_function(
            "() => { const row = document.querySelector('.entryli[data-index=\"1\"] .entryrow');"
            " return row && row.getAttribute('aria-current') === 'true'; }")
        projector = self._projector(context)
        projector.wait_for_function(
            "() => { const p = document.querySelector('#cue-prefix');"
            " return p && p.textContent.includes('Cue dua'); }")
        context.close()

    # ---------- US3 + hidden words ---------------------------------------------

    def _reading_page(self, context, service):
        page = context.new_page()
        page.goto(self.live_server_url + f'/tatib/{service.pk}/',
                  wait_until='networkidle')
        page.wait_for_selector('[data-entry-pk]')
        return page

    def _note(self, service):
        return tatib.ServiceEntry.objects.get(
            tatib=service, kind=tatib.ServiceEntryKind.NOTE)

    def _close_modal(self, page):
        page.locator('#editorModal button[data-editor-close]').click()
        page.wait_for_selector('#editorLeaveDialog[open]')
        page.locator('#editorLeaveDialog button[data-leave-accept]').click()
        page.wait_for_function(
            "() => { const m = document.querySelector('#editorModal');"
            " return m && !m.open; }")

    def test_note_stage_shows_full_text_and_offers_no_preview(self):
        context = self._context()
        page = self._reading_page(context, self.long_service)
        row = page.locator(f'[data-entry-pk="{self.long_note.pk}"]')
        row.wait_for()
        self.assertIn('Paragraph four is the unique tail', row.inner_text())
        self.assertEqual(row.locator('[data-preview-open]').count(), 0)
        self.assertEqual(row.locator('[data-entry-edit]').count(), 1)
        self.assertEqual(row.locator('[data-entry-delete]').count(), 1)
        context.close()

    def test_note_modal_has_no_preview_and_caps_input_at_64(self):
        context = self._context()
        page = self._reading_page(context, self.service)
        page.locator('.entry__add-btn[data-entry-open="note"]').last.evaluate(
            "el => el.click()")
        page.wait_for_selector('#editorContent form[data-entry-form="note"]')
        form = page.locator('#editorContent form[data-entry-form="note"]')
        self.assertEqual(form.locator('[data-entry-preview]').count(), 0)
        self.assertEqual(form.locator('input[name="text"]').get_attribute('maxlength'),
                         '64')
        self.assertTrue(form.locator('.editor__save').is_disabled())
        text = form.locator('input[name="text"]')
        text.focus()
        page.keyboard.type('x' * 65)
        self.assertEqual(len(text.input_value()), 64)
        self._close_modal(page)

        # The existing note's edit modal: same shape, full value loaded.
        page.locator(f'[data-entry-pk="{self.note.pk}"]').hover()
        page.locator(f'[data-entry-pk="{self.note.pk}"] [data-entry-edit]').click()
        page.wait_for_selector('#editorContent form[data-entry-form="note"]')
        edit = page.locator('#editorContent form[data-entry-form="note"]')
        self.assertEqual(edit.locator('[data-entry-preview]').count(), 0)
        self.assertEqual(edit.locator('input[name="text"]').get_attribute('maxlength'),
                         '64')
        self.assertEqual(edit.locator('input[name="text"]').input_value(), NOTE_TEXT)
        context.close()

    def test_next_band_names_the_note_and_the_header_only_toggles(self):
        context = self._context()
        dock = self._dock(context)
        self._open_service(dock, 'Ibadah Catatan')
        self._project_first_screen(dock, self.service)

        # Before stepping: the Next band names the note, projecting nothing yet.
        self.assertIn('Display KJ 255', dock.locator('.nextband__label').text_content())
        projector = self._projector(context)
        projector.wait_for_function(
            "() => { const i = document.querySelector('#cue-next-name.cue-running');"
            " return i && i.textContent.includes('Display KJ 255'); }")

        # Header click toggles the block only; the live screen does not move.
        self._expand(dock, 1)
        state = dock.evaluate(
            "() => JSON.parse(localStorage.getItem('gkps-display'))")
        self.assertEqual(state['screen'], 0)

        # The item inside jumps live to the note's screen.
        dock.locator('.entryli[data-index="1"] .screenerow--rest').click()
        self._wait_on(dock, self.service.pk, 2, True)
        context.close()

    def test_projector_entry_list_names_the_note(self):
        context = self._context()
        dock = self._dock(context)
        self._open_service(dock, 'Ibadah Catatan')
        self._project_first_screen(dock, self.service)
        projector = self._projector(context)
        projector.wait_for_selector('#cue-service')
        projector.locator('#cue-service').click()
        projector.wait_for_function(
            "() => { const rows = [...document.querySelectorAll('.entry-list__item')];"
            " return rows.some(r => r.textContent.includes('Display KJ 255')); }")
        context.close()

    def test_reduced_motion_keeps_the_cue_still(self):
        context = self.browser.new_context(
            viewport={'width': 1440, 'height': 900}, reduced_motion='reduce')
        dock = self._dock(context)
        self._open_service(dock, 'Ibadah Catatan')
        self._project_first_screen(dock, self.service)
        self._step(dock, self.service, 1)
        self._step(dock, self.service, 2)

        projector = self._projector(context)
        projector.wait_for_function(
            "() => { const i = document.querySelector('#cue-prefix .cue-running');"
            " return i && i.textContent.includes('Display KJ 255'); }")
        projector.locator('#cue-prefix .cue-running').hover()
        projector.wait_for_timeout(400)
        self.assertFalse(projector.evaluate(
            "() => document.querySelector('#cue-prefix .cue-running')"
            ".classList.contains('is-running')"))
        context.close()

    def test_next_band_click_onto_a_note_keeps_words_hidden(self):
        context = self._context()
        dock = self._dock(context)
        self._open_service(dock, 'Ibadah Catatan')
        self._project_first_screen(dock, self.service)
        dock.locator('#blankBtn').click()
        dock.wait_for_function(
            "() => document.querySelector('#blankBtn').getAttribute('aria-pressed') === 'true'")

        self.assertEqual(int(dock.locator('.nextband').get_attribute('data-screen')), 2)
        dock.locator('.nextband').click()
        self._wait_on(dock, self.service.pk, 2, False)
        self.assertEqual(
            dock.locator('#blankBtn').get_attribute('aria-pressed'), 'true')
        context.close()
