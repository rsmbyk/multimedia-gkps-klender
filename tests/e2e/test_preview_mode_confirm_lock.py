"""Browser acceptance for the preview mode-switch confirmation lock (spec 291)."""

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
class PreviewModeLockTests(StaticLiveServerTestCase):
    def setUp(self):
        super().setUp()
        self.service = tatib.TataIbadah.objects.create(
            name='Preview mode review', date=date(2026, 10, 13), is_active=True)
        tatib.ServiceEntry.objects.create(
            tatib=self.service, order_number=1, kind=tatib.ServiceEntryKind.TEXT,
            default_screen_mode='multi_line', title='Prayer',
            text='one\ntwo\n\nthree\nfour\nfive\nsix')
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch()

    def tearDown(self):
        self.browser.close()
        self.playwright.stop()
        super().tearDown()

    def open_confirm(self, page):
        page.goto(self.live_server_url + reverse('web-tatib-service', args=[self.service.pk]))
        page.locator('[data-entry-pk] [data-preview-open]').click()
        modal = page.locator('#previewModal')
        expect(modal).to_be_visible()
        break_button = modal.locator('[data-break-after="1"]')
        break_button.focus()
        break_button.press('Enter')
        expect(modal.locator('[data-preview-screen-mode]')).to_have_attribute('data-selected', 'custom')
        mode = modal.locator('[data-preview-mode="single_screen"]')
        mode.click()
        expect(modal.locator('[data-mode-confirm]')).to_be_visible()
        return modal, mode

    def test_opening_disables_the_mode_button(self):
        page = self.browser.new_page(viewport={'width': 1440, 'height': 900})
        _modal, mode = self.open_confirm(page)
        expect(mode).to_be_disabled()
        page.close()

    def test_every_close_route_hands_the_button_back(self):
        page = self.browser.new_page(viewport={'width': 1440, 'height': 900})
        for route in ('cancel', 'scrim', 'escape'):
            _modal, mode = self.open_confirm(page)
            expect(mode).to_be_disabled()
            if route == 'cancel':
                page.locator('[data-mode-confirm] [data-confirm-cancel]').click()
            elif route == 'scrim':
                box = page.locator('[data-mode-confirm]').bounding_box()
                page.mouse.click(box['x'] + 5, box['y'] + 5)
            else:
                page.keyboard.press('Escape')
            page.wait_for_timeout(200)
            expect(page.locator('[data-mode-confirm]')).to_be_hidden()
            expect(mode).to_be_enabled()
        page.close()

    def test_failed_save_accept_stays_disabled_until_reopen(self):
        page = self.browser.new_page(viewport={'width': 1440, 'height': 900})
        modal, mode = self.open_confirm(page)
        save_url = modal.locator('.preview__split').get_attribute('data-save-url')
        page.route(self.live_server_url + save_url, lambda route: route.abort())
        modal.locator('[data-confirm-accept]').click()
        page.wait_for_timeout(300)
        expect(page.locator('[data-mode-confirm]')).to_be_hidden()
        expect(modal.locator('[data-confirm-accept]')).to_be_disabled()
        mode.click()
        expect(page.locator('[data-mode-confirm]')).to_be_visible()
        expect(modal.locator('[data-confirm-accept]')).to_be_enabled()
        page.close()
