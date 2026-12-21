"""Form dialogs: one stop per choice group, pickers open on Tab (spec 273, US5).

Inside an entry dialog the choice controls were one stop each: the text form's
screen-mode pair, the media form's Upload / Media Library tabs, and every verse
square in a song's grid. The passage pickers (Chapter, From verse, To verse) only
opened on Enter or Space. Each group now answers Tab once, the arrows move inside
it and activate it the way a click does; a picker trigger opens its menu when the
ring lands on it.

Run under Django's runner through ``StaticLiveServerTestCase``; skips cleanly when
Playwright is absent.
"""
import unittest
from datetime import date

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import override_settings, tag
from django.urls import reverse

from multimedia.bible import models as bible
from multimedia.songs import models as songs
from multimedia.tatib import models as tatib

try:
    from tests.e2e.browser import sync_playwright
    HAS_PLAYWRIGHT = True
except ImportError:  # pragma: no cover - depends on environment
    HAS_PLAYWRIGHT = False


# One stop inside a group, and which member holds the ring.
GROUP = r"""
(sel) => {
  const box = document.querySelector(sel);
  if (!box) return null;
  const painted = (el) => !!(el.offsetWidth || el.offsetHeight || el.getClientRects().length);
  const members = [...box.querySelectorAll('button, [role="tab"], input[type="checkbox"]')]
      .filter((el) => painted(el));
  const a = document.activeElement;
  return {
    count: members.length,
    stops: members.filter((el) => el.tabIndex >= 0).length,
    owner: a && box.contains(a) ? (a.getAttribute('aria-label') || a.value || (a.textContent || '').trim().slice(0, 20)) : '',
    isStop: a && box.contains(a) ? a.tabIndex >= 0 : false,
  };
}
"""

