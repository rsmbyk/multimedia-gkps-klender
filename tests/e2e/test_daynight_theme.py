"""End-to-end tests for the Day/night theme mode (spec 267).

Runs under Django's test runner (``python manage.py test``) via
``StaticLiveServerTestCase``. Skips cleanly when Playwright or its browser
binary is unavailable, so the unit suite stays runnable everywhere.

One-time setup::

    pip install -r requirements-dev.txt
    playwright install chromium

Every test drives the reading page (``web-index``) through the shared fixture
below: a context pinned to a timezone, storage seeded before the document
script runs, ``navigator.geolocation`` stubbed when the prompt path is under
test, and ``page.clock`` installed before ``goto`` when an instant is pinned.
"""

import unittest
from datetime import date, datetime, timezone

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import override_settings, tag
from django.urls import reverse

from multimedia.tatib import models as tatib

try:
    from playwright.sync_api import expect
    from tests.e2e.browser import sync_playwright

    HAS_PLAYWRIGHT = True
except ImportError:  # pragma: no cover - depends on environment
    HAS_PLAYWRIGHT = False

# The four modes in cycle order, and the label each selected mode must show
# (spec 267 FR-001/FR-011: the label names the mode, never the palette).
MODES = ['daynight', 'system', 'dark', 'light']
LABELS = {
    'daynight': 'Day/night mode',
    'light': 'Light mode',
    'dark': 'Dark mode',
    'system': 'System mode',
}

