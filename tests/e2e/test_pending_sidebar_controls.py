"""Spec 262: a sidebar row's pending lock hides its controls, not its content.

An in-page fetch wrapper holds the navigation response so the in-flight state
can be sampled reliably while the pointer moves.
The assertions read what the operator sees: painted controls and painted row
content, on service, songbook and song rows.
"""
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import override_settings, tag
from playwright.sync_api import expect
from tests.e2e.browser import sync_playwright

from multimedia.songs import models as songs
from multimedia.tatib import models as tatib


def hold_fetch(page, ms=3000):
    """Hold every fetch response in-page so the pending state stays observable."""
    page.evaluate("""(ms) => {
      const orig = window.fetch;
      window.fetch = function () {
        return orig.apply(this, arguments).then(
          r => new Promise(resolve => setTimeout(() => resolve(r), ms)));
      };
    }""", ms)


@override_settings(DEBUG=True,
                   STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
@tag('e2e')
class PendingSidebarControlsTests(StaticLiveServerTestCase):
    def setUp(self):
        super().setUp()
        # Django's test runner sets the process TZ to UTC; the panel's "today"
        # uses Asia/Jakarta. Use the same clock so the marker exists at midnight.
        jakarta_today = datetime.now(timezone.utc).astimezone(ZoneInfo('Asia/Jakarta')).date()
        self.service = tatib.TataIbadah.objects.create(
            name='Pending service', date=jakarta_today, is_active=True)
        tatib.TataIbadahItem.objects.create(
            tatib=self.service, item_type=0, title='Opening', text='Body', order_number=1)
        self.book = songs.Book.objects.create(name='Plain book', short_name='PB')
        self.song = songs.Song.objects.create(book=self.book, title='A song', number='1')
        songs.Verse.objects.create(song=self.song, number=1, lyric='A lyric')

    def open_page(self, path):
        playwright = sync_playwright().start()
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page(viewport={'width': 1440, 'height': 900})
        page.goto(self.live_server_url + path)
        return playwright, browser, page

    def service_row(self, page):
        page.wait_for_selector('#panelBody li[data-editor-kind="tatib"] a.book')
        return page.locator('#panelBody li[data-editor-kind="tatib"]').first

    def click_and_leave(self, page, link):
        link.evaluate('el => el.click()')
        page.mouse.move(1300, 800)
        page.wait_for_timeout(150)

    def styles(self, row, selectors):
        return row.evaluate("""(el, selectors) => {
          const out = {};
          selectors.forEach(s => {
            const child = el.querySelector(s);
            out[s] = child ? [getComputedStyle(child).opacity,
                              getComputedStyle(child).display,
                              getComputedStyle(child).pointerEvents] : null;
          });
          return out;
        }""", selectors)

    def test_pending_service_row_hides_controls(self):
        playwright, browser, page = self.open_page('/tatib/')
        try:
            hold_fetch(page)
            row = self.service_row(page)
            link = row.locator('a.book')
            label = link.get_attribute('aria-label')
            self.click_and_leave(page, link)
            expect(row).to_have_class('gkps-pending-row')
            s = self.styles(row, ['.row-edit', '.row-delete'])
            self.assertEqual(s['.row-edit'][0], '0')
            self.assertEqual(s['.row-delete'][0], '0')
            self.assertEqual(s['.row-edit'][2], 'none')
            self.assertEqual(s['.row-delete'][2], 'none')
            self.assertEqual(link.get_attribute('aria-label'), label)
        finally:
            browser.close()
            playwright.stop()

    def test_pending_service_row_keeps_its_marks(self):
        playwright, browser, page = self.open_page('/tatib/')
        try:
            hold_fetch(page)
            row = self.service_row(page)
            self.click_and_leave(page, row.locator('a.book'))
            s = self.styles(row, ['.book__today', '.book__s', '.book__n'])
            self.assertEqual(s['.book__today'][1], 'block')
            self.assertEqual(s['.book__s'][1], 'block')
            self.assertEqual(s['.book__n'][1], 'block')
        finally:
            browser.close()
            playwright.stop()

    def test_controls_return_after_settlement(self):
        playwright, browser, page = self.open_page('/tatib/')
        try:
            row = self.service_row(page)
            row.locator('a.book').click()
            page.wait_for_url('**/tatib/**')
            page.wait_for_function("!document.querySelector('#panelBody li').classList"
                                   ".contains('gkps-pending-row')")
            page.mouse.move(1300, 800)
            page.wait_for_timeout(250)
            s = self.styles(row, ['.row-edit'])
            self.assertEqual(s['.row-edit'][0], '0')
            row.hover()
            expect(row.locator('.row-edit')).to_have_css('opacity', '1')
        finally:
            browser.close()
            playwright.stop()

    def test_pointer_does_not_change_pending_controls(self):
        playwright, browser, page = self.open_page('/tatib/')
        try:
            hold_fetch(page)
            row = self.service_row(page)
            link = row.locator('a.book')
            self.click_and_leave(page, link)
            away = self.styles(row, ['.row-edit'])['.row-edit'][0]
            box = link.bounding_box()
            page.mouse.move(box['x'] + box['width'] / 2, box['y'] + box['height'] / 2)
            page.wait_for_timeout(60)
            over = self.styles(row, ['.row-edit'])['.row-edit'][0]
            self.assertEqual(away, '0')
            self.assertEqual(over, '0')
        finally:
            browser.close()
            playwright.stop()

    def test_other_sidebars_hide_controls(self):
        playwright, browser, page = self.open_page('/songs/')
        try:
            hold_fetch(page)
            page.wait_for_selector('#panelBody li:has(> .row-edit) a.book')
            row = page.locator('#panelBody li:has(> .row-edit)').first
            self.click_and_leave(page, row.locator('a.book'))
            s = self.styles(row, ['.row-edit', '.row-delete', '.book__n'])
            self.assertEqual(s['.row-edit'][0], '0')
            self.assertEqual(s['.row-delete'][0], '0')
            self.assertEqual(s['.book__n'][1], 'block')
        finally:
            browser.close()
            playwright.stop()
