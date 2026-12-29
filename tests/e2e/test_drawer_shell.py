"""The drawer shell on small screens (spec 138).

Every assertion is a rectangle, a computed style or one of the shell's own state
attributes — the three things the spec's success criteria name. Run under
Django's runner through ``StaticLiveServerTestCase``; skips cleanly without
Playwright.
"""
from datetime import date
import re
import unittest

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

OVERLAY_MAX = 1272
PHONE_MAX = 720

STATE = """() => {
  const d = document.documentElement.dataset;
  return {
    nav: d.nav, ch: d.ch, rail: d.rail || 'closed',
    drawerOpen: d.drawerOpen || null, section: d.section, mode: d.mode || null,
  };
}"""

BOX = """(selector) => {
  const el = document.querySelector(selector);
  if (!el) return null;
  const r = el.getBoundingClientRect();
  const cs = getComputedStyle(el);
  return {
    left: Math.round(r.left), right: Math.round(r.right),
    top: Math.round(r.top), bottom: Math.round(r.bottom),
    width: Math.round(r.width), height: Math.round(r.height),
    visible: !!el.getClientRects().length && cs.visibility !== 'hidden',
    z: Number(cs.zIndex) || 0,
  };
}"""


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class DrawerShellE2ETests(StaticLiveServerTestCase):
    def setUp(self):
        self.service = tatib.TataIbadah.objects.create(
            name='Ibadah Minggu', date=date(2026, 10, 25), is_active=True)
        for order, text in enumerate(
                ['Nyanyian pembuka.', 'Doa pembuka.'] + [f'Bagian {n}.' for n in range(3, 13)], 1):
            tatib.ServiceEntry.objects.create(
                tatib=self.service, kind=tatib.ServiceEntryKind.TEXT,
                order_number=order, text=text)
        self.other_service = tatib.TataIbadah.objects.create(
            name='Ibadah Minggu Pelajar', date=date(2026, 10, 18), is_active=True)
        tatib.ServiceEntry.objects.create(
            tatib=self.other_service, kind=tatib.ServiceEntryKind.TEXT,
            order_number=1, text='Nyanyian pembuka.')

        self.songbook = songs.Book.objects.create(name='Buku Ende', short_name='BE',
                                                  is_hymn_book=True)
        self.song = songs.Song.objects.create(book=self.songbook, number=1, title='Sihol Pujionku')
        songs.Verse.objects.create(song=self.song, number=1, lyric='Bait satu')
        self.song2 = songs.Song.objects.create(book=self.songbook, number=2, title='Haholongan')
        songs.Verse.objects.create(song=self.song2, number=1, lyric='Bait satu')

        indonesian = bible.Language.objects.create(name='Indonesia')
        version = bible.Version.objects.create(lang=indonesian, name='Terjemahan Baru',
                                               abbreviation='TB')
        self.book = book = bible.Book.objects.create(name='Kej', testament='old', number_of_chapters=50)
        self.translation = bible.BookTranslation.objects.create(
            version=version, book=book, translation='Kejadian')
        bible.Verse.objects.create(book_translation=self.translation, chapter=1, verse=1,
                                   text='Pada mulanya Allah menciptakan langit dan bumi.')

        self._playwright = sync_playwright().start()
        try:
            self.browser = self._playwright.chromium.launch()
        except Exception as error:  # pragma: no cover - depends on environment
            self._playwright.stop()
            raise unittest.SkipTest(f'playwright browser unavailable: {error}')
        self.context = self.browser.new_context(viewport={'width': 1440, 'height': 900})
        self.page = self.context.new_page()
        self.page.set_default_timeout(5000)     # a missing element is a red test, not a hang

    def tearDown(self):
        self.browser.close()
        self._playwright.stop()
        super().tearDown()

    # -- helpers ---------------------------------------------------------

    def open(self, view, *args):
        self.page.goto(self.live_server_url + reverse(view, args=args))
        self.page.wait_for_load_state('networkidle')
        expect(self.page.locator('.rail')).to_be_attached()

    def at(self, width, height=900):
        self.page.set_viewport_size({'width': width, 'height': height})
        self.page.wait_for_timeout(200)

    def state(self):
        return self.page.evaluate(STATE)

    def box(self, selector):
        return self.page.evaluate(BOX, selector)

    def stage_width(self):
        return self.box('.stage')['width']

    def visible(self, selector):
        result = self.box(selector)
        return bool(result and result['visible'] and result['width'] > 0)

    def open_rail_section(self, section='tatib'):
        self.page.click(f'.rail__menu .rail__btn[data-panel="{section}"]')
        self.page.wait_for_timeout(260)

    def open_menu(self):
        self.page.click('#drawerControl')
        self.page.wait_for_timeout(260)

    def close_stack(self):
        """Put the shell back to the page: the server boots the desktop's open panel.

        Above 1272px Escape only closes the sidebar that holds keyboard focus
        (spec 290), so the whole stack is closed the way the shell closes it:
        the contents with Escape while it holds focus, then the active section's
        rail tile, which closes every open panel. Below 1272px Escape from the
        body takes the whole drawer stack (R14), so it stays the simple loop.
        """
        if self.page.evaluate("() => window.innerWidth") > 1272:
            state = self.state()
            if state['ch'] == 'open':
                self.page.evaluate(
                    "() => { const r = document.querySelector("
                    "'#chList .songrow, #chList .ch-num'); if (r) r.focus(); }")
                self.page.keyboard.press('Escape')
                self.page.wait_for_timeout(400)
            if self.state()['nav'] == 'open':
                section = self.page.evaluate("() => document.documentElement.dataset.section")
                self.page.click(f'.rail [data-panel="{section}"]')
                self.page.wait_for_timeout(500)
        state = self.state()
        for _ in range(4):
            state = self.state()
            if state['rail'] == 'closed' and state['nav'] == 'closed' and state['ch'] == 'closed':
                break
            self.page.keyboard.press('Escape')
            self.page.wait_for_timeout(400)
        state = self.state()
        self.assertEqual((state['rail'], state['nav'], state['ch']),
                         ('closed', 'closed', 'closed'))

    def wait_for_url(self, fragment):
        expect(self.page).to_have_url(re.compile(re.escape(fragment)))

    # -- US1: a drawer over the page ------------------------------------

    def test_the_stage_keeps_its_width_when_a_drawer_opens(self):
        self.open('web-tatib-service', self.service.pk)
        for width in (1024, 768):
            self.at(width)
            self.close_stack()
            closed = self.stage_width()
            self.open_rail_section()
            one = self.stage_width()
            self.assertEqual(closed, one, (width, 'level 1 moved the stage'))
            self.assertEqual(self.state()['drawerOpen'], 'true', width)
            self.assertFalse(self.visible('.drawer-backdrop') is False, (width, 'no backdrop'))

    def test_the_columns_layout_is_unchanged_above_the_breakpoint(self):
        self.open('web-tatib-service', self.service.pk)
        self.at(1440)
        self.close_stack()
        closed = self.stage_width()
        self.open_rail_section()
        one = self.stage_width()
        self.assertLess(one, closed, 'the desktop no longer pushes')
        self.assertIsNone(self.state()['mode'], 'the overlay must not apply above the breakpoint')

    # -- US2: one stack --------------------------------------------------

    def test_the_second_level_covers_its_parent(self):
        self.open('web-tatib-service', self.service.pk)
        self.at(1024)
        self.close_stack()
        self.open_rail_section()
        self.page.wait_for_timeout(300)
        state = self.state()
        self.assertEqual((state['nav'], state['ch']), ('open', 'open'), 'the stack did not open')
        panel = self.box('#panel')
        chapters = self.box('#chapters')
        self.assertEqual(panel['left'], chapters['left'])
        self.assertEqual(panel['width'], chapters['width'])
        self.assertGreaterEqual(chapters['z'], panel['z'])

    def test_a_drawer_rests_behind_the_rail(self):
        self.open('web-tatib-service', self.service.pk)
        self.at(1024)
        self.close_stack()
        rail = self.box('.rail')
        panel = self.box('#panel')
        self.assertGreater(rail['z'], panel['z'], 'the rail is not painted above the drawer')
        closed = self.box('#panel')
        self.assertLessEqual(closed['right'], rail['right'] + 1,
                             'a closed drawer is not behind the rail')

    def test_only_one_sections_stack_is_open(self):
        self.open('web-tatib-service', self.service.pk)
        self.at(1024)
        self.close_stack()
        self.open_rail_section()
        self.assertEqual(self.state()['nav'], 'open')
        # switching section is a navigation; the new page must not inherit the stack
        self.page.click('.rail__menu .rail__btn[data-panel="kidung"]')
        expect(self.page.locator('html')).to_have_attribute('data-section', 'kidung')
        self.page.wait_for_timeout(400)
        state = self.state()
        # a section switch keeps the stage and the URL; only the lists move
        self.assertEqual(state['section'], 'kidung')
        self.assertEqual((state['nav'], state['ch']), ('open', 'closed'))

    def test_a_lower_drawer_is_not_drawn_under_an_open_child(self):
        self.open('web-tatib-service', self.service.pk)
        self.at(1024)
        self.close_stack()
        self.open_rail_section()
        self.page.wait_for_timeout(320)
        state = self.state()
        self.assertEqual((state['nav'], state['ch']), ('open', 'open'))
        # both levels describe the stack, but only the top one is drawn: a lower
        # drawer exposed while the top one travels is what this rule prevents
        self.assertFalse(self.visible('#panel'), 'the parent is drawn under its child')
        self.assertTrue(self.visible('#chapters'))

    def test_the_stack_leaves_in_one_step(self):
        self.open('web-tatib-service', self.service.pk)
        self.at(1024)
        self.close_stack()
        self.open_rail_section()
        self.page.wait_for_timeout(320)
        self.page.keyboard.press('Escape')
        self.page.wait_for_timeout(120)      # one frame's worth: not the whole wipe
        state = self.state()
        self.assertEqual((state['nav'], state['ch']), ('closed', 'closed'),
                         'the levels left one after the other')

    # -- US3: the backdrop closes, the rail restores ---------------------

    def test_the_backdrop_closes_the_stack(self):
        self.open('web-tatib-service', self.service.pk)
        self.at(1024)
        self.close_stack()
        self.open_rail_section()
        self.assertTrue(self.visible('.drawer-backdrop'))
        self.page.mouse.click(1000, 450)           # the dimmed page, past the drawers
        self.page.wait_for_timeout(300)
        state = self.state()
        self.assertEqual((state['nav'], state['ch']), ('closed', 'closed'))
        self.assertIsNone(state['drawerOpen'])

    def test_the_rail_reopens_the_last_level(self):
        self.open('web-tatib-service', self.service.pk)
        self.at(1024)
        self.close_stack()
        self.open_rail_section()
        self.page.mouse.click(1000, 450)
        self.page.wait_for_timeout(300)
        self.open_rail_section()
        self.page.wait_for_timeout(300)
        state = self.state()
        self.assertEqual((state['nav'], state['ch']), ('open', 'open'))

    def test_escape_closes_the_stack(self):
        self.open('web-tatib-service', self.service.pk)
        self.at(1024)
        self.close_stack()
        self.open_rail_section()
        self.page.keyboard.press('Escape')
        self.page.wait_for_timeout(700)      # the wipe runs: 200ms + its timer
        state = self.state()
        self.assertEqual((state['rail'], state['nav'], state['ch']), ('closed', 'closed', 'closed'))

    # -- US2: above 1272px, Escape closes only the focused sidebar ------

    def open_desktop_section(self):
        """Open the section's first list and its contents on the desktop columns."""
        self.close_stack()
        self.page.click('.rail [data-panel="tatib"]')
        self.page.wait_for_timeout(700)

    def focus_first(self, selector):
        self.page.evaluate("(sel) => document.querySelector(sel).focus()", selector)
        self.page.wait_for_timeout(150)

    def focus_is_rail_tile(self):
        return self.page.evaluate(
            "() => document.activeElement === "
            "document.querySelector('.rail [data-panel=\"tatib\"]')")

    def test_escape_closes_only_the_focused_sidebar(self):
        self.open('web-tatib-service', self.service.pk)
        self.at(1440)
        self.open_desktop_section()
        self.assertEqual((self.state()['nav'], self.state()['ch']), ('open', 'open'))
        self.focus_first('#chList .songrow, #chList .ch-num')
        self.page.keyboard.press('Escape')
        self.page.wait_for_timeout(700)
        state = self.state()
        self.assertEqual((state['nav'], state['ch']), ('open', 'closed'),
                         'Escape in the contents list must leave the first list open')
        self.assertTrue(self.focus_is_rail_tile(),
                        'focus must move to the section rail tile')

    def test_escape_minimizes_the_bible_book_sidebar(self):
        """The Bible book sidebar minimizes on Escape instead of closing.

        The chapter list stays open: it is a separate sidebar (spec 290), and
        mini plus an open chapter list is the normal state after selecting a
        book (spec 090).
        """
        self.open('web-bible-chapter', self.book.pk, 1)
        self.at(1440)
        self.assertEqual((self.state()['nav'], self.state()['ch']), ('open', 'open'),
                         'the Bible page opens with both lists')
        self.focus_first('#panelBody .book')
        self.page.keyboard.press('Escape')
        self.page.wait_for_timeout(700)
        state = self.state()
        self.assertEqual((state['nav'], state['ch']), ('mini', 'open'),
                         'Escape in the book list minimizes it and leaves the chapter list open')
        self.assertTrue(self.page.evaluate(
            "() => document.activeElement === "
            "document.querySelector('.rail [data-panel=\"alkitab\"]')"),
            'focus must move to the Alkitab rail tile')

    def test_escape_minimizes_the_bible_book_index(self):
        """The book index lists every book and still opens its chapter list."""
        self.open('web-bible-book', self.book.pk)
        self.at(1440)
        self.assertEqual((self.state()['nav'], self.state()['ch']), ('open', 'open'),
                         'the book index opens the book list and its chapter list')
        self.focus_first('#panelBody .book')
        self.page.keyboard.press('Escape')
        self.page.wait_for_timeout(700)
        state = self.state()
        self.assertEqual((state['nav'], state['ch']), ('mini', 'open'),
                         'Escape minimizes the book list and leaves the chapter list open')

    def test_escape_with_an_empty_bible_filter_minimizes(self):
        self.open('web-bible-chapter', self.book.pk, 1)
        self.at(1440)
        self.focus_first('#bookFilter')
        self.page.keyboard.press('Escape')
        self.page.wait_for_timeout(700)
        state = self.state()
        self.assertEqual((state['nav'], state['ch']), ('mini', 'open'),
                         'an empty filter in the Bible book list minimizes it')

    def test_escape_closes_a_minimized_bible_sidebar(self):
        self.open('web-bible-chapter', self.book.pk, 1)
        self.at(1440)
        self.focus_first('#panelBody .book')
        self.page.keyboard.press('Escape')
        self.page.wait_for_function("() => document.documentElement.dataset.nav === 'mini'")
        self.focus_first('#panelBody .book')
        self.page.keyboard.press('Escape')
        self.page.wait_for_timeout(700)
        state = self.state()
        self.assertEqual((state['nav'], state['ch']), ('closed', 'open'),
                         'the next Escape on a minimized Bible sidebar closes it')

    def test_escape_closes_the_first_list_and_leaves_contents_open(self):
        self.open('web-tatib-service', self.service.pk)
        self.at(1440)
        self.open_desktop_section()
        self.focus_first('#panelBody .book')
        self.page.keyboard.press('Escape')
        self.page.wait_for_timeout(700)
        state = self.state()
        self.assertEqual((state['nav'], state['ch']), ('closed', 'open'),
                         'Escape in the first list must close it and leave the contents open')
        self.assertTrue(self.focus_is_rail_tile())

    def test_escape_does_nothing_when_focus_is_in_the_stage(self):
        self.open('web-tatib-service', self.service.pk)
        self.at(1440)
        self.open_desktop_section()
        self.focus_first('#read')
        self.page.keyboard.press('Escape')
        self.page.wait_for_timeout(700)
        state = self.state()
        self.assertEqual((state['nav'], state['ch']), ('open', 'open'),
                         'Escape with the stage focused must close nothing')
        self.assertEqual(self.page.evaluate("() => document.activeElement.id"), 'read')

    def test_escape_with_a_filter_clears_it_first(self):
        self.open('web-tatib-service', self.service.pk)
        self.at(1440)
        self.open_desktop_section()
        self.focus_first('#bookFilter')
        self.page.keyboard.type('abc')
        self.page.keyboard.press('Escape')
        self.page.wait_for_timeout(300)
        self.assertEqual(self.page.evaluate("() => document.getElementById('bookFilter').value"), '')
        state = self.state()
        self.assertEqual((state['nav'], state['ch']), ('open', 'open'),
                         'a filter with text must close nothing')
        # empty filter: closes the first list, leaves the contents open
        self.page.fill('#bookFilter', '')
        self.page.keyboard.press('Escape')
        self.page.wait_for_timeout(700)
        state = self.state()
        self.assertEqual((state['nav'], state['ch']), ('closed', 'open'),
                         'an empty filter must close the list that holds it')
        self.assertTrue(self.focus_is_rail_tile())

    # -- US4: the phone --------------------------------------------------

    def test_the_phone_shows_the_toolbar_and_no_strip(self):
        self.open('web-tatib-service', self.service.pk)
        self.at(425)
        self.assertTrue(self.visible('.topbar'), 'no toolbar at the phone width')
        self.assertLessEqual(self.box('.rail')['right'], 1, 'the rail strip is still on screen')
        self.assertEqual(self.stage_width(), 425)
        self.assertTrue(self.visible('#themeBtn') or self.visible('.topbar #themeBtn'),
                        'the theme control is not in the toolbar')
        self.assertLessEqual(self.box('#themeBtn')['right'], 425)

    def test_the_phone_drawers_span_the_window(self):
        self.open('web-tatib-service', self.service.pk)
        self.at(425)
        self.open_menu()
        self.page.click('.rail__menu .rail__btn[data-panel="tatib"]')
        self.page.wait_for_timeout(300)
        panel = self.box('#panel')
        self.assertEqual((panel['left'], panel['width']), (0, 425))

    def test_the_control_opens_and_closes_the_stack(self):
        self.open('web-tatib-service', self.service.pk)
        self.at(425)
        self.assertEqual(self.page.evaluate(
            "() => document.querySelector('#drawerControl').dataset.glyph"), 'menu')
        self.open_menu()
        self.assertEqual(self.state()['rail'], 'open')
        self.assertEqual(self.page.evaluate(
            "() => document.querySelector('#drawerControl').dataset.glyph"), 'close')
        self.page.click('#drawerControl')
        self.page.wait_for_timeout(250)
        state = self.state()
        self.assertEqual((state['rail'], state['nav'], state['ch']), ('closed', 'closed', 'closed'))

    def test_back_closes_the_open_drawer_instead_of_leaving(self):
        self.open('web-tatib-service', self.service.pk)
        self.at(425)
        url = self.page.url
        self.open_menu()
        self.assertEqual(self.state()['rail'], 'open')
        self.assertTrue(self.page.evaluate(
            "() => !!(history.state && history.state.gkpsDrawer)"))
        self.page.evaluate("() => history.back()")
        self.page.wait_for_function(
            "() => document.documentElement.dataset.rail !== 'open'")
        self.page.wait_for_timeout(300)
        state = self.state()
        self.assertEqual((state['rail'], state['nav'], state['ch']),
                         ('closed', 'closed', 'closed'))
        self.assertEqual(self.page.url, url)

    def test_back_closes_only_the_last_opened_level(self):
        self.open('web-tatib-service', self.service.pk)
        self.at(425)
        url = self.page.url
        self.open_menu()
        self.page.click('.rail__menu .rail__btn[data-panel="tatib"]')
        self.page.wait_for_timeout(400)
        state = self.state()
        self.assertEqual((state['rail'], state['nav']), ('open', 'open'))
        self.page.evaluate("() => history.back()")
        self.page.wait_for_function(
            "() => document.documentElement.dataset.nav === 'closed'")
        self.page.wait_for_timeout(300)
        state = self.state()
        self.assertEqual((state['rail'], state['nav']), ('open', 'closed'),
                         'Back closed more than the last opened level')
        self.assertEqual(self.page.url, url)
        self.page.evaluate("() => history.back()")
        self.page.wait_for_function(
            "() => document.documentElement.dataset.rail !== 'open'")
        self.page.wait_for_timeout(300)
        state = self.state()
        self.assertEqual((state['rail'], state['nav']), ('closed', 'closed'))
        self.assertEqual(self.page.url, url)

    def test_back_unwinds_chapters_then_panel(self):
        self.open('web-bible-chapter', self.book.pk, 1)
        self.at(425)
        self.open_menu()
        self.page.click('.rail__menu .rail__btn[data-panel="alkitab"]')
        self.page.wait_for_timeout(400)
        self.page.locator('#panelBody a.book').first.click()
        self.page.wait_for_timeout(900)
        state = self.state()
        self.assertEqual((state['rail'], state['nav'], state['ch']),
                         ('open', 'open', 'open'))
        url = self.page.url
        self.page.evaluate("() => history.back()")
        self.page.wait_for_function(
            "() => document.documentElement.dataset.ch !== 'open'")
        self.page.wait_for_timeout(300)
        state = self.state()
        self.assertEqual((state['nav'], state['ch']), ('open', 'closed'),
                         'Back did not close only the chapters level')
        self.assertEqual(self.page.url, url)
        self.page.evaluate("() => history.back()")
        self.page.wait_for_function(
            "() => document.documentElement.dataset.nav === 'closed'")
        self.page.wait_for_timeout(300)
        state = self.state()
        self.assertEqual((state['rail'], state['nav']), ('open', 'closed'))

    def test_back_unwinds_after_book_tap_opens_chapters(self):
        # The book tap is a no-history-write navigation (bible-book) whose
        # swap opens the chapters level: its sentinel must still arm when
        # the navigation lands, or Back skips straight to the panel.
        self.open('web-bible')
        self.at(425)
        self.open_menu()
        self.page.click('.rail__menu .rail__btn[data-panel="alkitab"]')
        self.page.wait_for_function(
            "() => document.documentElement.dataset.nav === 'open'")
        self.page.locator('#panelBody a.book').first.click()
        self.page.wait_for_function(
            "() => document.documentElement.dataset.ch === 'open'")
        self.page.wait_for_timeout(400)
        url = self.page.url
        self.page.evaluate("() => history.back()")
        self.page.wait_for_function(
            "() => document.documentElement.dataset.ch !== 'open'")
        self.page.wait_for_timeout(300)
        state = self.state()
        self.assertEqual((state['rail'], state['nav'], state['ch']),
                         ('open', 'open', 'closed'),
                         'Back did not close only the chapters level')
        self.assertEqual(self.page.url, url)
        self.page.evaluate("() => history.back()")
        self.page.wait_for_function(
            "() => document.documentElement.dataset.nav === 'closed'")
        self.page.wait_for_timeout(300)
        state = self.state()
        self.assertEqual((state['rail'], state['nav']), ('open', 'closed'))

    def test_back_unwinds_after_section_switch(self):
        # Switching sections is a rail navigation that writes no history
        # entry; the panel its swap opens must still arm its sentinel.
        self.open('web-bible')
        self.at(425)
        self.open_menu()
        self.page.click('.rail__menu .rail__btn[data-panel="tatib"]')
        self.page.wait_for_function(
            "() => document.documentElement.dataset.nav === 'open'")
        self.page.wait_for_timeout(400)
        url = self.page.url
        self.page.evaluate("() => history.back()")
        self.page.wait_for_function(
            "() => document.documentElement.dataset.nav === 'closed'")
        self.page.wait_for_timeout(300)
        state = self.state()
        self.assertEqual((state['rail'], state['nav']), ('open', 'closed'),
                         'Back did not close only the panel level')
        self.assertEqual(self.page.url, url)
        self.page.evaluate("() => history.back()")
        self.page.wait_for_function(
            "() => document.documentElement.dataset.rail !== 'open'")
        self.page.wait_for_timeout(300)
        self.assertEqual(self.state()['rail'], 'closed')

    def test_closing_with_the_control_spends_the_sentinel(self):
        self.open('web-tatib-service', self.service.pk)
        self.at(425)
        self.open_menu()
        self.page.click('#drawerControl')
        self.page.wait_for_function(
            "() => !(history.state && history.state.gkpsDrawer)", timeout=5000)
        state = self.state()
        self.assertEqual((state['rail'], state['nav']), ('closed', 'closed'))

    def test_row_navigation_supersedes_the_drawer_sentinel(self):
        self.open('web-tatib-service', self.service.pk)
        self.at(425)
        self.open_menu()
        self.page.click('.rail__menu .rail__btn[data-panel="tatib"]')
        self.page.wait_for_timeout(300)
        self.page.click(f'#panelBody a[href="{reverse("web-tatib-service", args=[self.other_service.pk])}"]')
        self.wait_for_url(f'/tatib/{self.other_service.pk}/')
        self.page.wait_for_timeout(400)
        self.assertFalse(self.page.evaluate(
            "() => !!(history.state && history.state.gkpsDrawer)"))
        self.page.evaluate("() => history.back()")
        self.page.wait_for_function(
            "() => location.pathname === '/tatib/%d/'" % self.service.pk, timeout=8000)
        self.page.wait_for_timeout(300)
        state = self.state()
        self.assertEqual((state['rail'], state['nav'], state['ch']),
                         ('closed', 'closed', 'closed'))

    def test_the_menu_lists_the_sections_with_their_names(self):
        self.open('web-tatib-service', self.service.pk)
        self.at(425)
        self.open_menu()
        names = self.page.evaluate(
            "() => [...document.querySelectorAll('.rail__menu .rail__btn .rail__name')]"
            ".filter((n) => n.getClientRects().length).map((n) => n.textContent.trim())")
        self.assertEqual(names, ['Search', 'Alkitab', 'Kidung', 'Tata Ibadah', 'Media Library'])
        self.assertFalse(self.visible('.rail__logo'), 'the logo is inside the menu drawer')

    def test_the_project_control_is_hidden_on_a_phone(self):
        self.open('web-tatib-service', self.service.pk)
        self.at(425)
        self.assertFalse(self.visible('[data-project-open]'), 'the Project control is still drawn')
        self.at(1024)
        self.assertTrue(self.visible('[data-project-open]'))

    def test_a_service_offers_no_contents_drawer_on_a_phone(self):
        self.open('web-tatib-service', self.service.pk)
        self.at(425)
        self.open_menu()
        self.page.click('.rail__menu .rail__btn[data-panel="tatib"]')
        self.page.wait_for_timeout(300)
        state = self.state()
        self.assertEqual(state['nav'], 'open')
        self.assertEqual(state['ch'], 'closed', 'a service opened a contents drawer on a phone')

    def test_a_sections_list_opens_over_the_menu(self):
        self.open('web-tatib-service', self.service.pk)
        self.at(425)
        self.open_menu()
        self.page.click('.rail__menu .rail__btn[data-panel="tatib"]')
        self.page.wait_for_timeout(300)
        state = self.state()
        self.assertEqual((state['rail'], state['nav']), ('open', 'open'),
                         'the menu closed instead of staying underneath')
        self.assertGreater(self.box('#panel')['z'], self.box('.rail')['z'])

    def test_a_service_row_on_a_phone_opens_the_page(self):
        self.open('web-tatib-service', self.service.pk)
        self.at(425)
        self.open_menu()
        self.page.click('.rail__menu .rail__btn[data-panel="tatib"]')
        self.page.wait_for_timeout(300)
        self.page.click(f'#panelBody a[href="{reverse("web-tatib-service", args=[self.other_service.pk])}"]')
        self.wait_for_url(f'/tatib/{self.other_service.pk}/')
        self.page.wait_for_timeout(400)
        self.assertIn(f'/tatib/{self.other_service.pk}/', self.page.url)
        state = self.state()
        self.assertEqual((state['rail'], state['nav'], state['ch']), ('closed', 'closed', 'closed'))

    def test_a_selected_menu_row_paints_its_name_in_the_icon_ink(self):
        self.open('web-tatib-service', self.service.pk)
        self.at(425)
        self.open_menu()
        self.page.click('.rail__menu .rail__btn[data-panel="tatib"]')
        self.page.wait_for_timeout(400)
        colours = self.page.evaluate("""() => {
          const row = document.querySelector('.rail__menu .rail__btn[aria-current], '
            + '.rail__menu .rail__btn[aria-expanded="true"]');
          if (!row) return null;
          const name = row.querySelector('.rail__name');
          return {name: getComputedStyle(name).color, row: getComputedStyle(row).color};
        }""")
        self.assertIsNotNone(colours, 'no selected row in the menu')
        self.assertEqual(colours['name'], colours['row'])

    # -- US5: nothing behind moves --------------------------------------

    def test_the_page_behind_a_drawer_does_not_scroll(self):
        self.open('web-tatib-service', self.service.pk)
        self.at(1024, 400)
        self.close_stack()
        self.page.evaluate("() => window.scrollTo(0, 120)")
        self.page.wait_for_timeout(120)
        before = self.page.evaluate("() => Math.round(window.scrollY)")
        self.assertGreater(before, 0, 'the fixture page is too short to scroll')
        self.open_rail_section()
        self.page.mouse.wheel(0, 400)
        self.page.wait_for_timeout(250)
        after = self.page.evaluate("() => Math.round(window.scrollY)")
        self.assertEqual(before, after, 'the page scrolled behind the drawer')

    def test_each_drawers_own_back_control_steps_one_level(self):
        self.open('web-bible-chapter', self.book.pk, 1)
        self.at(425)
        self.open_menu()
        self.page.click('.rail__menu .rail__btn[data-panel="alkitab"]')
        self.page.wait_for_timeout(400)
        self.assertEqual(self.state()['nav'], 'open')
        # a book row opens the chapter list; that drawer closes with its own control
        self.page.locator('#panelBody a.book').first.click()
        self.page.wait_for_timeout(900)
        state = self.state()
        self.assertEqual((state['nav'], state['ch']), ('open', 'open'))
        self.page.click('#chCollapse')
        self.page.wait_for_timeout(500)
        state = self.state()
        self.assertEqual(state['ch'], 'closed')
        self.assertEqual(state['nav'], 'open')

    def test_a_rows_edit_control_shows_without_hover(self):
        self.context.close()
        self.context = self.browser.new_context(viewport={'width': 1024, 'height': 900},
                                                has_touch=True, is_mobile=False)
        self.page = self.context.new_page()
        self.page.set_default_timeout(5000)
        self.open('web-tatib-service', self.service.pk)
        self.at(1024)
        self.close_stack()
        self.open_rail_section()
        opacity = self.page.evaluate(
            "() => getComputedStyle(document.querySelector('#panelBody .row-edit')).opacity")
        self.assertEqual(opacity, '1', 'the edit control is still hover-only under a touch pointer')

    def test_a_touch_drag_reorders_the_entries(self):
        """The grip owns the gesture: without touch-action, the first move scrolls."""
        self.context.close()
        self.context = self.browser.new_context(viewport={'width': 768, 'height': 768},
                                                has_touch=True, is_mobile=True)
        self.page = self.context.new_page()
        self.page.set_default_timeout(8000)
        self.open('web-tatib-service', self.service.pk)
        self.at(768)
        self.assertEqual(self.state()['ch'], 'open')
        order = """() => [...document.querySelectorAll('#chList > li')].map((li) => {
          const grip = li.querySelector('[data-move-grip]');
          return grip ? Number(grip.dataset.moveGrip) : null; }).filter(Boolean)"""
        before = self.page.evaluate(order)
        self.assertGreaterEqual(len(before), 3, 'the fixture needs rows to reorder')
        grip = self.box('#chList [data-move-grip]')
        self.assertEqual(self.page.evaluate(
            "() => getComputedStyle(document.querySelector('#chList [data-move-grip]')).touchAction"),
            'none')
        cdp = self.context.new_cdp_session(self.page)
        x, y = grip['left'] + 11, grip['top'] + 11
        cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x, 'y': y}]})
        self.page.wait_for_timeout(150)
        for step in range(1, 13):
            cdp.send('Input.dispatchTouchEvent',
                     {'type': 'touchMove', 'touchPoints': [{'x': x, 'y': y + step * 9}]})
            self.page.wait_for_timeout(45)
        self.assertTrue(self.page.evaluate("() => !!document.querySelector('#chList .is-dragging')"),
                        'the drag never started')
        cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
        self.page.wait_for_timeout(1200)
        self.assertNotEqual(self.page.evaluate(order), before, 'the drop wrote no order')

    def test_a_long_press_on_the_rail_selects_nothing(self):
        self.context.close()
        self.context = self.browser.new_context(viewport={'width': 1024, 'height': 768},
                                                has_touch=True)
        self.page = self.context.new_page()
        self.page.set_default_timeout(5000)
        self.open('web-tatib-service', self.service.pk)
        self.at(1024)
        box = self.box('.rail__menu .rail__btn[data-panel="tatib"]')
        self.page.mouse.move(box['left'] + box['width'] // 2, box['top'] + box['height'] // 2)
        self.page.mouse.down()
        self.page.wait_for_timeout(700)          # the long-press window
        metrics = self.page.evaluate("""() => ({
          ranges: window.getSelection().rangeCount,
          text: String(window.getSelection()).trim(),
          userSelect: getComputedStyle(document.querySelector('.rail')).userSelect,
        })""")
        self.page.mouse.up()
        self.assertEqual(metrics['ranges'], 0, 'the long press painted a selection')
        self.assertEqual(metrics['text'], '')
        self.assertEqual(metrics['userSelect'], 'none')

    def test_a_phone_row_is_two_lines(self):
        self.open('web-tatib-service', self.service.pk)
        self.at(425)
        self.open_menu()
        self.page.click('.rail__menu .rail__btn[data-panel="tatib"]')
        self.page.wait_for_timeout(300)
        metrics = self.page.evaluate("""() => {
          const row = document.querySelector('#panelBody .book');
          const name = row.querySelector('.book__n').getBoundingClientRect();
          const date = row.querySelector('.book__s').getBoundingClientRect();
          const edit = row.parentElement.querySelector('.row-edit');
          return {nameBottom: Math.round(name.bottom), dateTop: Math.round(date.top),
                  editDisplay: getComputedStyle(edit).display};
        }""")
        self.assertGreaterEqual(metrics['dateTop'], metrics['nameBottom'] - 1,
                                'the date is not under the name')
        # spec 296 US3: on phone the pencil left the row for the hold sheet,
        # so there is no trailing control for the name to run under.
        self.assertEqual(metrics['editDisplay'], 'none')

    def test_the_toolbar_icons_share_one_size(self):
        self.open('web-tatib-service', self.service.pk)
        self.at(425)
        widths = self.page.evaluate("""() => {
          /* the drawn glyph, not a sibling waiting its turn: the theme button
             holds three, two of them scaled and transparent at any moment */
          const drawn = (sel) => {
            const el = [...document.querySelectorAll(sel)].find((n) => {
              const cs = getComputedStyle(n);
              return cs.opacity > .5 && n.getClientRects().length;
            });
            return el ? Math.round(el.getBoundingClientRect().width) : null;
          };
          return {control: drawn('#drawerControl svg'), theme: drawn('#themeBtn svg')};
        }""")
        self.assertIsNotNone(widths['control'])
        self.assertIsNotNone(widths['theme'])
        self.assertEqual(widths['control'], widths['theme'])

    def test_resizing_across_the_breakpoint_leaves_a_fitting_state(self):
        self.open('web-tatib-service', self.service.pk)
        self.at(1024)
        self.close_stack()
        self.open_rail_section()
        self.at(1440)
        state = self.state()
        self.assertEqual(state['rail'], 'closed')
        self.at(425)
        self.assertTrue(self.visible('.topbar'))
        self.at(1440)
        self.assertFalse(self.visible('.topbar'))

    def test_a_navigation_keeps_the_open_stack(self):
        self.open('web-tatib-service', self.service.pk)
        self.at(1024)
        self.close_stack()
        self.open_rail_section()
        # the contents cover their parent: step back to the list, then choose
        self.page.click('#chCollapse')
        self.page.wait_for_timeout(500)
        before = self.state()
        self.page.click(f'#panelBody a[href="{reverse("web-tatib-service", args=[self.other_service.pk])}"]')
        self.wait_for_url(f'/tatib/{self.other_service.pk}/')
        self.page.wait_for_timeout(500)
        after = self.state()
        self.assertIn(f'/tatib/{self.other_service.pk}/', self.page.url)
        self.assertEqual(after['nav'], before['nav'], 'the stack closed under the operator')
        # the arriving service brings its own contents, exactly as today
        self.assertEqual(after['ch'], 'open')
