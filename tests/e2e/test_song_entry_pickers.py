"""Acceptance pins for the song entry's two pickers (spec 210).

A separate module from test_entry_pickers.py: that suite has a backdrop race on
unmodified develop, and this slice's pins must not inherit it.
"""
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
class SongEntryPickerE2ETests(StaticLiveServerTestCase):
    def setUp(self):
        super().setUp()
        self.service = tatib.TataIbadah.objects.create(
            name='Ibadah Picker', date=date(2026, 11, 21), is_active=True)
        self.book = songs.Book.objects.create(
            name='Kidung Jemaat', short_name='KJ', is_hymn_book=True)
        self.song = songs.Song.objects.create(book=self.book, number=152, title='Ada Kuasa')
        for number in range(1, 13):
            songs.Verse.objects.create(song=self.song, number=number, lyric=f'bait {number}')
        self.solo = songs.Song.objects.create(book=self.book, number=90, title='Bait Tunggal')
        songs.Verse.objects.create(song=self.solo, number=1, lyric='satu')
        self.other = songs.Song.objects.create(book=self.book, number=91, title='Lainnya')
        for number in range(1, 5):
            songs.Verse.objects.create(song=self.other, number=number, lyric=f'lagi {number}')
        self.void = songs.Song.objects.create(book=self.book, number=901, title='Kosong')
        for number in range(10, 22):
            songs.Song.objects.create(book=self.book, number=number, title=f'Song {number}')

        # the Edit probes need one stored song entry to open
        if self._testMethodName in ('test_edit_does_not_grab_the_song_search',
                                   'test_edit_repicking_same_song_keeps_the_selection'):
            self.stored_verses = list(
                self.song.verse_set.order_by('number').values_list('pk', flat=True)[:5])
            tatib.ServiceEntry.objects.create(
                tatib=self.service, order_number=1, kind=tatib.ServiceEntryKind.SONG,
                song=self.song,
                verses=[self.stored_verses[0], self.stored_verses[2], self.stored_verses[4]])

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

    def _page(self):
        page = self.browser.new_page(viewport={'width': 1440, 'height': 900})
        page.goto(self.live_server_url + reverse('web-tatib-service', args=[self.service.pk]))
        page.wait_for_load_state('networkidle')
        return page

    def _open_song(self, page):
        page.locator('.entry__empty-btn', has_text='Add Song').first.click()
        page.wait_for_selector('dialog[open]')

    def _pick(self, page, title):
        search = page.locator('#entry-song-search')
        search.fill(title)
        # the menu still holds the previous search's options until this one
        # lands; wait for this query's own row (its label carries the query
        # text for these fixtures), never just the first stale option
        page.wait_for_selector(f'#entry-song-options [data-song-label*="{title}"]')
        page.locator(f'#entry-song-options [data-song-label*="{title}"]').first.click()
        page.wait_for_function("document.querySelector('#id_song').value !== ''")

    def save_state(self, page):
        return page.evaluate(
            "() => { const b = document.querySelector('dialog[open] .editor__save');"
            " return {disabled: b ? b.disabled : null}; }")

    def test_search_is_focused_on_open(self):
        page = self._page()
        self._open_song(page)
        expect(page.locator('#entry-song-search')).to_be_focused()
        page.locator('#entry-song-search').fill('KJ 152')
        options = page.locator('#entry-song-options [data-song]')
        expect(options).to_have_count(1)
        expect(options.first).to_have_attribute('data-song', str(self.song.pk))

    def test_focusing_the_search_selects_its_text(self):
        """Gaining focus selects the whole query, so typing starts a new search."""
        page = self._page()
        self._open_song(page)
        self._pick(page, 'KJ 152')
        search = page.locator('#entry-song-search')
        page.locator('#editorTitle').click()          # take focus off the field
        expect(search).not_to_be_focused()
        search.click()
        page.wait_for_function(
            "() => { const el = document.getElementById('entry-song-search');"
            " return el.selectionStart === 0 && el.selectionEnd === el.value.length; }")
        state = search.evaluate(
            "el => ({start: el.selectionStart, end: el.selectionEnd, len: el.value.length})")
        self.assertEqual((state['start'], state['end']), (0, state['len']))
        page.keyboard.type('HAL 4')
        self.assertEqual(search.input_value(), 'HAL 4')

    def test_tab_chooses_the_highlighted_song_and_leaves_the_field(self):
        page = self._page()
        self._open_song(page)
        search = page.locator('#entry-song-search')
        search.fill('KJ 152')
        option = page.locator('#entry-song-options [data-song]')
        expect(option).to_have_count(1)
        # Assert against the option that was actually highlighted/committed, not a
        # hardcoded pk (--keepdb can leave matching rows from other runs).
        expected = option.first.get_attribute('data-song')
        search.press('Tab')
        page.wait_for_function(
            "id => document.getElementById('id_song').value === id"
            " && document.activeElement.id !== 'entry-song-search'", arg=expected)
        self.assertEqual(page.locator('#id_song').input_value(), expected)
        self.assertNotEqual(
            page.evaluate('document.activeElement.id'), 'entry-song-search')
        expect(page.locator('#entry-song-menu')).to_be_hidden()

    def test_results_scroll_with_the_highlight(self):
        page = self._page()
        self._open_song(page)
        search = page.locator('#entry-song-search')
        search.focus()
        page.wait_for_selector('#entry-song-options [data-song]')
        for _ in range(12):
            search.press('ArrowDown')
        page.wait_for_function("""() => {
          const list = document.querySelector('#entry-song-options');
          const active = list.querySelector('.is-active');
          if (!list || !active) return false;
          const view = list.getBoundingClientRect(), row = active.getBoundingClientRect();
          return list.scrollTop > 0 && row.top >= view.top - 1 && row.bottom <= view.bottom + 1;
        }""")
        state = page.evaluate("""() => {
          const list = document.querySelector('#entry-song-options');
          const active = list.querySelector('.is-active');
          const view = list.getBoundingClientRect(), row = active.getBoundingClientRect();
          return {top: list.scrollTop,
                  inView: row.top >= view.top - 1 && row.bottom <= view.bottom + 1};
        }""")
        self.assertGreater(state['top'], 0)
        self.assertTrue(state['inView'])

    def test_results_overlay_may_pass_dialog_bottom_without_resizing(self):
        page = self._page()
        self._open_song(page)
        page.locator('#entry-song-search').focus()
        page.wait_for_selector('#entry-song-options [data-song]')
        boxes = page.evaluate("""() => {
          const d = document.querySelector('dialog[open]').getBoundingClientRect();
          const m = document.querySelector('#entry-song-menu').getBoundingClientRect();
          return {dialogH: d.height, dialogBottom: d.bottom, menuBottom: m.bottom,
                  position: getComputedStyle(document.querySelector('#entry-song-menu')).position};
        }""")
        self.assertEqual(boxes['position'], 'fixed')
        self.assertGreaterEqual(boxes['menuBottom'], boxes['dialogBottom'] - 1)
        page.locator('#entry-song-search').fill('KJ 152')
        page.wait_for_function(
            "h => Math.abs(document.querySelector('dialog[open]').getBoundingClientRect().height - h) <= 1",
            arg=boxes['dialogH'])
        few = page.evaluate("document.querySelector('dialog[open]').getBoundingClientRect().height")
        self.assertAlmostEqual(boxes['dialogH'], few, delta=1)

    def test_fresh_pick_ticks_verse_one_only(self):
        page = self._page()
        self._open_song(page)
        self._pick(page, 'KJ 152')
        expect(page.locator('#entry-verses input[type=checkbox]')).to_have_count(12)
        checked = page.evaluate(
            "[...document.querySelectorAll('#entry-verses input')].filter(i => i.checked).length")
        self.assertEqual(checked, 1)
        expect(page.locator('[data-verses-summary]')).to_have_text('Bait 1')
        self.assertEqual(page.locator('#entry-verses input[type=checkbox]').count(), 12)

    def test_repicking_same_song_keeps_the_selection(self):
        page = self._page()
        self._open_song(page)
        self._pick(page, 'KJ 152')
        tiles = page.locator('#entry-verses .editor__verse-tile')
        page.wait_for_function(
            "document.querySelectorAll('#entry-verses .editor__verse-tile').length === 12")
        tiles.nth(1).evaluate('el => el.click()')
        tiles.nth(3).evaluate('el => el.click()')
        expect(page.locator('[data-verses-summary]')).to_have_text('Bait 1–2, 4')
        # choose the same song again through the picker, by its ID
        current = page.locator('#id_song').input_value()
        page.locator('#entry-song-search').fill('KJ 152')
        page.wait_for_selector('#entry-song-options [data-song]')
        page.locator(f'#entry-song-options [data-song][data-song="{current}"]').first.click()
        page.wait_for_function(
            "() => [...document.querySelectorAll('#entry-verses input[type=checkbox]')]"
            ".filter(i => i.checked).map(i => Number(i.dataset.number)).join(',') === '1,2,4'")
        checked = page.evaluate(
            "[...document.querySelectorAll('#entry-verses input[type=checkbox]')]"
            ".filter(i => i.checked).map(i => Number(i.dataset.number))")
        self.assertEqual(checked, [1, 2, 4])
        expect(page.locator('[data-verses-summary]')).to_have_text('Bait 1–2, 4')

    def test_edit_repicking_same_song_keeps_the_selection(self):
        """An Edit form with saved verses 1, 3, 5 keeps them when the song is
        chosen again (spec 286 US1 case 2)."""
        page = self._page()
        row = page.locator('.tatib__item--entry').first
        row.hover()
        row.locator('[data-entry-edit]').click()
        page.wait_for_selector('dialog[open] #entry-song-search')
        page.wait_for_function(
            "id => document.querySelector('dialog[open] #id_song').value === id",
            arg=str(self.song.pk))
        current = page.locator('dialog[open] #id_song').input_value()
        page.locator('dialog[open] #entry-song-search').fill('KJ 152')
        page.wait_for_selector('dialog[open] #entry-song-options [data-song]')
        page.locator(
            f'dialog[open] #entry-song-options [data-song][data-song="{current}"]'
        ).first.click()
        page.wait_for_function(
            "() => [...document.querySelectorAll('dialog[open] #entry-verses input[type=checkbox]')]"
            ".filter(i => i.checked).map(i => Number(i.dataset.number)).join(',') === '1,3,5'")
        checked = page.evaluate(
            "[...document.querySelectorAll('dialog[open] #entry-verses input[type=checkbox]')]"
            ".filter(i => i.checked).map(i => Number(i.dataset.number))")
        self.assertEqual(checked, [1, 3, 5])
        expect(page.locator('dialog[open] [data-verses-summary]')).to_have_text('Bait 1, 3, 5')
        self.assertFalse(page.evaluate(
            "!!(document.querySelector('dialog[open] .editor__save') || {}).disabled"))

    def test_different_song_starts_at_verse_one(self):
        """A pick of a different song is a fresh set, not the previous song's ticks."""
        page = self._page()
        self._open_song(page)
        self._pick(page, 'KJ 152')
        tiles = page.locator('#entry-verses .editor__verse-tile')
        page.wait_for_function(
            "document.querySelectorAll('#entry-verses .editor__verse-tile').length === 12")
        tiles.nth(1).evaluate('el => el.click()')
        tiles.nth(3).evaluate('el => el.click()')
        expect(page.locator('[data-verses-summary]')).to_have_text('Bait 1–2, 4')
        self._pick(page, 'Lainnya')
        page.wait_for_function(
            "() => [...document.querySelectorAll('#entry-verses input[type=checkbox]')]"
            ".filter(i => i.checked).map(i => Number(i.dataset.number)).join(',') === '1'")
        checked = page.evaluate(
            "[...document.querySelectorAll('#entry-verses input[type=checkbox]')]"
            ".filter(i => i.checked).map(i => Number(i.dataset.number))")
        self.assertEqual(checked, [1])
        expect(page.locator('[data-verses-summary]')).to_have_text('Bait 1')

    def test_click_and_drag_preview_commit(self):
        page = self._page()
        self._open_song(page)
        self._pick(page, 'KJ 152')
        tiles = page.locator('#entry-verses .editor__verse-tile')
        page.wait_for_function(
            "document.querySelectorAll('#entry-verses .editor__verse-tile').length === 12")
        tiles.nth(2).evaluate('el => el.click()')
        expect(tiles.nth(2).locator('input')).to_be_checked()
        expect(tiles.nth(0).locator('input')).to_be_checked()  # fresh pick keeps verse 1
        before = page.evaluate(
            "[...document.querySelectorAll('#entry-verses input')].map(i => i.checked)")
        # The picker's 190 ms close animation keeps the popover hit-testable
        # over the tiles; a real drag can only start once it is actually gone.
        expect(page.locator('#entry-song-menu')).to_be_hidden()
        a, b = tiles.nth(0).bounding_box(), tiles.nth(2).bounding_box()
        page.mouse.move(a['x'] + a['width'] / 2, a['y'] + a['height'] / 2)
        page.mouse.down()
        page.mouse.move(b['x'] + b['width'] / 2, b['y'] + b['height'] / 2, steps=4)
        held = page.evaluate(
            "[...document.querySelectorAll('#entry-verses input')].map(i => i.checked)")
        self.assertEqual(held, before)
        expect(page.locator('#pvReadout, [data-verse-readout]').first).to_contain_text('Preview')
        page.mouse.up()
        checked = page.evaluate(
            "[...document.querySelectorAll('#entry-verses input')].map(i => i.checked)")
        self.assertEqual(checked[:3], [True, True, True])

    def test_hidden_and_muted_states(self):
        page = self._page()
        self._open_song(page)
        panel = page.locator('[data-verse-panel]')
        # nothing picked: the whole section, label included, is collapsed
        self.assertAlmostEqual(panel.bounding_box()['height'], 0, delta=1)
        expect(page.locator('#entry-verses-label')).to_be_hidden()
        self._pick(page, 'Kosong')
        # spec 235: a verse-less pick keeps the section, label and summary row,
        # with only the summary visible (spec 210's old whole-section hide is superseded).
        expect(panel).to_be_visible()
        expect(page.locator('#entry-verses-label')).to_be_visible()
        expect(page.locator('[data-verses-summary]')).to_have_text('This song has no verses')
        expect(page.locator('[data-verse-quick]')).to_be_hidden()
        expect(page.locator('#entry-verses .editor__verse-tile')).to_have_count(0)
        self.assertTrue(self.save_state(page)['disabled'],
                        'a verse-less song cannot save')
        page.locator('#entry-song-search').fill('Bait Tunggal')
        # the menu still holds the previous pick's option until this search
        # lands; wait for this song's own row, not whatever is there first
        page.wait_for_selector('#entry-song-options [data-song="%s"]' % self.solo.pk)
        page.locator('#entry-song-options [data-song]').first.click()
        expect(panel).to_be_visible()
        expect(page.locator('#entry-verses input[type=checkbox]')).to_have_count(1)
        self.assertEqual(
            page.evaluate("getComputedStyle(document.querySelector('[data-verse-tiles]')).opacity"),
            '0.45')

    def test_a_failed_save_keeps_the_tile_grid(self):
        """Save with nothing ticked re-renders the form server-side; the checklist
        must come back as the same five-across tile grid, not a stacked list."""
        page = self._page()
        self._open_song(page)
        self._pick(page, 'KJ 152')
        page.wait_for_function(
            "document.querySelectorAll('#entry-verses .editor__verse-tile').length === 12")
        page.locator('[data-verse-clear]').click()
        # The gate is the point of the other pins; this pin is the server's 400
        # re-render, so the button is enabled for the attempt and the disabled
        # state is left to test_song_save_disabled_after_clearing_all_verses.
        page.evaluate(
            "() => { const b = document.querySelector('dialog[open] .editor__save'); b.disabled = false; }")
        page.get_by_role('button', name='Save', exact=True).click()
        page.wait_for_selector('dialog[open] .editor__verse-tile')
        page.wait_for_function(
            "() => { const s = document.querySelector('dialog[open] [data-verses-summary]');"
            " return s && s.textContent === 'No verses: keep at least one'"
            " && document.querySelectorAll('dialog[open] .editor__error').length === 1; }")
        state = page.evaluate("""() => {
          const boxes = [...document.querySelectorAll('.editor__verse-tile')];
          const inner = document.querySelector('.editor__verse-panel-inner');
          const first = boxes.slice(0, 5).map(b => Math.round(b.getBoundingClientRect().top));
          const last = boxes[boxes.length - 1].getBoundingClientRect();
          return {
            count: boxes.length,
            width: Math.round(boxes[0].getBoundingClientRect().width),
            firstRowTops: [...new Set(first)].length,
            gridChildren: document.querySelector('#entry-verses').children.length,
            wrapper: !!document.querySelector('#entry-verses #id_verses'),
            checked: boxes.filter(b => b.querySelector('input:checked')).length,
            summary: document.querySelector('[data-verses-summary]').textContent,
            cut: Math.round((last.bottom - inner.getBoundingClientRect().bottom) * 10) / 10,
            errors: [...document.querySelectorAll('dialog[open] .editor__error')].length,
          };
        }""")
        self.assertEqual(state['count'], 12)
        self.assertGreaterEqual(state['width'], 74)
        self.assertLessEqual(state['width'], 82)
        self.assertEqual(state['firstRowTops'], 1, 'five tiles share the first row')
        self.assertEqual(state['gridChildren'], 12)
        self.assertFalse(state['wrapper'], 'no extra wrapper around the tiles')
        self.assertEqual(state['checked'], 0)
        self.assertEqual(state['summary'], 'No verses: keep at least one')
        self.assertLessEqual(state['cut'], 0.5)
        self.assertEqual(state['errors'], 1)

    def test_edit_does_not_grab_the_song_search(self):
        """An opened Edit form leaves focus alone: no caret in the search field and
        no results list the operator did not ask for."""
        page = self._page()
        row = page.locator('.tatib__item--entry').first
        row.hover()
        row.locator('[data-entry-edit]').click()
        page.wait_for_selector('dialog[open] #entry-song-search')
        page.wait_for_function(
            "id => { const s = document.querySelector('dialog[open] #id_song');"
            " return s && s.value === id"
            " && document.querySelectorAll('dialog[open] #entry-verses .editor__verse-tile').length === 12; }",
            arg=str(self.song.pk))
        state = page.evaluate("""() => ({
          active: document.activeElement ? (document.activeElement.id
            || document.activeElement.className || document.activeElement.tagName) : null,
          menuHidden: document.querySelector('#entry-song-menu').hidden,
          song: document.querySelector('#id_song').value,
          tiles: document.querySelectorAll('dialog[open] #entry-verses .editor__verse-tile').length,
          checked: [...document.querySelectorAll('dialog[open] #entry-verses input')]
            .filter(i => i.checked).length,
          formMode: document.querySelector('dialog[open] .editor__form').dataset.entryMode,
        })""")
        self.assertNotEqual(state['active'], 'entry-song-search')
        self.assertTrue(state['menuHidden'])
        self.assertEqual(state['song'], str(self.song.pk))
        self.assertEqual(state['tiles'], 12)
        self.assertEqual(state['checked'], 3)
        self.assertEqual(state['formMode'], 'edit')

    def test_tile_grid_geometry_and_helper_position(self):
        page = self._page()
        self._open_song(page)
        self._pick(page, 'KJ 152')
        expect(page.locator('#entry-verses input[type=checkbox]')).to_have_count(12)
        grid = page.evaluate("""() => {
          const box = document.querySelector('#entry-verses');
          const tiles = [...box.querySelectorAll('.editor__verse-tile')];
          const quick = document.querySelector('.editor__verse-quick');
          return {
            columns: getComputedStyle(box).gridTemplateColumns.split(' ').length,
            width: Math.round(tiles[0].getBoundingClientRect().width),
            height: Math.round(tiles[0].getBoundingClientRect().height),
            row: Math.round(box.getBoundingClientRect().width),
            quickAbove: quick.getBoundingClientRect().top < box.getBoundingClientRect().top,
          };
        }""")
        self.assertEqual(grid['columns'], 5)
        panel_style = page.evaluate("""() => {
          const p = document.querySelector('[data-verse-panel]');
          const s = getComputedStyle(p);
          return { border: s.borderTopWidth, padding: s.paddingTop, radius: s.borderTopLeftRadius };
        }""")
        self.assertEqual(panel_style['border'], '1px')
        self.assertEqual(panel_style['padding'], '10px')
        self.assertEqual(panel_style['radius'], '10px')
        self.assertGreaterEqual(grid['width'], 74)
        self.assertLessEqual(grid['width'], 82)
        self.assertEqual(grid['height'], 40)
        self.assertGreaterEqual(grid['row'], 400)
        self.assertTrue(grid['quickAbove'])
        # the reveal clip is dropped once settled: no tile may be cut at rest
        page.wait_for_function(
            "() => getComputedStyle(document.querySelector('.editor__verse-panel-inner')).overflow === 'visible'")
        clip = page.evaluate("""() => {
          const inner = document.querySelector('.editor__verse-panel-inner');
          const tiles = [...document.querySelectorAll('.editor__verse-tile')];
          const last = tiles[tiles.length - 1].getBoundingClientRect();
          return { overflow: getComputedStyle(inner).overflow,
                   cut: Math.round((last.bottom - inner.getBoundingClientRect().bottom) * 10) / 10 };
        }""")
        self.assertEqual(clip['overflow'], 'visible')
        self.assertLessEqual(clip['cut'], 0.5)
        # a mouse click leaves no ring; only keyboard focus draws one
        tiles = page.locator('.editor__verse-tile')
        tiles.nth(2).click()
        ring = page.evaluate("""() => getComputedStyle(
          document.querySelectorAll('.editor__verse-tile')[2]).outlineWidth""")
        self.assertEqual(ring, '0px')
        # keyboard focus does draw one, so a sighted keyboard user can see where they are
        page.locator('#entry-song-search').focus()
        landed = False
        for _ in range(60):
            page.keyboard.press('Tab')
            landed = page.evaluate("""() => !!document.activeElement &&
              document.activeElement.type === 'checkbox' &&
              !!document.activeElement.closest('.editor__verse-tile')""")
            if landed:
                break
        self.assertTrue(landed, 'keyboard never reached a verse tile')
        self.assertEqual(page.evaluate("""() => getComputedStyle(
          document.activeElement.closest('.editor__verse-tile')).outlineWidth"""), '2px')

    def test_summary_inside_section_and_quick_states(self):
        page = self._page()
        self._open_song(page)
        self._pick(page, 'KJ 152')
        summary = page.locator('[data-verses-summary]')
        inside = page.evaluate(
            "!!document.querySelector('[data-verse-panel] [data-verses-summary]')")
        self.assertTrue(inside)
        # the empty-state rule drops the border until the picked song's verses
        # have rendered; wait for the picked state, not just the song id
        page.wait_for_function(
            "() => getComputedStyle(document.querySelector('[data-verses-summary]'))"
            ".borderBottomWidth === '1px'")
        self.assertEqual(
            summary.evaluate("el => getComputedStyle(el).borderBottomWidth"), '1px')
        # the summary is display text, not a control
        self.assertEqual(summary.evaluate('el => el.tagName'), 'P')
        self.assertEqual(summary.evaluate("el => getComputedStyle(el).cursor"), 'auto')
        summary.click()
        expect(page.locator('[data-verse-tiles]')).to_be_visible()
        all_button = page.locator('[data-verse-all]')
        clear = page.locator('[data-verse-clear]')
        page.locator('[data-verse-all]').click()
        expect(all_button).to_be_disabled()
        expect(summary).to_have_text('Bait 1–12')
        # the helper/All-Clear row is separated from the tiles by its own rule
        quick = page.locator('.editor__verse-quick')
        self.assertEqual(
            quick.evaluate("el => getComputedStyle(el).borderBottomWidth"), '1px')
        self.assertEqual(
            quick.evaluate("el => getComputedStyle(el).marginBottom"), '8px')
        gap = page.evaluate("""() => {
          const quick = document.querySelector('.editor__verse-quick');
          const grid = document.querySelector('[data-verse-tiles]');
          return Math.round((grid.getBoundingClientRect().top -
            quick.getBoundingClientRect().bottom) * 10) / 10;
        }""")
        self.assertEqual(gap, 8)
        page.locator('[data-verse-clear]').click()
        expect(clear).to_be_disabled()
        expect(summary).to_have_text('No verses: keep at least one')
