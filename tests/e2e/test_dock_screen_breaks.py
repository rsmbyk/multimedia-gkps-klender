"""Spec 323 US4 (FR-010/FR-012/FR-014) — a changed text-entry screen arrangement
reaches the dock's screen rows and the projector.

The break change is made the way a save makes it: the entry's `screen_breaks` (or its
mode) is written, and the same-browser `update` message makes each surface re-read the
island the server builds from them.
"""

import unittest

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
class DockScreenBreaksE2ETests(StaticLiveServerTestCase):
    def setUp(self):
        super().setUp()
        self.service = tatib.TataIbadah.objects.create(
            name='Ibadah Layanan', date=date_2027(), is_active=True)
        self.doa = tatib.ServiceEntry.objects.create(
            tatib=self.service, kind=tatib.ServiceEntryKind.TEXT, order_number=1,
            title='Doa', text='one\ntwo\nthree\nfour\nfive\nsix')
        self.berkat = tatib.ServiceEntry.objects.create(
            tatib=self.service, kind=tatib.ServiceEntryKind.TEXT, order_number=2,
            title='Berkat', text='Berkat Tuhan menyertai kita')
        self.songbook = songs.Book.objects.create(
            name='Nyanyian Kidung Baru', short_name='NKB', is_hymn_book=True)
        self.song = songs.Song.objects.create(
            book=self.songbook, number=43, title='Sinar Matahari Pagi')
        self.v1 = songs.Verse.objects.create(song=self.song, number=1, lyric='Sinar matahari pagi')
        self.v2 = songs.Verse.objects.create(song=self.song, number=2, lyric='Bersyukurlah selalu')
        self.song_entry = tatib.ServiceEntry.objects.create(
            tatib=self.service, kind=tatib.ServiceEntryKind.SONG, order_number=3,
            song=self.song, verses=[self.v1.pk, self.v2.pk])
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

    def _context(self):
        return self.browser.new_context(viewport={'width': 1440, 'height': 900})

    def _dock(self, context):
        page = context.new_page()
        page.goto(self.live_server_url + '/obs/dock', wait_until='domcontentloaded')
        page.wait_for_selector('.servicerow', state='attached')
        page.locator('.servicerow[data-name="Ibadah Layanan"]').first.click()
        page.wait_for_selector('.entryrow')
        return page

    def _state(self, page):
        return page.evaluate(
            "() => JSON.parse(localStorage.getItem('gkps-display') || 'null')")

    def _hook(self, page):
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

    def _expand(self, page, index):
        page.locator(f'.entryli[data-index="{index}"] .entryrow').click()
        page.wait_for_function("""(index) => {
          const inner = document.querySelector('.entryli[data-index="' + index + '"] .entryinner');
          return inner && inner.classList.contains('is-open');
        }""", arg=index)

    def _rows(self, page, index=0):
        return page.evaluate("""(index) => Array.from(document.querySelectorAll(
            '.entryli[data-index="' + index + '"] .screenerow')).map(r => r.textContent)""",
                             index)

    def _wait_rows(self, page, count, index=0):
        page.wait_for_function("""([index, count]) => document.querySelectorAll(
            '.entryli[data-index="' + index + '"] .screenerow').length === count""",
                               arg=[index, count], timeout=8000)

    def _set_breaks(self, breaks=None, mode=None):
        self.doa.screen_breaks = breaks
        if mode is not None:
            self.doa.default_screen_mode = mode
        self.doa.save()

    def _project_screen(self, page, index, row_nth):
        self._expand(page, index)
        page.locator(f'.entryli[data-index="{index}"] .screenerow').nth(row_nth).click()

    # ---------- FR-010: the dock's screen rows follow the new set -----------------

    def test_merge_removes_the_old_screen_row(self):
        context = self._context()
        dock = self._dock(context)
        self._expand(dock, 0)
        self._wait_rows(dock, 4)
        self.assertEqual(self._rows(dock), ['onetwo', 'threefour', 'fivesix', 'Rest'])
        self._hook(dock)
        self._set_breaks(breaks=[4])
        self._update(dock)
        self._wait_fetches(dock, 1)
        self._wait_rows(dock, 3)
        rows = self._rows(dock)
        self.assertIn('one', rows[0])
        self.assertIn('four', rows[0])
        self.assertIn('five', rows[1])
        self.assertNotIn('four', rows[1])
        self.assertEqual(rows[2], 'Rest')
        self.assertFalse(any(r == 'threefour' for r in rows),
                         'the removed screen row survived the merge: %r' % rows)
        context.close()

    def test_split_and_mode_change_follow_the_new_set(self):
        self._set_breaks(breaks=[4])
        context = self._context()
        dock = self._dock(context)
        self._expand(dock, 0)
        self._wait_rows(dock, 3)
        self._hook(dock)
        self._set_breaks(breaks=[2, 4])
        self._update(dock)
        self._wait_fetches(dock, 1)
        self._wait_rows(dock, 4)
        self.assertEqual(self._rows(dock), ['onetwo', 'threefour', 'fivesix', 'Rest'])
        self._set_breaks(breaks=None, mode=tatib.TextScreenMode.SINGLE_SCREEN)
        self._update(dock)
        self._wait_fetches(dock, 2)
        self._wait_rows(dock, 2)
        rows = self._rows(dock)
        self.assertIn('one', rows[0])
        self.assertIn('six', rows[0])
        self.assertEqual(rows[1], 'Rest')
        context.close()

    def test_dock_screen_rows_reconciled_when_count_changes(self):
        context = self._context()
        dock = self._dock(context)
        self._expand(dock, 0)
        self._wait_rows(dock, 4)
        dock.evaluate("""() => {
          window.__head = document.querySelector('.entryli[data-index="0"] .entryrow');
          window.__other = document.querySelector('.entryli[data-index="1"]');
        }""")
        self._hook(dock)
        self._set_breaks(breaks=[4])
        self._update(dock)
        self._wait_fetches(dock, 1)
        self._wait_rows(dock, 3)
        self.assertTrue(dock.evaluate("""() => document.querySelector(
            '.entryli[data-index="0"] .entryrow') === window.__head"""),
            'the entry header row was rebuilt when only its screens changed')
        self.assertTrue(dock.evaluate("""() => document.querySelector(
            '.entryli[data-index="1"]') === window.__other"""),
            'a neighbouring entry was rebuilt')
        context.close()

    # ---------- FR-014: the shared decision lands on a screen that exists ---------

    def test_projector_lands_on_a_screen_that_exists(self):
        context = self._context()
        dock = self._dock(context)
        self._project_screen(dock, 0, 1)
        dock.wait_for_function(
            "() => { const s = JSON.parse(localStorage.getItem('gkps-display') || 'null');"
            " return s && s.service === %d && s.screen === 1; }" % self.service.pk)
        projector = context.new_page()
        projector.goto(self.live_server_url + '/projector', wait_until='domcontentloaded')
        projector.wait_for_function(
            "() => document.querySelectorAll('#projectorScreens .screen[data-screen]').length === 10")
        self._hook(dock)
        self._set_breaks(breaks=[4])
        self._update(dock)
        self._wait_fetches(dock, 1)
        projector.wait_for_function(
            "() => document.querySelectorAll('#projectorScreens .screen[data-screen]').length === 9",
            timeout=8000)
        dock.wait_for_function(
            "() => { const s = JSON.parse(localStorage.getItem('gkps-display') || 'null');"
            " return s && s.screen === 0; }", timeout=8000)
        context.close()

    def test_projector_from_screen_two_lands_on_the_merged_screen(self):
        context = self._context()
        dock = self._dock(context)
        self._project_screen(dock, 0, 1)          # the second screen: 'three' and 'four'
        dock.wait_for_function(
            "() => { const s = JSON.parse(localStorage.getItem('gkps-display') || 'null');"
            " return s && s.service === %d && s.screen === 1; }" % self.service.pk)
        projector = context.new_page()
        projector.goto(self.live_server_url + '/projector', wait_until='domcontentloaded')
        projector.wait_for_function(
            "() => document.querySelectorAll('#projectorScreens .screen[data-screen]').length === 10")
        self._hook(dock)
        self._set_breaks(breaks=[4])              # one merged screen holds 'three' and 'four'
        self._update(dock)
        self._wait_fetches(dock, 1)
        dock.wait_for_function(
            "() => { const s = JSON.parse(localStorage.getItem('gkps-display') || 'null');"
            " return s && s.screen === 0; }", timeout=8000)
        context.close()

    def test_edge_text_break_change_while_live_on_removed_screen(self):
        context = self._context()
        dock = self._dock(context)
        self._project_screen(dock, 0, 2)          # 'five' and 'six'
        dock.wait_for_function(
            "() => { const s = JSON.parse(localStorage.getItem('gkps-display') || 'null');"
            " return s && s.service === %d && s.screen === 2; }" % self.service.pk)
        self._hook(dock)
        self._set_breaks(breaks=[4])              # the merged layout keeps 'five six' as screen 1
        self._update(dock)
        self._wait_fetches(dock, 1)
        dock.wait_for_function(
            "() => { const s = JSON.parse(localStorage.getItem('gkps-display') || 'null');"
            " return s && s.screen === 1; }", timeout=8000)
        context.close()

    # ---------- FR-012: other screen-count-changing edits -------------------------

    def test_song_verse_removal_lands_by_decision(self):
        context = self._context()
        dock = self._dock(context)
        self._expand(dock, 2)
        dock.locator('.entryli[data-index="2"] .screenerow').nth(2).click()   # verse 2 content
        dock.wait_for_function(
            "() => { const s = JSON.parse(localStorage.getItem('gkps-display') || 'null');"
            " return s && s.service === %d && s.screen === 8; }" % self.service.pk)
        self._hook(dock)
        songs.Verse.objects.filter(pk=self.v2.pk).update(is_deleted=True)
        self._update(dock)
        self._wait_fetches(dock, 1)
        # verse 2 is gone: the decision keeps the same lyric's verse 1, off the old
        # offset (2) into its screens — verse 1's rest row, index 7 (decide's own rule).
        dock.wait_for_function(
            "() => { const s = JSON.parse(localStorage.getItem('gkps-display') || 'null');"
            " return s && s.screen === 7; }", timeout=8000)
        context.close()

    def test_deleted_entry_falls_back(self):
        context = self._context()
        dock = self._dock(context)
        self._expand(dock, 2)                                                 # the song entry
        dock.locator('.entryli[data-index="2"] .screenerow').nth(2).click()   # verse 2 content (8)
        dock.wait_for_function(
            "() => { const s = JSON.parse(localStorage.getItem('gkps-display') || 'null');"
            " return s && s.service === %d && s.screen === 8; }" % self.service.pk)
        self._hook(dock)
        tatib.ServiceEntry.objects.filter(pk=self.song_entry.pk).delete()
        self._update(dock)
        self._wait_fetches(dock, 1)
        dock.wait_for_function(
            "() => document.querySelectorAll('.entryli').length === 2", timeout=8000)
        # decide(): the list is now shorter than the live index, so the removed entry's
        # own screen is the fallen one; the previous projectable entry's first screen is
        # the landing ('Berkat', index 4 in the new list's 6 screens).
        dock.wait_for_function(
            "() => { const s = JSON.parse(localStorage.getItem('gkps-display') || 'null');"
            " return s && s.screen === 4; }", timeout=8000)
        context.close()


def date_2027():
    from datetime import date
    return date(2027, 1, 10)
