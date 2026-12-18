"""The rail is one Tab stop, and the arrow keys move within it (spec 273, US1).

Today every tile in ``.rail`` is a stop of its own — seven presses to cross it —
and the survey that opened this slice measured 873 stops on a service page before
the reading stage's first control. The rail becomes one stop in the page's order;
Arrow Up/Down move the ring inside it, Home/End take its ends, and Enter or Space
opens the tile under the ring exactly as a pointer click does.

Everything is read from the live DOM: the stop is the tile whose effective
``tabIndex`` is 0, so "the marker moved with the ring" is asserted rather than
assumed.

Run under Django's runner through ``StaticLiveServerTestCase``; skips cleanly when
Playwright is absent.
"""
import re
import unittest
from datetime import date

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import override_settings, tag
from django.urls import reverse

from multimedia.tatib import models as tatib_app

try:
    from playwright.sync_api import expect
    from tests.e2e.browser import sync_playwright
    HAS_PLAYWRIGHT = True
except ImportError:  # pragma: no cover - depends on environment
    HAS_PLAYWRIGHT = False

# The rail as the keyboard sees it: its painted tiles, which of them are stops,
# and where the ring is now.
RAIL = r"""
() => {
  const rail = document.querySelector('.rail');
  const painted = (el) => !!(el.offsetWidth || el.offsetHeight || el.getClientRects().length);
  const tiles = [...rail.querySelectorAll('a[href], button:not([disabled])')].filter(painted);
  const name = (el) => el.id || el.getAttribute('aria-label') || el.dataset.tip
      || (el.textContent || '').trim();
  const active = document.activeElement;
  return {
    tiles: tiles.map(name),
    stops: tiles.filter((el) => el.tabIndex >= 0).map(name),
    focused: active ? name(active) : '',
    focusedInRail: !!active && rail.contains(active),
    themeMode: document.documentElement.dataset.themeMode,
    path: location.pathname,
  };
}
"""


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class RailKeyboardE2ETests(StaticLiveServerTestCase):
    def setUp(self):
        super().setUp()
        self.service = tatib_app.TataIbadah.objects.create(
            name='Ibadah Rail', date=date(2026, 12, 13), is_active=True)
        tatib_app.ServiceEntry.objects.create(
            tatib=self.service, kind=tatib_app.ServiceEntryKind.TEXT, order_number=1,
            title='Salam', text='Salam umat Tuhan.')

        self._playwright = sync_playwright().start()
        try:
            self.browser = self._playwright.chromium.launch()
        except Exception as error:  # pragma: no cover - depends on environment
            self._playwright.stop()
            raise unittest.SkipTest(f'playwright browser unavailable: {error}')
        self.page = self.browser.new_page(viewport={'width': 1440, 'height': 900})

    def tearDown(self):
        self.browser.close()
        self._playwright.stop()
        super().tearDown()

    # -- helpers ---------------------------------------------------------

    def open(self, path):
        self.page.goto(self.live_server_url + path)
        self.page.wait_for_load_state('networkidle')
        expect(self.page.locator('.rail')).to_be_visible()

    def open_landing(self):
        self.open(reverse('web-index'))

    def open_service(self):
        self.open(reverse('web-tatib-service', args=[self.service.pk]))

    def rail(self):
        return self.page.evaluate(RAIL)

    def tab_stops(self, presses=10):
        """Every stop the keyboard reaches from the top of the document."""
        self.page.evaluate("() => document.activeElement && document.activeElement.blur()")
        reached = []
        for _ in range(presses):
            self.page.keyboard.press('Tab')
            self.page.wait_for_timeout(20)
            reached.append(self.page.evaluate(
                "() => { const el = document.activeElement;"
                " return {name: (el && (el.id || el.getAttribute('aria-label'))) || '',"
                " inRail: !!(el && el.closest && el.closest('.rail'))}; }"))
        return reached

    # -- US1: the rail is one stop ---------------------------------------

    def test_the_rail_costs_one_tab_stop(self):
        self.open_service()
        rail_stops = [stop for stop in self.tab_stops() if stop['inRail']]
        self.assertEqual(len(rail_stops), 1,
                         ('the rail answered more than one Tab press', rail_stops))

    def test_the_only_stop_is_the_tile_the_page_marks_current(self):
        self.open_landing()
        state = self.rail()
        self.assertEqual(state['stops'], ['railSearch'],
                         ('the landing page marks Search current, so the one stop is it',
                          state))

    def test_the_first_tile_takes_the_stop_when_no_tile_is_marked(self):
        self.open_service()
        state = self.rail()
        self.assertEqual(state['stops'], ['GKPS Klender — home'],
                         ('no tile is marked current on a service page, so the stop is the first',
                          state))

    # -- US1: the arrows move the ring inside the rail --------------------

    def test_arrows_move_the_ring_down_and_up_the_rail(self):
        self.open_service()
        self.page.keyboard.press('Tab')                       # into the rail
        first = self.rail()
        self.assertTrue(first['focusedInRail'], ('Tab did not land in the rail', first))

        self.page.keyboard.press('ArrowDown')
        self.page.wait_for_timeout(20)
        second = self.rail()
        self.assertEqual(second['focused'], second['tiles'][1],
                         ('ArrowDown did not move the ring to the next tile', first, second))
        self.assertEqual(second['stops'], [second['focused']],
                         ('the Tab stop did not follow the ring', second))

        self.page.keyboard.press('ArrowUp')
        self.page.wait_for_timeout(20)
        back = self.rail()
        self.assertEqual(back['focused'], first['focused'],
                         ('ArrowUp did not come back to the first tile', back))

    def test_the_rail_does_not_wrap_at_its_ends(self):
        self.open_service()
        self.page.keyboard.press('Tab')
        self.page.keyboard.press('ArrowUp')                    # already at the first tile
        self.page.wait_for_timeout(20)
        top = self.rail()
        self.assertEqual(top['focused'], top['tiles'][0], ('ArrowUp escaped the rail', top))

        for _ in range(len(top['tiles']) + 2):
            self.page.keyboard.press('ArrowDown')
            self.page.wait_for_timeout(15)
        bottom = self.rail()
        self.assertEqual(bottom['focused'], bottom['tiles'][-1],
                         ('ArrowDown ran past the rail\'s last tile', bottom))

    def test_home_and_end_take_the_rail_s_ends(self):
        self.open_service()
        self.page.keyboard.press('Tab')
        self.page.keyboard.press('End')
        self.page.wait_for_timeout(20)
        end = self.rail()
        self.assertEqual(end['focused'], end['tiles'][-1], ('End is not the last tile', end))
        self.page.keyboard.press('Home')
        self.page.wait_for_timeout(20)
        home = self.rail()
        self.assertEqual(home['focused'], home['tiles'][0], ('Home is not the first tile', home))

    # -- US1: the tile under the ring opens -------------------------------

    def test_enter_opens_the_tile_under_the_ring(self):
        self.open_service()
        self.page.keyboard.press('Tab')
        stops = self.rail()['tiles']
        target = stops.index('railMediaLibrary') if 'railMediaLibrary' in stops else len(stops) - 1
        for _ in range(target):
            self.page.keyboard.press('ArrowDown')
            self.page.wait_for_timeout(15)
        self.page.keyboard.press('Enter')
        self.page.wait_for_url(re.compile(r'/media-library/?$'), timeout=5000)
        self.assertEqual(self.rail()['path'], '/media-library/')

    def test_space_opens_the_tile_under_the_ring(self):
        self.open_service()
        self.page.keyboard.press('Tab')
        stops = self.rail()['tiles']
        for _ in range(len(stops) - 1):                        # the day/night tile is last
            self.page.keyboard.press('ArrowDown')
            self.page.wait_for_timeout(15)
        before = self.rail()['themeMode']
        self.page.keyboard.press('Space')
        self.page.wait_for_timeout(80)
        after = self.rail()
        self.assertEqual(after['focused'], stops[-1],
                         ('Space moved the ring off the day/night tile', after))
        self.assertNotEqual(after['themeMode'], before,
                            ('Space did not press the day/night tile', before, after))
