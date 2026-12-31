"""Spec 323 FR-013/FR-015/FR-016 — the stale-screen sweep across the surfaces that
share the dock's display state: the overlay and the media source paint through the
shared decision, a reading-shell save broadcasts `update` at once, and a corrected
screen is written back to the browser-local state.
"""

import json
import unittest
from datetime import date

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import override_settings, tag

from multimedia.tatib import models as tatib

try:
    from tests.e2e.browser import sync_playwright

    HAS_PLAYWRIGHT = True
except ImportError:  # pragma: no cover - depends on environment
    HAS_PLAYWRIGHT = False

CORS = {
    'Access-Control-Allow-Origin': '*',
    'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
    'Access-Control-Allow-Headers': 'Content-Type, X-GKPS-Media-Token',
}


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class StaleScreenSweepE2ETests(StaticLiveServerTestCase):
    def setUp(self):
        super().setUp()
        self.service = tatib.TataIbadah.objects.create(
            name='Ibadah Layanan', date=date(2027, 1, 10), is_active=True)
        self.doa = tatib.ServiceEntry.objects.create(
            tatib=self.service, kind=tatib.ServiceEntryKind.TEXT, order_number=1,
            title='Doa', text='one\ntwo\nthree\nfour\nfive\nsix')
        self.m1 = tatib.MediaIdentity.objects.create(
            sha256='a' * 64, byte_count=1000, family='image', display_filename='satu.png')
        self.m2 = tatib.MediaIdentity.objects.create(
            sha256='b' * 64, byte_count=1000, family='image', display_filename='dua.png')
        self.e_m1 = tatib.ServiceEntry.objects.create(
            tatib=self.service, kind=tatib.ServiceEntryKind.MEDIA, order_number=2,
            media=self.m1, media_filename='satu.png')
        self.e_m2 = tatib.ServiceEntry.objects.create(
            tatib=self.service, kind=tatib.ServiceEntryKind.MEDIA, order_number=3,
            media=self.m2, media_filename='dua.png')
        self._playwright = sync_playwright().start()
        try:
            self.browser = self._playwright.chromium.launch()
        except Exception as error:  # pragma: no cover
            self._playwright.stop()
            raise unittest.SkipTest(f'playwright browser unavailable: {error}')

    def tearDown(self):
        self.browser.close()
        self._playwright.stop()
        super().tearDown()

    # ---------- helpers -------------------------------------------------------

    def _companion_route(self, route):
        req = route.request

        def reply(payload, status):
            return route.fulfill(status=status, content_type='application/json',
                                 headers=CORS, body=json.dumps(payload))
        if req.method == 'OPTIONS':
            return route.fulfill(status=204, headers=CORS)
        if req.url.endswith('/v1/status'):
            return reply({'write_token': 't'}, 200)
        return reply({'error': 'none'}, 404)

    def _context(self):
        context = self.browser.new_context(viewport={'width': 1440, 'height': 900})
        context.route('http://127.0.0.1:63174/**', self._companion_route)
        context.route('**/media-library/cloud/manifest/', lambda route: route.fulfill(
            status=200, content_type='application/json', body=json.dumps({'files': []})))
        return context

    def _dock(self, context):
        page = context.new_page()
        page.goto(self.live_server_url + '/obs/dock', wait_until='domcontentloaded')
        page.wait_for_selector('.servicerow', state='attached')
        page.locator('.servicerow[data-name="Ibadah Layanan"]').first.click()
        page.wait_for_selector('.entryrow')
        return page

    def _hook(self, page):
        page.evaluate("""() => {
          if (window.__fetchHooked) return;
          window.__fetchHooked = true; window.__projectorFetches = 0;
          const real = window.fetch;
          window.fetch = function (url, opts) {
            if (String(url).indexOf('/projector?service=') === 0) window.__projectorFetches += 1;
            return real.apply(this, arguments);
          };
        }""")

    def _update(self, page):
        page.evaluate("""() => { const c = new BroadcastChannel('gkps-service-display');
            c.postMessage({type: 'update'}); c.close(); }""")

    def _wait_fetches(self, page, count):
        page.wait_for_function('window.__projectorFetches >= %d' % count, timeout=8000)

    def _expand(self, page, index):
        page.locator(f'.entryli[data-index="{index}"] .entryrow').click()
        page.wait_for_function("""(index) => {
          const inner = document.querySelector('.entryli[data-index="' + index + '"] .entryinner');
          return inner && inner.classList.contains('is-open');
        }""", arg=index)

    def _state(self, page):
        return page.evaluate(
            "() => JSON.parse(localStorage.getItem('gkps-display') || 'null')")

    def _merge_doa(self):
        self.doa.screen_breaks = [4]
        self.doa.save()

    def _shrink_doa_single_screen(self):
        self.doa.default_screen_mode = tatib.TextScreenMode.SINGLE_SCREEN
        self.doa.screen_breaks = None
        self.doa.save()

    # ---------- FR-013: the overlay paints by the decision -------------------------

    def test_overlay_paints_by_the_decision_after_a_count_change(self):
        context = self._context()
        dock = self._dock(context)
        self._expand(dock, 0)
        dock.locator('.entryli[data-index="0"] .screenerow').nth(1).click()   # screen 1: three, four
        dock.wait_for_function(
            "() => { const s = JSON.parse(localStorage.getItem('gkps-display') || 'null');"
            " return s && s.service === %d && s.screen === 1 && s.on === true; }" % self.service.pk)
        overlay = context.new_page()
        overlay.goto(self.live_server_url + '/obs/source/overlay', wait_until='domcontentloaded')
        overlay.wait_for_function(
            "() => document.body.innerText.indexOf('three') !== -1", timeout=8000)
        self._hook(dock)
        self._merge_doa()                     # raw index 1 now names 'five six'; the merged
        self._update(dock)                    # screen 0 holds what was on air ('three','four')
        self._wait_fetches(dock, 1)
        overlay.wait_for_function(
            "() => document.body.innerText.indexOf('three') !== -1"
            " && document.body.innerText.indexOf('five') === -1", timeout=8000)
        self.assertNotIn('five', overlay.evaluate("() => document.body.innerText"))
        context.close()

    # ---------- FR-013: the media source resolves its held entry by identity -------

    def test_media_source_resolves_the_held_entry_by_identity(self):
        context = self._context()
        dock = self._dock(context)
        self._expand(dock, 1)                 # M1: screens 4 (content), 5 (rest)
        dock.locator('.entryli[data-index="1"] .screenerow').first.click()
        dock.wait_for_function(
            "() => { const s = JSON.parse(localStorage.getItem('gkps-display') || 'null');"
            " return s && s.service === %d && s.screen === 4 && s.on === true; }" % self.service.pk)
        media = context.new_page()
        media.goto(self.live_server_url + '/obs/source/media', wait_until='domcontentloaded')
        media.wait_for_function(
            "() => { const i = JSON.parse(localStorage.getItem('gkps-media-info') || 'null');"
            " return !!(i && i.sha256 === '%s'); }" % ('a' * 64), timeout=8000)
        self._hook(dock)
        self._shrink_doa_single_screen()      # Doa 4 -> 2 screens: raw index 4 now names M2's
        self._update(dock)                    # content screen; the decision keeps M1's screen
        self._wait_fetches(dock, 1)
        dock.wait_for_timeout(600)
        info = media.evaluate("() => JSON.parse(localStorage.getItem('gkps-media-info') || 'null')")
        self.assertEqual(info.get('sha256'), 'a' * 64,
                         'the media source switched to the screen the raw index names')
        self.assertEqual(info.get('entry_key'), 'entry-%d' % self.e_m1.pk)
        context.close()

    # ---------- FR-015: a reading-shell save broadcasts update at once -------------

    def test_reading_save_broadcasts_update(self):
        context = self._context()
        dock = self._dock(context)
        self._expand(dock, 0)
        dock.locator('.entryli[data-index="0"] .screenerow').first.click()
        dock.wait_for_function(
            "() => { const s = JSON.parse(localStorage.getItem('gkps-display') || 'null');"
            " return s && s.service === %d && s.on === true; }" % self.service.pk)
        dock.evaluate("""() => {
          window.__updates = 0;
          window.__updChannel = new BroadcastChannel('gkps-service-display');
          window.__updChannel.addEventListener('message', function (e) {
            if (e.data && e.data.type === 'update') window.__updates += 1;
          });
        }""")
        reading = context.new_page()
        reading.goto(self.live_server_url + '/tatib/%d/' % self.service.pk,
                     wait_until='domcontentloaded')
        reading.locator('[data-entry-pk] [data-preview-open]').first.click()
        reading.wait_for_selector('#previewModal[open]')
        reading.locator('#previewModal [data-break-after="2"]').click()
        dock.wait_for_function('window.__updates >= 1', timeout=10000)
        context.close()

    # ---------- FR-016: a corrected screen is written back ------------------------

    def test_projector_corrected_screen_is_written_back(self):
        context = self._context()
        dock = self._dock(context)
        self._expand(dock, 0)
        dock.locator('.entryli[data-index="0"] .screenerow').nth(1).click()   # screen 1
        dock.wait_for_function(
            "() => { const s = JSON.parse(localStorage.getItem('gkps-display') || 'null');"
            " return s && s.service === %d && s.screen === 1; }" % self.service.pk)
        projector = context.new_page()
        projector.goto(self.live_server_url + '/projector', wait_until='domcontentloaded')
        projector.wait_for_function(
            "() => document.querySelectorAll('#projectorScreens .screen[data-screen]').length === 8")
        self._hook(dock)
        self._merge_doa()
        self._update(dock)
        self._wait_fetches(dock, 1)
        dock.wait_for_function(
            "() => { const s = JSON.parse(localStorage.getItem('gkps-display') || 'null');"
            " return s && s.screen === 0; }", timeout=8000)
        self.assertEqual(self._state(dock)['screen'], 0)
        context.close()
