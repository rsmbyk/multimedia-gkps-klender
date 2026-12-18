"""End-to-end tests for spec 293: list add/edit/delete updates in place.

Same runner and skip behaviour as the other reading suites. The placeholder
assertions sample every animation frame between the save click and the settled
list, so a destination placeholder that appears for even one frame fails.
"""

import json
import unittest
from datetime import date

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import override_settings, tag
from django.urls import reverse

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
class InPlaceUpdatesE2ETests(StaticLiveServerTestCase):
    def setUp(self):
        super().setUp()
        self.book = songs.Book.objects.create(
            name='Kidung Harian', short_name='KH', is_hymn_book=False)
        self.alpha = songs.Song.objects.create(book=self.book, title='Alpha')
        self.beta = songs.Song.objects.create(book=self.book, title='Beta')
        self.gamma = songs.Song.objects.create(book=self.book, title='Gamma')
        self.service = tatib.TataIbadah.objects.create(
            name='Ibadah Minggu III', date=date(2026, 8, 23), is_active=True)
        for order, text in enumerate(('First', 'Last'), 1):
            tatib.ServiceEntry.objects.create(
                tatib=self.service, order_number=order,
                kind=tatib.ServiceEntryKind.TEXT, text=text)
        self._playwright = sync_playwright().start()
        try:
            self.browser = self._playwright.chromium.launch()
        except Exception as error:  # pragma: no cover - depends on environment
            self._playwright.stop()
            raise unittest.SkipTest(f'playwright browser unavailable: {error}')

    def tearDown(self):
        self._close_browser()
        super().tearDown()

    def _close_browser(self):
        if getattr(self, '_playwright', None) is not None:
            self.browser.close()
            self._playwright.stop()
            self._playwright = None

    def _page(self, url, reduced_motion=False):
        page = self.browser.new_page(viewport={'width': 1440, 'height': 900})
        if reduced_motion:
            page.emulate_media(reduced_motion='reduce')
        page.goto(self.live_server_url + url)
        page.wait_for_load_state('networkidle')
        return page

    # --- frame sampler: catches a placeholder/bar that lives for one frame ---

    def _start_sampler(self, page):
        page.evaluate("""() => {
          window.__pendingSamples = [];
          window.__pendingStop = false;
          function tick() {
            window.__pendingSamples.push({
              placeholder: document.querySelectorAll('.pv-placeholder').length,
              bar: document.querySelectorAll('.pv-stagebar').length,
              busy: document.querySelector('.stage')?.getAttribute('aria-busy') === 'true'
            });
            if (!window.__pendingStop) requestAnimationFrame(tick);
          }
          requestAnimationFrame(tick);
        }""")

    def _stop_sampler(self, page):
        page.wait_for_timeout(250)
        samples = page.evaluate("""() => {
          window.__pendingStop = true;
          return window.__pendingSamples;
        }""")
        self.assertTrue(samples, 'the sampler recorded no frame')
        self.assertEqual([s for s in samples if s['placeholder']], [],
                         'a destination placeholder appeared on a same-page save')
        self.assertEqual([s for s in samples if s['bar']], [],
                         'a stage bar appeared on a same-page save')
        self.assertEqual([s for s in samples if s['busy']], [],
                         'the stage went aria-busy on a same-page save')

    def _probe(self, page, selector):
        found = page.evaluate(
            '(sel) => { window.__probe = document.querySelector(sel); return !!window.__probe; }',
            selector)
        self.assertTrue(found, f'probe target missing: {selector}')

    def _probe_is_same_node(self, page, selector):
        return page.evaluate(
            '(sel) => window.__probe === document.querySelector(sel)', selector)

    def _save_and_wait_closed(self, page):
        page.click('.editor__save')
        page.wait_for_function("!document.querySelector('dialog[open]')", timeout=10000)

    def _song_row(self, page, song):
        return page.locator(f'#chList li:has(.songrow[data-i="{song.pk}"])')

    def _open_song_editor(self, page, song):
        row = self._song_row(page, song)
        row.hover()
        row.locator('.row-edit').click()
        page.wait_for_selector('dialog[open]')

    def _entry_texts(self, page):
        return page.evaluate("""() => [...document.querySelectorAll(
          '#readBody .tatib__item--entry .tatib__tx')].map(el => el.textContent.trim())""")

    def _open_service(self, page):
        page.wait_for_function(
            "document.querySelector('#readName')?.textContent.trim() === 'Ibadah Minggu III'",
            timeout=10000)

    # --- US1 -----------------------------------------------------------------

    def test_edited_song_row_updates_in_place_without_a_placeholder_frame(self):
        page = self._page(reverse('web-book', args=[self.book.pk]))
        self._open_song_editor(page, self.alpha)
        page.fill('#editorContent input[name="title"]', 'Alpha Edited')
        self._start_sampler(page)
        self._save_and_wait_closed(page)
        page.wait_for_function(
            "[...document.querySelectorAll('#chList .songrow__t')]"
            ".some(el => el.textContent.includes('Alpha Edited'))", timeout=10000)
        self._stop_sampler(page)
        link = page.locator(f'#chList .songrow[data-i="{self.alpha.pk}"]')
        expect(link).to_contain_text('Alpha Edited')
        self.assertIn('row-flash', link.get_attribute('class') or '')

    def test_unchanged_neighbour_row_keeps_its_dom_node_after_a_save(self):
        page = self._page(reverse('web-book', args=[self.book.pk]))
        neighbour = f'#chList .songrow[data-i="{self.beta.pk}"]'
        self._probe(page, neighbour)
        self._open_song_editor(page, self.alpha)
        page.fill('#editorContent input[name="title"]', 'Alpha Edited')
        self._save_and_wait_closed(page)
        page.wait_for_function(
            "[...document.querySelectorAll('#chList .songrow__t')]"
            ".some(el => el.textContent.includes('Alpha Edited'))", timeout=10000)
        self.assertTrue(self._probe_is_same_node(page, neighbour),
                        'the unchanged neighbour row was replaced by the save refresh')

    def test_deleted_sidebar_row_exits_and_neighbours_keep_their_nodes(self):
        page = self._page(reverse('web-book', args=[self.book.pk]))
        neighbour = f'#chList .songrow[data-i="{self.beta.pk}"]'
        self._probe(page, neighbour)
        row = self._song_row(page, self.alpha)
        row.hover()
        row.locator('button[data-editor-delete="song"]').click()
        page.wait_for_selector('#editorModal [data-editor-delete-form]')
        page.locator('#editorModal [data-editor-delete-form] button[type="submit"]').click()
        page.wait_for_function("!document.querySelector('dialog[open]')", timeout=10000)
        page.wait_for_function(
            f"document.querySelector('#chList .songrow[data-i=\"{self.alpha.pk}\"]')"
            "?.closest('li')?.classList.contains('row-exit') === true", timeout=10000)
        page.wait_for_function(
            f"!document.querySelector('#chList .songrow[data-i=\"{self.alpha.pk}\"]')",
            timeout=10000)
        self.assertTrue(self._probe_is_same_node(page, neighbour),
                        'the neighbour of a deleted row was replaced')

    # --- US2 -----------------------------------------------------------------

    def _add_text_entry(self, page, text):
        page.locator('.tatib__item--entry').first.hover()
        page.wait_for_timeout(250)
        page.locator('#readBody .entry__add').first.locator(
            '[data-entry-open="text"]').click()
        page.wait_for_selector('dialog[open]')
        page.fill('[name=text]', text)
        self._start_sampler(page)
        self._save_and_wait_closed(page)
        page.wait_for_function(
            f"[...document.querySelectorAll('#readBody .tatib__tx')]"
            f".some(el => el.textContent.trim() === '{text}')", timeout=10000)

    def test_added_entry_enters_and_deleted_entry_leaves_with_neighbours_sliding(self):
        page = self._page(reverse('web-tatib-service', args=[self.service.pk]))
        self._open_service(page)
        self._add_text_entry(page, 'Middle')
        self._stop_sampler(page)
        self.assertEqual(self._entry_texts(page), ['First', 'Middle', 'Last'])
        entered = page.locator('#readBody .tatib__item--entry').filter(has_text='Middle')
        self.assertIn('freshness-row-enter', entered.first.get_attribute('class') or '')
        neighbour = page.locator('#readBody .tatib__item--entry').filter(has_text='Last')
        self._probe(page, '#readBody .tatib__item--entry[data-entry-pk]')
        last_pk = neighbour.first.get_attribute('data-entry-pk')
        self._probe(page, f'#readBody .tatib__item--entry[data-entry-pk="{last_pk}"]')

        item = page.locator('#readBody .tatib__item--entry').filter(has_text='Middle').first
        item.hover()
        page.wait_for_timeout(250)
        item.locator('[data-entry-delete]').click()
        page.wait_for_selector('[data-confirm-delete]')
        self._start_sampler(page)
        page.click('[data-confirm-delete]')
        page.wait_for_function("!document.querySelector('dialog[open]')", timeout=10000)
        page.wait_for_function(
            "!document.querySelector('#readBody .tatib__tx') || "
            "![...document.querySelectorAll('#readBody .tatib__tx')]"
            ".some(el => el.textContent.trim() === 'Middle')", timeout=10000)
        self._stop_sampler(page)
        self.assertEqual(self._entry_texts(page), ['First', 'Last'])
        self.assertTrue(
            self._probe_is_same_node(
                page, f'#readBody .tatib__item--entry[data-entry-pk="{last_pk}"]'),
            'the entry after a deleted one was replaced instead of sliding up')

    def test_edited_entry_flashes_on_the_stage(self):
        page = self._page(reverse('web-tatib-service', args=[self.service.pk]))
        self._open_service(page)
        item = page.locator('#readBody .tatib__item--entry').first
        item.hover()
        page.wait_for_timeout(250)
        item.locator('[data-entry-edit]').click()
        page.wait_for_selector('dialog[open]')
        page.fill('[name=text]', 'First Edited')
        self._start_sampler(page)
        self._save_and_wait_closed(page)
        page.wait_for_function(
            "[...document.querySelectorAll('#readBody .tatib__tx')]"
            ".some(el => el.textContent.trim() === 'First Edited')", timeout=10000)
        self._stop_sampler(page)
        edited = page.locator('#readBody .tatib__item--entry').filter(
            has_text='First Edited').first
        self.assertIn('tatib__flash', edited.get_attribute('class') or '')

    # --- US3 -----------------------------------------------------------------

    def _media_library_page(self):
        inventory = [
            {'sha256': 'a' * 64, 'name': 'notes.pdf', 'family': 'pdf', 'size': 2048,
             'uploaded_at': '2026-10-17T12:00:00+00:00', 'unused_since': None,
             'delete_at': None},
            {'sha256': 'd' * 64, 'name': 'poster.png', 'family': 'image', 'size': 1024,
             'uploaded_at': '2026-10-16T12:00:00+00:00', 'unused_since': None,
             'delete_at': None},
            {'sha256': 'e' * 64, 'name': 'hymn.mp3', 'family': 'audio', 'size': 3072,
             'uploaded_at': '2026-10-15T12:00:00+00:00', 'unused_since': None,
             'delete_at': None},
        ]

        def companion(route):
            url, method = route.request.url, route.request.method
            if url.endswith('/status'):
                payload = {'connection': 'connected', 'file_count': len(inventory),
                           'total_size': sum(f['size'] for f in inventory),
                           'retention': '30', 'write_token': 'test-token'}
            elif url.endswith('/settings'):
                payload = {'retention': '30'}
            elif method == 'DELETE' and '/files/' in url:
                sha = url.rstrip('/').rsplit('/', 1)[-1]
                inventory[:] = [f for f in inventory if f['sha256'] != sha]
                payload = {'files': inventory}
            elif url.endswith('/files') or url.endswith('/references'):
                payload = {'files': inventory}
            else:
                payload = {'error': 'Not found'}
            route.fulfill(status=200, content_type='application/json',
                          body=json.dumps(payload),
                          headers={'Access-Control-Allow-Origin': self.live_server_url})

        page = self.browser.new_page(viewport={'width': 1440, 'height': 900})
        page.route('http://127.0.0.1:63174/**', companion)
        page.route('**/media-library/references/', lambda route: route.fulfill(
            status=200, content_type='application/json',
            body=json.dumps({'uses': {}, 'protected': []})))
        page.goto(self.live_server_url + reverse('web-media-library'))
        expect(page.locator('.media-library__file')).to_have_count(3, timeout=10000)
        return page

    def test_media_library_remove_exits_only_that_row_and_survivors_keep_their_nodes(self):
        page = self._media_library_page()
        survivor = f'.media-library__file[data-sha="{"d" * 64}"]'
        self._probe(page, survivor)
        page.evaluate(f"document.querySelector('{survivor}').focus()")
        first = page.locator('.media-library__file').first
        first.hover()
        page.wait_for_timeout(400)
        first.locator('.media-library__remove').click()
        expect(page.locator('#mediaRemoveDialog')).to_be_visible()
        page.locator('#mediaConfirmRemove').click()
        page.wait_for_function(
            f"!!document.querySelector('.media-library__file"
            f"[data-sha=\"{'a' * 64}\"]')"
            "?.classList.contains('row-exit')", timeout=10000)
        page.wait_for_function(
            f"!document.querySelector('.media-library__file[data-sha=\"{'a' * 64}\"]')",
            timeout=10000)
        expect(page.locator('.media-library__file')).to_have_count(2)
        self.assertTrue(self._probe_is_same_node(page, survivor),
                        'a surviving library row was rebuilt by the remove refresh')
        self.assertEqual(page.locator('#mediaResultCount').inner_text(),
                         '2 of 2 files shown')

    # --- reduced motion -------------------------------------------------------

    def test_in_place_changes_are_instant_under_reduced_motion(self):
        page = self._page(reverse('web-book', args=[self.book.pk]), reduced_motion=True)
        row = self._song_row(page, self.alpha)
        row.hover()
        row.locator('button[data-editor-delete="song"]').click()
        page.wait_for_selector('#editorModal [data-editor-delete-form]')
        page.locator('#editorModal [data-editor-delete-form] button[type="submit"]').click()
        page.wait_for_function("!document.querySelector('dialog[open]')", timeout=10000)
        page.wait_for_function(
            f"!document.querySelector('#chList .songrow[data-i=\"{self.alpha.pk}\"]')",
            timeout=10000)
        self.assertEqual(
            page.evaluate("document.querySelectorAll('.row-exit').length"), 0,
            'a leaving row still carried the exit class under reduced motion')
        page.close()

        page = self._page(reverse('web-tatib-service', args=[self.service.pk]),
                          reduced_motion=True)
        self._open_service(page)
        self._add_text_entry(page, 'Middle')
        entered = page.locator('#readBody .tatib__item--entry').filter(has_text='Middle')
        self.assertNotIn('freshness-row-enter',
                         entered.first.get_attribute('class') or '')