# A verse grid's squares: how many are stops, and which one holds the ring.
TILES = r"""
(sel) => {
  const box = document.querySelector(sel);
  if (!box) return null;
  const inputs = [...box.querySelectorAll('input[type="checkbox"]')];
  const a = document.activeElement;
  return {
    count: inputs.length,
    stops: inputs.filter((el) => el.tabIndex >= 0).length,
    owner: a && box.contains(a) ? (a.dataset.number || '') : '',
    checked: a && box.contains(a) ? a.checked : null,
  };
}
"""


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class ModalKeyboardE2ETests(StaticLiveServerTestCase):
    def setUp(self):
        super().setUp()
        language = bible.Language.objects.create(name='Indonesia')
        version = bible.Version.objects.create(lang=language, name='Terjemahan Baru', abbreviation='TB')
        book = bible.Book.objects.create(name='Mat', testament='new', number_of_chapters=3)
        self.mat_tb = bible.BookTranslation.objects.create(
            version=version, book=book, translation='Matius')
        for chapter in range(1, 4):
            for verse in range(1, 4):
                bible.Verse.objects.create(
                    book_translation=self.mat_tb, chapter=chapter, verse=verse,
                    text=f'Chapter {chapter} verse {verse}')

        hymn = songs.Book.objects.create(
            name='Nyanyikanlah Kidung Baru', short_name='NKB', is_hymn_book=True)
        self.many_song = songs.Song.objects.create(book=hymn, number=1, title='Banyak Niat')
        for number in range(1, 9):
            songs.Verse.objects.create(song=self.many_song, number=number, lyric=f'Line {number}')
        few = songs.Book.objects.create(name='Kidung Harian', short_name='KH', is_hymn_book=False)
        self.few_song = songs.Song.objects.create(book=few, title='Sedikit')
        for number in range(1, 4):
            songs.Verse.objects.create(song=self.few_song, number=number, lyric=f'Short {number}')

        self.service = tatib.TataIbadah.objects.create(
            name='Ibadah Minggu IV', date=date(2026, 9, 6), is_active=True)
        tatib.TataIbadahItem.objects.create(
            tatib=self.service, item_type=tatib.TataIbadahItemType.TEXT,
            title='Pembukaan', text='KJ 120', order_number=1)

        self._playwright = sync_playwright().start()
        try:
            self.browser = self._playwright.chromium.launch()
        except Exception as error:  # pragma: no cover - depends on environment
            self._playwright.stop()
            raise unittest.SkipTest(f'playwright browser unavailable: {error}')

    def tearDown(self):
        if self._playwright is not None:
            self.browser.close()
            self._playwright.stop()
            self._playwright = None
        super().tearDown()

    def _page(self):
        page = self.browser.new_page(viewport={'width': 1440, 'height': 900})
        page.goto(self.live_server_url + reverse('web-tatib-service', args=[self.service.pk]))
        page.wait_for_load_state('networkidle')
        return page

    def _open(self, page, kind):
        page.locator('.tatib__item').first.hover()
        page.locator(f'[data-entry-open="{kind}"]').first.click()
        page.wait_for_selector('dialog[open]')
        page.wait_for_function(
            "kind => { const f = document.querySelector(`form[data-entry-form=\"${kind}\"]`);"
            " return f && f.offsetParent !== null; }", arg=kind, timeout=5000)

    def _focus(self, page, selector):
        page.locator(selector).focus()

    def _pick_song(self, page, title):
        page.locator('#entry-song-search').fill('')
        page.locator('#entry-song-search').click()
        page.locator('#entry-song-search').fill(title)
        page.wait_for_function(
            """title => {
              const opts = [...document.querySelectorAll('#entry-song-options [data-song]')];
              return opts.some((o) => (o.textContent || '').includes(title));
            }""",
            arg=title, timeout=5000)
        option = page.locator('#entry-song-options [data-song]', has_text=title).first
        songId = option.get_attribute('data-song')
        option.click()
        page.wait_for_function(
            "id => document.querySelector('#id_song').value === id", arg=songId, timeout=5000)
        page.wait_for_selector('.editor__verse-tile')

    def _tab_to_chapter(self, page):
        # Polling only activeElement races the focus task: a second Tab can
        # land on the trigger while its menu is open, and the keydown handler
        # closes it again. Settle on focus-in-picker AND menu-open together;
        # if focus settled without opening, step away and Tab back so a fresh
        # landing opens it.
        for _ in range(40):
            state = page.evaluate(
                "() => { const a = document.activeElement;"
                " const m = document.getElementById('entry-chapter-menu');"
                " return {inPicker: !!(a && a.closest"
                " && a.closest('[data-entry-picker=chapter]')),"
                " open: !!(m && !m.hidden)}; }")
            if state['inPicker'] and state['open']:
                return True
            if state['inPicker']:
                page.keyboard.press('Shift+Tab')
                page.wait_for_timeout(60)
                page.keyboard.press('Tab')
            else:
                page.keyboard.press('Tab')
            page.wait_for_timeout(60)
        return False

    def _back_to_chapter(self, page):
        """Shift+Tab from the field after Chapter lands on the trigger (and opens)."""
        page.keyboard.press('Shift+Tab')
        return page.evaluate(
            "() => { const a = document.activeElement;"
            " return !!(a && a.closest && a.closest('[data-entry-picker=chapter]')); }")

    def _choose_book(self, page, name='Mat'):
        page.locator('#entry-book-search').click()
        page.locator('#entry-book-search').fill(name)
        page.wait_for_function(
            """name => {
              const opts = [...document.querySelectorAll('#entry-book-options [data-book]')];
              return opts.some((o) => (o.textContent || '').includes(name));
            }""",
            arg=name, timeout=5000)
        page.locator('#entry-book-options [data-book]', has_text=name).first.click()
        page.wait_for_function(
            "() => { const el = document.querySelector('#id_chapter');"
            " return el && !el.disabled && el.options.length > 0; }", timeout=5000)

    # --- the text form's screen-mode pair ------------------------------------

    def test_the_screen_mode_pair_is_one_stop_and_arrows_switch_it(self):
        page = self._page()
        self._open(page, 'text')
        page.wait_for_selector('[data-create-screen-mode]')
        self.assertEqual(page.evaluate(GROUP, '[data-create-screen-mode]')['stops'], 1,
                         'the screen-mode pair must be one Tab stop')

        self._focus(page, '[data-create-screen-mode] [data-create-mode][aria-pressed="true"]')
        self.assertEqual(page.evaluate(GROUP, '[data-create-screen-mode]')['owner'], 'Multi-line')

        page.keyboard.press('ArrowRight')
        self.assertEqual(page.locator('input[name="default_screen_mode"]').input_value(), 'single_screen')
        self.assertEqual(
            page.locator('[data-create-mode="single_screen"]').get_attribute('aria-pressed'), 'true')
        self.assertEqual(
            page.locator('[data-create-mode="multi_line"]').get_attribute('aria-pressed'), 'false')
        self.assertIn('One fitted screen', page.locator('[data-create-mode-help]').inner_text())
        self.assertEqual(page.evaluate(GROUP, '[data-create-screen-mode]')['owner'], 'Single-screen')

        page.keyboard.press('ArrowLeft')
        self.assertEqual(page.locator('input[name="default_screen_mode"]').input_value(), 'multi_line')

        # Tab leaves the pair in one press, whatever member holds the ring.
        page.keyboard.press('Tab')
        self.assertNotIn(page.evaluate(GROUP, '[data-create-screen-mode]')['owner'],
                         ['Multi-line', 'Single-screen'])

    # --- the song form's verse grid ------------------------------------------

    def test_the_verse_grid_is_one_stop_and_arrows_move_without_toggling(self):
        page = self._page()
        self._open(page, 'song')
        self._pick_song(page, 'Banyak Niat')
        self.assertEqual(page.locator('.editor__verse-tile').count(), 8)

        self.assertEqual(page.evaluate(TILES, '#entry-verses')['stops'], 1,
                         'the verse grid must be one Tab stop')

        # The ring opens on the first verse (nothing checked yet); arrows move it.
        page.locator('#entry-verses input[type="checkbox"]').first.focus()
        self.assertEqual(page.evaluate(TILES, '#entry-verses')['owner'], '1')

        page.keyboard.press('ArrowRight')
        self.assertEqual(page.evaluate(TILES, '#entry-verses')['owner'], '2')
        self.assertEqual(page.locator('#entry-verses input[type="checkbox"]').nth(1).is_checked(), False,
                         'arrows must not toggle a square')

        page.keyboard.press('ArrowDown')
        self.assertEqual(page.evaluate(TILES, '#entry-verses')['owner'], '7',
                         'ArrowDown moves to the same column in the row below')

        page.keyboard.press('Home')
        self.assertEqual(page.evaluate(TILES, '#entry-verses')['owner'], '1')
        page.keyboard.press('End')
        self.assertEqual(page.evaluate(TILES, '#entry-verses')['owner'], '8')

        # Space toggles the square under the ring and repaints the summary.
        before = page.locator('[data-verses-summary]').inner_text()
        page.keyboard.press('Space')
        self.assertEqual(page.locator('#entry-verses input[type="checkbox"]').nth(7).is_checked(), True)
        self.assertNotEqual(page.locator('[data-verses-summary]').inner_text(), before)
        self.assertEqual(page.evaluate(TILES, '#entry-verses')['owner'], '8')

        # Picking another song re-renders the grid: still one stop, on the first.
        self._pick_song(page, 'Sedikit')
        page.wait_for_function(
            "n => document.querySelectorAll('.editor__verse-tile').length === n",
            arg=3, timeout=5000)
        page.wait_for_function(
            "() => { const box = document.querySelector('#entry-verses');"
            " return !!box && box.querySelectorAll('[tabindex=\"0\"]').length === 1"
            " && box.querySelectorAll('[tabindex=\"-1\"]').length === box.querySelectorAll('input[type=checkbox]').length - 1; }",
            timeout=5000)
        self.assertEqual(page.locator('.editor__verse-tile').count(), 3)
        self.assertEqual(page.evaluate(TILES, '#entry-verses')['stops'], 1,
                         'a re-rendered grid must still be one stop')

        # Tab leaves the grid in one press.
        page.keyboard.press('Tab')
        self.assertNotIn(page.evaluate(TILES, '#entry-verses')['owner'], ['1', '2', '3'])

    def test_tabbing_the_song_picker_commits_the_song_and_lands_on_all(self):
        """Tab on a highlighted song commits it and puts the ring on the verse
        panel's All, not on Cancel: the panel is still hidden while the verses
        load, so the focus move has to wait for it (regression)."""
        page = self._page()
        self._open(page, 'song')
        page.locator('#entry-song-search').focus()
        page.wait_for_function(
            "() => document.querySelectorAll('#entry-song-options [data-song]').length > 0")
        page.keyboard.press('ArrowDown')          # leave the filter on the list
        page.keyboard.press('Tab')                # commit the highlighted song
        page.wait_for_function(
            "() => { const a = document.activeElement;"
            " return !!(a && a.closest && a.closest('[data-verse-all]')); }",
            timeout=5000)
        self.assertNotEqual(page.locator('#id_song').input_value(), '',
                           'Tab must commit the highlighted song')
        self.assertTrue(page.locator('[data-verse-panel]').is_visible(),
                        'the verse panel must be visible once the song is chosen')
        # The ring continues into the panel in order: All, Clear, tiles, Save, Cancel.
        page.keyboard.press('Tab')
        self.assertTrue(page.locator('[data-verse-clear]').evaluate(
            "el => document.activeElement === el"), 'after All comes Clear')

    def test_all_stays_a_stop_when_every_verse_is_selected(self):
        """All is aria-disabled (not disabled) once every verse is ticked, so the
        ring still reaches it before Clear; a disabled button would be skipped."""
        page = self._page()
        self._open(page, 'song')
        self._pick_song(page, 'Banyak Niat')
        page.wait_for_function(
            "() => { const p = document.querySelector('[data-verse-panel]');"
            " return p && p.dataset.settled === 'true'; }", timeout=3000)
        # Close the song list (Escape in the list is the picker's own close, not
        # the dialog's leave prompt); if a leave prompt appears, cancel it.
        for _ in range(3):
            page.keyboard.press('Escape')
            page.wait_for_timeout(200)
        if page.locator('#editorLeaveDialog').evaluate(
                "el => !!(el && el.open)"):
            page.keyboard.press('Escape')
            page.wait_for_timeout(200)
        page.locator('[data-verse-all]').click()          # all 8 ticked
        self.assertTrue(page.locator('[data-verse-all]').evaluate(
            "el => el.getAttribute('aria-disabled') === 'true' && !el.disabled"),
            'All must be aria-disabled but still focusable')

        page.locator('#entry-song-search').focus()
        page.keyboard.press('Escape')                     # close any list the focus opened
        page.keyboard.press('Tab')
        self.assertTrue(page.locator('[data-verse-all]').evaluate(
            "el => document.activeElement === el"),
            'All must be the next stop when every verse is selected')
        page.keyboard.press('Tab')
        self.assertTrue(page.locator('[data-verse-clear]').evaluate(
            "el => document.activeElement === el"), 'then Clear')

    # --- the passage pickers ------------------------------------------------

    def test_the_chapter_dropdown_opens_on_tab_without_enter_or_space(self):
        page = self._page()
        self._open(page, 'scripture')
        self._choose_book(page)
        self.assertEqual(page.locator('#id_chapter').input_value(), '1')

        self.assertTrue(self._tab_to_chapter(page), 'Tab never reached the Chapter trigger')
        menu = page.locator('#entry-chapter-menu')
        self.assertEqual(menu.evaluate("el => el.hidden"), False, 'the menu must open on Tab alone')
        self.assertEqual(page.locator('#entry-chapter-trigger').get_attribute('aria-expanded'), 'true')
        self.assertEqual(page.evaluate("() => document.activeElement.id"), 'entry-chapter-trigger',
                         'the ring must stay on the trigger while the menu opens')
        self.assertEqual(page.locator('#id_chapter').input_value(), '1',
                         'opening the menu must not change the chapter')

        # Tab away from the trigger without entering the list commits nothing.
        self.assertTrue(self._tab_to_chapter(page), 'Tab never reached the Chapter trigger')
        page.wait_for_function(
            "() => { const m = document.querySelector('#entry-chapter-menu'); return m && !m.hidden; }",
            timeout=3000)
        self.assertEqual(page.evaluate("() => document.activeElement.id"),
                         'entry-chapter-trigger', 'Tab must land on the trigger')
        page.keyboard.press('Tab')
        page.wait_for_function("() => document.querySelector('#entry-chapter-menu').hidden", timeout=1000)
        self.assertEqual(menu.evaluate("el => el.hidden"), True)
        self.assertEqual(page.locator('#id_chapter').input_value(), '1',
                         'leaving without entering the list must not commit an option')

        # Escape closes the menu; the Tab right after must leave the trigger,
        # not reopen the same dropdown.
        self.assertTrue(self._back_to_chapter(page), 'Shift+Tab never reached the Chapter trigger')
        page.keyboard.press('Escape')
        page.wait_for_function("() => document.querySelector('#entry-chapter-menu').hidden", timeout=1000)
        self.assertEqual(menu.evaluate("el => el.hidden"), True)
        self.assertEqual(page.locator('#id_chapter').input_value(), '1')
        page.keyboard.press('Tab')
        page.wait_for_function("() => document.querySelector('#entry-chapter-menu').hidden", timeout=1000)
        self.assertEqual(menu.evaluate("el => el.hidden"), True,
                         'Tab must not reopen a closed dropdown')
        self.assertFalse(page.evaluate(
            "() => { const a = document.activeElement;"
            " return !!(a && a.closest && a.closest('#entry-chapter-trigger')); }"),
            'Tab must move to the next control, not stay on / reopen the trigger')
        self.assertTrue(self._back_to_chapter(page), 'Shift+Tab never returned to the Chapter trigger')

        # ArrowDown enters the list on the next option; Tab commits and closes.
        page.keyboard.press('ArrowDown')
        self.assertEqual(page.evaluate(
            "() => document.activeElement === document.querySelector('#entry-chapter-menu input[type=search]')"),
            True, 'ArrowDown must move into the list')
        page.keyboard.press('Tab')
        self.assertEqual(menu.evaluate("el => el.hidden"), True, 'Tab commits and closes the menu')
        self.assertEqual(page.locator('#id_chapter').input_value(), '2')

    # --- the media form's source tabs ----------------------------------------

    def test_the_source_tabs_are_one_stop_and_arrows_switch_the_panel(self):
        page = self._page()
        self._open(page, 'media')
        self.assertEqual(page.evaluate(GROUP, '[role="tablist"]')['stops'], 1,
                         'the source tabs must be one Tab stop')

        self._focus(page, '[data-media-tab-button][aria-selected="true"]')
        self.assertEqual(page.evaluate(GROUP, '[role="tablist"]')['owner'], 'Upload')

        page.keyboard.press('ArrowRight')
        self.assertEqual(page.locator('[data-media-tab-button][aria-selected="true"]').get_attribute('data-media-tab-button'), 'library')
        self.assertEqual(page.locator('[data-media-panel="library"]').evaluate("el => el.hidden"), False)
        self.assertEqual(page.locator('[data-media-panel="upload"]').evaluate("el => el.hidden"), True)
        self.assertEqual(page.evaluate(GROUP, '[role="tablist"]')['owner'], 'Media Library')

        page.keyboard.press('ArrowLeft')
        self.assertEqual(page.locator('[data-media-tab-button][aria-selected="true"]').get_attribute('data-media-tab-button'), 'upload')

        page.keyboard.press('Tab')
        self.assertNotIn(page.evaluate(GROUP, '[role="tablist"]')['owner'], ['Upload', 'Media Library'])