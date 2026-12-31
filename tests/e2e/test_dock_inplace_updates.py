"""Spec 323 US3 — a changed service updates the dock's runner list in place.

A re-read is driven the way the dock hears one: the same-browser `update` message on
the display channel (its channel handler drops the service cache and re-fetches the
projector island). The stored display state is the dock's own `gkps-display` key.
"""

import json
import unittest
from datetime import date

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import override_settings, tag

from multimedia.songs import models as songs
from multimedia.tatib import models as tatib

try:
    from tests.e2e.browser import sync_playwright

    HAS_PLAYWRIGHT = True
except ImportError:  # pragma: no cover - depends on environment
    HAS_PLAYWRIGHT = False


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class DockInplaceUpdatesE2ETests(StaticLiveServerTestCase):
    def setUp(self):
        super().setUp()
        self.service = tatib.TataIbadah.objects.create(
            name='Ibadah Pagi', date=date(2027, 1, 10), is_active=True)
        self.entries = []
        for order, title in ((1, 'Salam'), (2, 'Doa'), (3, 'Warta')):
            self.entries.append(tatib.ServiceEntry.objects.create(
                tatib=self.service, kind=tatib.ServiceEntryKind.TEXT,
                order_number=order, title=title, text=f'{title} umat Tuhan'))
        self.other = tatib.TataIbadah.objects.create(
            name='Ibadah Sore', date=date(2027, 1, 17), is_active=True)
        for order, title in ((1, 'Salam'), (2, 'Doa')):
            tatib.ServiceEntry.objects.create(
                tatib=self.other, kind=tatib.ServiceEntryKind.TEXT,
                order_number=order, title=title, text=f'{title} sore')
        self.songbook = songs.Book.objects.create(
            name='Nyanyian Kidung Baru', short_name='NKB', is_hymn_book=True)
        self.song = songs.Song.objects.create(
            book=self.songbook, number=43, title='Sinar Matahari Pagi')
        songs.Verse.objects.create(song=self.song, number=1, lyric='Sinar matahari pagi')
        songs.Verse.objects.create(song=self.song, number=2, lyric='Bersyukurlah selalu')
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

    def _context(self, **kwargs):
        return self.browser.new_context(viewport={'width': 1440, 'height': 900}, **kwargs)

    def _dock(self, context):
        page = context.new_page()
        page.goto(self.live_server_url + '/obs/dock', wait_until='domcontentloaded')
        page.wait_for_selector('.servicerow', state='attached')
        return page

    def _open_service(self, page, name='Ibadah Pagi'):
        page.locator(f'.servicerow[data-name="{name}"]').first.click()
        page.wait_for_selector('.entryrow')

    def _state(self, page):
        return page.evaluate(
            "() => JSON.parse(localStorage.getItem('gkps-display') || 'null')")

    def _hook(self, page):
        """Count the island fetches a re-read makes (the dock re-fetches /projector)."""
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

    def _remember_nodes(self, page):
        page.evaluate("""() => {
          window.__nodes = {};
          document.querySelectorAll('.entryli').forEach(li => {
            window.__nodes[li.dataset.entryKey] = {li: li, row: li.querySelector('.entryrow')};
          });
        }""")

    def _same_node(self, page, index):
        return page.evaluate("""(index) => {
          const li = document.querySelector('.entryli[data-index="' + index + '"]');
          const saved = li && window.__nodes[li.dataset.entryKey];
          return !!(saved && saved.li === li && saved.row === li.querySelector('.entryrow'));
        }""", arg=index)

    def _project_first_screen(self, page, index):
        page.locator(f'.entryli[data-index="{index}"] .entryrow').click()
        page.wait_for_function("""(index) => {
          const inner = document.querySelector('.entryli[data-index="' + index + '"] .entryinner');
          return inner && inner.classList.contains('is-open');
        }""", arg=index)
        page.locator(f'.entryli[data-index="{index}"] .screenerow').first.click()

    # ---------- US3 ------------------------------------------------------------

    def test_title_edit_updates_the_row_in_place_with_flash(self):
        context = self._context()
        dock = self._dock(context)
        self._open_service(dock)
        self._remember_nodes(dock)
        self._hook(dock)
        tatib.ServiceEntry.objects.filter(pk=self.entries[0].pk).update(title='Salam Baru')
        self._update(dock)
        self._wait_fetches(dock, 1)
        dock.wait_for_function("""() => {
          const row = document.querySelector('.entryli[data-index="0"] .entryrow');
          return row && row.textContent.indexOf('Salam Baru') !== -1;
        }""", timeout=8000)
        self.assertTrue(dock.evaluate("""() => document.querySelector(
          '.entryli[data-index="0"] .entryrow').classList.contains('entryflash')"""),
            'the changed row did not take the shared flash cue')
        self.assertTrue(self._same_node(dock, 0), 'the changed row was replaced, not updated')
        self.assertTrue(self._same_node(dock, 1), 'an unchanged row lost its DOM node')
        self.assertTrue(self._same_node(dock, 2), 'an unchanged row lost its DOM node')
        others = dock.evaluate("""() => Array.from(document.querySelectorAll('.entryli'))
            .slice(1).some(li => li.querySelector('.entryrow').classList.contains('entryflash'))""")
        self.assertFalse(others, 'an unchanged row flashed')
        context.close()

    def test_added_entry_enters_at_its_position(self):
        context = self._context()
        dock = self._dock(context)
        self._open_service(dock)
        self._remember_nodes(dock)
        self._hook(dock)
        tatib.ServiceEntry.objects.create(
            tatib=self.service, kind=tatib.ServiceEntryKind.TEXT,
            order_number=4, title='Penutup', text='Penutup umat Tuhan')
        self._update(dock)
        self._wait_fetches(dock, 1)
        dock.wait_for_function(
            "() => document.querySelectorAll('.entryli').length === 4", timeout=8000)
        for index in (0, 1, 2):
            self.assertTrue(self._same_node(dock, index),
                            f'row {index} was rebuilt when one entry was added')
        new_row = dock.locator('.entryli[data-index="3"] .entryrow')
        self.assertIn('Penutup', new_row.inner_text())
        self.assertTrue(dock.evaluate("""() => {
          const li = document.querySelector('.entryli[data-index="3"]');
          return li && li.dataset.entryKey.length > 0;
        }"""))
        context.close()

    def test_removed_entry_leaves_and_live_follows_decide(self):
        context = self._context()
        dock = self._dock(context)
        self._open_service(dock)
        self._project_first_screen(dock, 2)          # the last entry, 'Warta' (screen 4)
        target = int(dock.locator('.entryli[data-index="2"] .screenerow').first
                     .get_attribute('data-screen'))
        self.assertEqual(target, 4)
        dock.wait_for_function(
            "() => { const s = JSON.parse(localStorage.getItem('gkps-display') || 'null');"
            " return s && s.service === %d && s.screen === %d; }" % (self.service.pk, target))
        self._remember_nodes(dock)
        self._hook(dock)
        tatib.ServiceEntry.objects.filter(pk=self.entries[2].pk).delete()
        self._update(dock)
        self._wait_fetches(dock, 1)
        dock.wait_for_function(
            "() => document.querySelectorAll('.entryli').length === 2", timeout=8000)
        self.assertTrue(self._same_node(dock, 0), 'the surviving row was rebuilt')
        self.assertTrue(self._same_node(dock, 1), 'the surviving row was rebuilt')
        # decide(): the removed live entry (the list is now shorter than its screen
        # index) falls back to the previous projectable entry's first screen — 'Doa',
        # the remaining entry's second screen at index 2 — never a missing index.
        dock.wait_for_function(
            "() => { const s = JSON.parse(localStorage.getItem('gkps-display') || 'null');"
            " return s && s.screen === 2; }", timeout=8000)
        context.close()

    def test_same_data_reread_keeps_hover_block_and_scroll(self):
        context = self._context()
        dock = self._dock(context)
        self._open_service(dock)
        dock.locator('.entryli[data-index="0"] .entryrow').click()
        dock.wait_for_function("""() => {
          const inner = document.querySelector('.entryli[data-index="0"] .entryinner');
          return inner && inner.classList.contains('is-open');
        }""")
        dock.locator('.entryli[data-index="1"] .entryrow').hover()
        self._remember_nodes(dock)
        scroll = dock.evaluate("() => document.getElementById('runBody').scrollTop")
        self._hook(dock)
        self._update(dock)
        self._wait_fetches(dock, 1)
        dock.wait_for_timeout(200)
        for index in (0, 1, 2):
            self.assertTrue(self._same_node(dock, index),
                            f'row {index} was rebuilt on a same-data re-read')
        self.assertTrue(dock.evaluate("""() => document.querySelector(
            '.entryli[data-index="0"] .entryinner').classList.contains('is-open')"""),
            'the hand-opened block was closed by the re-read')
        self.assertTrue(dock.evaluate("""() => document.querySelector(
            '.entryli[data-index="1"] .entryrow').matches(':hover')"""),
            'the hovered row lost its hover')
        self.assertEqual(
            dock.evaluate("() => document.getElementById('runBody').scrollTop"), scroll)
        flashes = dock.evaluate("""() => document.querySelectorAll('.entryrow.entryflash').length""")
        self.assertEqual(flashes, 0, 'an unchanged row flashed on a same-data re-read')
        context.close()

    def test_goto_block_is_untouched(self):
        context = self._context()
        dock = self._dock(context)
        self._open_service(dock)
        dock.bring_to_front()
        dock.keyboard.press('g')
        dock.wait_for_selector('.bandswap.is-find')
        dock.fill('#findInput', 'NKB 43')
        dock.wait_for_timeout(350)
        dock.keyboard.press('Enter')
        dock.wait_for_function(
            "() => { const s = JSON.parse(localStorage.getItem('gkps-display') || 'null');"
            " return !!(s && s.goto); }")
        dock.wait_for_function(
            "() => document.querySelectorAll('#offBody .offrow').length > 0")
        goto_before = json.dumps(self._state(dock).get('goto'), sort_keys=True)
        dock.evaluate("""() => { window.__offRows = Array.from(
            document.querySelectorAll('#offBody > *')); }""")
        self._hook(dock)
        self._update(dock)
        self._wait_fetches(dock, 1)
        dock.wait_for_timeout(200)
        self.assertTrue(dock.evaluate("() => !document.getElementById('offBlock').hidden"))
        self.assertTrue(dock.evaluate("""() => {
          const rows = Array.from(document.querySelectorAll('#offBody > *'));
          return rows.length === window.__offRows.length &&
                 rows.every((row, i) => row === window.__offRows[i]);
        }"""), 'the Go To block rows were rebuilt by the re-read')
        self.assertEqual(json.dumps(self._state(dock).get('goto'), sort_keys=True),
                         goto_before)
        context.close()

    def test_picker_view_is_untouched(self):
        context = self._context()
        dock = self._dock(context)
        self._open_service(dock)
        dock.locator('#switchBtn').click()
        dock.wait_for_function("() => document.getElementById('dockPanel').dataset.view === 'pick'")
        dock.evaluate("() => { window.__serv = Array.from(document.querySelectorAll('.servicerow')); }")
        self._hook(dock)
        self._update(dock)
        self._wait_fetches(dock, 1)
        dock.wait_for_timeout(200)
        self.assertTrue(dock.evaluate("""() => {
          const rows = Array.from(document.querySelectorAll('.servicerow'));
          return rows.length === window.__serv.length &&
                 rows.every((row, i) => row === window.__serv[i]);
        }"""), 'the picker rows were rebuilt by a re-read of the open service')
        self.assertEqual(
            dock.evaluate("() => document.getElementById('dockPanel').dataset.view"), 'pick')
        context.close()

    def test_reduced_motion_lands_instantly(self):
        context = self._context(reduced_motion='reduce')
        dock = self._dock(context)
        self._open_service(dock)
        self._hook(dock)
        tatib.ServiceEntry.objects.filter(pk=self.entries[0].pk).update(title='Salam Baru')
        self._update(dock)
        self._wait_fetches(dock, 1)
        dock.wait_for_function("""() => {
          const row = document.querySelector('.entryli[data-index="0"] .entryrow');
          return row && row.textContent.indexOf('Salam Baru') !== -1;
        }""", timeout=8000)
        anim = dock.evaluate("""() => getComputedStyle(document.querySelector(
            '.entryli[data-index="0"] .entryrow')).animationName""")
        self.assertEqual(anim, 'none',
                         'the flash animated under prefers-reduced-motion: reduce')
        context.close()

    def test_changed_row_keeps_hover_and_focus(self):
        context = self._context()
        dock = self._dock(context)
        self._open_service(dock)
        row = dock.locator('.entryli[data-index="0"] .entryrow')
        row.hover()
        self._remember_nodes(dock)
        self._hook(dock)
        tatib.ServiceEntry.objects.filter(pk=self.entries[0].pk).update(title='Salam Baru')
        self._update(dock)
        self._wait_fetches(dock, 1)
        dock.wait_for_function("""() => {
          const row = document.querySelector('.entryli[data-index="0"] .entryrow');
          return row && row.textContent.indexOf('Salam Baru') !== -1;
        }""", timeout=8000)
        self.assertTrue(self._same_node(dock, 0), 'the changed row was replaced')
        self.assertTrue(dock.evaluate("""() => document.querySelector(
            '.entryli[data-index="0"] .entryrow').matches(':hover')"""),
            'the changed row lost its hover')
        context.close()

    def test_crossing_morph_finishes_then_reconciles(self):
        context = self._context()
        dock = self._dock(context)
        self._open_service(dock)
        self._project_first_screen(dock, 0)
        dock.wait_for_function(
            "() => { const s = JSON.parse(localStorage.getItem('gkps-display') || 'null');"
            " return s && s.service === %d && s.screen === 0; }" % self.service.pk)
        # Move the live entry across: expand entry 1 and click its screen row (a crossing
        # with a morph between the two blocks).
        dock.locator('.entryli[data-index="1"] .entryrow').click()
        dock.wait_for_function("""() => {
          const inner = document.querySelector('.entryli[data-index="1"] .entryinner');
          return inner && inner.classList.contains('is-open');
        }""")
        self._hook(dock)
        dock.locator('.entryli[data-index="1"] .screenerow').first.click()
        tatib.ServiceEntry.objects.filter(pk=self.entries[2].pk).update(title='Warta Baru')
        self._update(dock)
        self._wait_fetches(dock, 1)
        dock.wait_for_function(
            "() => document.querySelectorAll('.entryinner.is-morph').length === 0",
            timeout=8000)
        dock.wait_for_function("""() => {
          const row = document.querySelector('.entryli[data-index="2"] .entryrow');
          return row && row.textContent.indexOf('Warta Baru') !== -1;
        }""", timeout=8000)
        self.assertEqual(dock.evaluate("() => document.querySelectorAll('.entryli').length"), 3)
        self.assertEqual(dock.evaluate("""() => {
          const row = document.querySelector('.entryli[data-index="1"] .entryrow');
          return row && row.getAttribute('aria-current');
        }"""), 'true')
        context.close()

    # ---------- FR-011: the browsing dock applies the re-read too -------------

    def _browsing_setup(self):
        context = self._context()
        browsing = self._dock(context)
        self._open_service(browsing, 'Ibadah Pagi')
        onair = self._dock(context)
        self._open_service(onair, 'Ibadah Sore')
        self._project_first_screen(onair, 0)
        onair.wait_for_function(
            "() => { const s = JSON.parse(localStorage.getItem('gkps-display') || 'null');"
            " return s && s.service === %d && s.on === true; }" % self.other.pk)
        return context, browsing, onair

    def test_browsing_dock_applies_the_reread(self):
        context, browsing, onair = self._browsing_setup()
        self._remember_nodes(browsing)
        self._hook(browsing)
        tatib.ServiceEntry.objects.filter(pk=self.entries[0].pk).update(title='Salam Baru')
        self._update(browsing)
        self._wait_fetches(browsing, 1)
        browsing.wait_for_function("""() => {
          const row = document.querySelector('.entryli[data-index="0"] .entryrow');
          return row && row.textContent.indexOf('Salam Baru') !== -1;
        }""", timeout=8000)
        self.assertTrue(self._same_node(browsing, 1), 'an unchanged row was rebuilt')
        state = self._state(browsing)
        self.assertEqual(state['service'], self.other.pk,
                         'the browsing re-read wrote the display state')
        context.close()

    def test_browsing_dock_writes_no_display_state(self):
        context, browsing, onair = self._browsing_setup()
        before = json.dumps(self._state(browsing), sort_keys=True)
        self._hook(browsing)
        tatib.ServiceEntry.objects.filter(pk=self.entries[1].pk).update(title='Doa Baru')
        self._update(browsing)
        self._wait_fetches(browsing, 1)
        browsing.wait_for_function("""() => {
          const row = document.querySelector('.entryli[data-index="1"] .entryrow');
          return row && row.textContent.indexOf('Doa Baru') !== -1;
        }""", timeout=8000)
        self.assertEqual(json.dumps(self._state(browsing), sort_keys=True), before,
                         'the browsing re-read changed the display state')
        context.close()
