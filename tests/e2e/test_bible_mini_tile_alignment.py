"""Mini Bible book and chapter tiles share their row tops (spec 317).

With the books panel mini and the chapter rail open, both columns paint
44px tiles on a 60px pitch. Their first tile tops must coincide at rest:
the chapter list reserves 3px above its first row for the focus ring
(spec 223, reading/R52), and the mini book list carries the same reserve
instead of starting 3px higher.
"""
import unittest

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import override_settings, tag
from django.urls import reverse

from multimedia.bible import models as bible

try:
    from tests.e2e.browser import sync_playwright
    HAS_PLAYWRIGHT = True
except ImportError:  # pragma: no cover - depends on environment
    HAS_PLAYWRIGHT = False


MEASURE = """() => {
  const box = el => { const r = el.getBoundingClientRect();
    return {top: +r.top.toFixed(2), height: +r.height.toFixed(2), width: +r.width.toFixed(2)}; };
  return {
    books: [...document.querySelectorAll('#panelBody .group .book')].map(box),
    chapters: [...document.querySelectorAll('#chList .ch-num')].map(box),
    panelBodyTop: getComputedStyle(document.querySelector('#panelBody')).paddingTop,
    chBodyTop: getComputedStyle(document.querySelector('#chBody')).paddingTop,
    panelScrollTop: document.querySelector('#panelBody').scrollTop,
    chScrollTop: document.querySelector('#chBody').scrollTop,
  };
}"""


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class BibleMiniTileAlignmentE2ETests(StaticLiveServerTestCase):
    def setUp(self):
        super().setUp()
        language = bible.Language.objects.create(name='Indonesia')
        version = bible.Version.objects.create(
            lang=language, name='Terjemahan Baru', abbreviation='TB')
        self.books = {}
        for code, translation, testament, chapters in (
                ('Kej', 'Kejadian', 'old', 5),
                ('Kel', 'Keluaran', 'old', 2),
                ('Ima', 'Imamat', 'old', 2),
                ('Mat', 'Matius', 'new', 3),
                ('Mrk', 'Markus', 'new', 2)):
            book = bible.Book.objects.create(
                name=code, testament=testament, number_of_chapters=chapters)
            link = bible.BookTranslation.objects.create(
                version=version, book=book, translation=translation)
            for chapter in range(1, chapters + 1):
                bible.Verse.objects.create(
                    book_translation=link, chapter=chapter, verse=1,
                    text=f'{translation} {chapter}:1')
            self.books[code] = book

        self._playwright = sync_playwright().start()
        try:
            self.browser = self._playwright.chromium.launch(
                executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        except Exception as error:
            self._playwright.stop()
            raise unittest.SkipTest(f'playwright browser unavailable: {error}')
        self.page = self.browser.new_page(
            viewport={'width': 1440, 'height': 900}, device_scale_factor=1)

    def tearDown(self):
        self.browser.close()
        self._playwright.stop()
        super().tearDown()

    def open_mini(self):
        url = reverse('web-bible-chapter', args=[self.books['Kej'].pk, 3])
        self.page.goto(self.live_server_url + url)
        self.page.wait_for_load_state('networkidle')
        if self.page.evaluate("() => document.documentElement.dataset.nav") != 'mini':
            self.page.click('#panelCollapse')
        self.page.wait_for_function(
            "() => document.documentElement.dataset.nav === 'mini'")
        self.page.wait_for_timeout(400)
        return self.page.evaluate(MEASURE)

    def test_first_tops_coincide_and_pitches_hold_at_rest(self):
        m = self.open_mini()
        self.assertEqual(m['panelScrollTop'], 0, m)
        self.assertEqual(m['chScrollTop'], 0, m)
        self.assertGreaterEqual(len(m['books']), 5)
        self.assertGreaterEqual(len(m['chapters']), 5)
        # First tile tops coincide (was +3px: chapter lower).
        self.assertAlmostEqual(m['chapters'][0]['top'], m['books'][0]['top'],
                               delta=0.5, msg=m)
        # Tiles keep their shared size in both columns.
        for tile in m['books'] + m['chapters']:
            self.assertAlmostEqual(tile['height'], 44, delta=0.5, msg=tile)
            self.assertAlmostEqual(tile['width'], 44, delta=0.5, msg=tile)
        # Chapter pitch is a uniform 60px.
        for a, b in zip(m['chapters'], m['chapters'][1:]):
            self.assertAlmostEqual(b['top'] - a['top'], 60, delta=0.5, msg=m)
        # Book pitch is 60px within a testament and keeps its one 62px
        # step at the seam (third old-testament book to first new one).
        deltas = [round(b['top'] - a['top'], 2)
                  for a, b in zip(m['books'], m['books'][1:])]
        self.assertEqual(deltas[:2], [60, 60], m)
        self.assertEqual(deltas[2], 62, m)

    def test_dark_theme_keeps_the_same_alignment(self):
        self.open_mini()
        self.page.evaluate("() => document.documentElement.dataset.theme = 'dark'")
        self.page.wait_for_timeout(100)
        m = self.page.evaluate(MEASURE)
        self.assertAlmostEqual(m['chapters'][0]['top'], m['books'][0]['top'],
                               delta=0.5, msg=m)

    def test_chapter_list_keeps_its_top_reserve(self):
        m = self.open_mini()
        # reading/R52: the reserve that aligns the columns is not spent.
        self.assertEqual(m['chBodyTop'], '3px', m)
        self.assertEqual(m['panelBodyTop'], '3px', m)
        self.page.evaluate(
            "() => document.querySelector('#chList .ch-num').focus()")
        state = self.page.evaluate("""() => ({
          active: document.activeElement.textContent.trim(),
          scrollTop: document.querySelector('#chBody').scrollTop,
        })""")
        self.assertEqual(state['active'], '1', state)
        self.assertEqual(state['scrollTop'], 0, state)
