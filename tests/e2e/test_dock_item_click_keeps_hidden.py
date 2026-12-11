"""Spec 275 — an item click in the dock keeps the eye's shown/hidden state.

The screen row inside an entry (and the sticky Next band, an item click by R15) still jumps,
centres and re-enters following exactly as before; only the flagged `on` write changes: a move
made by an item click carries the flag through instead of forcing the words shown. From idle
(nothing on air) an item click still starts the display shown.

Fixtures are created in setUp before the browser starts; ORM reads, if any, happen only after
the browser is closed. One context is one browser: its dock, projector and second dock tab
share the one display state, as on the operator's laptop.
"""

import unittest
from datetime import date

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import override_settings, tag

from multimedia.tatib import models as tatib

try:
    from playwright.sync_api import sync_playwright

    HAS_PLAYWRIGHT = True
except ImportError:  # pragma: no cover - depends on environment
    HAS_PLAYWRIGHT = False


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class DockItemClickKeepsHiddenE2ETests(StaticLiveServerTestCase):
    def setUp(self):
        super().setUp()
        # Three one-screen text entries: screens 0, 1, 2 in order.
        self.service = tatib.TataIbadah.objects.create(
            name='Ibadah Pagi', date=date(2026, 10, 18), is_active=True)
        for n, title in ((1, 'Salam'), (2, 'Doa'), (3, 'Warta')):
            tatib.ServiceEntry.objects.create(
                tatib=self.service, order_number=n, kind=tatib.ServiceEntryKind.TEXT,
                title=title, text=f'Baris {title} pagi')
        self.other = tatib.TataIbadah.objects.create(
            name='Ibadah Sore', date=date(2026, 10, 25), is_active=True)
        for n, title in ((1, 'Salam'), (2, 'Doa')):
            tatib.ServiceEntry.objects.create(
                tatib=self.other, order_number=n, kind=tatib.ServiceEntryKind.TEXT,
                title=title, text=f'Baris {title} sore')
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

    def _dock(self, context):
        page = context.new_page()
        page.goto(self.live_server_url + '/obs/dock', wait_until='domcontentloaded')
        # Attached, not visible: a dock opened while a service is on air lands on
        # the runner, with the picker present but hidden behind it.
        page.wait_for_selector('.servicerow', state='attached')
        return page

    def _open_service(self, page, name):
        page.locator(f'.servicerow[data-name="{name}"]').first.click()
        page.wait_for_selector('.entryrow')

    def _state(self, page):
        return page.evaluate(
            "() => JSON.parse(localStorage.getItem('gkps-display') || 'null')")

    def _wait_on(self, page, service, screen, on):
        """Poll the stored state until it settles on the expected place and flag."""
        page.wait_for_function(
            """([service, screen, on]) => {
                 const s = JSON.parse(localStorage.getItem('gkps-display') || 'null');
                 return s && s.service === service && s.screen === screen && s.on === on;
               }""", arg=[service, screen, on])

    def _expand(self, page, index):
        page.locator(f'.entryli[data-index="{index}"] .entryrow').click()
        page.wait_for_function(
            """index => { const inner = document.querySelector(
                 '.entryli[data-index="' + index + '"] .entryinner');
                 return inner && inner.classList.contains('is-open')
                     && !inner.classList.contains('is-morph'); }""", arg=index)

    def _project_first_screen(self, page):
        """Put the browsed service on air, shown, at screen 0 — through its own item."""
        self._expand(page, 0)
        page.locator('.entryli[data-index="0"] .screenerow').first.click()
        self._wait_on(page, self.service.pk, 0, True)

    def _hide_words(self, page):
        page.locator('#blankBtn').click()
        page.wait_for_function(
            "() => document.querySelector('#blankBtn').getAttribute('aria-pressed') === 'true'")

    def _click_item(self, page, entry_index, screen_index=0):
        """Expand an entry and click its item; return the screen that item names."""
        self._expand(page, entry_index)
        row = page.locator(
            f'.entryli[data-index="{entry_index}"] .screenerow').nth(screen_index)
        target = int(row.get_attribute('data-screen'))
        row.click()
        return target

    # ---------- the tests -----------------------------------------------------

    def test_hidden_words_stay_hidden_on_screen_row_click(self):
        context = self.browser.new_context(viewport={'width': 1440, 'height': 900})
        dock = self._dock(context)
        self._open_service(dock, 'Ibadah Pagi')
        self._project_first_screen(dock)

        projector = context.new_page()
        projector.goto(self.live_server_url + '/projector', wait_until='domcontentloaded')
        projector.wait_for_function(
            "document.body.classList.contains('words-hidden') === false")

        second_dock = self._dock(context)

        self._hide_words(dock)
        projector.wait_for_function(
            "document.body.classList.contains('words-hidden') === true")

        # The item click jumps to entry 2's screen — and the words stay hidden everywhere.
        target = self._click_item(dock, 1)
        self._wait_on(dock, self.service.pk, target, False)

        self.assertEqual(
            dock.locator('#blankBtn').get_attribute('aria-pressed'), 'true',
            'the eye flipped back to shown on an item click')
        projector.wait_for_function(
            "document.body.classList.contains('words-hidden') === true",
            timeout=3000)
        # A second dock tab must not flip the shared state back to shown either.
        second_dock.wait_for_timeout(600)
        state = self._state(second_dock)
        self.assertEqual((state['service'], state['screen'], state['on']),
                         (self.service.pk, target, False),
                         'a receiving tab rewrote the flag to shown')
        context.close()

    def test_shown_words_stay_shown_on_screen_row_click(self):
        context = self.browser.new_context(viewport={'width': 1440, 'height': 900})
        dock = self._dock(context)
        self._open_service(dock, 'Ibadah Pagi')
        self._project_first_screen(dock)

        target = self._click_item(dock, 1)
        self._wait_on(dock, self.service.pk, target, True)
        self.assertEqual(
            dock.locator('#blankBtn').get_attribute('aria-pressed'), 'false')
        context.close()

    def test_hidden_words_stay_hidden_on_next_band_click(self):
        context = self.browser.new_context(viewport={'width': 1440, 'height': 900})
        dock = self._dock(context)
        self._open_service(dock, 'Ibadah Pagi')
        self._project_first_screen(dock)
        self._hide_words(dock)

        target = int(dock.locator('.nextband').get_attribute('data-screen'))
        dock.locator('.nextband').click()
        self._wait_on(dock, self.service.pk, target, False)
        self.assertEqual(
            dock.locator('#blankBtn').get_attribute('aria-pressed'), 'true',
            'the Next band flipped the words back on')
        context.close()

    def test_hidden_words_stay_hidden_when_item_switches_service(self):
        context = self.browser.new_context(viewport={'width': 1440, 'height': 900})
        dock = self._dock(context)
        self._open_service(dock, 'Ibadah Pagi')
        self._project_first_screen(dock)
        self._hide_words(dock)

        dock.locator('#switchBtn').click()
        self._open_service(dock, 'Ibadah Sore')
        target = self._click_item(dock, 1)
        self._wait_on(dock, self.other.pk, target, False)
        context.close()

    def test_idle_item_click_still_shows_words(self):
        context = self.browser.new_context(viewport={'width': 1440, 'height': 900})
        dock = self._dock(context)
        self._open_service(dock, 'Ibadah Pagi')
        self.assertIsNone(self._state(dock))

        target = self._click_item(dock, 1)
        self._wait_on(dock, self.service.pk, target, True)
        self.assertEqual(
            dock.locator('#blankBtn').get_attribute('aria-pressed'), 'false')
        context.close()
