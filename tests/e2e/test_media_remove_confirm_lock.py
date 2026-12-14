"""Browser acceptance for the Media Library remove confirmation lock (spec 291)."""

import json
import unittest

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import override_settings, tag
from django.urls import reverse

try:
    from playwright.sync_api import expect, sync_playwright
    HAS_PLAYWRIGHT = True
except ImportError:  # pragma: no cover - depends on environment
    HAS_PLAYWRIGHT = False


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class MediaRemoveLockTests(StaticLiveServerTestCase):
    def setUp(self):
        super().setUp()
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch()

    def tearDown(self):
        self.browser.close()
        self.playwright.stop()
        super().tearDown()

    def connected_page(self):
        page = self.browser.new_page(viewport={'width': 1440, 'height': 900})
        sample = {'sha256': 'a' * 64, 'name': 'notes.pdf', 'family': 'pdf', 'size': 2048,
                  'uploaded_at': '2026-10-17T12:00:00+00:00', 'unused_since': None, 'delete_at': None}

        def companion(route):
            url = route.request.url
            if url.endswith('/status'):
                payload = {'connection': 'connected', 'file_count': 1, 'total_size': 2048,
                           'retention': '30', 'write_token': 'test-token'}
            else:
                payload = {'files': [sample]}
            route.fulfill(status=200, content_type='application/json', body=json.dumps(payload),
                          headers={'Access-Control-Allow-Origin': self.live_server_url})

        page.route('http://127.0.0.1:63174/**', companion)
        page.goto(self.live_server_url + reverse('web-media-library'))
        page.locator('.media-library__file').first.hover()
        return page

    def open_confirm(self, page):
        page.locator('.media-library__file').first.hover()
        page.locator('.media-library__remove').first.click()
        expect(page.locator('#mediaRemoveDialog')).to_be_visible()
        return page.locator('.media-library__file .media-library__remove').first

    def test_opening_disables_the_row_button(self):
        page = self.connected_page()
        opener = self.open_confirm(page)
        expect(opener).to_be_disabled()
        page.close()

    def test_every_close_route_hands_the_button_back(self):
        page = self.connected_page()
        for route in ('cancel', 'scrim', 'escape'):
            opener = self.open_confirm(page)
            expect(opener).to_be_disabled()
            if route == 'cancel':
                page.locator('#mediaRemoveDialog [data-media-close]').click()
            elif route == 'scrim':
                box = page.locator('#mediaRemoveDialog').bounding_box()
                page.mouse.click(box['x'] + 5, box['y'] + 5)
            else:
                page.keyboard.press('Escape')
            page.wait_for_timeout(250)
            expect(page.locator('#mediaRemoveDialog')).to_be_hidden()
            expect(opener).to_be_enabled()
        page.close()

    def test_failed_remove_accept_stays_disabled_until_reopen(self):
        page = self.connected_page()
        opener = self.open_confirm(page)

        def fail_delete(route):
            if route.request.method == 'DELETE':
                route.abort()
            else:
                route.fulfill(status=200, content_type='application/json',
                              body=json.dumps({'files': [{'sha256': 'a' * 64,
                                'name': 'notes.pdf', 'family': 'pdf', 'size': 2048,
                                'uploaded_at': '2026-10-17T12:00:00+00:00'}]}),
                              headers={'Access-Control-Allow-Origin': self.live_server_url})
        page.route('http://127.0.0.1:63174/**', fail_delete)
        accept = page.locator('#mediaConfirmRemove')
        accept.click()
        page.wait_for_timeout(300)
        expect(accept).to_be_disabled()
        expect(opener).to_be_disabled()
        page.locator('#mediaRemoveDialog [data-media-close]').click()
        page.wait_for_timeout(250)
        self.open_confirm(page)
        expect(page.locator('#mediaConfirmRemove')).to_be_enabled()
        page.close()
