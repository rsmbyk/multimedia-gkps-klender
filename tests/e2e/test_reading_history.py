"""Undo/redo on the open service and song reading stage (spec 310).

Drives the real modals/grips in a browser: every successful stage save kind
records history, the floating cluster appears only with history, undo/redo
walk the stack, page changes and reloads discard it, and the freshness
badge hides it. Server state is asserted after the browser closes (the
Playwright loop must not overlap ORM access).
"""
import json
import unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import date

from django.contrib.auth import get_user_model
from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.db import connections
from django.test import override_settings, tag
from django.urls import reverse

from multimedia.bible import models as bible
from multimedia.songs import models as songs
from multimedia.tatib import models as tatib

try:
    from playwright.sync_api import expect
    from tests.e2e.browser import sync_playwright
    HAS_PLAYWRIGHT = True
except ImportError:  # pragma: no cover - depends on environment
    HAS_PLAYWRIGHT = False


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class ReadingHistoryE2ETests(StaticLiveServerTestCase):
    def setUp(self):
        super().setUp()
        # --- service with three text entries + one media entry ---
        self.service = tatib.TataIbadah.objects.create(
            name='Ibadah Uji Undo', date=date(2026, 12, 20), is_active=True)
        self.e1 = self._text_entry(1, 'Pembuka lama')
        self.e2 = self._text_entry(2, 'Tengah')
        self.e3 = self._text_entry(3, 'Penutup')
        self.media = tatib.MediaIdentity.objects.create(
            sha256='e' * 64, byte_count=2048, family='pdf', display_filename='slides.pdf')
        self.media_entry = tatib.ServiceEntry.objects.create(
            tatib=self.service, kind=tatib.ServiceEntryKind.MEDIA, order_number=4,
            media=self.media, media_filename='slides.pdf', title='Slides')
        # --- ordinary song with verses, and a hymn song for the owner lane ---
        ordinary = songs.Book.objects.create(name='Buku Ende', short_name='BE')
        self.song = songs.Song.objects.create(book=ordinary, title='Lagu Uji')
        self.verses = [songs.Verse.objects.create(song=self.song, number=n, lyric=text)
                       for n, text in enumerate(
                           ['Bait satu lama', 'Bait dua', 'Bait tiga'], 1)]
        self.owner = get_user_model().objects.create_superuser(
            username='history-owner-e2e', email='history-owner@example.com',
            password='history-owner-password')
        hymn_book = songs.Book.objects.create(
            name='Kidung Jemaat', short_name='KJ', is_hymn_book=True)
        self.hymn = songs.Song.objects.create(book=hymn_book, number=7, title='Hymn Uji')
        self.hymn_verse = songs.Verse.objects.create(
            song=self.hymn, number=1, lyric='Bait hymn lama')
        # --- template with a choice + two options ---
        self.template = tatib.TataIbadah.objects.create(name='Template Uji', is_active=True)
        tatib.ServiceEntry.objects.create(
            tatib=self.template, kind=tatib.ServiceEntryKind.TEXT, order_number=1,
            title='Pembuka', text='Pembuka template')
        self.choice = tatib.ServiceEntry.objects.create(
            tatib=self.template, kind=tatib.ServiceEntryKind.CHOICE,
            fill_kind=tatib.SlotKind.TEXT, title='Doa Pilihan', order_number=2)
        tatib.ServiceEntry.objects.create(
            tatib=self.template, kind=tatib.ServiceEntryKind.TEXT, parent=self.choice,
            order_number=3, title='Satu', text='Pilihan satu')
        tatib.ServiceEntry.objects.create(
            tatib=self.template, kind=tatib.ServiceEntryKind.TEXT, parent=self.choice,
            order_number=4, title='Dua', text='Pilihan dua')
        # --- legacy service (old rows) + bible for navigation legs ---
        self.legacy = tatib.TataIbadah.objects.create(
            name='Ibadah Lama', date=date(2026, 9, 6), is_active=True)
        self.legacy_row = tatib.TataIbadahItem.objects.create(
            tatib=self.legacy, order_number=1,
            item_type=tatib.TataIbadahItemType.TEXT, text='Baris lama')
        lang = bible.Language.objects.create(name='Indonesia')
        version = bible.Version.objects.create(
            lang=lang, name='Terjemahan Baru', abbreviation='TB')
        book = bible.Book.objects.create(name='Yoh', testament='new', number_of_chapters=2)
        self.translation = bible.BookTranslation.objects.create(
            version=version, book=book, translation='Yohanes')
        bible.Verse.objects.create(book_translation=self.translation, chapter=1, verse=1,
                                   text='Pada mulanya adalah Firman.')

        self._playwright = sync_playwright().start()
        try:
            self.browser = self._playwright.chromium.launch()
        except Exception as error:  # pragma: no cover - depends on environment
            self._playwright.stop()
            raise unittest.SkipTest(f'playwright browser unavailable: {error}')
        self._page_obj = None

    def tearDown(self):
        self._close_browser()
        super().tearDown()

    def _close_browser(self):
        if getattr(self, '_playwright', None) is None:
            return
        self.browser.close()
        self._playwright.stop()
        self._playwright = None
        self._page_obj = None

    # --- helpers ---

    def _text_entry(self, order, text):
        return tatib.ServiceEntry.objects.create(
            tatib=self.service, kind=tatib.ServiceEntryKind.TEXT,
            order_number=order, text=text)

    def _page(self, url, viewport=None, init=None):
        page = self.browser.new_page(viewport=viewport or {'width': 1440, 'height': 900})
        page.set_default_timeout(8000)
        if init:
            page.add_init_script(init)
        page.goto(self.live_server_url + url)
        if not init:
            page.wait_for_load_state('networkidle')
        page.wait_for_selector('#read', state='attached')
        page.wait_for_timeout(300)
        self._page_obj = page
        return page

    def _service_page(self, init=None):
        return self._page(reverse('web-tatib-service', args=[self.service.pk]), init=init)

    def _song_page(self, init=None):
        return self._page(reverse('web-song', args=[self.song.pk]), init=init)

    def _cluster(self, page):
        return page.locator('#readingHistory')

    def _assert_cluster(self, page, *, visible, undo=None, redo=None,
                        undo_label=None, redo_label=None):
        cluster = self._cluster(page)
        if not visible:
            page.wait_for_function(
                "() => { const c = document.getElementById('readingHistory');"
                " return c && c.hidden; }", timeout=8000)
            return
        page.wait_for_function(
            "() => { const c = document.getElementById('readingHistory');"
            " return c && !c.hidden; }", timeout=8000)
        page.wait_for_timeout(300)  # morph-in settles
        if undo is not None:
            self.assertEqual(page.locator('#histUndo').is_disabled(), not undo)
        if redo is not None:
            self.assertEqual(page.locator('#histRedo').is_disabled(), not redo)
        if undo_label:
            self.assertEqual(page.locator('#histUndo').get_attribute('aria-label'), undo_label)
        if redo_label:
            self.assertEqual(page.locator('#histRedo').get_attribute('aria-label'), redo_label)

    def _stage_texts(self, page):
        return page.evaluate("""() => [].slice.call(
          document.querySelectorAll('#readBody .tatib__tx'))
          .map(function (n) { return n.textContent.trim(); })""")

    def _wait_texts(self, page, expected):
        page.wait_for_function(
            "(want) => { const got = [].slice.call("
            "document.querySelectorAll('#readBody .tatib__tx'))"
            ".map(function (n) { return n.textContent.trim(); });"
            " return JSON.stringify(got) === JSON.stringify(want); }",
            arg=expected, timeout=10000)

    def _edit_entry_text(self, page, entry_pk, new_text):
        page.locator(f'.tatib__item[data-entry-pk="{entry_pk}"]').hover()
        page.locator(f'[data-entry-edit="{entry_pk}"]').click()
        page.wait_for_selector('dialog[open]')
        page.fill('#editorContent [name=text]', new_text)
        page.click('#editorContent form .editor__save')
        page.wait_for_function("!document.querySelector('dialog[open]')", timeout=10000)

    def _delete_entry(self, page, entry_pk):
        page.locator(f'.tatib__item[data-entry-pk="{entry_pk}"]').hover()
        page.locator(f'[data-entry-delete="{entry_pk}"]').click()
        page.wait_for_selector('[data-confirm-delete]')
        page.click('[data-confirm-delete]')
        page.wait_for_function("!document.querySelector('dialog[open]')", timeout=10000)

    def _verse_lyrics(self, page):
        return page.evaluate("""() => [].slice.call(
          document.querySelectorAll('#readBody .v .v__text'))
          .map(function (n) { return n.textContent.trim(); })""")

    def _wait_lyrics(self, page, expected):
        page.wait_for_function(
            "(want) => { const got = [].slice.call("
            "document.querySelectorAll('#readBody .v .v__text'))"
            ".map(function (n) { return n.textContent.trim(); });"
            " return JSON.stringify(got) === JSON.stringify(want); }",
            arg=expected, timeout=10000)

    def _sign_in_owner(self, page):
        page.goto(f'{self.live_server_url}/settings/')
        page.wait_for_load_state('networkidle')
        page.locator('#signinModeToggle').click()
        page.fill('#signinUsername', 'history-owner-e2e')
        page.fill('#signinPassword', 'history-owner-password')
        page.locator('#signinSubmit').click()
        page.wait_for_url('**/settings/general/')

    def _bump_delete_entry(self, pk):
        def work():
            try:
                tatib.ServiceEntry.objects.filter(pk=pk).delete()
            finally:
                connections.close_all()
        with ThreadPoolExecutor(max_workers=1) as pool:
            pool.submit(work).result()

    # --- US3 basics + FR-007 geometry ---

    def test_at_rest_cluster_is_hidden(self):
        page = self._service_page()
        self._assert_cluster(page, visible=False)
        self.assertFalse(page.locator('#histUndo').is_visible())
        page.close()

    def test_cluster_floats_centred_on_action_line(self):
        page = self._service_page()
        self._edit_entry_text(page, self.e1.pk, 'Pembuka baru')
        self._assert_cluster(page, visible=True, undo=True, redo=False)
        box = page.evaluate("""() => {
          const c = document.getElementById('readingHistory').getBoundingClientRect();
          const read = document.getElementById('read').getBoundingClientRect();
          const headTop = document.querySelector('.read__head-top').getBoundingClientRect();
          return {cx: c.left + c.width / 2, cy: c.top + c.height / 2,
                  readCx: read.left + read.width / 2,
                  headTop: headTop.top, headBottom: headTop.bottom, h: c.height};
        }""")
        self.assertLessEqual(abs(box['cx'] - box['readCx']), 2)
        self.assertGreaterEqual(box['cy'], box['headTop'] - 1)
        self.assertLessEqual(box['cy'], box['headBottom'] + 1)
        self.assertEqual(box['h'], 34)
        page.close()

    def test_cluster_position_at_phone_width(self):
        page = self._page(reverse('web-tatib-service', args=[self.service.pk]),
                          viewport={'width': 390, 'height': 844})
        page.evaluate("""() => document.dispatchEvent(new CustomEvent('history:record', {
          detail: {source: 'form', saveUrl: '/editor/entry/%d/save/',
            getUrl: '/editor/entry/%d/edit/', deleteUrl: '/editor/entry/%d/delete/',
            initial: [['text', 'lama']], submitted: [['text', 'baru']],
            response: {ok: true, id: %d, kind: 'entry'}}}))"""
                      % (self.e1.pk, self.e1.pk, self.e1.pk, self.e1.pk))
        self._assert_cluster(page, visible=True, undo=True)
        box = page.evaluate("""() => {
          const c = document.getElementById('readingHistory').getBoundingClientRect();
          const read = document.getElementById('read').getBoundingClientRect();
          return {cx: c.left + c.width / 2, readCx: read.left + read.width / 2};
        }""")
        self.assertLessEqual(abs(box['cx'] - box['readCx']), 2)
        page.close()

    def test_pressed_accent_is_primary_in_dark_mode(self):
        page = self._service_page()
        self._edit_entry_text(page, self.e1.pk, 'Pembuka baru')
        self._assert_cluster(page, visible=True, undo=True)
        for _ in range(3):
            theme = page.evaluate("() => document.documentElement.dataset.theme")
            if theme == 'dark':
                break
            page.locator('#themeBtn').click()
            page.wait_for_timeout(300)
        self.assertEqual(
            page.evaluate("() => document.documentElement.dataset.theme"), 'dark')
        btn = page.locator('#histUndo').bounding_box()
        self.assertIsNotNone(btn)
        page.mouse.move(btn['x'] + btn['width'] / 2, btn['y'] + btn['height'] / 2)
        page.mouse.down()
        page.wait_for_timeout(250)
        bg = page.locator('#histUndo').evaluate(
            "el => getComputedStyle(el).backgroundColor")
        page.mouse.up()
        self.assertEqual(bg, 'rgb(124, 156, 240)')
        page.close()

    # --- US1: service entries ---

    def test_edit_entry_undo_and_redo(self):
        page = self._service_page()
        self._assert_cluster(page, visible=False)
        self._edit_entry_text(page, self.e1.pk, 'Pembuka baru')
        self._wait_texts(page, ['Pembuka baru', 'Tengah', 'Penutup'])
        self._assert_cluster(page, visible=True, undo=True, redo=False,
                             undo_label='Undo edit entry')
        page.click('#histUndo')
        self._wait_texts(page, ['Pembuka lama', 'Tengah', 'Penutup'])
        self._assert_cluster(page, visible=True, undo=False, redo=True,
                             redo_label='Redo edit entry')
        page.click('#histRedo')
        self._wait_texts(page, ['Pembuka baru', 'Tengah', 'Penutup'])
        self._assert_cluster(page, visible=True, undo=True, redo=False)
        page.close()
        self._close_browser()
        self.assertEqual(
            list(self.service.service_entries.filter(kind=tatib.ServiceEntryKind.TEXT).order_by('order_number').values_list('text', flat=True)),
            ['Pembuka baru', 'Tengah', 'Penutup'])

    def test_add_entry_undo_and_redo_at_same_seam(self):
        page = self._service_page()
        page.locator('.tatib__item').first.hover()
        page.locator('#readBody .entry__add').first.locator('[data-entry-open="text"]').click()
        page.wait_for_selector('dialog[open]')
        page.fill('#editorContent [name=text]', 'Sisipan')
        page.click('#editorContent form .editor__save')
        page.wait_for_function("!document.querySelector('dialog[open]')", timeout=10000)
        self._wait_texts(page, ['Pembuka lama', 'Sisipan', 'Tengah', 'Penutup'])
        self._assert_cluster(page, visible=True, undo=True, undo_label='Undo add entry')
        page.click('#histUndo')
        self._wait_texts(page, ['Pembuka lama', 'Tengah', 'Penutup'])
        page.click('#histRedo')
        self._wait_texts(page, ['Pembuka lama', 'Sisipan', 'Tengah', 'Penutup'])
        page.close()
        self._close_browser()
        self.assertEqual(
            list(self.service.service_entries.filter(kind=tatib.ServiceEntryKind.TEXT).order_by('order_number').values_list('text', flat=True)),
            ['Pembuka lama', 'Sisipan', 'Tengah', 'Penutup'])

    def test_delete_entry_undo_and_redo(self):
        page = self._service_page()
        self._delete_entry(page, self.e2.pk)
        self._wait_texts(page, ['Pembuka lama', 'Penutup'])
        self._assert_cluster(page, visible=True, undo=True, undo_label='Undo delete entry')
        page.click('#histUndo')
        self._wait_texts(page, ['Pembuka lama', 'Tengah', 'Penutup'])
        page.click('#histRedo')
        self._wait_texts(page, ['Pembuka lama', 'Penutup'])
        page.close()
        self._close_browser()
        self.assertEqual(
            list(self.service.service_entries.filter(kind=tatib.ServiceEntryKind.TEXT).order_by('order_number').values_list('text', flat=True)),
            ['Pembuka lama', 'Penutup'])

    def test_reorder_entries_undo_and_redo(self):
        page = self._service_page()
        page.wait_for_selector('#chList [data-move-grip]')
        grip = page.locator(f'#chList [data-move-grip="{self.e1.pk}"]')
        grip.focus()
        with page.expect_response(lambda r: '/editor/entry/reorder/' in r.url) as written:
            page.keyboard.press('ArrowDown')
        self.assertTrue(written.value.ok)
        page.wait_for_timeout(600)
        self._wait_texts(page, ['Tengah', 'Pembuka lama', 'Penutup'])
        self._assert_cluster(page, visible=True, undo=True, undo_label='Undo reorder entries')
        page.click('#histUndo')
        self._wait_texts(page, ['Pembuka lama', 'Tengah', 'Penutup'])
        page.click('#histRedo')
        self._wait_texts(page, ['Tengah', 'Pembuka lama', 'Penutup'])
        page.close()
        self._close_browser()
        self.assertEqual(
            list(self.service.service_entries.filter(kind=tatib.ServiceEntryKind.TEXT).order_by('order_number').values_list('text', flat=True)),
            ['Tengah', 'Pembuka lama', 'Penutup'])

    def test_media_entry_delete_undo_and_redo(self):
        page = self._service_page()
        self._delete_entry(page, self.media_entry.pk)
        page.wait_for_function(
            "document.querySelectorAll('#readBody .tatib__tx').length === 3")
        self._assert_cluster(page, visible=True, undo=True, undo_label='Undo delete entry')
        page.click('#histUndo')
        page.wait_for_function(
            "document.body.innerText.includes('Slides')", timeout=10000)
        page.click('#histRedo')
        page.wait_for_function(
            "!document.querySelector('.entry__media-icon') &&"
            " document.querySelectorAll('#readBody .tatib__tx').length === 3", timeout=10000)
        page.close()
        self._close_browser()
        self.assertFalse(tatib.ServiceEntry.objects.filter(
            tatib=self.service, kind=tatib.ServiceEntryKind.MEDIA).exists())

    def test_screen_breaks_undo_and_redo(self):
        page = self._service_page()
        self._edit_entry_text(page, self.e1.pk, 'Satu\nDua\nTiga\nEmpat')
        page.locator(f'.tatib__item[data-entry-pk="{self.e1.pk}"]').hover()
        page.locator('[data-preview-open]').first.click()
        page.wait_for_selector('dialog[open] .preview__split')
        page.wait_for_selector('[data-break-after="1"]')
        with page.expect_response(lambda r: '/screen-breaks/' in r.url) as saved:
            page.locator('[data-break-after="1"]').click()
        self.assertTrue(saved.value.ok)
        page.keyboard.press('Escape')
        page.wait_for_function("!document.querySelector('dialog[open]')", timeout=10000)
        self._assert_cluster(page, visible=True, undo=True,
                             undo_label='Undo change screen breaks')
        page.click('#histUndo')
        page.wait_for_timeout(800)
        # reopen the preview: the gap must be unset again
        page.locator(f'.tatib__item[data-entry-pk="{self.e1.pk}"]').hover()
        page.locator('[data-preview-open]').first.click()
        page.wait_for_selector('dialog[open] .preview__split')
        gap_set = page.locator('[data-break-after="1"]').evaluate(
            "el => el.classList.contains('is-set')")
        page.keyboard.press('Escape')
        self.assertFalse(gap_set)
        page.close()

    def test_choice_delete_undo_restores_group(self):
        page = self._page(reverse('web-tatib-service', args=[self.template.pk]) + '?mode=template')
        page.wait_for_selector(f'.tatib__item[data-entry-pk="{self.choice.pk}"]')
        self._delete_entry(page, self.choice.pk)
        page.wait_for_function(
            "!document.querySelector('.choice__options')", timeout=10000)
        self._assert_cluster(page, visible=True, undo=True, undo_label='Undo delete entry')
        page.click('#histUndo')
        page.wait_for_function(
            "document.body.innerText.includes('Pilihan satu') &&"
            " document.body.innerText.includes('Pilihan dua')", timeout=15000)
        page.click('#histRedo')
        page.wait_for_function(
            "!document.querySelector('.choice__options')", timeout=10000)
        page.close()
        self._close_browser()
        self.assertFalse(tatib.ServiceEntry.objects.filter(
            tatib=self.template, parent=self.choice).exists())
        self.assertFalse(tatib.ServiceEntry.objects.filter(pk=self.choice.pk).exists())

    def test_legacy_row_edit_undo_and_redo(self):
        page = self._page(reverse('web-tatib-service', args=[self.legacy.pk]))
        page.locator('.tatib__item').first.hover()
        page.locator(f'[data-old-item-edit="{self.legacy_row.pk}"]').click()
        page.wait_for_selector('dialog[open]')
        page.fill('#editorContent [name=text]', 'Baris baru')
        page.click('#editorContent form .editor__save')
        page.wait_for_function("!document.querySelector('dialog[open]')", timeout=10000)
        self._wait_texts(page, ['Baris baru'])
        self._assert_cluster(page, visible=True, undo=True, undo_label='Undo edit row')
        page.click('#histUndo')
        self._wait_texts(page, ['Baris lama'])
        page.click('#histRedo')
        self._wait_texts(page, ['Baris baru'])
        page.close()

    def test_legacy_row_delete_undo_and_redo(self):
        second = tatib.TataIbadahItem.objects.create(
            tatib=self.legacy, order_number=2,
            item_type=tatib.TataIbadahItemType.TEXT, title='Penutup', text='Doa penutup')
        page = self._page(reverse('web-tatib-service', args=[self.legacy.pk]))
        self._wait_texts(page, ['Baris lama', 'Doa penutup'])
        page.locator('.tatib__item').first.hover()
        page.locator(f'[data-old-item-delete="{self.legacy_row.pk}"]').click()
        page.wait_for_selector('[data-confirm-delete]')
        page.click('[data-confirm-delete]')
        page.wait_for_function("!document.querySelector('dialog[open]')", timeout=10000)
        self._wait_texts(page, ['Doa penutup'])
        self._assert_cluster(page, visible=True, undo=True, undo_label='Undo delete row')
        page.click('#histUndo')
        self._wait_texts(page, ['Baris lama', 'Doa penutup'])
        created = tatib.TataIbadahItem.objects.filter(
            tatib=self.legacy, text='Baris lama').first()
        self.assertIsNotNone(created)
        self.assertNotEqual(created.pk, self.legacy_row.pk)
        self.assertEqual(created.order_number, 1)
        second.refresh_from_db()
        self.assertEqual(second.order_number, 2)
        self.assertFalse(tatib.ServiceEntry.objects.filter(tatib=self.legacy).exists())
        page.click('#histRedo')
        self._wait_texts(page, ['Doa penutup'])
        self.assertFalse(tatib.TataIbadahItem.objects.filter(pk=created.pk).exists())
        page.close()

    def test_template_legacy_row_delete_undo_and_redo(self):
        row = tatib.TataIbadahItem.objects.create(
            tatib=self.template, order_number=5,
            item_type=tatib.TataIbadahItemType.END_OF_SECTION, text='Catatan template')
        page = self._page(
            reverse('web-tatib-service', args=[self.template.pk]) + '?mode=template')
        page.locator(f'[data-old-item-delete="{row.pk}"]').scroll_into_view_if_needed()
        page.locator(f'[data-old-item-delete="{row.pk}"]').hover()
        page.locator(f'[data-old-item-delete="{row.pk}"]').click()
        page.wait_for_selector('[data-confirm-delete]')
        page.click('[data-confirm-delete]')
        page.wait_for_function("!document.querySelector('dialog[open]')", timeout=10000)
        page.wait_for_function(
            "!document.querySelector('[data-old-item-pk=\"" + str(row.pk) + "\"]')",
            timeout=10000)
        self._assert_cluster(page, visible=True, undo=True, undo_label='Undo delete row')
        page.click('#histUndo')
        page.wait_for_function(
            "() => document.body.textContent.includes('Catatan template')", timeout=10000)
        created = tatib.TataIbadahItem.objects.filter(
            tatib=self.template, text='Catatan template').first()
        self.assertIsNotNone(created)
        self.assertNotEqual(created.pk, row.pk)
        self.assertEqual(created.item_type, tatib.TataIbadahItemType.END_OF_SECTION)
        page.click('#histRedo')
        page.wait_for_function(
            "!document.body.textContent.includes('Catatan template')", timeout=10000)
        self.assertFalse(tatib.TataIbadahItem.objects.filter(pk=created.pk).exists())
        page.close()

    def test_sidebar_rename_of_open_service_undo_and_redo(self):
        page = self._service_page()
        control = page.locator(
            f'#panelBody [data-editor-open="tatib"][data-editor-id="{self.service.pk}"]')
        control.scroll_into_view_if_needed()
        control.locator('xpath=ancestor::li[1]').hover()
        control.click()
        page.wait_for_selector('dialog[open]')
        page.fill('#editorContent [name=name]', 'Ibadah Renamed')
        page.click('#editorContent form .editor__save')
        page.wait_for_function("!document.querySelector('dialog[open]')", timeout=10000)
        page.wait_for_function("document.querySelector('#readName').textContent.trim() === 'Ibadah Renamed'")
        self._assert_cluster(page, visible=True, undo=True,
                             undo_label='Undo edit Tata Ibadah')
        page.click('#histUndo')
        page.wait_for_function("document.querySelector('#readName').textContent.trim() === 'Ibadah Uji Undo'")
        page.click('#histRedo')
        page.wait_for_function("document.querySelector('#readName').textContent.trim() === 'Ibadah Renamed'")
        page.close()

    def test_failed_undo_keeps_pointer_and_reports(self):
        page = self._service_page()
        self._edit_entry_text(page, self.e1.pk, 'Pembuka baru')
        self._assert_cluster(page, visible=True, undo=True)
        self._bump_delete_entry(self.e1.pk)
        page.click('#histUndo')
        page.wait_for_function(
            "() => document.querySelector('.edit-toasts') &&"
            " document.querySelector('.edit-toasts').textContent.includes('Could not undo')",
            timeout=15000)
        # pointer unmoved: Undo still offered, Redo still not
        self._assert_cluster(page, visible=True, undo=True, redo=False)
        page.close()

    # --- US2: song verses ---

    def _open_verse_editor(self, page, verse_pk):
        page.locator(f'.v[data-verse="{verse_pk}"]').hover()
        pencil = page.locator(f'[data-verse-edit="{verse_pk}"]')
        expect(pencil).to_be_visible()
        # Row-number spans intermittently intercept pointer clicks here
        # (see ITEM-333); the delegated handler sees a real bubbling click.
        pencil.evaluate('el => el.click()')

    def _edit_verse(self, page, verse_pk, new_lyric):
        self._open_verse_editor(page, verse_pk)
        page.wait_for_selector('dialog[open]')
        page.fill('#editorContent textarea', new_lyric)
        page.click('#editorContent form .editor__save')
        page.wait_for_function("!document.querySelector('dialog[open]')", timeout=10000)
        page.wait_for_selector('.v')

    def test_verse_edit_undo_redo_without_reload(self):
        page = self._song_page()
        page.evaluate("() => { window.__historyAlive = 'yes'; }")
        self._edit_verse(page, self.verses[0].pk, 'Bait satu baru')
        self._wait_lyrics(page, ['Bait satu baru', 'Bait dua', 'Bait tiga'])
        self.assertEqual(page.evaluate("() => window.__historyAlive"), 'yes',
                         'verse save must refresh in place, not reload')
        self._assert_cluster(page, visible=True, undo=True, undo_label='Undo edit verse')
        page.click('#histUndo')
        self._wait_lyrics(page, ['Bait satu lama', 'Bait dua', 'Bait tiga'])
        page.click('#histRedo')
        self._wait_lyrics(page, ['Bait satu baru', 'Bait dua', 'Bait tiga'])
        page.close()
        self._close_browser()
        self.assertEqual(
            list(self.song.verse_set.filter(is_deleted=False).order_by('number').values_list('lyric', flat=True)),
            ['Bait satu baru', 'Bait dua', 'Bait tiga'])

    def test_verse_add_and_delete_undo_redo(self):
        page = self._song_page()
        page.locator('[data-add-verse]').first.click()
        page.wait_for_selector('dialog[open]')
        page.fill('#editorContent textarea', 'Bait empat')
        page.click('#editorContent form .editor__save')
        page.wait_for_function("!document.querySelector('dialog[open]')", timeout=10000)
        self._wait_lyrics(page, ['Bait satu lama', 'Bait dua', 'Bait tiga', 'Bait empat'])
        self._assert_cluster(page, visible=True, undo=True, undo_label='Undo add verse')
        page.click('#histUndo')
        self._wait_lyrics(page, ['Bait satu lama', 'Bait dua', 'Bait tiga'])
        page.click('#histRedo')
        self._wait_lyrics(page, ['Bait satu lama', 'Bait dua', 'Bait tiga', 'Bait empat'])

        self._open_verse_editor(page, self.verses[1].pk)
        page.wait_for_selector('dialog[open]')
        page.locator('[data-verse-delete]').click()
        page.wait_for_selector('[data-confirm-delete]')
        page.click('[data-confirm-delete]')
        page.wait_for_function("!document.querySelector('dialog[open]')", timeout=10000)
        self._wait_lyrics(page, ['Bait satu lama', 'Bait tiga', 'Bait empat'])
        self._assert_cluster(page, visible=True, undo=True, undo_label='Undo delete verse')
        page.click('#histUndo')
        self._wait_lyrics(page, ['Bait satu lama', 'Bait dua', 'Bait tiga', 'Bait empat'])
        page.click('#histRedo')
        self._wait_lyrics(page, ['Bait satu lama', 'Bait tiga', 'Bait empat'])
        page.close()
        self._close_browser()
        self.assertEqual(
            list(self.song.verse_set.filter(is_deleted=False).order_by('number').values_list('lyric', flat=True)),
            ['Bait satu lama', 'Bait tiga', 'Bait empat'])

    def test_verse_reorder_undo_and_redo(self):
        page = self._song_page()
        grip = page.locator(f'.v[data-verse="{self.verses[0].pk}"] .v__grip')
        grip.focus()
        with page.expect_response(lambda r: '/editor/verse/reorder/' in r.url) as written:
            page.keyboard.press('ArrowDown')
        self.assertTrue(written.value.ok)
        page.wait_for_timeout(500)
        self._wait_lyrics(page, ['Bait dua', 'Bait satu lama', 'Bait tiga'])
        self._assert_cluster(page, visible=True, undo=True, undo_label='Undo reorder verses')
        page.click('#histUndo')
        self._wait_lyrics(page, ['Bait satu lama', 'Bait dua', 'Bait tiga'])
        page.click('#histRedo')
        self._wait_lyrics(page, ['Bait dua', 'Bait satu lama', 'Bait tiga'])
        page.close()

    def test_hymn_lyric_edit_undo_and_redo(self):
        page = self._song_page()
        self._sign_in_owner(page)
        page.goto(self.live_server_url + reverse('web-song', args=[self.hymn.pk]))
        page.wait_for_load_state('networkidle')
        page.wait_for_selector('.v')
        self._edit_verse(page, self.hymn_verse.pk, 'Bait hymn baru')
        self._wait_lyrics(page, ['Bait hymn baru'])
        self._assert_cluster(page, visible=True, undo=True, undo_label='Undo edit verse')
        page.click('#histUndo')
        self._wait_lyrics(page, ['Bait hymn lama'])
        page.click('#histRedo')
        self._wait_lyrics(page, ['Bait hymn baru'])
        page.close()

    # --- lifetime + freshness + native undo ---

    def test_history_dies_on_page_change_and_reload(self):
        page = self._service_page()
        self._edit_entry_text(page, self.e1.pk, 'Pembuka baru')
        self._assert_cluster(page, visible=True, undo=True)
        # move to a song in-page (shell swap), then back: the stack is gone
        page.locator('[data-panel="kidung"]').click()
        page.wait_for_selector('#panelBody .book')
        page.locator('#panelBody .book').first.click()
        page.wait_for_selector('#chList .songrow')
        page.locator('#chList .songrow').first.click()
        page.wait_for_function(
            "() => document.getElementById('read').dataset.pageKind === 'song'")
        self._assert_cluster(page, visible=False)
        page.locator('[data-panel="tatib"]').click()
        page.wait_for_selector('#panelBody .book')
        page.locator(f'.book[href="{reverse("web-tatib-service", args=[self.service.pk])}"]').click()
        page.wait_for_function(
            "() => document.querySelector('#readName') &&"
            " document.querySelector('#readName').textContent.trim() !== ''")
        page.wait_for_timeout(500)
        self._assert_cluster(page, visible=False)
        # and a full reload starts empty even though the edit persisted
        self.assertIn('Pembuka baru', self._stage_texts(page))
        page.reload()
        page.wait_for_load_state('networkidle')
        page.wait_for_selector('#read', state='attached')
        self._assert_cluster(page, visible=False)
        page.close()

    def test_cluster_hides_under_freshness_badge(self):
        page = self._service_page(init='window.GKPS_FRESHNESS_INTERVAL = 100;')
        self._edit_entry_text(page, self.e1.pk, 'Pembuka baru')
        self._assert_cluster(page, visible=True, undo=True)
        page.evaluate("""() => {
          const read = document.getElementById('read');
          read.dataset.pageVersion = String(Number(read.dataset.pageVersion) - 1);
        }""")
        page.wait_for_selector('#freshnessBadge:not([hidden])', timeout=10000)
        page.wait_for_timeout(600)
        self._assert_cluster(page, visible=False)
        page.click('[data-freshness-reload]')
        page.wait_for_function(
            "() => document.getElementById('freshnessBadge').hidden", timeout=10000)
        self._assert_cluster(page, visible=True, undo=True)
        page.close()

    def test_native_undo_untouched_in_textarea(self):
        page = self._song_page()
        self._open_verse_editor(page, self.verses[0].pk)
        page.wait_for_selector('dialog[open] textarea')
        page.locator('#editorContent textarea').click()
        page.keyboard.press('End')
        page.keyboard.type('XYZ')
        self.assertTrue(page.locator('#editorContent textarea').input_value().endswith('XYZ'))
        page.keyboard.press('Control+z')
        page.wait_for_timeout(300)
        self.assertFalse(page.locator('#editorContent textarea').input_value().endswith('XYZ'))
        self._assert_cluster(page, visible=False)
        page.close()
