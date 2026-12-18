"""Preview screen-break gaps on phone: two taps, reveal then confirm (spec 296, US8)."""
import unittest
from datetime import date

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


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class MobilePreviewGapsE2ETests(StaticLiveServerTestCase):
    def setUp(self):
        self.service = tatib.TataIbadah.objects.create(
            name='Screen break review', date=date(2026, 12, 20), is_active=True)
        self.entry = tatib.ServiceEntry.objects.create(
            tatib=self.service, order_number=1, kind=tatib.ServiceEntryKind.TEXT,
            title='Prayer', text='one\ntwo\nthree\nfour\nfive\nsix')
        self.saves = []
        self._playwright = sync_playwright().start()
        try:
            self.browser = self._playwright.chromium.launch()
        except Exception as error:  # pragma: no cover - depends on environment
            self._playwright.stop()
            raise unittest.SkipTest(f'playwright browser unavailable: {error}')
        self.context = self.browser.new_context(
            viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True)
        self.page = self.context.new_page()
        self.page.set_default_timeout(8000)
        self.page.on('request', lambda r: self.saves.append(r.url)
                     if 'screen-breaks' in r.url else None)

    def tearDown(self):
        self.browser.close()
        self._playwright.stop()
        super().tearDown()

    def open_preview(self):
        self.page.goto(self.live_server_url + reverse('web-tatib-service', args=[self.service.pk]))
        self.page.wait_for_load_state('networkidle')
        self.page.locator('[data-preview-open]').first.evaluate('el => el.click()')
        self.page.wait_for_selector('#previewModal[open]')
        self.page.wait_for_timeout(300)

    def label_opacity(self, gap):
        return gap.locator('span').evaluate('(label) => getComputedStyle(label).opacity')

    def test_first_tap_reveals_add_without_saving(self):
        self.open_preview()
        gap = self.page.locator('[data-break-after="1"]')
        gap.tap()
        self.page.wait_for_timeout(300)
        expect(gap).not_to_have_class('preview__gap is-set')
        self.assertEqual(self.label_opacity(gap), '1')
        self.assertEqual(len(self.saves), 0)
        expect(self.page.locator('[data-preview-screen-mode]')) \
            .to_have_attribute('data-selected', 'multi_line')

    def test_tap_elsewhere_disarms_without_saving(self):
        self.open_preview()
        gap = self.page.locator('[data-break-after="1"]')
        gap.tap()
        self.assertEqual(self.label_opacity(gap), '1')
        self.page.locator('.preview__line').first.tap()
        self.page.wait_for_timeout(300)
        self.assertEqual(self.label_opacity(gap), '0')
        self.assertEqual(len(self.saves), 0)

    def test_second_tap_on_same_gap_confirms_add(self):
        self.open_preview()
        gap = self.page.locator('[data-break-after="1"]')
        gap.tap()
        gap.tap()
        expect(gap).to_have_class('preview__gap is-set')
        self.assertGreaterEqual(len(self.saves), 1)

    def has_class(self, gap, name):
        return gap.evaluate("(el, name) => el.classList.contains(name)", name)

    def test_remove_break_also_takes_two_taps(self):
        self.open_preview()
        gap = self.page.locator('[data-break-after="2"]')  # set by default (multi_line)
        self.assertTrue(self.has_class(gap, 'is-set'))
        gap.tap()
        self.page.wait_for_timeout(300)
        self.assertTrue(self.has_class(gap, 'is-set'))
        self.assertTrue(self.has_class(gap, 'is-armed'))
        self.assertEqual(self.label_opacity(gap), '1')
        self.assertEqual(len(self.saves), 0)
        gap.tap()
        self.page.wait_for_function(
            "() => !document.querySelector('[data-break-after=\"2\"]').classList.contains('is-set')")
        self.assertGreaterEqual(len(self.saves), 1)
