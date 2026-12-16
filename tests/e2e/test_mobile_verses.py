"""Song verses on phone: tap edits, hold reorders (spec 296, US4)."""
import unittest

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import override_settings, tag
from django.urls import reverse

from multimedia.songs import models as songs

try:
    from playwright.sync_api import expect, sync_playwright
    HAS_PLAYWRIGHT = True
except ImportError:  # pragma: no cover - depends on environment
    HAS_PLAYWRIGHT = False


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class MobileVersesE2ETests(StaticLiveServerTestCase):
    def setUp(self):
        ordinary = songs.Book.objects.create(name='Buku Ende', short_name='BE')
        self.song = songs.Song.objects.create(book=ordinary, title='Sihol Pujionku')
        for n, lyric in enumerate(
                ['Bait pertama yang panjang', 'Bait kedua yang panjang', 'Bait ketiga yang panjang'], 1):
            songs.Verse.objects.create(song=self.song, number=n, lyric=lyric)
        self.single = songs.Song.objects.create(book=ordinary, title='Lagu Tunggal')
        songs.Verse.objects.create(song=self.single, number=1, lyric='Satu bait saja')
        self.empty_song = songs.Song.objects.create(book=ordinary, title='Lagu Kosong')
        hymn = songs.Book.objects.create(name='Kidung Jemaat', short_name='KJ', is_hymn_book=True)
        self.hymn_song = songs.Song.objects.create(book=hymn, number=4, title='Hymn Empat')
        songs.Verse.objects.create(song=self.hymn_song, number=1, lyric='Bait hymn satu')
        songs.Verse.objects.create(song=self.hymn_song, number=2, lyric='Bait hymn dua')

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

    def open_song(self, song):
        self.page.goto(self.live_server_url + reverse('web-song', args=[song.id]))
        self.page.wait_for_load_state('networkidle')
        self.page.wait_for_selector('.v')

    def fire(self, locator, kind, x, y):
        locator.evaluate(
            """(el, args) => {
              const [kind, x, y] = args;
              el.dispatchEvent(new PointerEvent(kind, {
                bubbles: true, cancelable: true, pointerType: 'touch',
                clientX: x, clientY: y, screenX: x, screenY: y,
                pointerId: 9, isPrimary: true, button: 0, buttons: 1}));
            }""", [kind, x, y])

    def test_add_verse_button_is_full_width_on_phone(self):
        self.open_song(self.song)
        box = self.page.locator('[data-add-verse]').bounding_box()
        self.assertGreaterEqual(box['width'], 340)
        # and the empty song's invitation button spans the same width
        self.page.goto(self.live_server_url + reverse('web-song', args=[self.empty_song.id]))
        self.page.wait_for_load_state('networkidle')
        self.page.wait_for_selector('[data-add-verse]')
        box = self.page.locator('[data-add-verse]').bounding_box()
        # invitation block padding (16px sides) inside the stage padding
        self.assertGreaterEqual(box['width'], 320)

    def test_gutter_buttons_not_drawn_on_phone(self):
        self.open_song(self.song)
        expect(self.page.locator('.v__grip').first).to_be_hidden()
        expect(self.page.locator('.v__edit').first).to_be_hidden()

    def test_tap_on_verse_opens_its_edit_modal(self):
        self.open_song(self.song)
        self.page.locator('.v[data-verse-number="2"]').tap()
        expect(self.page.locator('#editorModal[open]')).to_be_visible()
        expect(self.page.locator('#editorModal')).to_contain_text('Edit verse 2')

    def test_hold_and_drag_reorders_verse(self):
        self.open_song(self.song)
        row = self.page.locator('.v[data-verse-number="2"]')
        row.scroll_into_view_if_needed()
        box = row.bounding_box()
        x, y = box['x'] + box['width'] / 2, box['y'] + box['height'] / 2
        self.fire(row, 'pointerdown', x, y)
        self.page.wait_for_timeout(650)  # hold arms reorder
        self.fire(row, 'pointermove', x, y - 140)
        self.page.wait_for_timeout(250)
        self.fire(row, 'pointerup', x, y - 140)
        self.page.wait_for_timeout(900)  # write lands
        self.open_song(self.song)
        first = self.page.locator('.v').first
        expect(first).to_contain_text('Bait kedua yang panjang')

    def test_real_touch_hold_and_drag_reorders_verse(self):
        # A real finger drag, not synthetic events: the browser is free to
        # take the gesture over for scrolling (pointercancel) unless the
        # drag suppresses it — the owner's phone could not reorder (spec 296 review).
        self.open_song(self.song)
        row = self.page.locator('.v[data-verse-number="2"]')
        row.scroll_into_view_if_needed()
        box = row.bounding_box()
        x, y = box['x'] + box['width'] / 2, box['y'] + box['height'] / 2
        session = self.page.context.new_cdp_session(self.page)

        def touch(typ, tx, ty):
            points = [{'x': tx, 'y': ty, 'id': 1}] if typ != 'touchEnd' else []
            session.send('Input.dispatchTouchEvent',
                         {'type': typ, 'touchPoints': points})

        touch('touchStart', x, y)
        self.page.wait_for_timeout(700)  # hold arms reorder
        for i in range(1, 8):
            touch('touchMove', x, y - 20 * i)
            self.page.wait_for_timeout(40)
        self.page.wait_for_timeout(250)
        touch('touchEnd', x, y - 140)
        session.detach()
        self.page.wait_for_timeout(900)  # write lands
        self.open_song(self.song)
        first = self.page.locator('.v').first
        expect(first).to_contain_text('Bait kedua yang panjang')

    def test_tap_on_hymn_verse_opens_nothing(self):
        self.open_song(self.hymn_song)
        self.page.locator('.v[data-verse-number="1"]').tap()
        self.page.wait_for_timeout(400)
        expect(self.page.locator('#editorModal[open]')).to_have_count(0)

    def test_hold_clears_text_selection_instead_of_entering_it(self):
        # Owner device: holding a verse entered the browser's text
        # selection mode instead of reorder. On phone the verse row is a
        # control (tap/hold), so it must not be selectable, and arming
        # the drag must clear any selection the long-press started.
        self.open_song(self.song)
        row = self.page.locator('.v[data-verse-number="2"]')
        row.scroll_into_view_if_needed()
        self.assertEqual(
            self.page.evaluate(
                "() => getComputedStyle(document.querySelector('.v')).userSelect"),
            'none')
        self.page.evaluate("""() => {
          const text = document.querySelector('.v[data-verse-number="2"] .v__text');
          const range = document.createRange();
          range.selectNodeContents(text);
          const sel = window.getSelection();
          sel.removeAllRanges();
          sel.addRange(range);
        }""")
        box = row.bounding_box()
        x, y = box['x'] + box['width'] / 2, box['y'] + box['height'] / 2
        self.fire(row, 'pointerdown', x, y)
        self.page.wait_for_timeout(650)  # hold arms reorder
        state = self.page.evaluate("""() => ({
          arranging: document.body.classList.contains('is-arranging'),
          selection: String(window.getSelection() || ''),
        })""")
        self.assertTrue(state['arranging'], state)
        self.assertEqual(state['selection'], '', state)
        self.fire(row, 'pointerup', x, y)
        self.page.wait_for_timeout(300)
        expect(self.page.locator('#editorModal[open]')).to_have_count(0)

    def test_single_verse_hold_does_not_reorder_or_edit(self):
        self.open_song(self.single)
        row = self.page.locator('.v')
        box = row.bounding_box()
        x, y = box['x'] + box['width'] / 2, box['y'] + box['height'] / 2
        self.fire(row, 'pointerdown', x, y)
        self.page.wait_for_timeout(650)
        self.fire(row, 'pointerup', x, y)
        self.page.wait_for_timeout(300)
        expect(self.page.locator('#editorModal[open]')).to_have_count(0)
        expect(row).to_have_count(1)
