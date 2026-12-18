"""Phone toolbar identity + stage scroller (spec 296, US1).

At <=720px the reading identity (Bible book+chapter and TB/SIM toggle; Tata
Ibadah name+date; Song title+songbook) lives in the top toolbar, the logo
yields to it, and the stage is its own scroller below the toolbar so the
scrollbar never paints through it. Search landing centring (R15) is guarded.
"""
import unittest
from datetime import date

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import override_settings, tag
from django.urls import reverse

from multimedia.bible import models as bible
from multimedia.songs import models as songs
from multimedia.tatib import models as tatib
from multimedia.tatib.models import TataIbadahKind

try:
    from playwright.sync_api import expect
    from tests.e2e.browser import sync_playwright
    HAS_PLAYWRIGHT = True
except ImportError:  # pragma: no cover - depends on environment
    HAS_PLAYWRIGHT = False


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class MobileToolbarE2ETests(StaticLiveServerTestCase):
    def setUp(self):
        indonesian = bible.Language.objects.create(name='Indonesia')
        version = bible.Version.objects.create(
            lang=indonesian, name='Terjemahan Baru', abbreviation='TB')
        book = bible.Book.objects.create(
            name='Yoh', testament='new', number_of_chapters=21)
        self.translation = bible.BookTranslation.objects.create(
            version=version, book=book, translation='Yohanes')
        for n in range(1, 31):
            bible.Verse.objects.create(
                book_translation=self.translation, chapter=3, verse=n,
                text='Ayat %d dari pasal tiga.' % n)
        bible.Verse.objects.create(
            book_translation=self.translation, chapter=1, verse=1,
            text='Ayat pembuka pasal satu.')
        sim_version = bible.Version.objects.create(
            lang=indonesian, name='Bibel Simalungun', abbreviation='SIM')
        sim_translation = bible.BookTranslation.objects.create(
            version=sim_version, book=book, translation='Johannes')
        bible.Verse.objects.create(
            book_translation=sim_translation, chapter=3, verse=1,
            text='Sonai do hinakasi ni Debata portibi on.')
        bible.Verse.objects.create(
            book_translation=sim_translation, chapter=1, verse=1,
            text='Ulaon ni Apostel pasal sada.')
        self.book = book

        hymn_book = songs.Book.objects.create(
            name='Kidung Jemaat', short_name='KJ', is_hymn_book=True)
        self.song = songs.Song.objects.create(
            book=hymn_book, number=4, title='Bapa Engkau Sungguh Baik')
        songs.Verse.objects.create(song=self.song, number=1, lyric='Bait satu')

        self.service = tatib.TataIbadah.objects.create(
            name='Ibadah Minggu Paskah', date=date(2026, 12, 20), kind=TataIbadahKind.SERVICE,
            is_active=True)
        tatib.ServiceEntry.objects.create(
            tatib=self.service, kind=tatib.ServiceEntryKind.TEXT, order_number=1,
            text='Nyanyian pembuka.')
        self.empty_service = tatib.TataIbadah.objects.create(
            name='Ibadah Kosong', date=date(2026, 12, 27), kind=TataIbadahKind.SERVICE,
            is_active=True)
        ordinary = songs.Book.objects.create(name='Buku Ende', short_name='BE')
        self.empty_song = songs.Song.objects.create(book=ordinary, title='Lagu Kosong')
        self.template = tatib.TataIbadah.objects.create(
            name='Minggu Biasa', kind=TataIbadahKind.TEMPLATE, is_active=True)
        tatib.ServiceEntry.objects.create(
            tatib=self.template, kind=tatib.ServiceEntryKind.TEXT, order_number=1,
            text='Nyanyian pembuka.')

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

    def open(self, view, *args):
        self.page.goto(self.live_server_url + reverse(view, args=args))
        self.page.wait_for_load_state('networkidle')

    def topbar_text(self):
        return self.page.evaluate("""() => ({
          name: document.getElementById('topbarName')?.textContent || '',
          sub: document.getElementById('topbarSub')?.textContent || '',
          mode: document.documentElement.dataset.topbar || '',
          langInBar: !!document.querySelector('#topbarLang .read__lang'),
          genInBar: !!document.querySelector('#topbarActions [data-generate-open]'),
        })""")

    # -- Bible ------------------------------------------------------------

    def test_bible_identity_and_toggle_live_in_toolbar(self):
        self.open('web-bible-chapter', self.book.id, 3)
        info = self.topbar_text()
        self.assertEqual(info['name'], 'Yohanes 3')
        expect(self.page.locator('#topbarLangBtn')).to_be_visible()
        expect(self.page.locator('.topbar__logo')).to_be_hidden()
        expect(self.page.locator('.read__title')).to_be_hidden()

    def test_toggle_does_not_accumulate_across_swaps(self):
        self.open('web-bible-chapter', self.book.id, 3)
        count = lambda: self.page.locator('.read__lang').count()
        self.assertEqual(count(), 1)
        for chapter in (1, 3):
            self.page.locator('#drawerControl').tap()
            self.page.locator('[data-panel="alkitab"]').tap()
            self.page.locator('#panelBody .book').first.tap()
            self.page.wait_for_selector('#chList .ch-num')
            self.page.locator(f'#chList .ch-num[data-n="{chapter}"]').tap()
            self.page.wait_for_function(
                f"() => document.getElementById('topbarName')?.textContent === 'Yohanes {chapter}'")
            self.assertEqual(count(), 1)
            # the stage's segmented control stays hidden and the toolbar
            # button keeps working after the swap (owner review, spec 296)
            expect(self.page.locator('.read__lang')).to_be_hidden()
            btn = self.page.locator('#topbarLangBtn')
            expect(btn).to_be_visible()
            self.assertEqual(btn.inner_text().strip(), 'TB')
            # and it still switches after the swap, in place
            self.page.evaluate("() => { window.__spa = 1; }")
            diag_before = self.page.evaluate("""() => ({
              langCount: document.querySelectorAll('.read__lang').length,
              langInStage: !!document.querySelector('.stage .read__lang'),
              codeBtnText: document.getElementById('topbarLangBtn')?.textContent,
              simPressed: document.querySelector('#langSim')?.getAttribute('aria-pressed'),
              readLang: document.querySelector('#read')?.getAttribute('lang'),
              readName: document.getElementById('readName')?.textContent,
              topbarName: document.getElementById('topbarName')?.textContent,
              dataTopbar: document.documentElement.dataset.topbar,
            })""")
            btn.tap()
            self.page.wait_for_timeout(800)
            diag_after = self.page.evaluate("""() => ({
              readLang: document.querySelector('#read')?.getAttribute('lang'),
              readName: document.getElementById('readName')?.textContent,
              topbarName: document.getElementById('topbarName')?.textContent,
              simPressed: document.querySelector('#langSim')?.getAttribute('aria-pressed'),
              spa: window.__spa || 0,
            })""")
            self.assertEqual(diag_after['readName'], 'Johannes', (diag_before, diag_after))
            self.page.wait_for_function(
                "() => document.getElementById('topbarName')?.textContent === 'Johannes %d'" % chapter)
            self.assertEqual(self.page.evaluate("() => window.__spa || 0"), 1)
            self.assertEqual(btn.inner_text().strip(), 'SIM')
            btn.tap()
            self.page.wait_for_function(
                f"() => document.getElementById('topbarName')?.textContent === 'Yohanes {chapter}'")

    def test_translation_is_a_theme_style_code_button_on_phone(self):
        self.open('web-bible-chapter', self.book.id, 3)
        # one plain button like the theme toggle: code as its label, no
        # pressed-state segmented control drawn at all on phone
        btn = self.page.locator('#topbarLangBtn')
        expect(btn).to_be_visible()
        self.assertEqual(btn.inner_text().strip(), 'TB')
        self.assertIsNone(btn.get_attribute('aria-pressed'))
        box = btn.bounding_box()
        theme_box = self.page.locator('#themeBtn').bounding_box()
        self.assertEqual(box['height'], theme_box['height'])
        self.assertEqual(box['width'], theme_box['width'])
        self.assertEqual(self.page.locator('.read__lang').count(), 1)
        expect(self.page.locator('.read__lang')).to_be_hidden()
        # tapping the code button switches edition, still one button
        self.page.evaluate("() => { window.__spa = 1; }")
        btn.tap()
        self.page.wait_for_function(
            "() => document.getElementById('topbarName')?.textContent === 'Johannes 3'")
        self.assertEqual(btn.inner_text().strip(), 'SIM')
        # edition switch is in place: no full reload (which would flash the
        # server-rendered open drawers before the narrow boot-close runs)
        self.assertEqual(self.page.evaluate("() => window.__spa || 0"), 1)

    def test_stage_is_the_scroller_below_the_toolbar(self):
        self.open('web-bible-chapter', self.book.id, 3)
        geo = self.page.evaluate("""() => {
          const stage = document.querySelector('.stage');
          const bar = document.querySelector('.topbar');
          const sr = stage.getBoundingClientRect(), br = bar.getBoundingClientRect();
          return {stageTop: sr.top, barBottom: br.bottom, overflowY: getComputedStyle(stage).overflowY,
                  scrollHeight: stage.scrollHeight, clientHeight: stage.clientHeight};
        }""")
        self.assertGreaterEqual(geo['stageTop'], geo['barBottom'] - 1)
        self.assertEqual(geo['overflowY'], 'auto')
        self.assertGreater(geo['scrollHeight'], geo['clientHeight'])
        scrolled = self.page.evaluate("""() => {
          const s = document.querySelector('.stage'); s.scrollTop = 200;
          return {stage: s.scrollTop, doc: window.scrollY};
        }""")
        self.assertGreater(scrolled['stage'], 0)
        self.assertEqual(scrolled['doc'], 0)
        # no dead space above the first verse: the scroller already starts
        # below the toolbar, so its top padding is just the reading inset
        gap = self.page.evaluate("""() => {
          const stage = document.querySelector('.stage').getBoundingClientRect();
          const first = document.querySelector('.v').getBoundingClientRect();
          return first.top - stage.top;
        }""")
        self.assertLessEqual(gap, 40)

    # -- Tata Ibadah --------------------------------------------------------

    def test_tatib_name_and_date_are_toolbar_header_and_subheader(self):
        self.open('web-tatib-service', self.service.id)
        info = self.topbar_text()
        self.assertEqual(info['name'], 'Ibadah Minggu Paskah')
        self.assertIn('2026', info['sub'])
        self.assertEqual(info['mode'], 'stacked')

    def test_template_use_template_stays_in_stage_full_width(self):
        # Owner review: Use template belongs to the stage head (its desktop
        # home), full width on phone — not relocated into the toolbar.
        self.open('web-tatib-service', self.template.id)
        info = self.topbar_text()
        self.assertEqual(info['sub'], 'Tata Ibadah')
        self.assertFalse(info['genInBar'])
        btn = self.page.locator('.read__project [data-generate-open]')
        expect(btn).to_be_visible()
        box = btn.bounding_box()
        self.assertGreaterEqual(box['width'], 340)
        btn.tap()
        expect(self.page.locator('#generateModal[open]')).to_be_visible()

    def test_media_files_button_hidden_on_phone(self):
        self.open('web-tatib-service', self.service.id)
        if self.page.locator('#serviceMediaButton').count():
            expect(self.page.locator('#serviceMediaButton')).to_be_hidden()

    # -- Song ---------------------------------------------------------------

    def test_song_title_and_songbook_are_toolbar_header_subheader(self):
        self.open('web-song', self.song.id)
        info = self.topbar_text()
        self.assertEqual(info['name'], 'Bapa Engkau Sungguh Baik')
        self.assertIn('KJ 4', info['sub'])

    # -- Guardrails -----------------------------------------------------------

    def test_empty_reading_stage_is_vertically_centred_on_phone(self):
        self.page.goto(self.live_server_url + reverse('web-tatib') + '?stage=empty')
        self.page.wait_for_load_state('networkidle')
        self.page.wait_for_selector('.read[data-kind="empty"] .entry__empty')
        geo = self.page.evaluate("""() => {
          const s = document.querySelector('.stage').getBoundingClientRect();
          const e = document.querySelector('.read[data-kind="empty"] .entry__empty').getBoundingClientRect();
          return {stageCentre: s.top + s.height / 2, blockCentre: e.top + e.height / 2,
                  stageTop: s.top, stageBottom: s.bottom};
        }""")
        self.assertAlmostEqual(geo['blockCentre'], geo['stageCentre'], delta=4, msg=geo)

    def centre_delta(self, block_sel):
        return self.page.evaluate("""(sel) => {
          const s = document.querySelector('.stage').getBoundingClientRect();
          const e = document.querySelector(sel).getBoundingClientRect();
          return Math.abs((e.top + e.height / 2) - (s.top + s.height / 2));
        }""", block_sel)

    def test_empty_service_invitation_is_centred_on_phone(self):
        self.open('web-tatib-service', self.empty_service.id)
        self.page.wait_for_selector('.entry__empty')
        self.assertLessEqual(self.centre_delta('.entry__empty'), 4)

    def test_empty_song_invitation_is_centred_on_phone(self):
        self.open('web-song', self.empty_song.id)
        self.page.wait_for_selector('.entry__empty')
        self.assertLessEqual(self.centre_delta('.entry__empty'), 4)

    def test_logo_stays_on_landing_and_search_centre_holds(self):
        self.open('web-index')
        expect(self.page.locator('.topbar__logo')).to_be_visible()
        centre = self.page.evaluate("""() => {
          const el = document.getElementById('searchQuery');
          const r = el.getBoundingClientRect();
          return Math.abs((r.top + r.height / 2) - window.innerHeight / 2);
        }""")
        self.assertLessEqual(centre, 2)

    def test_desktop_header_unchanged(self):
        self.page.set_viewport_size({'width': 1440, 'height': 900})
        self.open('web-bible-chapter', self.book.id, 3)
        expect(self.page.locator('.read__title')).to_be_visible()
        inside = self.page.evaluate(
            "() => !!document.querySelector('.read__row .read__lang')")
        self.assertTrue(inside)
