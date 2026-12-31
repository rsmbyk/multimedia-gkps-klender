"""Spec 324: an open service/template/song page updates itself in place when it changed elsewhere."""
import unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import date

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.db import connections
from django.db.models import F
from django.test import override_settings, tag
from django.urls import reverse

from multimedia.songs import models as songs
from multimedia.tatib import models as tatib

try:
    from tests.e2e.browser import sync_playwright
    HAS_PLAYWRIGHT = True
except ImportError:  # pragma: no cover
    HAS_PLAYWRIGHT = False


PAGE_GATE = """
  window.GKPS_FRESHNESS_INTERVAL = 100;
  window.__holdPageFetch = false;
  window.__pageFetchPending = false;
  window.__pageFetches = 0;
  (function () {
    var orig = window.fetch;
    window.fetch = function (url, init) {
      var href = String(url);
      var pageRequest = init && init.cache === 'no-store'
        && href.indexOf(window.location.pathname) === 0;
      if (pageRequest) window.__pageFetches += 1;
      if (pageRequest && window.__holdPageFetch) {
        var args = arguments;
        window.__pageFetchPending = true;
        return new Promise(function (resolve, reject) {
          window.__releasePageFetch = function () {
            window.__pageFetchPending = false;
            window.__holdPageFetch = false;
            orig.apply(window, args).then(resolve, reject);
          };
        });
      }
      return orig.apply(this, arguments);
    };
  })();
"""

STATE = """() => {
  const read = document.getElementById('read');
  const badge = document.getElementById('freshnessBadge');
  const span = badge ? badge.querySelector('span') : null;
  const modal = document.getElementById('editorModal');
  return {
    version: read ? read.dataset.pageVersion : null,
    badgeHidden: badge ? badge.hidden : null,
    badgeText: span ? span.textContent : '',
    stale: document.documentElement.dataset.pageStale || '',
    disabled: read ? Array.from(read.querySelectorAll('button'))
      .filter(b => b.disabled && !b.closest('#readingHistory')).length : -1,
    modalOpen: modal ? modal.open : false,
    pageFetches: window.__pageFetches,
    historyLength: window.history.length,
    sameDocument: window.__sameDocument === document,
    bodyText: document.getElementById('readBody') ? document.getElementById('readBody').textContent : ''
  };
}"""


