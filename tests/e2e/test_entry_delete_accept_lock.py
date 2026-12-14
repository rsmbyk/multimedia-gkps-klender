"""Browser acceptance for the entry delete accept lock (spec 291)."""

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
class EntryDeleteAcceptLockTests(StaticLiveServerTestCase):
    def setUp(self):
        super().setUp()
        self.service = tatib.TataIbadah.objects.create(
            name='Keyboard service', date=date(2026, 12, 6), is_active=True)
        for order, title in enumerate(('Opening', 'Survivor'), 1):
            tatib.ServiceEntry.objects.create(
                tatib=self.service, order_number=order,
                kind=tatib.ServiceEntryKind.TEXT, title=title, text=title)
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch()

    def tearDown(self):
        self.browser.close()
        self.playwright.stop()
        super().tearDown()

    def open_confirm(self, page):
        page.goto(self.live_server_url + reverse('web-tatib-service', args=[self.service.pk]))
        page.locator('.tatib__item').first.hover()
        page.locator('[data-entry-delete]').first.click()
        expect(page.locator('#editorModal [data-confirm-delete]')).to_be_visible()
        return page.locator('#editorModal [data-confirm-delete]')

    def test_failed_delete_accept_stays_disabled(self):
        page = self.browser.new_page(viewport={'width': 1440, 'height': 900})
        accept = self.open_confirm(page)
        page.route('**/*', lambda route: (
            route.abort() if '/editor/entry/' in route.request.url and route.request.method == 'POST'
            else route.continue_()))
        accept.click()
        page.wait_for_timeout(300)
        expect(accept).to_be_disabled()
        expect(page.locator('#editorModal [data-confirm-delete]')).to_be_visible()
        page.close()

    def test_reopen_enables_the_accept(self):
        page = self.browser.new_page(viewport={'width': 1440, 'height': 900})
        accept = self.open_confirm(page)
        page.route('**/*', lambda route: (
            route.abort() if '/editor/entry/' in route.request.url and route.request.method == 'POST'
            else route.continue_()))
        accept.click()
        page.wait_for_timeout(300)
        expect(accept).to_be_disabled()
        page.locator('#editorModal [data-editor-close]').click()
        page.wait_for_timeout(250)
        expect(self.open_confirm(page)).to_be_enabled()
        page.close()
