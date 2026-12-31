"""Spec 324 US3: when the in-place update cannot be fetched, today's invalidation applies meanwhile."""
import re
import unittest

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import override_settings, tag

try:
    from tests.e2e.browser import sync_playwright
    HAS_PLAYWRIGHT = True
except ImportError:  # pragma: no cover
    HAS_PLAYWRIGHT = False

from tests.e2e.test_freshness_in_place import FreshnessFixtures, PAGE_GATE, STATE

IDLE_TEXT = 'This page was edited elsewhere.'


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class FreshnessFallbackE2ETests(FreshnessFixtures, StaticLiveServerTestCase):
    def setUp(self):
        super().setUp()
        self.make_fixtures()
        self.playwright = sync_playwright().start()
        try:
            self.browser = self.playwright.chromium.launch()
        except Exception as error:  # pragma: no cover
            self.playwright.stop()
            raise unittest.SkipTest(f'playwright browser unavailable: {error}')

    def tearDown(self):
        if getattr(self, 'browser', None):
            self.browser.close()
        if getattr(self, 'playwright', None):
            self.playwright.stop()
        super().tearDown()

    def _open(self, url):
        page = self.browser.new_page(viewport={'width': 1440, 'height': 900}, device_scale_factor=1)
        page.add_init_script(PAGE_GATE)
        page.goto(url)
        page.wait_for_selector('#read', state='attached')
        return page

    def _state(self, page):
        return page.evaluate(STATE)

    def _wait_version(self, page, version, timeout=5000):
        page.wait_for_function(
            "v => { const r = document.getElementById('read');"
            " return !!r && Number(r.dataset.pageVersion) === v; }", arg=int(version), timeout=timeout)

    def _page_pattern(self):
        return re.compile(r'/tatib/%d/(\?.*)?$' % self.service.pk)

    def test_failed_fetch_applies_invalidation_then_retry_clears(self):
        page = self._open(self._service_url())
        page.evaluate("window.__sameDocument = document")
        failing = {'on': True}

        def pages(route):
            if failing['on']:
                route.fulfill(status=500, body='down')
            else:
                route.continue_()

        page.route(self._page_pattern(), pages)
        page.eval_on_selector('[data-entry-edit]', 'el => el.click()')
        page.wait_for_selector('#editorModal[open]')
        self._edit_service(name='Ibadah Pulih')
        page.wait_for_function(
            "() => document.documentElement.dataset.pageStale === 'true'", timeout=5000)
        stale = self._state(page)
        self.assertFalse(stale['badgeHidden'])
        self.assertEqual(stale['badgeText'].strip(), IDLE_TEXT)
        self.assertGreater(stale['disabled'], 0)
        self.assertFalse(stale['modalOpen'])           # today's invalidation closes dialogs
        self.assertEqual(stale['version'], str(self.service_version))

        failing['on'] = False
        self._wait_version(page, self.service_version + 1)
        page.wait_for_function("() => document.getElementById('freshnessBadge').hidden", timeout=5000)
        clean = self._state(page)
        self.assertEqual(clean['stale'], '')
        self.assertEqual(clean['disabled'], 0)
        self.assertTrue(clean['sameDocument'])
        self.assertIn('Ibadah Pulih', page.locator('#readName').inner_text())
        page.close()

    def test_404_is_treated_as_a_failed_update(self):
        page = self._open(self._service_url())
        page.route(self._page_pattern(), lambda route: route.fulfill(status=404, body='gone'))
        self._edit_service(name='Ibadah Hilang')
        page.wait_for_function(
            "() => document.documentElement.dataset.pageStale === 'true'", timeout=5000)
        stale = self._state(page)
        self.assertFalse(stale['badgeHidden'])
        self.assertGreater(stale['disabled'], 0)
        page.unroute(self._page_pattern())
        page.evaluate("window.__sameDocument = document")
        page.eval_on_selector('#freshnessBadge [data-freshness-reload]', 'el => el.click()')
        self._wait_version(page, self.service_version + 1)
        page.wait_for_function("() => document.getElementById('freshnessBadge').hidden", timeout=5000)
        clean = self._state(page)
        self.assertEqual(clean['stale'], '')
        self.assertTrue(clean['sameDocument'])
        page.close()

    def test_reload_button_clears_the_invalidation(self):
        page = self._open(self._service_url())
        page.route(self._page_pattern(), lambda route: route.fulfill(status=503, body='busy'))
        self._edit_service(name='Ibadah Reload')
        page.wait_for_function(
            "() => document.documentElement.dataset.pageStale === 'true'", timeout=5000)
        page.unroute(self._page_pattern())
        page.evaluate("window.__sameDocument = document")
        page.eval_on_selector('#freshnessBadge [data-freshness-reload]', 'el => el.click()')
        self._wait_version(page, self.service_version + 1)
        page.wait_for_function("() => document.getElementById('freshnessBadge').hidden", timeout=5000)
        clean = self._state(page)
        self.assertEqual(clean['stale'], '')
        self.assertEqual(clean['disabled'], 0)
        self.assertTrue(clean['sameDocument'])
        page.close()

    def test_reload_during_an_update_applies_once(self):
        page = self._open(self._service_url())
        page.evaluate("window.__holdPageFetch = true")
        self._edit_service(name='Ibadah Sekali')
        page.wait_for_function("() => window.__pageFetchPending === true", timeout=5000)
        before = self._state(page)['pageFetches']
        page.eval_on_selector('#freshnessBadge [data-freshness-reload]', 'el => el.click()')
        page.wait_for_timeout(250)
        self.assertEqual(self._state(page)['pageFetches'], before)   # Reload ignored while updating
        page.evaluate("window.__releasePageFetch && window.__releasePageFetch()")
        self._wait_version(page, self.service_version + 1)
        page.wait_for_function("() => document.getElementById('freshnessBadge').hidden", timeout=5000)
        self.assertEqual(self._state(page)['pageFetches'], before)
        page.close()

    def test_malformed_poll_never_falls_back(self):
        page = self._open(self._service_url())
        page.route('**/freshness/page/?kind=service**',
                   lambda route: route.fulfill(status=200, content_type='application/json',
                                               body='{"version": null}'))
        page.wait_for_timeout(450)
        state = self._state(page)
        self.assertEqual(state['stale'], '')
        self.assertTrue(state['badgeHidden'])
        self.assertEqual(state['version'], str(self.service_version))
        page.unroute('**/freshness/page/?kind=service**')
        page.close()