class FreshnessFixtures:
    def make_fixtures(self):
        self.book = songs.Book.objects.create(name='Kidung Harian', short_name='KH')
        self.song = songs.Song.objects.create(book=self.book, number=1, title='Satu')
        self.verse = songs.Verse.objects.create(song=self.song, number=1, lyric='Bait satu')
        self.service = tatib.TataIbadah.objects.create(name='Ibadah', date=date(2026, 11, 1))
        self.service_version = 5
        tatib.TataIbadah.objects.filter(pk=self.service.pk).update(version=self.service_version)
        self.entry = tatib.ServiceEntry.objects.create(
            tatib=self.service, kind=tatib.ServiceEntryKind.TEXT, order_number=1,
            title='Votum', text='Pertolongan kita datang dari Tuhan.')
        self.entry2 = tatib.ServiceEntry.objects.create(
            tatib=self.service, kind=tatib.ServiceEntryKind.TEXT, order_number=2,
            title='Doa', text='Amin.')
        self.template = tatib.TataIbadah.objects.create(name='Template Ibadah')
        tatib.TataIbadah.objects.filter(pk=self.template.pk).update(version=5)
        self.template_entry = tatib.ServiceEntry.objects.create(
            tatib=self.template, kind=tatib.ServiceEntryKind.TEXT, order_number=1,
            title='Slot Template', text='Isi template')

    # --- helpers ---------------------------------------------------------------

    def _service_url(self, pk=None):
        return self.live_server_url + reverse('web-tatib-service', args=[pk or self.service.pk])

    def _open(self, url):
        page = self.browser.new_page(viewport={'width': 1440, 'height': 900}, device_scale_factor=1)
        page.add_init_script(PAGE_GATE)
        page.goto(url)
        page.wait_for_selector('#read', state='attached')
        return page

    def _state(self, page):
        return page.evaluate(STATE)

    def _wait_version(self, page, version, timeout=5000):
        page.wait_for_function(
            "v => { const r = document.getElementById('read');"
            " return !!r && Number(r.dataset.pageVersion) === v; }", arg=int(version), timeout=timeout)

    def _work(self, callback):
        def run():
            try:
                callback()
            finally:
                connections.close_all()
        with ThreadPoolExecutor(max_workers=1) as pool:
            pool.submit(run).result()

    def _edit_service(self, name=None):
        """Another computer edits the service: bump its version, maybe its name."""
        def work():
            if name:
                tatib.TataIbadah.objects.filter(pk=self.service.pk).update(
                    name=name, version=F('version') + 1)
            else:
                tatib.TataIbadah.objects.filter(pk=self.service.pk).update(version=F('version') + 1)
        self._work(work)

    def _bump_version(self, model, pk):
        self._work(lambda: model.objects.filter(pk=pk).update(version=F('version') + 1))


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class FreshnessInPlaceE2ETests(FreshnessFixtures, StaticLiveServerTestCase):
    def setUp(self):
        super().setUp()
        self.make_fixtures()
        self.playwright = sync_playwright().start()
        try:
            self.browser = self.playwright.chromium.launch()
        except Exception as error:  # pragma: no cover
            self.playwright.stop()
            raise unittest.SkipTest(f'playwright browser unavailable: {error}')

    def tearDown(self):
        if getattr(self, 'browser', None):
            self.browser.close()
        if getattr(self, 'playwright', None):
            self.playwright.stop()
        super().tearDown()

    # --- US1: the page updates itself in place ---------------------------------

    def test_version_ahead_swaps_the_page_in_place(self):
        page = self._open(self._service_url())
        page.evaluate("window.__sameDocument = document")
        self._edit_service(name='Ibadah In Place')
        self._wait_version(page, self.service_version + 1)
        page.wait_for_function(
            "() => document.getElementById('readName') && "
            "document.getElementById('readName').textContent.includes('Ibadah In Place')", timeout=5000)
        state = self._state(page)
        self.assertTrue(state['sameDocument'])
        self.assertEqual(state['stale'], '')
        self.assertTrue(state['badgeHidden'])
        page.close()

    def test_same_version_leaves_the_page_alone(self):
        page = self._open(self._service_url())
        page.wait_for_timeout(500)          # several poll intervals, nothing changed
        state = self._state(page)
        self.assertEqual(state['pageFetches'], 0)
        self.assertTrue(state['badgeHidden'])
        self.assertEqual(state['stale'], '')
        page.close()

    def test_no_stale_state_and_no_disabled_controls(self):
        page = self._open(self._service_url())
        page.evaluate("window.__holdPageFetch = true")
        self._edit_service(name='Ibadah Dst')
        page.wait_for_function("() => window.__pageFetchPending === true", timeout=5000)
        during = self._state(page)
        self.assertFalse(during['badgeHidden'])
        self.assertIn('updating', during['badgeText'].lower())
        self.assertEqual(during['stale'], '')
        self.assertEqual(during['disabled'], 0)
        page.evaluate("window.__releasePageFetch && window.__releasePageFetch()")
        self._wait_version(page, self.service_version + 1)
        after = self._state(page)
        self.assertTrue(after['badgeHidden'])
        self.assertEqual(after['stale'], '')
        self.assertEqual(after['disabled'], 0)
        page.close()

    def test_update_adds_no_history_entry(self):
        page = self._open(self._service_url())
        before = page.evaluate("window.history.length")
        self._edit_service(name='Ibadah Tanpa Riwayat')
        self._wait_version(page, self.service_version + 1)
        self.assertEqual(page.evaluate("window.history.length"), before)
        page.close()

    def test_badge_says_updating_then_hides(self):
        page = self._open(self._service_url())
        page.evaluate("window.__holdPageFetch = true")
        self._edit_service(name='Ibadah Badge')
        page.wait_for_function("() => window.__pageFetchPending === true", timeout=5000)
        during = self._state(page)
        self.assertFalse(during['badgeHidden'])
        self.assertIn('edited elsewhere', during['badgeText'].lower())
        self.assertIn('updating', during['badgeText'].lower())
        page.evaluate("window.__releasePageFetch && window.__releasePageFetch()")
        self._wait_version(page, self.service_version + 1)
        page.wait_for_function("() => document.getElementById('freshnessBadge').hidden", timeout=5000)
        after = self._state(page)
        self.assertEqual(after['badgeText'].strip(), 'This page was edited elsewhere.')
        page.close()

    def test_template_and_song_pages_update_in_place(self):
        template_url = (self.live_server_url
                        + reverse('web-tatib-service', args=[self.template.pk]) + '?mode=template')
        page = self._open(template_url)
        page.wait_for_selector('#read[data-page-kind="template"]')
        self._bump_version(tatib.TataIbadah, self.template.pk)
        self._wait_version(page, 6)
        state = self._state(page)
        self.assertTrue(state['badgeHidden'])
        self.assertEqual(state['stale'], '')
        page.close()

        page = self._open(self.live_server_url + reverse('web-song', args=[self.song.pk]))
        page.wait_for_selector('#read[data-page-kind="song"]')
        before = int(page.locator('#read').get_attribute('data-page-version'))
        self._bump_version(songs.Song, self.song.pk)
        self._wait_version(page, before + 1)
        state = self._state(page)
        self.assertTrue(state['badgeHidden'])
        self.assertEqual(state['stale'], '')
        page.close()

    # --- US2: the operator's place and work survive ---------------------------

    def test_place_cue_and_undo_history_survive_the_update(self):
        page = self._open(self._service_url())
        page.eval_on_selector('[data-entry-edit]', 'el => el.click()')
        page.wait_for_selector('#editorModal[open]')
        page.locator('#editorModal textarea[name="text"]').fill('Pertolongan kita datang dari Tuhan. (diedit)')
        page.locator('#editorModal button[type="submit"]').click()
        page.wait_for_function("() => { const m = document.getElementById('editorModal'); return m && !m.open; }")
        page.wait_for_function(
            "() => document.getElementById('readBody').textContent.includes('(diedit)')", timeout=5000)
        page.wait_for_function(
            "() => { const h = document.getElementById('readingHistory'); return !!h && !h.hidden; }",
            timeout=5000)
        after_save = int(page.locator('#read').get_attribute('data-page-version'))
        # another computer edits entry 2; the open page updates in place
        def work():
            tatib.ServiceEntry.objects.filter(pk=self.entry2.pk).update(
                text='Amin, amin.', version=F('version') + 1)
            tatib.TataIbadah.objects.filter(pk=self.service.pk).update(version=F('version') + 1)
        self._work(work)
        self._wait_version(page, after_save + 1)
        page.wait_for_function(
            "() => document.getElementById('readBody').textContent.includes('Amin, amin.')", timeout=5000)
        page.wait_for_function(
            "() => { const h = document.getElementById('readingHistory'); return !!h && !h.hidden; }",
            timeout=5000)
        self.assertEqual(page.evaluate("document.querySelectorAll('.target-flash').length"), 0)
        page.close()

    def test_dialog_stays_open_and_keeps_typed_text(self):
        page = self._open(self._service_url())
        page.eval_on_selector('[data-entry-edit]', 'el => el.click()')
        page.wait_for_selector('#editorModal[open]')
        page.locator('#editorModal textarea[name="text"]').fill('Teks yang sedang saya ketik.')
        self._edit_service(name='Ibadah Lain')
        self._wait_version(page, self.service_version + 1)
        page.wait_for_function("() => document.getElementById('freshnessBadge').hidden", timeout=5000)
        state = self._state(page)
        self.assertTrue(state['modalOpen'])
        self.assertEqual(
            page.locator('#editorModal textarea[name="text"]').input_value(),
            'Teks yang sedang saya ketik.')
        self.assertEqual(state['stale'], '')
        page.close()

    def test_dialog_closes_when_its_entry_is_removed(self):
        page = self._open(self._service_url())
        page.eval_on_selector('[data-entry-edit]', 'el => el.click()')
        page.wait_for_selector('#editorModal[open]')
        entry_pk = self.entry.pk

        def work():
            tatib.ServiceEntry.objects.filter(pk=entry_pk).delete()
            tatib.TataIbadah.objects.filter(pk=self.service.pk).update(version=F('version') + 1)
        self._work(work)
        page.wait_for_function("() => !document.getElementById('editorModal').open", timeout=5000)
        self._wait_version(page, self.service_version + 1)
        self.assertFalse(self._state(page)['modalOpen'])
        page.close()

    def test_pending_write_and_save_refresh_skip_the_update(self):
        page = self._open(self._service_url())
        page.evaluate(
            "() => document.dispatchEvent(new CustomEvent('freshness:write', {detail: {pending: true}}))")
        self._edit_service(name='Ibadah Tertunda')
        page.wait_for_timeout(450)
        held = self._state(page)
        self.assertTrue(held['badgeHidden'])
        self.assertEqual(held['pageFetches'], 0)
        self.assertEqual(held['version'], str(self.service_version))
        page.evaluate(
            "() => document.dispatchEvent(new CustomEvent('freshness:write', {detail: {pending: false}}))")
        self._wait_version(page, self.service_version + 1)
        page.close()

    def test_malformed_or_failed_poll_changes_nothing(self):
        page = self._open(self._service_url())
        page.route('**/freshness/page/?kind=service**',
                   lambda route: route.fulfill(status=200, content_type='application/json',
                                               body='{"version": "bukan angka"}'))
        page.wait_for_timeout(450)
        state = self._state(page)
        self.assertTrue(state['badgeHidden'])
        self.assertEqual(state['stale'], '')
        self.assertEqual(state['pageFetches'], 0)
        page.unroute('**/freshness/page/?kind=service**')
        page.route('**/freshness/page/?kind=service**',
                   lambda route: route.fulfill(status=500, body='boom'))
        page.wait_for_timeout(450)
        state = self._state(page)
        self.assertTrue(state['badgeHidden'])
        self.assertEqual(state['stale'], '')
        page.unroute('**/freshness/page/?kind=service**')
        page.close()

    def test_navigating_away_discards_the_update_answer(self):
        page = self._open(self._service_url())
        page.evaluate("window.__holdPageFetch = true")
        self._edit_service(name='Ibadah Ditinggal')
        page.wait_for_function("() => window.__pageFetchPending === true", timeout=5000)
        song_url = self.live_server_url + reverse('web-song', args=[self.song.pk])
        page.evaluate("u => window.gkpsNavigate(u, {kind: 'song'})", song_url)
        page.wait_for_selector('#read[data-page-kind="song"]', timeout=5000)
        page.evaluate("window.__releasePageFetch && window.__releasePageFetch()")
        page.wait_for_timeout(500)
        state = self._state(page)
        self.assertEqual(state['stale'], '')
        self.assertTrue(state['badgeHidden'])
        page.close()

    def test_version_ahead_again_mid_update_wins(self):
        page = self._open(self._service_url())
        page.evaluate("window.__holdPageFetch = true")
        self._edit_service(name='Ibadah Satu')
        page.wait_for_function("() => window.__pageFetchPending === true", timeout=5000)
        self._edit_service(name='Ibadah Dua')      # version moved ahead again
        page.evaluate("window.__releasePageFetch && window.__releasePageFetch()")
        self._wait_version(page, self.service_version + 2)
        page.wait_for_function(
            "() => document.getElementById('readName') && "
            "document.getElementById('readName').textContent.includes('Ibadah Dua')", timeout=5000)
        self.assertTrue(self._state(page)['badgeHidden'])
        page.close()

    def test_same_content_bump_is_harmless(self):
        page = self._open(self._service_url())
        text_before = self._state(page)['bodyText']
        self._edit_service()
        self._wait_version(page, self.service_version + 1)
        page.wait_for_function("() => document.getElementById('freshnessBadge').hidden", timeout=5000)
        state = self._state(page)
        self.assertEqual(state['stale'], '')
        self.assertEqual(state['bodyText'], text_before)
        page.close()

    def test_list_only_navigation_keeps_freshness_state(self):
        page = self._open(self._service_url())
        page.evaluate("""() => {
          document.documentElement.dataset.pageStale = 'true';
          document.getElementById('freshnessBadge').hidden = false;
        }""")
        page.locator('#panel .panel__mode').click()
        page.wait_for_timeout(200)
        kept = self._state(page)
        self.assertEqual(kept['stale'], 'true')
        self.assertFalse(kept['badgeHidden'])
        page.evaluate("u => window.gkpsNavigate(u, {kind: 'service'})", self._service_url())
        page.wait_for_function("() => document.getElementById('freshnessBadge').hidden", timeout=5000)
        cleared = self._state(page)
        self.assertEqual(cleared['stale'], '')
        page.close()
