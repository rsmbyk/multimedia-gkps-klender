"""Browser acceptance for the sidebar delete confirmation lock (spec 291)."""

import unittest
from datetime import date

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import override_settings, tag
from django.urls import reverse

from multimedia.tatib import models as tatib

try:
    from playwright.sync_api import expect, sync_playwright
    HAS_PLAYWRIGHT = True
except ImportError:  # pragma: no cover - depends on environment
    HAS_PLAYWRIGHT = False


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class SidebarDeleteLockTests(StaticLiveServerTestCase):
    def setUp(self):
        super().setUp()
        self.service = tatib.TataIbadah.objects.create(
            name='Ibadah Minggu', date=date(2026, 11, 1), is_active=True)
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch()

    def tearDown(self):
        self.browser.close()
        self.playwright.stop()
        super().tearDown()

    def open_confirm(self, page):
        page.goto(self.live_server_url + reverse('web-index'))
        page.locator('[data-panel="tatib"]').click()
        row = page.locator(f'a.book[href="/tatib/{self.service.pk}/"]')
        row.hover()
        opener = page.locator(
            f'button[data-editor-delete="tatib"][data-editor-id="{self.service.pk}"]')
        opener.click()
        expect(page.locator('#editorModal [data-editor-delete-form]')).to_be_visible()
        return opener

    def test_opening_disables_the_row_button(self):
        page = self.browser.new_page(viewport={'width': 1440, 'height': 900})
        opener = self.open_confirm(page)
        expect(opener).to_be_disabled()
        page.close()

    def test_every_close_route_hands_the_button_back(self):
        page = self.browser.new_page(viewport={'width': 1440, 'height': 900})
        for route in ('cancel', 'scrim', 'escape'):
            opener = self.open_confirm(page)
            expect(opener).to_be_disabled()
            if route == 'cancel':
                page.locator('#editorContent [data-editor-close]').click()
            elif route == 'scrim':
                page.mouse.click(20, 20)
            else:
                page.keyboard.press('Escape')
            page.wait_for_timeout(250)
            expect(page.locator('#editorModal')).to_be_hidden()
            expect(opener).to_be_enabled()
        page.close()

    def test_failed_delete_accept_stays_disabled(self):
        page = self.browser.new_page(viewport={'width': 1440, 'height': 900})
        opener = self.open_confirm(page)
        page.route('**/*', lambda route: (
            route.abort() if '/editor/' in route.request.url and route.request.method == 'POST'
            else route.continue_()))
        accept = page.locator('#editorContent [data-editor-delete-form] button[type="submit"]')
        accept.click()
        page.wait_for_timeout(250)
        expect(accept).to_be_disabled()
        expect(opener).to_be_disabled()
        page.locator('#editorContent [data-editor-close]').click()
        page.wait_for_timeout(250)
        opener = self.open_confirm(page)
        expect(page.locator('#editorContent [data-editor-delete-form] button[type="submit"]')).to_be_enabled()
        expect(opener).to_be_disabled()
        page.close()
