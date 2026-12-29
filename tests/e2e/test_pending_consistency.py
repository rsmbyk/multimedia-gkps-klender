"""Spec 295: one placeholder per destination, however it is requested.

The gap cases: an in-place refresh of the open page, a search-result click into
a song/service, a search refresh, a direct Media Library open, supersede/failure
and reduced motion. The module models tests/e2e/test_navigation_pending.py.
"""

import unittest
import uuid
from datetime import date
from urllib.parse import quote

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import override_settings, tag

from multimedia.bible import models as bible
from multimedia.songs import models as songs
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
class PendingConsistencyE2ETests(StaticLiveServerTestCase):
    def setUp(self):
        super().setUp()
        language = bible.Language.objects.create(name='Indonesia')
        version = bible.Version.objects.create(lang=language, name='TB', abbreviation='TB')
        self.book = bible.Book.objects.create(
            name='Kej', testament='old', number_of_chapters=2)
        translation = bible.BookTranslation.objects.create(
            version=version, book=self.book, translation='Kejadian')
        for chapter in (1, 2):
            bible.Verse.objects.create(
                book_translation=translation, chapter=chapter, verse=1,
                text='Verse ' + str(chapter))
        self.songbook = songs.Book.objects.create(
            name='Kidung Uji', short_name='KU', is_hymn_book=True)
        self.song = songs.Song.objects.create(
            book=self.songbook, title='Alpha Uji', number=1)
        songs.Verse.objects.create(song=self.song, number=1, lyric='Lyric one')
        self.service = tatib.TataIbadah.objects.create(
            name='Ibadah Uji', date=date(2026, 12, 14), is_active=True)
        tatib.ServiceEntry.objects.create(
            tatib=self.service, order_number=1,
            kind=tatib.ServiceEntryKind.TEXT, text='First')

    def _start(self):
        playwright = sync_playwright().start()
        try:
            browser = playwright.chromium.launch()
        except Exception as error:  # pragma: no cover - depends on environment
            playwright.stop()
            raise unittest.SkipTest(f'playwright browser unavailable: {error}')
        return playwright, browser

    def _page(self, browser, url='', reduced_motion=False):
        page = browser.new_page(viewport={'width': 1440, 'height': 900})
        if reduced_motion:
            page.emulate_media(reduced_motion='reduce')
        page.goto(self.live_server_url + url)
        page.wait_for_load_state('networkidle')
        return page

    def _slow(self, page, latency=1800):
        cdp = page.context.new_cdp_session(page)
        cdp.send('Network.enable')
        cdp.send('Network.emulateNetworkConditions', {
            'offline': False,
            'latency': latency,
            'downloadThroughput': 10 * 1024 * 1024,
            'uploadThroughput': 10 * 1024 * 1024,
        })

    def _refresh(self, page):
        # A cache-buster keeps the in-page fetch off the memory cache, so the
        # CDP latency actually delays it and the pending state is observable.
        # The call is not returned, so page.evaluate does not await it.
        page.evaluate(
            "(q) => { window.gkpsNavigate(location.href + (location.href.indexOf('?') === -1 ? '?' : '&') + q, {kind:'refresh'}); }",
            '_gkps=' + uuid.uuid4().hex)

    def test_chapter_refresh_seeds_the_open_chapter(self):
        playwright, browser = self._start()
        page = self._page(browser, f'/bible/{self.book.pk}/1/')
        try:
            self._slow(page)
            self._refresh(page)
            expect(page.locator('#pvPh-bible')).to_be_visible(timeout=3000)
            ph = page.locator('#pvPh-bible')
            self.assertEqual(ph.locator('.pv-ph-name').inner_text(), 'Kejadian')
            self.assertEqual(ph.locator('.pv-ph-no').inner_text(), '1')
            self.assertEqual(ph.locator('p.v').count(), 5)
            expect(page.locator('.pv-placeholder')).to_have_count(0, timeout=10000)
            self.assertIsNone(page.locator('.stage').get_attribute('aria-busy'))
        finally:
            page.close()
            browser.close()
            playwright.stop()

    def test_song_search_result_uses_the_song_placeholder(self):
        playwright, browser = self._start()
        page = self._page(browser, '/search?q=' + quote(self.song.title))
        try:
            row = page.locator('.result-row[data-kind="songs"]:has-text("Alpha Uji")').first
            self.assertGreater(row.count(), 0, 'song result row not found')
            expected = row.locator('.result-row__title').inner_text()
            self._slow(page)
            row.click()
            expect(page.locator('#pvPh-song')).to_be_visible(timeout=3000)
            ph = page.locator('#pvPh-song')
            self.assertEqual(ph.locator('.pv-ph-name').inner_text(), expected)
            self.assertEqual(ph.locator('p.v').count(), 3)
            expect(page.locator('.pv-placeholder')).to_have_count(0, timeout=10000)
        finally:
            page.close()
            browser.close()
            playwright.stop()

    def test_service_search_result_uses_the_service_placeholder(self):
        playwright, browser = self._start()
        page = self._page(browser, '/search?q=' + quote(self.service.name))
        try:
            row = page.locator('.result-row[data-kind="tatib"]:has-text("Ibadah Uji")').first
            self.assertGreater(row.count(), 0, 'service result row not found')
            expected = row.locator('.result-row__title').inner_text()
            self._slow(page)
            row.click()
            expect(page.locator('#pvPh-tatib')).to_be_visible(timeout=3000)
            ph = page.locator('#pvPh-tatib')
            self.assertEqual(ph.locator('.pv-ph-name').inner_text(), expected)
            self.assertEqual(ph.locator('.pv-ph-eyebrow').text_content(), 'Tata Ibadah')
            self.assertEqual(ph.locator('.tatib__item').count(), 3)
            expect(page.locator('.pv-placeholder')).to_have_count(0, timeout=10000)
        finally:
            page.close()
            browser.close()
            playwright.stop()

    def test_search_refresh_uses_the_results_placeholder(self):
        playwright, browser = self._start()
        page = self._page(browser, '/search?q=' + quote(self.song.title))
        try:
            self._slow(page)
            self._refresh(page)
            expect(page.locator('#pvPh-results')).to_be_visible(timeout=3000)
            ph = page.locator('#pvPh-results')
            self.assertIn(self.song.title, ph.locator('.pv-ph-query').text_content())
            expect(page.locator('.pv-placeholder')).to_have_count(0, timeout=10000)
        finally:
            page.close()
            browser.close()
            playwright.stop()

    def test_media_direct_matches_the_rail_skeleton(self):
        playwright, browser = self._start()
        page = browser.new_page(viewport={'width': 1440, 'height': 900})
        # Hold the media companion's /v1 responses until the loading state is asserted;
        # the CDP latency alone does not reliably hold the cross-origin fetch.
        held_media = []
        def hold_media_files(route):
            held_media.append(route)
        page.route('**/v1/**', hold_media_files)
        self._slow(page)
        page.goto(self.live_server_url + '/media-library/', wait_until='commit')
        expect(page.locator('#mediaFileList .media-library__file[data-skeleton]')).to_have_count(3, timeout=10000)
        page.wait_for_load_state('domcontentloaded')
        rail = None
        try:
            self.assertEqual(page.locator('#mediaResultCount').text_content().strip(), 'Loading files…')
            self.assertTrue(page.locator('#mediaEmpty').is_hidden())
            direct = page.locator('#mediaFileList .media-library__file[data-skeleton]').first
            direct_signature = direct.evaluate("el => { var clone = el.cloneNode(true); clone.removeAttribute('data-skeleton'); return clone.outerHTML; }")
            for route in held_media:
                route.continue_()
            expect(page.locator('#mediaFileList .media-library__file[data-skeleton]')).to_have_count(0, timeout=10000)

            rail = browser.new_page(viewport={'width': 1440, 'height': 900})
            self._slow(rail)
            rail.goto(self.live_server_url + '/')
            rail.wait_for_load_state('load')
            rail.wait_for_timeout(500)
            rail.locator('#railMediaLibrary').click()
            expect(rail.locator('#pvPh-media-library')).to_be_visible(timeout=3000)
            self.assertEqual(rail.locator('#pvPh-media-library .media-library__file').count(), 3)
            rail_file = rail.locator('#pvPh-media-library .media-library__file').first
            self.assertEqual(rail_file.evaluate("el => el.outerHTML"), direct_signature)
        finally:
            if rail is not None:
                rail.close()
            page.close()
            browser.close()
            playwright.stop()

    def test_bible_search_result_uses_the_chapter_placeholder(self):
        playwright, browser = self._start()
        page = self._page(browser, '/search?q=' + quote('Verse 1'))
        try:
            row = page.locator('.result-row[data-kind="bible"]').first
            self.assertGreater(row.count(), 0, 'bible result row not found')
            self._slow(page)
            row.click()
            expect(page.locator('#pvPh-bible')).to_be_visible(timeout=3000)
            ph = page.locator('#pvPh-bible')
            # The row reference is parsed into book + chapter, not kept whole.
            self.assertEqual(ph.locator('.pv-ph-name').inner_text(), 'Kejadian')
            self.assertEqual(ph.locator('.pv-ph-no').inner_text(), '1')
            expect(page.locator('.pv-placeholder')).to_have_count(0, timeout=10000)
        finally:
            page.close()
            browser.close()
            playwright.stop()

    def test_pending_clears_on_settlement_and_supersede(self):
        playwright, browser = self._start()
        page = self._page(browser, f'/bible/{self.book.pk}/1/')
        try:
            self._slow(page)
            page.locator(f'a[href="/bible/{self.book.pk}/2/"]').first.click()
            expect(page.locator('#pvPh-bible')).to_be_visible(timeout=3000)
            self.assertEqual(page.locator('#pvPh-bible .pv-ph-no').inner_text(), '2')
            # The next click supersedes the in-flight fetch, so the pending
            # state retargets to chapter 1 and does not leave two placeholders.
            page.locator(f'a[href="/bible/{self.book.pk}/1/"]').first.click()
            expect(page.locator('#pvPh-bible .pv-ph-no')).to_have_text('1', timeout=3000)
            expect(page.locator('.pv-placeholder')).to_have_count(0, timeout=10000)
            self.assertIsNone(page.locator('.stage').get_attribute('aria-busy'))
        finally:
            page.close()
            browser.close()
            playwright.stop()

    def test_failure_falls_back_to_a_full_page_load(self):
        playwright, browser = self._start()
        page = self._page(browser, f'/bible/{self.book.pk}/1/')
        try:
            self._slow(page)

            def abort_fetch(route):
                if route.request.headers.get('x-requested-with') == 'fetch':
                    route.abort()
                else:
                    route.continue_()

            page.route(f'**/bible/{self.book.pk}/2/**', abort_fetch)
            page.locator(f'a[href="/bible/{self.book.pk}/2/"]').first.click()
            page.wait_for_function(
                r"(pk) => location.href.replace(/\/+$/, '').endsWith('/bible/' + pk + '/2')",
                arg=self.book.pk, timeout=8000)
            expect(page.locator('#read')).to_have_attribute('data-page-kind', 'bible')
            expect(page.locator('.pv-placeholder')).to_have_count(0)
        finally:
            page.close()
            browser.close()
            playwright.stop()

    def test_pending_is_instant_under_reduced_motion(self):
        playwright, browser = self._start()
        page = self._page(browser, f'/bible/{self.book.pk}/1/', reduced_motion=True)
        try:
            self._slow(page)
            page.locator(f'a[href="/bible/{self.book.pk}/2/"]').first.click()
            expect(page.locator('#pvPh-bible')).to_be_visible(timeout=3000)
            bar = page.locator('.stage > .pv-stagebar')
            duration_ms = bar.evaluate("el => parseFloat(getComputedStyle(el, '::before').animationDuration) * 1000")
            self.assertLess(duration_ms, 1, 'reduced motion must stop the sweep')
            expect(page.locator('.pv-placeholder')).to_have_count(0, timeout=10000)
        finally:
            page.close()
            browser.close()
            playwright.stop()