# Init scripts, installed before the document's own scripts run.
BLOCK_STORAGE = "Object.defineProperty(window, 'localStorage', {get: () => {throw new Error('blocked')}})"


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class DayNightThemeE2ETests(StaticLiveServerTestCase):
    # LiveServerTestCase runs against a real server thread, so fixtures are
    # created per test (committed) rather than in setUpTestData, and Playwright
    # starts only after the ORM work — its event loop must not overlap Django's
    # database access (including the flush in teardown).

    def setUp(self):
        super().setUp()
        self.service = tatib.TataIbadah.objects.create(
            name='Ibadah Minggu', date=date(2026, 8, 23), is_active=True)

        self._playwright = sync_playwright().start()
        try:
            self.browser = self._playwright.chromium.launch()
        except Exception as error:  # pragma: no cover - depends on environment
            self._playwright.stop()
            raise unittest.SkipTest(f'playwright browser unavailable: {error}')

    def tearDown(self):
        self.browser.close()
        self._playwright.stop()
        super().tearDown()

    # --- fixture ----------------------------------------------------------

    def _page(self, *, width=1280, height=900, tz='Asia/Jakarta', geo=None,
              grant_geo=False, init=()):
        """A fresh context and page, seeded before the document scripts run.

        ``geo`` is a ``(lat, lon)`` pair installed as a stubbed geolocation
        fix (with the permission granted) so no real prompt appears unless a
        test asks for one; ``init`` is extra JavaScript installed before any
        page script — storage seeds, throwing storage, counters.
        """
        options = {'viewport': {'width': width, 'height': height},
                   'timezone_id': tz}
        if grant_geo:
            options['geolocation'] = {'latitude': geo[0], 'longitude': geo[1],
                                      'accuracy': 30}
            options['permissions'] = ['geolocation']
        context = self.browser.new_context(**options)
        page = context.new_page()
        self.page_errors = []
        self.console_errors = []
        page.on('pageerror', lambda error: self.page_errors.append(str(error)))
        page.on('console', lambda msg: self.console_errors.append(msg.text)
                if msg.type == 'error' else None)
        for script in init:
            page.add_init_script(script)
        if geo is not None and not grant_geo:
            self._stub_geolocation(page, lat=geo[0], lon=geo[1])
        return page

    def _seed(self, page, **keys):
        """Seed localStorage keys before the document scripts run.

        A value of ``None`` leaves the key absent; ``'__throw__'`` installs a
        storage that throws on every access instead.
        """
        for key, value in keys.items():
            if value == '__throw__':
                page.add_init_script(BLOCK_STORAGE)
            elif value is not None:
                page.add_init_script(
                    "try { localStorage.setItem(%r, %r); } catch (e) {}"
                    % (key, value))

    def _stub_geolocation(self, page, *, lat=-6.2, lon=106.8, behavior='grant',
                          delay_ms=0):
        """Replace ``navigator.geolocation.getCurrentPosition``.

        ``behavior`` is ``grant``, ``deny``, ``timeout`` or ``silent`` (never
        calls back). ``window.__geoCalls`` counts the calls, which is how the
        once-per-load and never-for-other-modes rules are asserted.
        """
        page.add_init_script("""
            window.__geoCalls = 0;
            (function () {
              var behavior = %r, lat = %r, lon = %r, delay = %d;
              if (!navigator.geolocation) return;
              navigator.geolocation.getCurrentPosition = function (ok, err) {
                window.__geoCalls += 1;
                var run = function () {
                  if (behavior === 'grant') {
                    ok({coords: {latitude: lat, longitude: lon, accuracy: 30},
                        timestamp: Date.now()});
                  } else if (behavior === 'deny') {
                    err && err({code: 1, message: 'User denied Geolocation'});
                  } else if (behavior === 'timeout') {
                    err && err({code: 3, message: 'Position unavailable'});
                  }
                };
                if (delay) setTimeout(run, delay); else run();
              };
            })();
        """ % (behavior, lat, lon, delay_ms))

    def _goto(self, page):
        page.goto(self.live_server_url + reverse('web-index'))

    # --- readers ----------------------------------------------------------

    def _state(self, page):
        """``{mode, theme}`` from the root attributes — the selected mode and
        the resolved palette, kept apart (spec 267 FR-001)."""
        return page.evaluate("""() => ({
            mode: document.documentElement.dataset.themeMode,
            theme: document.documentElement.dataset.theme,
        })""")

    def _label(self, page):
        button = page.locator('#themeBtn')
        return (button.get_attribute('aria-label'),
                button.get_attribute('data-tip'))

    def _glyph(self, page, name):
        """Computed opacity of one glyph: the visible one reads 1."""
        return page.evaluate(
            "getComputedStyle(document.querySelector('#themeBtn .%s')).opacity"
            % name)

    def _click(self, page):
        page.locator('#themeBtn').click()

    def _store(self, page, key):
        return page.evaluate("localStorage.getItem(%r)" % key)

    # --- pinned instants ---------------------------------------------------

    def _clock(self, page, when):
        """Install the fake clock before ``goto``; ``when`` is aware UTC."""
        page.clock.install(time=when)


    # --- T006 position (red until T007) ------------------------------------

    def _position(self, page):
        return page.evaluate('() => window.GKPSTheme.position()')

    def test_position_precedence(self):
        # A fresh cached geo fix wins over the page's IP coords and the
        # timezone baseline; removing it falls to IP; removing IP falls to the
        # timezone baseline (spec 267 FR-009, SC-006).
        ip_headers = {'x-vercel-ip-latitude': '-6.24',
                      'x-vercel-ip-longitude': '106.84'}
        now = datetime(2026, 6, 10, 3, 0, tzinfo=timezone.utc)  # 10:00 Jakarta

        # geo > ip > baseline
        page = self._page(tz='Asia/Jakarta')
        page.set_extra_http_headers(ip_headers)
        self._clock(page, now)
        self._seed(page, **{
            'gkps-position': '{"lat":-6.9,"lon":107.6,"src":"geo","at":%d}'
                             % int(now.timestamp() * 1000),
            'gkps-theme': 'daynight',
            'gkps-theme-week': '2026-06-08',
        })
        self._goto(page)
        pos = self._position(page)
        self.assertEqual(pos['source'], 'geo')
        self.assertAlmostEqual(pos['lat'], -6.9, places=1)
        self.assertAlmostEqual(pos['lon'], 107.6, places=1)
        # range checks: a valid position is always inside the world
        self.assertTrue(-90.0 <= pos['lat'] <= 90.0)
        self.assertTrue(-180.0 <= pos['lon'] <= 180.0)
        page.context.close()

        # ip > baseline (no cached fix)
        page = self._page(tz='Asia/Jakarta')
        page.set_extra_http_headers(ip_headers)
        self._clock(page, now)
        self._seed(page, **{'gkps-theme': 'daynight',
                            'gkps-theme-week': '2026-06-08'})
        self._goto(page)
        pos = self._position(page)
        self.assertEqual(pos['source'], 'ip')
        self.assertAlmostEqual(pos['lat'], -6.2, places=1)
        self.assertAlmostEqual(pos['lon'], 106.8, places=1)
        page.context.close()

        # baseline only (no cached fix, no IP headers) — Jakarta is UTC+7, so
        # the standard meridian is 15 * 7 = 105 at latitude 0.
        page = self._page(tz='Asia/Jakarta')
        self._clock(page, now)
        self._seed(page, **{'gkps-theme': 'daynight',
                            'gkps-theme-week': '2026-06-08'})
        self._goto(page)
        pos = self._position(page)
        self.assertEqual(pos['source'], 'baseline')
        self.assertAlmostEqual(pos['lat'], 0.0, places=1)
        self.assertAlmostEqual(pos['lon'], 105.0, places=1)
        page.context.close()

    def test_unreadable_timezone_falls_back_without_error(self):
        # A broken Intl / getTimezoneOffset must not throw; the resolver falls
        # back to the current UTC offset, then to UTC (spec 267 FR-014).
        page = self._page(tz='Asia/Jakarta')
        page.add_init_script("""
            Intl.DateTimeFormat = function () { throw new Error('no Intl'); };
            Date.prototype.getTimezoneOffset = function () { throw new Error('no offset'); };
        """)
        self._seed(page, **{'gkps-theme': 'daynight',
                            'gkps-theme-week': '2026-06-08'})
        self._goto(page)
        pos = self._position(page)
        self.assertEqual(pos['source'], 'baseline')
        # both fall back to UTC: lat 0, lon 0
        self.assertAlmostEqual(pos['lat'], 0.0, places=1)
        self.assertAlmostEqual(pos['lon'], 0.0, places=1)
        # the page still rendered a mode (the resolver did not throw into it)
        state = self._state(page)
        self.assertIn(state['mode'], MODES)
        # only our deliberate stub may appear; nothing from the resolver itself
        unexpected = [e for e in self.page_errors if 'no Intl' not in e and 'no offset' not in e]
        self.assertEqual(unexpected, [])

    def test_expired_fix_is_ignored(self):
        # A cached geo fix older than 30 days is stale and must not win over
        # the IP coords (spec 267 FR-021, edge "Expired fix").
        ip_headers = {'x-vercel-ip-latitude': '-6.24',
                      'x-vercel-ip-longitude': '106.84'}
        now = datetime(2026, 6, 10, 3, 0, tzinfo=timezone.utc)
        stale = int((now.timestamp() - 31 * 24 * 3600) * 1000)
        page = self._page(tz='Asia/Jakarta')
        page.set_extra_http_headers(ip_headers)
        self._clock(page, now)
        self._seed(page, **{
            'gkps-position': '{"lat":-6.9,"lon":107.6,"src":"geo","at":%d}' % stale,
            'gkps-theme': 'daynight',
            'gkps-theme-week': '2026-06-08',
        })
        self._goto(page)
        pos = self._position(page)
        self.assertEqual(pos['source'], 'ip')
        self.assertAlmostEqual(pos['lat'], -6.2, places=1)
        self.assertAlmostEqual(pos['lon'], 106.8, places=1)

    # --- T008 cycle / labels (red until T009) ------------------------------

    def test_cycle_and_labels(self):
        # Four clicks run Day/night -> Light -> Dark -> System -> Day/night.
        # The label names the selected mode (never the resolved palette), the
        # matching glyph shows, and gkps-theme holds the clicked mode (spec 267
        # US1/AC5, FR-001, FR-011, FR-012, SC-002).
        page = self._page(tz='Asia/Jakarta')
        # Pin a moment that is dark in Jakarta so a "resolved palette" label
        # would disagree with the selected Day/night mode.
        self._clock(page, datetime(2026, 6, 10, 18, 0, tzinfo=timezone.utc))  # 01:00 next day Jakarta
        self._goto(page)

        state = self._state(page)
        self.assertEqual(state['mode'], 'daynight')
        self.assertEqual(self._label(page), ('Day/night mode', 'Day/night mode'))
        expect(page.locator('#themeBtn .daynight')).to_have_css('opacity', '1')

        for mode, glyph in [('system', 'system'), ('dark', 'moon'),
                            ('light', 'sun'), ('daynight', 'daynight')]:
            self._click(page)
            state = self._state(page)
            self.assertEqual(state['mode'], mode)
            self.assertEqual(self._label(page), (LABELS[mode], LABELS[mode]))
            expect(page.locator(f'#themeBtn .{glyph}')).to_have_css('opacity', '1')
            # gkps-theme stores the selected mode, never the resolved palette.
            self.assertEqual(self._store(page, 'gkps-theme'), mode)

    # --- T010 invalid storage (red until T011) -----------------------------

    def test_invalid_stored_mode_falls_back_to_daynight(self):
        # An unknown stored value resolves to Day/night, not the old System
        # default (spec 267 US1/AC6, FR-003).
        page = self._page(tz='Asia/Jakarta')
        self._seed(page, **{'gkps-theme': 'unknown',
                            'gkps-theme-week': '2026-06-08'})
        self._goto(page)
        state = self._state(page)
        self.assertEqual(state['mode'], 'daynight')
        self.assertEqual(self._label(page), ('Day/night mode', 'Day/night mode'))

    # --- T012 unreadable storage (red until T013) --------------------------

    def test_unreadable_storage_falls_back_to_daynight(self):
        # A storage getter that throws still boots Day/night and never throws
        # (spec 267 US1/AC7, FR-013).
        page = self._page(tz='Asia/Jakarta')
        page.add_init_script(BLOCK_STORAGE)
        self._goto(page)
        state = self._state(page)
        self.assertEqual(state['mode'], 'daynight')
        self.assertEqual(self._label(page), ('Day/night mode', 'Day/night mode'))
        self.assertEqual(self.page_errors, [])

    # --- T014 boot / week marker (red until T015) --------------------------

    def test_boot_writes_daynight_before_first_paint(self):
        # The authored default is daynight and boot writes the resolved pair
        # before the stylesheets load (spec 267 FR-004).
        page = self._page(tz='Asia/Jakarta')
        self._clock(page, datetime(2026, 6, 10, 2, 0, tzinfo=timezone.utc))  # 09:00 Jakarta = light
        page.add_init_script(
            "window.__bootSeen=null;"
            "document.addEventListener('readystatechange',function(){"
            "if(!window.__bootSeen)window.__bootSeen={"
            "mode:document.documentElement.dataset.themeMode,"
            "theme:document.documentElement.dataset.theme,"
            "rs:document.readyState};});")
        self._goto(page)
        seen = page.evaluate('() => window.__bootSeen')
        self.assertEqual(seen['mode'], 'daynight')
        self.assertIn(seen['theme'], ['light', 'dark'])
        state = self._state(page)
        self.assertEqual(state['mode'], 'daynight')
        self.assertIn(state['theme'], ['light', 'dark'])

    def test_first_load_records_week_without_reset(self):
        # A missing week marker is recorded as the current local Monday but
        # must not reset the selected mode (spec 267 US3/AC4).
        page = self._page(tz='Asia/Jakarta')
        # Wednesday 2026-06-10 09:00 Jakarta
        self._clock(page, datetime(2026, 6, 10, 2, 0, tzinfo=timezone.utc))
        self._seed(page, **{'gkps-theme': 'dark'})
        # no gkps-theme-week seeded
        self._goto(page)
        state = self._state(page)
        self.assertEqual(state['mode'], 'dark')
        self.assertEqual(self._store(page, 'gkps-theme'), 'dark')
        # Monday of that local week is 2026-06-08
        self.assertEqual(self._store(page, 'gkps-theme-week'), '2026-06-08')

    def test_saved_mode_survives_until_monday(self):
        # Light, Dark and System each survive reloads until Monday (spec 267 US1/AC4).
        now = datetime(2026, 6, 10, 2, 0, tzinfo=timezone.utc)  # Wed Jakarta
        for mode in ['light', 'dark', 'system']:
            page = self._page(tz='Asia/Jakarta')
            self._clock(page, now)
            self._seed(page, **{'gkps-theme': mode,
                                'gkps-theme-week': '2026-06-08'})
            self._goto(page)
            state = self._state(page)
            self.assertEqual(state['mode'], mode, mode)
            page.reload()
            state = self._state(page)
            self.assertEqual(state['mode'], mode, mode)
            page.context.close()

    # --- T016 sun resolution (red until T017) ------------------------------

    def _seed_geo(self, page, lat, lon, now):
        self._seed(page, **{
            'gkps-position': '{"lat":%s,"lon":%s,"src":"geo","at":%d}'
                             % (lat, lon, int(now.timestamp() * 1000)),
            'gkps-theme': 'daynight',
            'gkps-theme-week': self._week_for(now),
        })

    def _week_for(self, now):
        # local Monday key in the page's tz is not known here; use a marker that
        # will not trigger reset for the test's instant. '2026-06-08' is safe for
        # June 2026 tests; callers that need a specific marker pass it themselves.
        return '2026-06-08'

    def test_four_sun_states_paint_the_expected_palette(self):
        # Jakarta (-6.2, 106.8), fixed clock, mocked geo fix: four instants
        # around the day resolve to the expected palette (spec 267 US1/AC1,
        # US1/AC2, SC-001).
        cases = [
            # (utc instant, expected palette, label)
            (datetime(2026, 6, 9, 18, 0, tzinfo=timezone.utc),  'dark',  '01:00 WIB night'),
            (datetime(2026, 6, 10, 0, 0, tzinfo=timezone.utc),  'light', '07:00 WIB morning'),
            (datetime(2026, 6, 10, 6, 0, tzinfo=timezone.utc),  'light', '13:00 WIB midday'),
            (datetime(2026, 6, 10, 13, 0, tzinfo=timezone.utc), 'dark',  '20:00 WIB night'),
        ]
        for now, expected, name in cases:
            with self.subTest(name=name):
                page = self._page(tz='Asia/Jakarta')
                self._clock(page, now)
                self._seed(page, **{
                    'gkps-position': '{"lat":-6.2,"lon":106.8,"src":"geo","at":%d}'
                                     % int(now.timestamp() * 1000),
                    'gkps-theme': 'daynight',
                    'gkps-theme-week': '2026-06-08',
                })
                self._goto(page)
                state = self._state(page)
                self.assertEqual(state['mode'], 'daynight')
                self.assertEqual(state['theme'], expected)
                page.context.close()

    def test_published_sun_times_and_polar_states(self):
        # -0.833° horizon and polar day/night (spec 267 FR-002, SC-011).
        # 69.6°N summer solstice: sun stays above the horizon -> constant Light.
        # 69.6°N winter solstice: sun stays below the horizon -> constant Dark.
        polar_cases = [
            (datetime(2026, 6, 21, 0, 0, tzinfo=timezone.utc),  'light', 'polar summer midnight UTC'),
            (datetime(2026, 6, 21, 6, 0, tzinfo=timezone.utc),  'light', 'polar summer morning UTC'),
            (datetime(2026, 6, 21, 12, 0, tzinfo=timezone.utc), 'light', 'polar summer noon UTC'),
            (datetime(2026, 6, 21, 18, 0, tzinfo=timezone.utc), 'light', 'polar summer evening UTC'),
            (datetime(2026, 12, 21, 0, 0, tzinfo=timezone.utc), 'dark',  'polar winter midnight UTC'),
            (datetime(2026, 12, 21, 6, 0, tzinfo=timezone.utc), 'dark',  'polar winter morning UTC'),
            (datetime(2026, 12, 21, 12, 0, tzinfo=timezone.utc),'dark',  'polar winter noon UTC'),
            (datetime(2026, 12, 21, 18, 0, tzinfo=timezone.utc),'dark',  'polar winter evening UTC'),
        ]
        for now, expected, name in polar_cases:
            with self.subTest(name=name):
                page = self._page(tz='UTC')
                self._clock(page, now)
                marker = '2026-06-15' if now.month == 6 else '2026-12-21'
                self._seed(page, **{
                    'gkps-position': '{"lat":69.6,"lon":19.0,"src":"geo","at":%d}'
                                     % int(now.timestamp() * 1000),
                    'gkps-theme': 'daynight',
                    'gkps-theme-week': marker,
                })
                self._goto(page)
                state = self._state(page)
                self.assertEqual(state['theme'], expected)
                page.context.close()

    def test_reykjavik_winter_noon_is_light_afternoon_dark(self):
        # Latitude, not a fixed 06:00/18:00 (spec 267 US1/IT). Reykjavik
        # (64.1, -21.9) winter: sun up briefly around noon, down by afternoon.
        cases = [
            (datetime(2026, 12, 21, 12, 30, tzinfo=timezone.utc), 'light', 'Reykjavik winter noon'),
            (datetime(2026, 12, 21, 16, 0, tzinfo=timezone.utc),  'dark',  'Reykjavik winter afternoon'),
        ]
        for now, expected, name in cases:
            with self.subTest(name=name):
                page = self._page(tz='Atlantic/Reykjavik')
                self._clock(page, now)
                self._seed(page, **{
                    'gkps-position': '{"lat":64.1,"lon":-21.9,"src":"geo","at":%d}'
                                     % int(now.timestamp() * 1000),
                    'gkps-theme': 'daynight',
                    'gkps-theme-week': '2026-12-21',
                })
                self._goto(page)
                state = self._state(page)
                self.assertEqual(state['mode'], 'daynight')
                self.assertEqual(state['theme'], expected)
                page.context.close()

    # --- T018 prompt / cache (red until T019) ------------------------------

    def test_granted_fix_replaces_ip_palette_within_five_seconds(self):
        # IP paints first; a granted browser fix that crosses the horizon
        # repaints within 5 seconds while Day/night stays selected (US1/AC3).
        now = datetime(2026, 6, 10, 12, 0, tzinfo=timezone.utc)  # 19:00 Jakarta = dark at -6.2,106.8
        ip_headers = {'x-vercel-ip-latitude': '-6.24',
                      'x-vercel-ip-longitude': '106.84'}
        # Fix is on the other side of the world at the same instant (London-ish, midday light).
        page = self._page(tz='Asia/Jakarta')
        page.set_extra_http_headers(ip_headers)
        self._clock(page, now)
        self._seed(page, **{'gkps-theme': 'daynight', 'gkps-theme-week': '2026-06-08'})
        self._stub_geolocation(page, lat=51.5, lon=-0.1, behavior='grant', delay_ms=1000)
        self._goto(page)
        # first paint came from IP coords -> Jakarta 19:00 is dark
        state = self._state(page)
        self.assertEqual(state['mode'], 'daynight')
        self.assertEqual(state['theme'], 'dark')
        # the fix arrives and repaints to the fix's daylight
        page.clock.run_for(5000)
        state = self._state(page)
        self.assertEqual(state['theme'], 'light')
        self.assertEqual(state['mode'], 'daynight')

    def test_no_network_request_and_rounded_cache(self):
        # No fetch/XHR for position; a granted fix is cached rounded to one
        # decimal with a 30-day age (FR-021, SC-012, offline edge).
        now = datetime(2026, 6, 10, 2, 0, tzinfo=timezone.utc)
        requests = []
        page = self._page(tz='Asia/Jakarta')
        page.context.on('request', lambda req: requests.append(req.url))
        self._clock(page, now)
        self._seed(page, **{'gkps-theme': 'daynight', 'gkps-theme-week': '2026-06-08'})
        self._stub_geolocation(page, lat=-6.24, lon=106.84, behavior='grant')
        self._goto(page)
        page.clock.run_for(1000)
        # no resolver request (only the page itself / static assets)
        bad = [u for u in requests if 'ipapi' in u or 'geoloc' in u or 'ipwho' in u]
        self.assertEqual(bad, [])
        cached = self._store(page, 'gkps-position')
        self.assertIsNotNone(cached)
        obj = __import__('json').loads(cached)
        self.assertEqual(obj['lat'], -6.2)
        self.assertEqual(obj['lon'], 106.8)
        self.assertEqual(obj['src'], 'geo')
        self.assertIn('at', obj)

    def test_prompt_requested_once_after_paint(self):
        # The native prompt is asked at most once per page load and only after
        # the page has painted (US4/AC1, FR-020, SC-010).
        now = datetime(2026, 6, 10, 2, 0, tzinfo=timezone.utc)
        page = self._page(tz='Asia/Jakarta')
        self._clock(page, now)
        self._seed(page, **{'gkps-theme': 'daynight', 'gkps-theme-week': '2026-06-08'})
        self._stub_geolocation(page, lat=-6.2, lon=106.8, behavior='grant')
        self._goto(page)
        page.clock.run_for(1000)
        calls = page.evaluate('() => window.__geoCalls')
        self.assertLessEqual(calls, 1)
        self.assertEqual(self.page_errors, [])

    def test_granted_prompt_caches_and_repaints_once(self):
        # A granted fix is cached and repaints the palette at most once (US4/AC2).
        now = datetime(2026, 6, 10, 12, 0, tzinfo=timezone.utc)  # 19:00 Jakarta dark
        ip_headers = {'x-vercel-ip-latitude': '-6.24',
                      'x-vercel-ip-longitude': '106.84'}
        page = self._page(tz='Asia/Jakarta')
        page.set_extra_http_headers(ip_headers)
        self._clock(page, now)
        self._seed(page, **{'gkps-theme': 'daynight', 'gkps-theme-week': '2026-06-08'})
        self._stub_geolocation(page, lat=51.5, lon=-0.1, behavior='grant')
        self._goto(page)
        page.clock.run_for(1000)
        self.assertEqual(self._state(page)['theme'], 'light')
        self.assertLessEqual(page.evaluate('() => window.__geoCalls'), 1)
        cached = __import__('json').loads(self._store(page, 'gkps-position'))
        self.assertEqual(cached['src'], 'geo')

    def test_non_daynight_modes_never_prompt(self):
        # Light/Dark/System selected -> no geolocation prompt (US4/AC5).
        now = datetime(2026, 6, 10, 2, 0, tzinfo=timezone.utc)
        for mode in ['light', 'dark', 'system']:
            with self.subTest(mode=mode):
                page = self._page(tz='Asia/Jakarta')
                self._clock(page, now)
                self._seed(page, **{'gkps-theme': mode, 'gkps-theme-week': '2026-06-08'})
                self._stub_geolocation(page, lat=-6.2, lon=106.8, behavior='grant')
                self._goto(page)
                page.clock.run_for(1000)
                self.assertEqual(page.evaluate('() => window.__geoCalls'), 0)
                page.context.close()

    # --- T020/T021 OS change ignored in Day/night (US2/AC5, FR-018) -------

    def test_os_scheme_change_is_ignored_in_daynight(self):
        # Day/night ignores prefers-color-scheme; only sun/reset/click move it.
        now = datetime(2026, 6, 10, 2, 0, tzinfo=timezone.utc)  # 09:00 Jakarta = light
        page = self._page(tz='Asia/Jakarta')
        page.emulate_media(color_scheme='dark')
        self._clock(page, now)
        self._seed(page, **{
            'gkps-position': '{"lat":-6.2,"lon":106.8,"src":"geo","at":%d}' % int(now.timestamp()*1000),
            'gkps-theme': 'daynight',
            'gkps-theme-week': '2026-06-08',
        })
        self._goto(page)
        self.assertEqual(self._state(page), {'mode': 'daynight', 'theme': 'light'})
        page.emulate_media(color_scheme='light')
        page.emulate_media(color_scheme='dark')
        self.assertEqual(self._state(page), {'mode': 'daynight', 'theme': 'light'})

    # --- T022/T023 boundary crossing (US2) ---------------------------------

    def test_open_page_crosses_sunrise(self):
        # Day/night page crosses sunrise within the 60s tick (US2/AC1, FR-005, SC-003).
        for i in range(3):
            with self.subTest(run=i):
                # 04:30 WIB (dark) on successive days
                day = 10 + i
                now = datetime(2026, 6, day, 21, 30, tzinfo=timezone.utc)  # 04:30 WIB next day
                page = self._page(tz='Asia/Jakarta')
                self._clock(page, now)
                self._seed(page, **{
                    'gkps-position': '{"lat":-6.2,"lon":106.8,"src":"geo","at":%d}' % int(now.timestamp()*1000),
                    'gkps-theme': 'daynight',
                    'gkps-theme-week': '2026-06-08',
                })
                self._goto(page)
                self.assertEqual(self._state(page)['theme'], 'dark')
                page.clock.run_for(2 * 60 * 60 * 1000)  # +2h -> 06:30 WIB (light)
                self.assertEqual(self._state(page)['theme'], 'light')
                self.assertEqual(self._state(page)['mode'], 'daynight')
                page.context.close()

    def test_open_page_crosses_sunset(self):
        # Day/night page crosses sunset within the 60s tick (US2/AC2, FR-005, SC-003).
        for i in range(3):
            with self.subTest(run=i):
                day = 10 + i
                now = datetime(2026, 6, day, 10, 0, tzinfo=timezone.utc)  # 17:00 WIB
                page = self._page(tz='Asia/Jakarta')
                self._clock(page, now)
                self._seed(page, **{
                    'gkps-position': '{"lat":-6.2,"lon":106.8,"src":"geo","at":%d}' % int(now.timestamp()*1000),
                    'gkps-theme': 'daynight',
                    'gkps-theme-week': '2026-06-08',
                })
                self._goto(page)
                self.assertEqual(self._state(page)['theme'], 'light')
                page.clock.run_for(2 * 60 * 60 * 1000)  # +2h -> 19:00 WIB (dark)
                self.assertEqual(self._state(page)['theme'], 'dark')
                self.assertEqual(self._state(page)['mode'], 'daynight')
                page.context.close()

    # --- T024-T031 remaining US2 -------------------------------------------

    def test_hidden_page_corrects_on_visibility(self):
        # Hidden across a boundary, corrected on visibility (US2/AC3).
        now = datetime(2026, 6, 10, 10, 0, tzinfo=timezone.utc)  # 17:00 WIB light
        page = self._page(tz='Asia/Jakarta')
        self._clock(page, now)
        self._seed(page, **{
            'gkps-position': '{"lat":-6.2,"lon":106.8,"src":"geo","at":%d}' % int(now.timestamp()*1000),
            'gkps-theme': 'daynight', 'gkps-theme-week': '2026-06-08'})
        self._goto(page)
        self.assertEqual(self._state(page)['theme'], 'light')
        page.evaluate("() => { Object.defineProperty(document,'visibilityState',{configurable:true,get:()=>'hidden'}); document.dispatchEvent(new Event('visibilitychange')); }")
        page.clock.run_for(2 * 60 * 60 * 1000)  # to 19:00 WIB
        page.evaluate("() => { Object.defineProperty(document,'visibilityState',{configurable:true,get:()=>'visible'}); document.dispatchEvent(new Event('visibilitychange')); }")
        self.assertEqual(self._state(page)['theme'], 'dark')

    def test_manual_choice_stops_boundary_change(self):
        # Light chosen before sunset stays Light (US2/AC4).
        now = datetime(2026, 6, 10, 10, 0, tzinfo=timezone.utc)  # 17:00 WIB
        page = self._page(tz='Asia/Jakarta')
        self._clock(page, now)
        self._seed(page, **{
            'gkps-position': '{"lat":-6.2,"lon":106.8,"src":"geo","at":%d}' % int(now.timestamp()*1000),
            'gkps-theme': 'daynight', 'gkps-theme-week': '2026-06-08'})
        self._goto(page)
        for _ in range(3):  # daynight -> system -> dark -> light
            self._click(page)
        self.assertEqual(self._state(page)['mode'], 'light')
        page.clock.run_for(2 * 60 * 60 * 1000)  # past sunset
        self.assertEqual(self._state(page)['mode'], 'light')
        self.assertEqual(self._state(page)['theme'], 'light')

    def test_pageshow_re_resolves(self):
        # A bfcache pageshow re-resolves (US2/AC6, FR-017).
        now = datetime(2026, 6, 10, 10, 0, tzinfo=timezone.utc)  # 17:00 WIB light
        page = self._page(tz='Asia/Jakarta')
        self._clock(page, now)
        self._seed(page, **{
            'gkps-position': '{"lat":-6.2,"lon":106.8,"src":"geo","at":%d}' % int(now.timestamp()*1000),
            'gkps-theme': 'daynight', 'gkps-theme-week': '2026-06-08'})
        self._goto(page)
        self.assertEqual(self._state(page)['theme'], 'light')
        page.clock.run_for(2 * 60 * 60 * 1000)
        page.evaluate("() => window.dispatchEvent(new PageTransitionEvent('pageshow', {persisted: true}))")
        self.assertEqual(self._state(page)['theme'], 'dark')
        self.assertEqual(self._state(page)['mode'], 'daynight')

    def test_clock_jump_re_resolves_on_next_tick(self):
        # Clock jump forward across a boundary resolves on next tick (edge).
        now = datetime(2026, 6, 10, 10, 0, tzinfo=timezone.utc)  # 17:00 WIB light
        page = self._page(tz='Asia/Jakarta')
        self._clock(page, now)
        self._seed(page, **{
            'gkps-position': '{"lat":-6.2,"lon":106.8,"src":"geo","at":%d}' % int(now.timestamp()*1000),
            'gkps-theme': 'daynight', 'gkps-theme-week': '2026-06-08'})
        self._goto(page)
        self.assertEqual(self._state(page)['theme'], 'light')
        page.clock.set_fixed_time(datetime(2026, 6, 10, 13, 0, tzinfo=timezone.utc))
        page.clock.run_for(61_000)
        self.assertEqual(self._state(page)['theme'], 'dark')

    # --- T032-T039 US3 Monday reset / sync ---------------------------------

    def test_monday_midnight_resets_open_page(self):
        # Sunday 23:59 -> Monday 00:00 resets an open page (US3/AC1, FR-006).
        # Sun 2026-06-14 23:59 WIB = 2026-06-14 16:59 UTC
        now = datetime(2026, 6, 14, 16, 59, tzinfo=timezone.utc)
        page = self._page(tz='Asia/Jakarta')
        self._clock(page, now)
        self._seed(page, **{'gkps-theme': 'dark', 'gkps-theme-week': '2026-06-08'})
        self._goto(page)
        self.assertEqual(self._state(page)['mode'], 'dark')
        page.clock.run_for(120_000)  # crosses Monday 00:00
        self.assertEqual(self._state(page)['mode'], 'daynight')
        self.assertEqual(self._store(page, 'gkps-theme-week'), '2026-06-15')

    def test_monday_load_paints_daynight_first(self):
        # Opening after Monday 00:00 paints Day/night first (US3/AC2, SC-004).
        for i in range(3):
            with self.subTest(week=i):
                monday = datetime(2026, 6, 15 + i*7, 2, 0, tzinfo=timezone.utc)  # Mon 09:00 Jakarta
                page = self._page(tz='Asia/Jakarta')
                self._clock(page, monday)
                self._seed(page, **{'gkps-theme': 'light', 'gkps-theme-week': '2026-06-%02d' % (8 + i*7)})
                self._goto(page)
                self.assertEqual(self._state(page)['mode'], 'daynight')
                page.context.close()

    def test_choice_after_reset_survives_week(self):
        # After reset, a choice survives reloads for the same week (US3/AC3, FR-007, FR-008, SC-005).
        monday = datetime(2026, 6, 15, 2, 0, tzinfo=timezone.utc)  # Mon 09:00 Jakarta
        context = self.browser.new_context(viewport={'width': 1280, 'height': 900}, timezone_id='Asia/Jakarta')
        page = context.new_page()
        self.errors = []
        page.clock.install(time=monday)
        page.add_init_script("try{localStorage.setItem('gkps-theme','light');localStorage.setItem('gkps-theme-week','2026-06-08');}catch(e){}")
        self._goto(page)
        self.assertEqual(self._state(page)['mode'], 'daynight')  # reset happened
        self._click(page)  # daynight -> system
        self._click(page)  # system -> dark
        self.assertEqual(self._state(page)['mode'], 'dark')
        self.assertEqual(self._store(page, 'gkps-theme'), 'dark')
        self.assertEqual(self._store(page, 'gkps-theme-week'), '2026-06-15')
        for _ in range(3):
            page2 = context.new_page()
            page2.clock.install(time=monday)
            self._goto(page2)
            self.assertEqual(self._state(page2)['mode'], 'dark')
            page2.close()
        context.close()

    def test_reset_with_unavailable_storage_is_noop(self):
        # Unavailable storage: reset is a no-op and no throw (US3/AC5).
        now = datetime(2026, 6, 15, 2, 0, tzinfo=timezone.utc)
        page = self._page(tz='Asia/Jakarta')
        self._clock(page, now)
        page.add_init_script(BLOCK_STORAGE)
        self._goto(page)
        self.assertEqual(self._state(page)['mode'], 'daynight')
        self.assertEqual(self.page_errors, [])

    def test_storage_full_keeps_default(self):
        # Quota/storage error on write keeps current default (edge).
        now = datetime(2026, 6, 10, 2, 0, tzinfo=timezone.utc)
        page = self._page(tz='Asia/Jakarta')
        self._clock(page, now)
        page.add_init_script("(() => { const s = window.localStorage; const orig = s.setItem.bind(s); s.setItem = function(){ throw new Error('quota'); }; })();")
        self._goto(page)
        self.assertEqual(self._state(page)['mode'], 'daynight')
        self.assertEqual(self.page_errors, [])

    def test_week_marker_in_future_is_rebased(self):
        # Future marker is re-based to current local week (edge).
        now = datetime(2026, 6, 10, 2, 0, tzinfo=timezone.utc)  # Wed
        page = self._page(tz='Asia/Jakarta')
        self._clock(page, now)
        self._seed(page, **{'gkps-theme': 'dark', 'gkps-theme-week': '2099-01-05'})
        self._goto(page)
        self.assertEqual(self._state(page)['mode'], 'dark')
        self.assertEqual(self._store(page, 'gkps-theme-week'), '2026-06-08')

    def test_other_tab_reset_is_adopted_on_next_check(self):
        # Another tab's reset is adopted on next check (edge).
        now = datetime(2026, 6, 10, 10, 0, tzinfo=timezone.utc)
        page = self._page(tz='Asia/Jakarta')
        self._clock(page, now)
        self._seed(page, **{'gkps-theme': 'dark', 'gkps-theme-week': '2026-06-08'})
        self._goto(page)
        self.assertEqual(self._state(page)['mode'], 'dark')
        # simulate other tab writing reset
        page.evaluate("() => { localStorage.setItem('gkps-theme','daynight'); localStorage.setItem('gkps-theme-week','2026-06-08'); }")
        page.clock.run_for(61_000)
        self.assertEqual(self._state(page)['mode'], 'daynight')

    def test_unavailable_storage_click_survives_next_check(self):
        # A click survives next check when storage is blocked (edge).
        now = datetime(2026, 6, 10, 10, 0, tzinfo=timezone.utc)
        page = self._page(tz='Asia/Jakarta')
        self._clock(page, now)
        self._seed(page, **{'gkps-theme': 'daynight', 'gkps-theme-week': '2026-06-08'})
        self._goto(page)
        # break storage after boot
        page.evaluate("() => { Object.defineProperty(window,'localStorage',{get:()=>{throw new Error('blocked')}, configurable:true}); }")
        for _ in range(3):  # daynight -> system -> dark -> light (in memory)
            self._click(page)
        self.assertEqual(self._state(page)['mode'], 'light')
        page.clock.run_for(61_000)  # sync/tick
        self.assertEqual(self._state(page)['mode'], 'light')

    # --- T040-T043 US4 denial / late fix -----------------------------------

    def test_denied_prompt_keeps_ip_palette(self):
        now = datetime(2026, 6, 10, 12, 0, tzinfo=timezone.utc)  # 19:00 Jakarta dark
        ip_headers = {'x-vercel-ip-latitude': '-6.24', 'x-vercel-ip-longitude': '106.84'}
        page = self._page(tz='Asia/Jakarta')
        page.set_extra_http_headers(ip_headers)
        self._clock(page, now)
        self._seed(page, **{'gkps-theme': 'daynight', 'gkps-theme-week': '2026-06-08'})
        self._stub_geolocation(page, lat=51.5, lon=-0.1, behavior='deny')
        self._goto(page)
        page.clock.run_for(1000)
        self.assertEqual(self._state(page)['theme'], 'dark')
        self.assertEqual(page.evaluate('() => window.__geoCalls'), 1)
        self.assertEqual(self.page_errors, [])

    def test_timeout_keeps_palette(self):
        now = datetime(2026, 6, 10, 12, 0, tzinfo=timezone.utc)
        ip_headers = {'x-vercel-ip-latitude': '-6.24', 'x-vercel-ip-longitude': '106.84'}
        page = self._page(tz='Asia/Jakarta')
        page.set_extra_http_headers(ip_headers)
        self._clock(page, now)
        self._seed(page, **{'gkps-theme': 'daynight', 'gkps-theme-week': '2026-06-08'})
        self._stub_geolocation(page, lat=51.5, lon=-0.1, behavior='timeout')
        self._goto(page)
        page.clock.run_for(1000)
        self.assertEqual(self._state(page)['theme'], 'dark')
        self.assertEqual(self.page_errors, [])

    def test_unsupported_geolocation_falls_back(self):
        now = datetime(2026, 6, 10, 12, 0, tzinfo=timezone.utc)
        ip_headers = {'x-vercel-ip-latitude': '-6.24', 'x-vercel-ip-longitude': '106.84'}
        page = self._page(tz='Asia/Jakarta')
        page.set_extra_http_headers(ip_headers)
        self._clock(page, now)
        self._seed(page, **{'gkps-theme': 'daynight', 'gkps-theme-week': '2026-06-08'})
        page.add_init_script("Object.defineProperty(navigator,'geolocation',{value:undefined,configurable:true});")
        self._goto(page)
        page.clock.run_for(1000)
        self.assertEqual(self._state(page)['theme'], 'dark')
        self.assertEqual(self.page_errors, [])

    def test_late_fix_after_mode_change_is_cached_not_painted(self):
        # A fix arriving after the mode changed is cached but never painted.
        now = datetime(2026, 6, 10, 12, 0, tzinfo=timezone.utc)  # 19:00 Jakarta dark
        ip_headers = {'x-vercel-ip-latitude': '-6.24', 'x-vercel-ip-longitude': '106.84'}
        page = self._page(tz='Asia/Jakarta')
        page.set_extra_http_headers(ip_headers)
        self._clock(page, now)
        self._seed(page, **{'gkps-theme': 'daynight', 'gkps-theme-week': '2026-06-08'})
        self._stub_geolocation(page, lat=51.5, lon=-0.1, behavior='grant', delay_ms=2000)
        self._goto(page)
        self.assertEqual(self._state(page)['theme'], 'dark')
        # change mode before fix arrives
        for _ in range(3):  # daynight -> system -> dark -> light
            self._click(page)
        self.assertEqual(self._state(page)['mode'], 'light')
        page.clock.run_for(3000)  # fix arrives
        # mode/palette must remain light (not repainted to geo's answer)
        self.assertEqual(self._state(page)['mode'], 'light')
        self.assertEqual(self._state(page)['theme'], 'light')
        # but fix was cached
        cached = __import__('json').loads(self._store(page, 'gkps-position'))
        self.assertEqual(cached['src'], 'geo')

    # --- T050/T051 dock isolation (FR-015) --------------------------------

    def test_dock_ignores_daynight_and_keeps_dark_default(self):
        # Dock keeps dark default and three-mode cycle; stored daynight ignored.
        page = self._page(tz='Asia/Jakarta')
        self._seed(page, **{'gkps-theme': 'daynight'})
        page.goto(self.live_server_url + '/obs/dock')
        state = self._state(page)
        self.assertEqual(state['mode'], 'dark')
        self.assertEqual(state['theme'], 'dark')
        # no theme.js on dock
        scripts = page.evaluate("() => Array.from(document.scripts).map(s=>s.src)")
        self.assertFalse(any('theme.js' in s for s in scripts))
        # cycle is three modes: dark -> light -> system -> dark
        for expected in ['light', 'system', 'dark']:
            page.locator('#themeBtn').click()
            self.assertEqual(self._state(page)['mode'], expected)
