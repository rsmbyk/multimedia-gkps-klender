"""Spec 258: stale-page invalidation and sidebar reconciliation in a real browser."""
import re
import unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import date

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.db import connections
from django.test import override_settings, tag
from django.urls import reverse

from multimedia.songs import models as songs
from multimedia.tatib import models as tatib

try:
    from tests.e2e.browser import sync_playwright
    HAS_PLAYWRIGHT = True
except ImportError:  # pragma: no cover
    HAS_PLAYWRIGHT = False


class Fixtures:
    def make_fixtures(self):
        self.book = songs.Book.objects.create(name='Kidung Harian', short_name='KH')
        self.song = songs.Song.objects.create(book=self.book, number=1, title='Satu')
        self.verse = songs.Verse.objects.create(song=self.song, number=1, lyric='Bait satu')
        self.verse2 = songs.Verse.objects.create(song=self.song, number=2, lyric='Bait dua')
        self.service = tatib.TataIbadah.objects.create(name='Ibadah', date=date(2026, 11, 1))
        tatib.TataIbadah.objects.filter(pk=self.service.pk).update(version=5)
        self.entry = tatib.ServiceEntry.objects.create(
            tatib=self.service, kind=tatib.ServiceEntryKind.TEXT, order_number=1,
            title='Votum', text='Pertolongan kita')
        self.entry2 = tatib.ServiceEntry.objects.create(
            tatib=self.service, kind=tatib.ServiceEntryKind.TEXT, order_number=2,
            title='Doa', text='Amin')
        self.song_entry = tatib.ServiceEntry.objects.create(
            tatib=self.service, kind=tatib.ServiceEntryKind.SONG, order_number=3,
            song=songs.Song.objects.create(book=self.book, title='Lagu Judul'),
            verses=[])
        self.titled_song = self.song_entry.song
        self.titled_verse = songs.Verse.objects.create(
            song=self.titled_song, number=1, lyric='Bait judul')
        self.song_entry.verses = [self.titled_verse.pk]
        self.song_entry.save(update_fields=['verses'])
        self.template = tatib.TataIbadah.objects.create(name='Template Ibadah')
        tatib.TataIbadah.objects.filter(pk=self.template.pk).update(version=5)
        tatib.ServiceEntry.objects.create(
            tatib=self.template, kind=tatib.ServiceEntryKind.TEXT, order_number=1,
            title='Slot Template', text='Isi template')


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class LiveReadingFreshnessE2ETests(Fixtures, StaticLiveServerTestCase):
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

    def _page(self, url):
        page = self.browser.new_page(viewport={'width': 1440, 'height': 900},
                                     device_scale_factor=1)
        page.add_init_script('window.GKPS_FRESHNESS_INTERVAL = 100;')
        page.add_init_script("window.__animations = []; document.addEventListener('animationstart', e => window.__animations.push(e.animationName), true);")
        page.goto(self.live_server_url + url)
        page.wait_for_selector('#read', state='attached')
        return page

    def _stale_baseline(self, page):
        page.evaluate("""() => {
          const read = document.getElementById('read');
          read.dataset.pageVersion = String(Number(read.dataset.pageVersion) - 1);
        }""")

    def test_version_ahead_updates_the_service_page_in_place(self):
        page = self._page(reverse('web-tatib-service', args=[self.service.pk]))
        self._stale_baseline(page)
        page.wait_for_function(
            "v => Number(document.getElementById('read').dataset.pageVersion) === v",
            arg=5, timeout=5000)
        state = page.evaluate("""() => ({
          stale: document.documentElement.dataset.pageStale || '',
          badgeHidden: document.getElementById('freshnessBadge').hidden,
          disabled: Array.from(document.querySelectorAll('#read button'))
            .filter(b => b.disabled && !b.closest('#readingHistory')).length
        })""")
        self.assertEqual(state['stale'], '')
        self.assertTrue(state['badgeHidden'])
        self.assertEqual(state['disabled'], 0)
        page.close()

    def _bump(self, model, pk):
        def work():
            try:
                row = model.objects.get(pk=pk)
                row.version += 1
                row.save(update_fields=['version'])
            finally:
                connections.close_all()
        with ThreadPoolExecutor(max_workers=1) as pool:
            pool.submit(work).result()

    def _navigate_to_service(self, page):
        url = self.live_server_url + reverse('web-tatib-service', args=[self.service.pk])
        page.evaluate("(u) => window.gkpsNavigate(u, {kind: 'service'})", url)
        page.wait_for_function(
            "() => { const r = document.getElementById('read');"
            " return r && r.dataset.pageKind === 'service'"
            " && r.dataset.pageId === '%d'; }" % self.service.pk, timeout=5000)

    def test_inplace_navigation_tracks_the_service_now_on_stage(self):
        # Owner's phone (spec 258): freshness polls the record now on stage, not the
        # node it loaded with. Spec 324: a difference updates the page in place.
        page = self._page(reverse('web-song', args=[self.song.pk]))
        self._navigate_to_service(page)
        self._bump(songs.Song, self.song.pk)  # the record just left: no update
        page.wait_for_timeout(700)
        self.assertEqual(
            int(page.locator('#read').get_attribute('data-page-version')), 5)
        self._bump(tatib.TataIbadah, self.service.pk)  # the record on stage: updates
        page.wait_for_function(
            "v => Number(document.getElementById('read').dataset.pageVersion) === v",
            arg=6, timeout=5000)
        page.close()

    def test_service_opened_from_the_list_page_is_tracked(self):
        # The list page's stage carries no version; opening a service from
        # it in place must still start tracking that service.
        page = self._page(reverse('web-tatib'))
        self._navigate_to_service(page)
        self._bump(tatib.TataIbadah, self.service.pk)
        page.wait_for_function(
            "v => Number(document.getElementById('read').dataset.pageVersion) === v",
            arg=6, timeout=5000)
        page.close()

    def test_update_keeps_an_open_dialog(self):
        # Spec 324 FR-005: the update applies behind the dialog; the dialog stays.
        page = self._page(reverse('web-tatib-service', args=[self.service.pk]))
        page.eval_on_selector('[data-entry-edit]', 'el => el.click()')
        page.wait_for_selector('#editorModal[open]')
        self._stale_baseline(page)
        page.wait_for_function(
            "v => Number(document.getElementById('read').dataset.pageVersion) === v",
            arg=5, timeout=5000)
        self.assertTrue(page.evaluate("document.getElementById('editorModal').open"))
        self.assertTrue(page.locator('#freshnessBadge').is_hidden())
        page.close()

    def test_reload_swaps_content_without_browser_navigation(self):
        # Spec 324 FR-006/FR-007: the badge is the fallback of a failed update; its
        # Reload button still swaps the page in place, without a browser navigation.
        page = self._page(reverse('web-tatib-service', args=[self.service.pk]))
        pattern = re.compile(r'/tatib/%d/(\?.*)?$' % self.service.pk)
        page.route(pattern, lambda route: route.fulfill(status=500, body='down'))
        self._stale_baseline(page)
        page.wait_for_selector('#freshnessBadge:not([hidden])', timeout=5000)
        self.assertEqual(page.evaluate("document.documentElement.dataset.pageStale"), 'true')
        page.unroute(pattern)
        page.evaluate("window.__sameDocument = document")
        page.eval_on_selector('#freshnessBadge button', 'el => el.click()')
        page.wait_for_selector('#freshnessBadge[hidden]', state='attached', timeout=5000)
        self.assertTrue(page.evaluate("window.__sameDocument === document"))
        self.assertIsNone(page.evaluate("document.documentElement.dataset.pageStale || null"))
        page.close()

    def test_sidebar_inserts_a_new_service_with_animation(self):
        page = self._page(reverse('web-tatib'))
        with ThreadPoolExecutor(max_workers=1) as pool:
            pool.submit(tatib.TataIbadah.objects.create,
                        name='Ibadah Baru', date=date(2026, 11, 8)).result()
        page.wait_for_function(
            "() => Array.from(document.querySelectorAll('#panelBody a')).some(a => a.textContent.includes('Ibadah Baru'))",
            timeout=5000)
        page.wait_for_timeout(80)
        running = page.evaluate("window.__animations")
        self.assertIn('freshness-row-in', running)
        page.close()

    def _mark_stale(self, page):
        page.evaluate("""() => {
          document.documentElement.dataset.pageStale = 'true';
          document.getElementById('freshnessBadge').hidden = false;
        }""")

    def test_home_navigation_to_service_reload_and_cross_section_resets_stale_state(self):
        page = self._page(reverse('web-index'))
        page.locator('.rail [data-panel="tatib"]').click()
        page.locator(f'#panelBody a[href="/tatib/{self.service.pk}/"]').click()
        page.wait_for_selector('#read[data-page-kind="service"]')
        self._mark_stale(page)

        page.locator('#panel .panel__mode').click()
        page.wait_for_timeout(150)
        self.assertFalse(page.locator('#freshnessBadge').is_hidden())

        page.locator('.rail [data-panel="kidung"]').click()
        page.wait_for_timeout(150)
        self.assertFalse(page.locator('#freshnessBadge').is_hidden())

        page.locator('#panelBody a').first.click()
        page.locator('#chList a').first.click()
        page.wait_for_selector('#read[data-page-kind="song"]')
        self.assertTrue(page.locator('#freshnessBadge').is_hidden())
        self.assertIsNone(page.evaluate("document.documentElement.dataset.pageStale || null"))

        page.locator('.rail [data-panel="tatib"]').click()
        page.locator(f'#panelBody a[href="/tatib/{self.service.pk}/"]').click()
        page.wait_for_selector('#read[data-page-kind="service"]')
        self._mark_stale(page)
        self.assertFalse(page.locator('#freshnessBadge').is_hidden())
        page.eval_on_selector('#freshnessBadge [data-freshness-reload]', 'el => el.click()')
        page.wait_for_selector('#freshnessBadge[hidden]', state='attached', timeout=5000)
        page.wait_for_timeout(350)
        self.assertTrue(page.locator('#freshnessBadge').is_hidden())
        self.assertIsNone(page.evaluate("document.documentElement.dataset.pageStale || null"))
        page.close()

    def test_template_page_polls_template_kind_without_404_and_detects_external_edit(self):
        page = self._page(reverse('web-tatib-service', args=[self.template.pk]) + '?mode=template')
        statuses = []
        page.on('response', lambda resp: statuses.append((resp.url, resp.status))
                if '/freshness/page/' in resp.url else None)
        page.wait_for_selector('#read[data-page-kind="template"]')
        with page.expect_response(
            lambda resp: '/freshness/page/' in resp.url and 'kind=template' in resp.url,
            timeout=5000,
        ) as resp_info:
            pass
        self.assertEqual(resp_info.value.status, 200)
        self.assertFalse(any(status == 404 for _, status in statuses))
        self._stale_baseline(page)
        page.wait_for_function(
            "v => Number(document.getElementById('read').dataset.pageVersion) === v",
            arg=5, timeout=5000)
        self.assertTrue(page.locator('#freshnessBadge').is_hidden())
        page.close()

    def test_delayed_or_malformed_freshness_poll_never_falsely_invalidates(self):
        page = self.browser.new_page(viewport={'width': 1440, 'height': 900},
                                     device_scale_factor=1)
        page.add_init_script("""
          window.GKPS_FRESHNESS_INTERVAL = 100;
          window.__holdServicePoll = false;
          window.__servicePollPending = false;
          const origFetch = window.fetch;
          window.fetch = function (url, init) {
            if (window.__holdServicePoll && String(url).includes('/freshness/page/?kind=service')) {
              window.__servicePollPending = true;
              return new Promise((resolve) => {
                window.__resolveServicePoll = (version) => {
                  window.__servicePollPending = false;
                  resolve(new Response(JSON.stringify({ version }), {
                    status: 200,
                    headers: { 'Content-Type': 'application/json' },
                  }));
                };
              });
            }
            return origFetch.apply(this, arguments);
          };
        """)
        page.route('**/freshness/page/?kind=service**', lambda route: (
            route.fulfill(status=200, content_type='application/json', body='{"version": null}')
        ))
        page.goto(self.live_server_url + reverse('web-tatib-service', args=[self.service.pk]))
        page.wait_for_selector('#read[data-page-kind="service"]')
        with page.expect_response(
            lambda resp: '/freshness/page/' in resp.url and 'kind=service' in resp.url,
            timeout=5000,
        ):
            pass
        self.assertTrue(page.locator('#freshnessBadge').is_hidden())

        page.unroute('**/freshness/page/?kind=service**')
        page.evaluate('window.__holdServicePoll = true')
        page.wait_for_function('() => window.__servicePollPending === true', timeout=5000)
        page.locator('.rail [data-panel="kidung"]').click()
        page.locator('#panelBody a').first.click()
        page.locator('#chList a').first.click()
        page.wait_for_selector('#read[data-page-kind="song"]')
        page.evaluate('() => window.__resolveServicePoll && window.__resolveServicePoll(99)')
        page.wait_for_timeout(250)
        self.assertTrue(page.locator('#freshnessBadge').is_hidden())
        page.close()

    def test_delayed_freshness_poll_never_invalidates_during_editor_saved_refresh(self):
        page = self.browser.new_page(viewport={'width': 1440, 'height': 900},
                                     device_scale_factor=1)
        page.add_init_script("""
          window.GKPS_FRESHNESS_INTERVAL = 100;
          window.__holdServicePoll = false;
          window.__servicePollPending = false;
          const origFetch = window.fetch;
          window.fetch = function (url, init) {
            if (window.__holdServicePoll && String(url).includes('/freshness/page/?kind=service')) {
              window.__servicePollPending = true;
              return new Promise((resolve) => {
                window.__resolveServicePoll = (version) => {
                  window.__servicePollPending = false;
                  resolve(new Response(JSON.stringify({ version }), {
                    status: 200,
                    headers: { 'Content-Type': 'application/json' },
                  }));
                };
              });
            }
            return origFetch.apply(this, arguments);
          };
        """)
        page.goto(self.live_server_url + reverse('web-tatib-service', args=[self.service.pk]))
        page.wait_for_selector('#read[data-page-kind="service"]')
        page.evaluate('window.__holdServicePoll = true')
        page.wait_for_function('() => window.__servicePollPending === true', timeout=5000)
        edit_btn = page.locator(f'#panelBody [data-editor-open="tatib"][data-editor-id="{self.service.pk}"]')
        edit_btn.locator('xpath=ancestor::li[1]').hover()
        edit_btn.click()
        page.wait_for_selector('#editorModal[open]')
        page.locator('#editorModal input[name="name"]').fill('Ibadah Editor Saved')
        page.locator('#editorModal button[type="submit"]').click()
        page.wait_for_function("() => { const m = document.getElementById('editorModal'); return m && !m.open; }")
        page.wait_for_function(
            "() => document.getElementById('readName') && document.getElementById('readName').textContent.includes('Ibadah Editor Saved')",
            timeout=5000)
        page.evaluate('window.__holdServicePoll = false')
        page.evaluate('() => window.__resolveServicePoll && window.__resolveServicePoll(99)')
        page.wait_for_timeout(250)
        self.assertTrue(page.locator('#freshnessBadge').is_hidden())
        page.close()

    def test_single_operator_entry_reorder_syncs_baseline_across_polls(self):
        page = self._page(reverse('web-tatib-service', args=[self.service.pk]))
        initial_ver = int(page.locator('#read').get_attribute('data-page-version'))
        grip = page.locator('[data-move-grip]').first
        grip.focus()
        grip.press('ArrowDown')
        page.wait_for_function(
            f"() => Number(document.getElementById('read').dataset.pageVersion) === {initial_ver + 1}",
            timeout=5000)
        page.wait_for_timeout(350)
        self.assertTrue(page.locator('#freshnessBadge').is_hidden())
        page.close()

    def test_single_operator_verse_reorder_syncs_baseline_across_polls(self):
        page = self._page(reverse('web-song', args=[self.song.pk]))
        initial_ver = int(page.locator('#read').get_attribute('data-page-version'))
        grip = page.locator('.v__grip').first
        grip.focus()
        grip.press('ArrowDown')
        page.wait_for_function(
            f"() => Number(document.getElementById('read').dataset.pageVersion) === {initial_ver + 1}",
            timeout=5000)
        page.wait_for_timeout(350)
        self.assertTrue(page.locator('#freshnessBadge').is_hidden())
        page.close()

    def test_from_server_uses_no_store_and_pageshow_persisted_quietly_refreshes(self):
        page = self._page(reverse('web-tatib-service', args=[self.service.pk]))
        page.evaluate("""() => {
          window.__fetchCaches = [];
          const origFetch = window.fetch;
          window.fetch = function (url, init) {
            window.__fetchCaches.push([String(url), init && init.cache]);
            return origFetch.apply(this, arguments);
          };
        }""")
        def update_service_in_worker():
            try:
                tatib.TataIbadah.objects.filter(pk=self.service.pk).update(
                    name='Ibadah Updated', version=self.service.version + 1)
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=1) as pool:
            pool.submit(update_service_in_worker).result()
        page.evaluate("""() => {
          const ev = new Event('pageshow');
          Object.defineProperty(ev, 'persisted', { value: true });
          window.dispatchEvent(ev);
        }""")
        page.wait_for_function(
            "() => document.getElementById('readName') && document.getElementById('readName').textContent.includes('Ibadah Updated')",
            timeout=5000)
        caches = page.evaluate("window.__fetchCaches")
        self.assertTrue(any(f'/tatib/{self.service.pk}/' in url and cache == 'no-store'
                            for url, cache in caches))
        self.assertTrue(page.locator('#freshnessBadge').is_hidden())
        page.close()

    def test_cross_section_song_edit_updates_open_service_stage_and_keeps_kidung_sidebar(self):
        page = self._page(reverse('web-tatib-service', args=[self.service.pk]))
        page.locator('.rail [data-panel="kidung"]').click()
        page.locator(f'#panelBody a[href="/songs/book/{self.book.pk}/"]').click()
        page.wait_for_selector(
            f'#chList [data-editor-open="song"][data-editor-id="{self.titled_song.pk}"]')
        edit_btn = page.locator(
            f'#chList [data-editor-open="song"][data-editor-id="{self.titled_song.pk}"]')
        edit_btn.locator('xpath=ancestor::li[1]').hover()
        edit_btn.click()
        page.wait_for_selector('#editorModal[open]')
        page.locator('#editorModal input[name="title"]').fill('Lagu Judul Revised')
        page.locator('#editorModal button[type="submit"]').click()
        page.wait_for_function("() => { const m = document.getElementById('editorModal'); return m && !m.open; }")
        page.wait_for_function(
            "() => document.getElementById('readBody') && document.getElementById('readBody').textContent.includes('Lagu Judul Revised')",
            timeout=5000)
        self.service.refresh_from_db()
        self.assertEqual(page.evaluate("document.documentElement.dataset.section"), 'kidung')
        self.assertEqual(int(page.locator('#read').get_attribute('data-page-version')), self.service.version)
        page.wait_for_timeout(350)
        self.assertTrue(page.locator('#freshnessBadge').is_hidden())
        page.close()
