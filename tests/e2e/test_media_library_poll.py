"""Browser acceptance: an unchanged status poll must not redraw the file list (spec 283).

The handoff polls the companion every 2 seconds and dispatches media:status
each time; the library must not rebuild its rows when nothing changed.
"""
import json
import unittest

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import override_settings, tag
from django.urls import reverse

try:
    from playwright.sync_api import expect
    from tests.e2e.browser import sync_playwright
    HAS_PLAYWRIGHT = True
except ImportError:
    HAS_PLAYWRIGHT = False

SAMPLE = {'sha256': 'a' * 64, 'name': 'notes.pdf', 'family': 'pdf', 'size': 2048,
          'uploaded_at': '2026-10-17T12:00:00+00:00', 'unused_since': None, 'delete_at': None}


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class MediaLibraryPollE2ETests(StaticLiveServerTestCase):
    def setUp(self):
        self.playwright = sync_playwright().start()
        try:
            self.browser = self.playwright.chromium.launch()
        except Exception as error:
            self.playwright.stop()
            raise unittest.SkipTest(f'playwright browser unavailable: {error}')

    def tearDown(self):
        self.browser.close()
        self.playwright.stop()

    def page(self):
        page = self.browser.new_page(viewport={'width': 1440, 'height': 900})

        def companion(route):
            url = route.request.url
            if url.endswith('/status'):
                payload = {'connection': 'connected', 'file_count': 1, 'total_size': 2048,
                           'retention': '30', 'write_token': 'test-token'}
            elif url.endswith('/files') or url.endswith('/references'):
                payload = {'files': [SAMPLE]}
            else:
                payload = {'error': 'Not found'}
            route.fulfill(status=200, content_type='application/json', body=json.dumps(payload),
                          headers={'Access-Control-Allow-Origin': self.live_server_url})

        page.route('http://127.0.0.1:63174/**', companion)
        page.route('**/media-library/cloud/status/**', lambda route: route.fulfill(
            status=200, content_type='application/json', body=json.dumps({'online': {}})))
        page.goto(self.live_server_url + reverse('web-media-library'))
        page.wait_for_function(
            "document.getElementById('mediaResultCount').textContent.includes('files shown')",
            timeout=15000)
        return page

    def test_an_unchanged_status_poll_does_not_redraw_the_rows(self):
        page = self.page()
        page.evaluate("() => { window.__row = document.querySelector("
                      "'#mediaFileList .media-library__file'); window.__row.focus(); }")
        for _ in range(2):
            page.evaluate(
                "() => document.dispatchEvent(new CustomEvent('media:status',"
                " {detail: {online: {}, transfers: []}}))")
            page.wait_for_timeout(200)
        same_node = page.evaluate(
            "() => window.__row === document.querySelector('#mediaFileList .media-library__file')")
        self.assertTrue(same_node, 'an unchanged poll replaced the row DOM nodes (list blink)')
        self.assertTrue(page.evaluate("() => document.activeElement === window.__row"),
                        'an unchanged poll took the keyboard focus off the row')
        page.context.close()

    def test_a_changed_status_still_redraws_the_rows(self):
        page = self.page()
        page.evaluate(
            """() => {
              const detail = {online: {}, transfers: []};
              detail.online['a'.repeat(64)] = new Date(Date.now() + 3 * 86400000).toISOString();
              document.dispatchEvent(new CustomEvent('media:status', {detail}));
            }""")
        expect(page.locator('.media-library__cloud-available')).to_be_visible(timeout=5000)
        page.context.close()
