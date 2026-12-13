"""The primary action (Save) is disabled until the form's required fields are
filled/selected, across every editable form in the shared #editorModal.

Sidebar editors (songbook/song/tatib/verse) use the browser's constraint
validation over their Django-required fields. Entry forms read the controls their
pickers write (hidden selects for book/chapter/verse/song, the verse checkboxes,
the textarea/text), because those required values are not standard validated
inputs. The legacy row form requires its text for a text row.
"""

import unittest
from datetime import date

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import override_settings, tag
from django.urls import reverse

from multimedia.bible import models as bible
from multimedia.songs import models as songs
from multimedia.tatib import models as tatib

try:
    from playwright.sync_api import sync_playwright
    HAS_PLAYWRIGHT = True
except ImportError:  # pragma: no cover - depends on environment
    HAS_PLAYWRIGHT = False


def save_state(page):
    return page.evaluate("""() => {
      const f = document.querySelector('#editorModal form.editor__form');
      const s = f && f.querySelector('.editor__save');
      return {open: !!(f && document.getElementById('editorModal').open),
              disabled: s ? s.disabled : null,
              validity: f ? f.checkValidity() : null};
    }""")


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class RequiredSaveGateE2ETests(StaticLiveServerTestCase):
    def _seed(self):
        lang, _ = bible.Language.objects.get_or_create(name='Indonesia')
        version, _ = bible.Version.objects.get_or_create(
            lang=lang, name='Terjemahan Baru', abbreviation='TB')
        mat, _ = bible.Book.objects.get_or_create(
            name='Mat', testament='new', number_of_chapters=28)
        mat_tb, _ = bible.BookTranslation.objects.get_or_create(
            version=version, book=mat, translation='Matius')
        bible.Verse.objects.get_or_create(
            book_translation=mat_tb, chapter=5, verse=13,
            defaults={'text': 'Kamu adalah garam dunia.'})
        bible.Verse.objects.get_or_create(
            book_translation=mat_tb, chapter=5, verse=14,
            defaults={'text': 'Kamu adalah terang dunia.'})
        bible.Verse.objects.get_or_create(
            book_translation=mat_tb, chapter=1, verse=1,
            defaults={'text': 'Dalam awal mulia Tulisan Injil Lukas.'})
        nkb, _ = songs.Book.objects.get_or_create(
            name='Nyanyikanlah Kidung Baru', short_name='NKB', is_hymn_book=True)
        song, _ = songs.Song.objects.get_or_create(
            book=nkb, number=12, title='Di Waktu Pagi', key='c')
        songs.Verse.objects.get_or_create(song=song, number=1,
                                         defaults={'lyric': 'Di waktu pagi aku bersyukur'})
        songs.Verse.objects.get_or_create(song=song, number=2,
                                         defaults={'lyric': 'Bersama seluruh ciptaan'})
        service, _ = tatib.TataIbadah.objects.get_or_create(
            name='Gate Service', defaults={'date': date(2026, 10, 25), 'is_active': True})
        tatib.TataIbadahItem.objects.get_or_create(
            tatib=service, item_type=tatib.TataIbadahItemType.TEXT, title='Pembukaan',
            defaults={'text': 'KJ 120', 'order_number': 1})
        return service

    def setUp(self):
        super().setUp()
        self.service = self._seed()
        self.legacy = tatib.TataIbadahItem.objects.get(title='Pembukaan')
        self.playwright = sync_playwright().start()
        try:
            self.browser = self.playwright.chromium.launch()
        except Exception as error:  # pragma: no cover - depends on environment
            self.playwright.stop()
            self.skipTest(f'playwright browser unavailable: {error}')
        self.page = self.browser.new_page(viewport={'width': 1440, 'height': 900})

    def tearDown(self):
        self.browser.close()
        self.playwright.stop()
        super().tearDown()

    def _open_service(self):
        page = self.page
        page.goto(self.live_server_url + reverse('web-index'))
        page.wait_for_load_state('networkidle')
        page.locator('[data-panel="tatib"]').click()
        page.locator(
            f'.book[href="{reverse("web-tatib-service", args=[self.service.pk])}"]').click()
        page.wait_for_function(
            "document.querySelector('#readName') && document.querySelector('#readName').textContent.trim() === 'Gate Service'")
        page.wait_for_timeout(600)
        return page

    def _new_tatib(self):
        page = self.page
        page.goto(self.live_server_url + reverse('web-index'))
        page.wait_for_load_state('networkidle')
        page.locator('[data-panel="tatib"]').click()
        page.locator('#panelAdd').first.click()
        page.wait_for_selector('#editorModal form.editor__form', state='visible')
        page.wait_for_timeout(1200)
        return page

    # --- sidebar editors: browser constraint validation over Django-required fields

    def test_new_tatib_save_disabled_until_name(self):
        page = self._new_tatib()
        self.assertTrue(save_state(page)['open'])
        self.assertTrue(save_state(page)['disabled'], 'new tatib with no name should disable Save')
        page.fill('#id_name', 'Gate Service Renamed')
        page.wait_for_timeout(200)
        self.assertFalse(save_state(page)['disabled'], 'filling the name should enable Save')

    def test_edit_tatib_save_enabled_when_clean(self):
        page = self._open_service()
        row = page.locator(
            f'#panelBody [data-editor-open="tatib"][data-editor-id="{self.service.pk}"]')
        row.locator('xpath=ancestor::li[1]').hover()
        row.click()
        page.wait_for_selector('dialog[open]')
        page.wait_for_timeout(600)
        self.assertFalse(save_state(page)['disabled'], 'clean edit with all required fields should enable Save')

    # --- legacy row form: a text row needs its text

    def _open_legacy_edit(self):
        page = self._open_service()
        page.locator(f'#readBody [data-old-item-pk="{self.legacy.pk}"]').first.hover()
        page.locator(f'[data-old-item-edit="{self.legacy.pk}"]').click()
        page.wait_for_selector('dialog[open]')
        page.wait_for_timeout(400)
        return page

    def test_legacy_text_disabled_when_cleared(self):
        page = self._open_legacy_edit()
        self.assertFalse(save_state(page)['disabled'], 'legacy text row with text should enable Save')
        page.fill('[name="text"]', '')
        page.wait_for_timeout(200)
        self.assertTrue(save_state(page)['disabled'], 'clearing the text should disable Save')
        page.fill('[name="text"]', 'KJ 152')
        page.wait_for_timeout(200)
        self.assertFalse(save_state(page)['disabled'], 'retyping the text should enable Save')

    # --- entry forms: the controls the pickers write

    def _open_new_entry(self, kind):
        page = self._open_service()
        page.locator(f'[data-entry-open="{kind}"]').first.click(force=True)
        page.wait_for_selector('#editorModal form.editor__form', state='visible')
        page.wait_for_timeout(1200)
        return page

    def test_scripture_save_disabled_until_passage(self):
        page = self._open_new_entry('scripture')
        self.assertTrue(save_state(page)['disabled'], 'new scripture with no book should disable Save')
        page.locator('[data-entry-picker="book"] [data-menu-anchor]').click()
        page.wait_for_selector('[data-entry-picker="book"] [data-book]', timeout=5000)
        page.locator('[data-entry-picker="book"] [data-book]').first.click()
        page.wait_for_timeout(2500)
        self.assertFalse(save_state(page)['disabled'],
                         'choosing a book (with chapter/verse auto-set) should enable Save')

    def test_song_save_enabled_after_auto_verse_one(self):
        page = self._open_new_entry('song')
        self.assertTrue(save_state(page)['disabled'], 'new song with no song should disable Save')
        page.locator('[data-entry-picker="song"] [data-menu-anchor]').click()
        page.wait_for_selector('[data-entry-picker="song"] [data-song]', timeout=5000)
        page.locator('[data-entry-picker="song"] [data-song]').first.click()
        page.wait_for_timeout(800)
        self.assertFalse(save_state(page)['disabled'],
                         'picking a song should enable Save through its auto-ticked verse 1')

    def test_song_save_disabled_after_clearing_all_verses(self):
        page = self._open_new_entry('song')
        page.locator('[data-entry-picker="song"] [data-menu-anchor]').click()
        page.wait_for_selector('[data-entry-picker="song"] [data-song]', timeout=5000)
        page.locator('[data-entry-picker="song"] [data-song]').first.click()
        page.wait_for_timeout(800)
        self.assertFalse(save_state(page)['disabled'], 'picking a song should enable Save')
        page.locator('[data-entry-picker="verses"] [data-verse-clear]').click()
        page.wait_for_timeout(200)
        self.assertTrue(save_state(page)['disabled'], 'clearing every verse should disable Save')
        page.locator('[data-entry-picker="verses"] .editor__verse-tile input[type=checkbox]').first.check(force=True)
        page.wait_for_timeout(200)
        self.assertFalse(save_state(page)['disabled'], 'ticking a verse should enable Save')
        # clearing every verse and re-picking the same song must stay empty
        page.locator('[data-entry-picker="verses"] [data-verse-clear]').click()
        page.wait_for_timeout(200)
        current = page.locator('#id_song').input_value()
        search = page.locator('#entry-song-search')
        search.fill(search.input_value())
        page.wait_for_selector('#entry-song-options [data-song]')
        page.locator(
            f'#entry-song-options [data-song][data-song="{current}"]').first.click()
        page.wait_for_timeout(600)
        self.assertTrue(save_state(page)['disabled'],
                        're-picking the same song with an empty kept set stays empty')
        checked = page.evaluate(
            "[...document.querySelectorAll('#entry-verses input[type=checkbox]:checked')].length")
        self.assertEqual(checked, 0, 'an empty kept set must not fall back to verse 1')