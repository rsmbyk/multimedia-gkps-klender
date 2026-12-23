"""Reordering a song's verses by its grip (spec 189; cancel spec 308).

Desktop grip drags: a drop writes the order at once, while Escape, a
right-button press, or a browser-abandoned drag (``pointercancel``) puts the
verse back where it was and posts nothing. The phone hold gesture keeps its
own suite in ``test_mobile_verses.py`` (spec 296).
"""
import unittest

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import override_settings, tag
from django.urls import reverse

from multimedia.songs import models as songs

try:
    from tests.e2e.browser import sync_playwright

    HAS_PLAYWRIGHT = True
except ImportError:  # pragma: no cover - depends on environment
    HAS_PLAYWRIGHT = False


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class VerseReorderE2ETests(StaticLiveServerTestCase):
    def setUp(self):
        ordinary = songs.Book.objects.create(name='Buku Ende', short_name='BE')
        self.song = songs.Song.objects.create(book=ordinary, title='Sihol Pujionku')
        self.verses = []
        for n, lyric in enumerate(
                ['Bait pertama yang panjang sekali', 'Bait kedua yang panjang sekali',
                 'Bait ketiga yang panjang sekali'], 1):
            self.verses.append(
                songs.Verse.objects.create(song=self.song, number=n, lyric=lyric))
        self.lyrics = [v.lyric for v in self.verses]

        self._playwright = sync_playwright().start()
        try:
            self.browser = self._playwright.chromium.launch()
        except Exception as error:  # pragma: no cover - depends on environment
            self._playwright.stop()
            raise unittest.SkipTest(f'playwright browser unavailable: {error}')
        self.context = self.browser.new_context(viewport={'width': 1440, 'height': 900})
        self.page = self.context.new_page()
        self.page.set_default_timeout(5000)
        self.writes = []
        self.page.on('response', lambda r: self.writes.append(r.url)
                     if '/editor/verse/reorder/' in r.url else None)

    def tearDown(self):
        self.browser.close()
        self._playwright.stop()
        super().tearDown()

    def _open_song(self):
        self.page.goto(self.live_server_url + reverse('web-song', args=[self.song.id]))
        self.page.wait_for_load_state('networkidle')
        self.page.wait_for_selector('.v')
        self.page.wait_for_timeout(300)

    def _order(self):
        # scoped like the engine's verses(): the ghost copy also wears .v
        return self.page.evaluate("""() => [].slice.call(
          document.querySelectorAll('#readBody .v'))
          .map(function (row) { return row.querySelector('.v__text').textContent; })""")

    def _numbers(self):
        return self.page.evaluate("""() => [].slice.call(
          document.querySelectorAll('#readBody .v .v__n'))
          .map(function (n) { return n.textContent; })""")

    def _drag_first_past_third(self):
        """Grab verse 1 by its grip and drag it below verse 3 (ghost showing)."""
        row = self.page.locator('.v[data-verse-number="1"]')
        row.hover()
        self.page.wait_for_timeout(250)
        grip = row.locator('.v__grip')
        box = grip.bounding_box()
        self.assertIsNotNone(box)
        x, y = box['x'] + box['width'] / 2, box['y'] + box['height'] / 2
        self.page.mouse.move(x, y)
        self.page.mouse.down()
        self.page.mouse.move(x, y + 220, steps=10)
        self.page.wait_for_timeout(300)
        self.assertEqual(self.page.locator('.verse__ghost').count(), 1)
        self.assertEqual(self._order(), [self.lyrics[1], self.lyrics[2], self.lyrics[0]])
        return x, y

    def _assert_restored(self):
        self.assertEqual(self.page.locator('.verse__ghost').count(), 0)
        self.assertEqual(self._order(), self.lyrics)
        self.assertEqual(self._numbers(), ['1', '2', '3'])
        self.assertEqual(self.page.locator('.v.is-compact').count(), 0)
        self.assertFalse(self.page.evaluate(
            "() => { const a = document.querySelector('.verse-add');"
            " return a ? a.hidden : false; }"))
        self.assertFalse(self.page.evaluate(
            "() => document.body.classList.contains('is-arranging')"))

    def _server_order(self):
        return list(self.song.verse_set.order_by('number').values_list('lyric', flat=True))

    def test_dragging_a_verse_grip_reorders_at_once(self):
        self._open_song()
        x, y = self._drag_first_past_third()
        with self.page.expect_response(
                lambda r: '/editor/verse/reorder/' in r.url) as written:
            self.page.mouse.up()
        self.assertTrue(written.value.ok)
        self.page.wait_for_timeout(500)
        self.assertEqual(self._order(), [self.lyrics[1], self.lyrics[2], self.lyrics[0]])
        self.assertEqual(self.page.locator('.verse__ghost').count(), 0)
        self.assertEqual(self._server_order(),
                         [self.lyrics[1], self.lyrics[2], self.lyrics[0]])

    def test_escape_cancels_a_verse_drag_and_posts_nothing(self):
        self._open_song()
        self._drag_first_past_third()
        self.page.keyboard.press('Escape')
        self.page.wait_for_timeout(400)
        self._assert_restored()
        self.page.mouse.up()
        self.page.wait_for_timeout(600)
        self.assertEqual(self.writes, [])
        self._assert_restored()
        self.assertEqual(self._server_order(), self.lyrics)

    def test_right_button_cancels_a_verse_drag_and_posts_nothing(self):
        self._open_song()
        self._drag_first_past_third()
        self.page.mouse.down(button='right')
        self.page.wait_for_timeout(400)
        self._assert_restored()
        self.page.mouse.up(button='right')
        self.page.mouse.up()
        self.page.wait_for_timeout(600)
        self.assertEqual(self.writes, [])
        self._assert_restored()
        self.assertEqual(self._server_order(), self.lyrics)

    def test_pointercancel_restores_a_verse_drag_and_posts_nothing(self):
        self._open_song()
        self._drag_first_past_third()
        self.page.locator('.v__grip').first.dispatch_event(
            'pointercancel', {'pointerId': 1})
        self.page.wait_for_timeout(400)
        self._assert_restored()
        self.page.mouse.up()
        self.page.wait_for_timeout(600)
        self.assertEqual(self.writes, [])
        self._assert_restored()
        self.assertEqual(self._server_order(), self.lyrics)
