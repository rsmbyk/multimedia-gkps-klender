"""Alkitab on phone: no mini collapse, labelled back bar, chapter grid (spec 296, US2)."""
import unittest

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import override_settings, tag
from django.urls import reverse

from multimedia.bible import models as bible

try:
    from playwright.sync_api import expect
    from tests.e2e.browser import sync_playwright
    HAS_PLAYWRIGHT = True
except ImportError:  # pragma: no cover - depends on environment
    HAS_PLAYWRIGHT = False


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class MobileChaptersE2ETests(StaticLiveServerTestCase):
    def setUp(self):
        indonesian = bible.Language.objects.create(name='Indonesia')
        version = bible.Version.objects.create(
            lang=indonesian, name='Terjemahan Baru', abbreviation='TB')
        self.book = bible.Book.objects.create(
            name='Kej', testament='old', number_of_chapters=50)
        self.translation = bible.BookTranslation.objects.create(
            version=version, book=self.book, translation='Kejadian')
        for chapter in (1, 2, 3):
            bible.Verse.objects.create(
                book_translation=self.translation, chapter=chapter, verse=1,
                text='Ayat pembuka pasal %d.' % chapter)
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

    def open_chapters(self):
        self.page.goto(self.live_server_url + reverse('web-bible'))
        self.page.wait_for_load_state('networkidle')
        self.page.locator('#drawerControl').tap()
        self.page.locator('[data-panel="alkitab"]').tap()
        self.page.locator('#panelBody .book').first.tap()
        self.page.wait_for_selector('#chList .ch-num')

    def test_books_drawer_has_no_collapse_button_on_phone(self):
        self.page.goto(self.live_server_url + reverse('web-bible'))
        self.page.wait_for_load_state('networkidle')
        self.page.locator('#drawerControl').tap()
        self.page.locator('[data-panel="alkitab"]').tap()
        self.page.wait_for_selector('#panelBody .book')
        expect(self.page.locator('#panelCollapse')).to_be_hidden()

    def test_back_bar_is_full_width_and_labelled(self):
        self.open_chapters()
        bar = self.page.locator('#chCollapse')
        expect(bar).to_be_visible()
        expect(bar).to_contain_text('Back to books')
        box = bar.bounding_box()
        self.assertGreaterEqual(box['width'], 340)
        self.assertGreaterEqual(box['height'], 44)
        # content (arrow + label) is centred as one group, arrow pointing back
        geo = self.page.evaluate("""() => {
          const bar = document.querySelector('#chCollapse');
          const svg = bar.querySelector('svg');
          const label = bar.querySelector('.ch__collapse-label');
          const b = bar.getBoundingClientRect();
          const s = svg.getBoundingClientRect();
          const l = label.getBoundingClientRect();
          return {
            barCentre: b.left + b.width / 2,
            contentCentre: (s.left + l.right) / 2,
            transform: getComputedStyle(svg).transform,
          };
        }""")
        self.assertAlmostEqual(geo['contentCentre'], geo['barCentre'], delta=2)
        # the base glyph already points left (back); no rotation may flip it
        self.assertIn(geo['transform'], ('none', 'matrix(1, 0, 0, 1, 0, 0)'), geo['transform'])

    def test_chapter_numbers_form_a_grid_without_chevrons(self):
        self.open_chapters()
        geo = self.page.evaluate("""() => {
          const tiles = [...document.querySelectorAll('#chList .ch-num')];
          const boxes = tiles.slice(0, 12).map((el) => {
            const r = el.getBoundingClientRect();
            return {x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width)};
          });
          const ind = (sel) => { const el = document.querySelector(sel);
            return el ? getComputedStyle(el).display : 'none'; };
          return {boxes, chUp: ind('#chUp'), chDown: ind('#chDown')};
        }""")
        self.assertGreaterEqual(geo['boxes'][0]['w'], 44)
        # grid: the second tile sits on the same row, not below the first
        self.assertEqual(geo['boxes'][0]['y'], geo['boxes'][1]['y'])
        self.assertGreater(geo['boxes'][1]['x'], geo['boxes'][0]['x'])
        self.assertEqual(geo['chUp'], 'none')
        self.assertEqual(geo['chDown'], 'none')

    def test_tapping_a_chapter_opens_it_and_closes_drawers(self):
        self.open_chapters()
        self.page.locator('#chList .ch-num[data-n="2"]').tap()
        self.page.wait_for_url('**/bible/%d/2/' % self.book.id)
        state = self.page.evaluate(
            "() => ({ch: document.documentElement.dataset.ch, nav: document.documentElement.dataset.nav})")
        self.assertEqual(state['ch'], 'closed')
