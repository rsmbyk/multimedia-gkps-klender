"""Editing a settled fill-in inside the Generate modal reopens its form filled
with the values it was settled with, for every kind a fill-in can resolve to.

Settling a slot only ever validated its form — nothing is stored server-side —
so the values live in the dialog (and its seven-day draft). Edit used to fetch
the kind's blank New form and ask the operator to choose everything again;
now it carries the settled data back and the server renders the form bound
to it, exactly as an ordinary entry's Edit form renders its entry.
"""

import json
import unittest
from datetime import date

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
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

KEY_PREFIX = 'gkps:generate:'


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class GenerateFillInEditPrefillTests(StaticLiveServerTestCase):
    def setUp(self):
        self.template = tatib.TataIbadah.objects.create(name='Skeleton', is_active=True)
        tatib.ServiceEntry.objects.create(
            tatib=self.template, kind=tatib.ServiceEntryKind.TEXT, order_number=1,
            title='Votum', text='Pertolongan kita adalah dalam nama Tuhan.')
        self.text_fill = tatib.ServiceEntry.objects.create(
            tatib=self.template, kind=tatib.ServiceEntryKind.FILL_IN,
            fill_kind=tatib.SlotKind.TEXT, title='Doa Syafaat', order_number=2)
        self.song_fill = tatib.ServiceEntry.objects.create(
            tatib=self.template, kind=tatib.ServiceEntryKind.FILL_IN,
            fill_kind=tatib.SlotKind.SONG, title='Lagu Pembuka', order_number=3)
        self.scripture_fill = tatib.ServiceEntry.objects.create(
            tatib=self.template, kind=tatib.ServiceEntryKind.FILL_IN,
            fill_kind=tatib.SlotKind.SCRIPTURE, title='Bacaan Pertama', order_number=4)
        self.media_fill = tatib.ServiceEntry.objects.create(
            tatib=self.template, kind=tatib.ServiceEntryKind.FILL_IN,
            fill_kind=tatib.SlotKind.MEDIA, title='Tayangan', order_number=5)

        book = songs.Book.objects.create(
            name='Nyanyikanlah Kidung Baru', short_name='NKB', is_hymn_book=True)
        self.song = songs.Song.objects.create(
            book=book, number=152, title='Ada Kuasa', key='c')
        self.verses = [
            songs.Verse.objects.create(song=self.song, number=n, lyric=f'bait {n}')
            for n in (1, 2, 3)]

        lang = bible.Language.objects.create(name='Indonesia')
        version = bible.Version.objects.create(
            lang=lang, name='Terjemahan Baru', abbreviation='TB')
        scripture_book = bible.Book.objects.create(
            name='Mat', testament='new', number_of_chapters=28)
        self.matius = bible.BookTranslation.objects.create(
            version=version, book=scripture_book, translation='Matius')
        for number in (13, 14, 15):
            bible.Verse.objects.create(
                book_translation=self.matius, chapter=5, verse=number,
                text=f'Kamu adalah garam dunia {number}.')

        self.media = tatib.MediaIdentity.objects.create(
            sha256='e' * 64, byte_count=2048, family='image',
            display_filename='banner.png')

        self.start_browser()

    def start_browser(self):
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch()
        self.page = self.browser.new_page(viewport={'width': 1440, 'height': 900})
        self._stopped = False

    def stop_browser(self):
        if getattr(self, '_stopped', True):
            return
        self.page.close()
        self.browser.close()
        self.playwright.stop()
        self._stopped = True

    def tearDown(self):
        self.stop_browser()
        super().tearDown()

    # --------------------------------------------------------------- helpers

    def goto_template(self):
        self.page.goto(self.live_server_url + reverse(
            'web-tatib-service', args=[self.template.pk]))
        self.page.wait_for_timeout(400)

    def open_generate(self):
        self.page.click('[data-generate-open]')
        expect(self.page.locator('#generateModal')).to_be_visible()

    def preseed(self, slot, data, label=''):
        """Write the seven-day draft a settled slot leaves behind, as a browser
        that settled it earlier would hold it, then open the modal on it."""
        settled = {str(slot.pk): {'label': label, 'data': data}}
        record = {'v': 2, 'step': 1, 'settled': settled, 'name': '', 'date': '',
                  'savedAt': 0}
        self.goto_template()
        self.page.evaluate(
            """([key, record]) => {
              record.savedAt = Date.now();
              localStorage.setItem(key, JSON.stringify(record));
            }""", [KEY_PREFIX + str(self.template.pk), record])
        self.open_generate()
        row = self.page.locator(f'[data-slot-row="{slot.pk}"]')
        expect(row).to_have_attribute('data-set', 'true')
        return row

    def click_slot_action(self, slot):
        self.page.click(f'[data-slot-row="{slot.pk}"] [data-slot-action]')
        expect(self.page.locator('#editorContent form')).to_be_visible()

    def record(self):
        raw = self.page.evaluate(
            'key => localStorage.getItem(key)', KEY_PREFIX + str(self.template.pk))
        return json.loads(raw) if raw else None

    # ------------------------------------------------------------------ text

    def test_editing_a_settled_text_fill_in_reopens_with_its_text_and_mode(self):
        self.goto_template()
        self.open_generate()
        # The first Set still opens blank.
        self.click_slot_action(self.text_fill)
        self.assertEqual(self.page.input_value('#editorContent textarea[name="text"]'), '')
        self.page.fill('#editorContent textarea[name="text"]', 'Tuhan, dengarkanlah kami.')
        self.page.click('#editorContent [data-create-mode="single_screen"]')
        self.page.click('#editorContent .editor__save')
        expect(self.page.locator('#editorModal')).to_be_hidden()
        row = self.page.locator(f'[data-slot-row="{self.text_fill.pk}"]')
        expect(row).to_have_attribute('data-set', 'true')

        # Edit reopens filled: the words and the screen mode chosen at Set.
        self.click_slot_action(self.text_fill)
        expect(self.page.locator('#editorContent textarea[name="text"]')) \
            .to_have_value('Tuhan, dengarkanlah kami.')
        mode = self.page.evaluate("""() => {
          const switcher = document.querySelector('[data-create-screen-mode]');
          const pressed = mode => document.querySelector(
            '[data-create-mode="' + mode + '"]').getAttribute('aria-pressed');
          return {selected: switcher.dataset.selected,
                  single: pressed('single_screen'), multi: pressed('multi_line')};
        }""")
        self.assertEqual(mode, {'selected': 'single_screen', 'single': 'true',
                                'multi': 'false'})
        expect(self.page.locator('#editorContent .editor__save')).to_be_enabled()
        expect(self.page.locator('#editorTitle')).to_contain_text('Edit text')

        # Cancelling the filled form changes nothing: the settled words stand.
        before = self.record()
        self.page.click('#editorContent .editor__cancel')
        expect(self.page.locator('#editorModal')).to_be_hidden()
        self.assertEqual(self.record(), before)

        # Revising from the filled form replaces the settled words.
        self.click_slot_action(self.text_fill)
        expect(self.page.locator('#editorContent textarea[name="text"]')) \
            .to_have_value('Tuhan, dengarkanlah kami.')
        self.page.fill('#editorContent textarea[name="text"]', 'Tuhan, dengarkanlah doa kami.')
        self.page.click('#editorContent .editor__save')
        expect(self.page.locator('#editorModal')).to_be_hidden()
        settled = self.record()['settled'][str(self.text_fill.pk)]
        self.assertEqual(settled['data']['text'], ['Tuhan, dengarkanlah doa kami.'])
        self.assertEqual(settled['data']['default_screen_mode'], ['single_screen'])

    # ------------------------------------------------------------------ song

    def test_editing_a_settled_song_fill_in_reopens_with_song_and_verses(self):
        verse_ids = [str(v.pk) for v in self.verses[:2]]
        self.preseed(self.song_fill, {
            'kind': [str(int(tatib.ServiceEntryKind.SONG))],
            'song': [str(self.song.pk)], 'verses': verse_ids,
        }, label='NKB 152 — Ada Kuasa · Bait 1–2')
        self.click_slot_action(self.song_fill)

        expect(self.page.locator('#entry-song-search')) \
            .to_have_value('NKB 152 Ada Kuasa')
        self.assertEqual(self.page.input_value('#id_song'), str(self.song.pk))
        checked = self.page.evaluate("""() =>
          [...document.querySelectorAll('#editorContent [name="verses"]:checked')]
            .map(el => el.value)""")
        self.assertEqual(sorted(checked), sorted(verse_ids))
        expect(self.page.locator('[data-verses-summary]')).to_contain_text('Bait 1–2')
        expect(self.page.locator('#editorContent .editor__save')).to_be_enabled()

        # Saving the filled form unchanged settles the same song again.
        self.page.click('#editorContent .editor__save')
        expect(self.page.locator('#editorModal')).to_be_hidden()
        expect(self.page.locator(
            f'[data-slot-row="{self.song_fill.pk}"] .g-value')) \
            .to_contain_text('Ada Kuasa')

    # -------------------------------------------------------------- scripture

    def test_editing_a_settled_scripture_fill_in_reopens_with_its_passage(self):
        self.preseed(self.scripture_fill, {
            'kind': [str(int(tatib.ServiceEntryKind.SCRIPTURE))],
            'book_translation': [str(self.matius.pk)], 'chapter': ['5'],
            'verse_start': ['13'], 'verse_end': ['14'],
        }, label='Matius 5:13-14')
        self.click_slot_action(self.scripture_fill)

        expect(self.page.locator('#entry-book-search')).to_have_value('Matius')
        self.assertEqual(
            self.page.input_value('#id_book_translation'), str(self.matius.pk))
        expect(self.page.locator('#entry-chapter-trigger [data-picker-label]')) \
            .to_contain_text('5')
        expect(self.page.locator('#entry-verse_start-trigger [data-picker-label]')) \
            .to_contain_text('13')
        expect(self.page.locator('#entry-verse_end-trigger [data-picker-label]')) \
            .to_contain_text('14')
        expect(self.page.locator('#editorContent .editor__save')).to_be_enabled()

        self.page.click('#editorContent .editor__save')
        expect(self.page.locator('#editorModal')).to_be_hidden()
        expect(self.page.locator(
            f'[data-slot-row="{self.scripture_fill.pk}"] .g-value')) \
            .to_contain_text('Matius 5:13-14')

    # ----------------------------------------------------------------- media

    def test_editing_a_settled_media_fill_in_reopens_with_its_file(self):
        sample = {'sha256': self.media.sha256, 'name': 'banner.png',
                  'family': 'image', 'size': 2048,
                  'uploaded_at': '2026-12-01T00:00:00+00:00'}

        def companion(route):
            url = route.request.url
            payload = {'files': [sample]} if url.endswith('/files') \
                else {'error': 'Not found'}
            route.fulfill(status=200, content_type='application/json',
                          body=json.dumps(payload),
                          headers={'Access-Control-Allow-Origin': self.live_server_url})

        self.page.route('http://127.0.0.1:63174/**', companion)
        self.preseed(self.media_fill, {
            'kind': [str(int(tatib.ServiceEntryKind.MEDIA))],
            'title': ['Tayangan'], 'media': [self.media.sha256],
            'media_filename': ['banner.png'],
        }, label='banner.png · Image')
        self.click_slot_action(self.media_fill)

        self.assertEqual(
            self.page.input_value('#editorContent input[name="media"]'),
            self.media.sha256)
        self.assertEqual(
            self.page.input_value('#editorContent input[name="media_filename"]'),
            'banner.png')
        expect(self.page.locator('.media-entry__readonly')) \
            .to_contain_text('banner.png')
        expect(self.page.locator(
            f'[data-media-hash="{self.media.sha256}"]')) \
            .to_have_attribute('aria-selected', 'true')
        expect(self.page.locator('#editorContent .editor__save')).to_be_enabled()

        # Saving the filled form unchanged settles the same file again.
        self.page.click('#editorContent .editor__save')
        expect(self.page.locator('#editorModal')).to_be_hidden()
        expect(self.page.locator(
            f'[data-slot-row="{self.media_fill.pk}"]')).to_have_attribute('data-set', 'true')
