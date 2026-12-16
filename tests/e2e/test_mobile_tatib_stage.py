"""Tata Ibadah stage on phone: tap-to-sheet entries, plus rows (spec 296, US5)."""
import unittest
from datetime import date

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import override_settings, tag
from django.urls import reverse

from multimedia.songs import models as songs
from multimedia.tatib import models as tatib
from multimedia.tatib.models import TataIbadahKind

try:
    from playwright.sync_api import expect, sync_playwright
    HAS_PLAYWRIGHT = True
except ImportError:  # pragma: no cover - depends on environment
    HAS_PLAYWRIGHT = False


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class MobileTatibStageE2ETests(StaticLiveServerTestCase):
    def setUp(self):
        book = songs.Book.objects.create(name='Kidung Jemaat', short_name='KJ', is_hymn_book=True)
        self.song = songs.Song.objects.create(book=book, number=4, title='Bapa Engkau Sungguh Baik')
        verse = songs.Verse.objects.create(song=self.song, number=1, lyric='Bait pertama')
        self.service = tatib.TataIbadah.objects.create(
            name='Ibadah Minggu Paskah', date=date(2026, 12, 20),
            kind=TataIbadahKind.SERVICE, is_active=True)
        tatib.ServiceEntry.objects.create(
            tatib=self.service, kind=tatib.ServiceEntryKind.TEXT, order_number=1,
            title='Votum dan Salam', text='Pertolongan kita adalah dalam nama Tuhan.')
        tatib.ServiceEntry.objects.create(
            tatib=self.service, kind=tatib.ServiceEntryKind.SONG, order_number=2,
            title='Lagu Pembuka', song=self.song, verses=[verse.id])
        self.template = tatib.TataIbadah.objects.create(
            name='Minggu Biasa', kind=TataIbadahKind.TEMPLATE, is_active=True)
        tatib.ServiceEntry.objects.create(
            tatib=self.template, kind=tatib.ServiceEntryKind.TEXT, order_number=1,
            title='Pembuka', text='Isi pembuka template.')
        self.sep_service = tatib.TataIbadah.objects.create(
            name='Ibadah Pemisah', date=date(2026, 12, 27),
            kind=TataIbadahKind.SERVICE, is_active=True)
        tatib.ServiceEntry.objects.create(
            tatib=self.sep_service, kind=tatib.ServiceEntryKind.TEXT, order_number=1,
            title='Satu', text='Bagian satu.')
        tatib.ServiceEntry.objects.create(
            tatib=self.sep_service, kind=tatib.ServiceEntryKind.SECTION_BREAK, order_number=2)
        tatib.ServiceEntry.objects.create(
            tatib=self.sep_service, kind=tatib.ServiceEntryKind.TEXT, order_number=3,
            title='Dua', text='Bagian dua.')
        media = tatib.MediaIdentity.objects.create(
            sha256='2' * 64, byte_count=120, family='image', display_filename='slide.png')
        tatib.ServiceEntry.objects.create(
            tatib=self.sep_service, kind=tatib.ServiceEntryKind.MEDIA, order_number=4,
            media=media, media_filename='slide.png', title='Gambar')

        self._playwright = sync_playwright().start()
        try:
            self.browser = self._playwright.chromium.launch()
        except Exception as error:  # pragma: no cover - depends on environment
            self._playwright.stop()
            raise unittest.SkipTest(f'playwright browser unavailable: {error}')
        self.context = self.browser.new_context(
            viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True)
        self.page = self.context.new_page()
        self.page.set_default_timeout(5000)

    def tearDown(self):
        self.browser.close()
        self._playwright.stop()
        super().tearDown()

    def open_service(self, service):
        self.page.goto(self.live_server_url + reverse('web-tatib-service', args=[service.id]))
        self.page.wait_for_load_state('networkidle')
        self.page.wait_for_selector('.tatib__item')

    def test_entry_cluster_not_drawn_and_no_controls_column(self):
        self.open_service(self.service)
        expect(self.page.locator('.entry__acts').first).to_be_hidden()
        pad = self.page.evaluate("""() => {
          const el = document.querySelector('.tatib__item--acts');
          return parseFloat(getComputedStyle(el).paddingRight);
        }""")
        self.assertLessEqual(pad, 16)

    def test_tap_on_entry_opens_its_sheet(self):
        self.open_service(self.service)
        self.page.locator('.tatib__item[data-entry-pk]').first.locator('.tatib__tx').tap()
        sheet = self.page.locator('#actionSheet[open]')
        expect(sheet).to_be_visible()
        expect(sheet).to_contain_text('Preview')
        expect(sheet).to_contain_text('Edit')
        expect(sheet).to_contain_text('Delete')

    def test_entry_edit_action_opens_its_editor(self):
        self.open_service(self.service)
        self.page.locator('.tatib__item[data-entry-pk]').first.locator('.tatib__tx').tap()
        expect(self.page.locator('#actionSheet[open]')).to_be_visible()
        self.page.locator('#actionSheet [data-sheet-action]', has_text='Edit').tap()
        self.page.wait_for_function(
            "() => document.getElementById('editorModal').open === true")
        # The delayed synthesized click of that same tap must not land on
        # the freshly opened editor's backdrop and close it (owner's phone:
        # the modal opened and immediately closed).
        self.page.evaluate("""() => {
          document.getElementById('editorModal').dispatchEvent(
            new MouseEvent('click', {bubbles: true, cancelable: true}));
        }""")
        self.page.wait_for_timeout(400)
        expect(self.page.locator('#editorModal[open]')).to_be_visible()

    def test_section_separator_rules_hidden_on_phone(self):
        self.open_service(self.sep_service)
        disp = self.page.evaluate("""() => {
          const eos = document.querySelector('.tatib__eos');
          const add = document.querySelector('.entry__add');
          const start = document.querySelector('.entry__start');
          return {eosBefore: getComputedStyle(eos, '::before').display,
                  eosAfter: getComputedStyle(eos, '::after').display,
                  seamAdd: getComputedStyle(add, '::before').display,
                  seamStart: getComputedStyle(start, '::before').display};
        }""")
        self.assertEqual(disp, {'eosBefore': 'none', 'eosAfter': 'none',
                                'seamAdd': 'none', 'seamStart': 'none'}, disp)

    def test_title_tap_opens_sheet_and_jump_lives_there(self):
        # Owner review: the entry title no longer navigates on phone —
        # tapping it opens the entry sheet like anywhere else on the entry,
        # and the jump is the sheet's first action.
        self.open_service(self.service)
        # the title link itself is inert (pointer-events none): a finger
        # lands on the heading around it, which opens the sheet
        self.page.locator('.tatib__item--song .read__sec').tap()
        sheet = self.page.locator('#actionSheet[open]')
        expect(sheet).to_be_visible()
        self.assertIn('/tatib/', self.page.url)
        expect(self.page.locator('#actionSheet [data-sheet-action="jump"]')).to_contain_text('Open song')
        self.page.locator('#actionSheet [data-sheet-action="jump"]').tap()
        self.page.wait_for_function(
            "() => location.pathname === '/songs/%d/'" % self.song.id)

    def test_entry_sheet_shows_entry_subheader(self):
        # The bait row (song) and the media file info (media) ride along as
        # the sheet's subheader.
        self.open_service(self.service)
        self.page.locator('.tatib__item--song .read__sec').tap()
        expect(self.page.locator('#sheetSub')).to_contain_text('Bait 1')
        self.page.keyboard.press('Escape')
        self.open_service(self.sep_service)
        self.page.locator('.tatib__item--media .read__sec').tap()
        expect(self.page.locator('#sheetSub')).to_contain_text('slide.png')

    def test_plus_rows_are_full_width_and_bar_buttons_hidden(self):
        self.open_service(self.service)
        plus = self.page.locator('[data-entry-plus]').first
        expect(plus).to_be_visible()
        box = plus.bounding_box()
        self.assertGreaterEqual(box['width'], 340)
        self.assertGreaterEqual(box['height'], 44)
        expect(self.page.locator('.entry__add-inner').first).to_be_hidden()

    def test_plus_opens_add_sheet_and_text_opens_editor(self):
        self.open_service(self.service)
        self.page.locator('[data-entry-plus]').first.tap()
        sheet = self.page.locator('#actionSheet[open]')
        expect(sheet).to_be_visible()
        for kind in ('Text', 'Song', 'Passage', 'Media', 'Note'):
            expect(sheet).to_contain_text(kind)
        sheet.locator('[data-sheet-action]', has_text='Text').tap()
        expect(self.page.locator('#editorModal[open]')).to_be_visible()
        expect(self.page.locator('#editorModal')).to_contain_text('Text')

    def test_add_sheet_rows_carry_kind_icons(self):
        self.open_service(self.service)
        self.page.locator('[data-entry-plus]').first.tap()
        expect(self.page.locator('#actionSheet[open]')).to_be_visible()
        icons = self.page.evaluate("""() => {
          const byLabel = {};
          document.querySelectorAll('#actionSheet [data-sheet-action="add"]')
            .forEach(b => {
              const svg = b.querySelector('svg');
              byLabel[b.textContent.trim()] = svg ? svg.innerHTML : '';
            });
          return byLabel;
        }""")
        self.assertIn('M4.5 6.5', icons['Text'])
        self.assertIn('M9 17.4V5.6', icons['Song'])
        self.assertIn('M12 9.6c', icons['Passage'])
        self.assertIn('<rect', icons['Media'])
        self.assertIn('M15.3 3.5', icons['Note'])
        self.assertEqual(len({icons[k] for k in ('Text', 'Song', 'Passage', 'Media', 'Note')}), 5)

    def test_template_plus_sheet_includes_slots(self):
        self.open_service(self.template)
        self.page.locator('[data-entry-plus]').first.tap()
        sheet = self.page.locator('#actionSheet[open]')
        expect(sheet).to_be_visible()
        expect(sheet).to_contain_text('Fill-in')
        expect(sheet).to_contain_text('Choice')
