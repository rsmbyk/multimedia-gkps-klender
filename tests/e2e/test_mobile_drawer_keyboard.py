"""Phone drawers survive the software keyboard (spec 296 review fix).

Opening a sidebar focuses its filter, the phone opens the keyboard, and the
layout viewport resizes in height only. That must not close the drawer: the
shell's resize handler was meant for *entering* phone width, not for every
resize while narrow.
"""
import unittest

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import override_settings, tag
from django.urls import reverse

from multimedia.bible import models as bible

try:
    from playwright.sync_api import expect, sync_playwright
    HAS_PLAYWRIGHT = True
except ImportError:  # pragma: no cover - depends on environment
    HAS_PLAYWRIGHT = False


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class MobileDrawerKeyboardE2ETests(StaticLiveServerTestCase):
    def setUp(self):
        indonesian = bible.Language.objects.create(name='Indonesia')
        version = bible.Version.objects.create(
            lang=indonesian, name='Terjemahan Baru', abbreviation='TB')
        book = bible.Book.objects.create(
            name='Kej', testament='old', number_of_chapters=50)
        bible.BookTranslation.objects.create(
            version=version, book=book, translation='Kejadian')
        self._playwright = sync_playwright().start()
        try:
            self.browser = self._playwright.chromium.launch()
        except Exception as error:  # pragma: no cover - depends on environment
            self._playwright.stop()
            raise unittest.SkipTest(f'playwright browser unavailable: {error}')
        self.context = self.browser.new_context(
            viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True)
        self.page = self.context.new_page()
        self.page.set_default_timeout(5000)

    def tearDown(self):
        self.browser.close()
        self._playwright.stop()
        super().tearDown()

    def open_books_drawer(self):
        self.page.goto(self.live_server_url + reverse('web-bible'))
        self.page.wait_for_load_state('networkidle')
        self.page.locator('#drawerControl').tap()
        self.page.locator('[data-panel="alkitab"]').tap()
        self.page.wait_for_selector('#panelBody .book')

    def nav_state(self):
        return self.page.evaluate("() => document.documentElement.dataset.nav")

    def test_keyboard_height_resize_keeps_drawer_open(self):
        self.open_books_drawer()
        self.assertEqual(self.nav_state(), 'open')
        # focusing the filter is what raises the phone keyboard
        self.page.locator('#bookFilter').tap()
        # the keyboard shrinks the layout viewport in height only
        self.page.set_viewport_size({'width': 390, 'height': 480})
        self.page.wait_for_timeout(500)
        self.assertEqual(self.nav_state(), 'open')
        expect(self.page.locator('#panelBody .book').first).to_be_visible()

    def test_phone_drawers_have_no_scrim_but_tablet_still_does(self):
        self.open_books_drawer()
        # the drawer covers the whole phone width, so there is no dimmed
        # page behind it to click — and no scrim flashing in mid-slide
        expect(self.page.locator('#drawerBackdrop')).to_be_hidden()
        self.page.set_viewport_size({'width': 768, 'height': 900})
        self.page.wait_for_timeout(400)
        expect(self.page.locator('#drawerBackdrop')).to_be_visible()

    def test_entering_phone_width_still_closes_drawers(self):
        self.page.set_viewport_size({'width': 1440, 'height': 900})
        self.page.goto(self.live_server_url + reverse('web-bible'))
        self.page.wait_for_load_state('networkidle')
        self.page.wait_for_timeout(300)
        self.assertEqual(self.nav_state(), 'open')
        self.page.set_viewport_size({'width': 390, 'height': 844})
        self.page.wait_for_timeout(500)
        self.assertEqual(self.nav_state(), 'closed')
