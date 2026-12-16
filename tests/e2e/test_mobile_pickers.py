"""Entry-form pickers on phone: sheets, grids, modal date (spec 296, US9)."""
import unittest
from datetime import date

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import override_settings, tag
from django.urls import reverse

from multimedia.bible import models as bible
from multimedia.songs import models as songs
from multimedia.tatib import models as tatib
from multimedia.tatib.models import TataIbadahKind

try:
    from playwright.sync_api import expect, sync_playwright
    HAS_PLAYWRIGHT = True
except ImportError:  # pragma: no cover - depends on environment
    HAS_PLAYWRIGHT = False


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class MobilePickersE2ETests(StaticLiveServerTestCase):
    def setUp(self):
        indonesian = bible.Language.objects.create(name='Indonesia')
        version = bible.Version.objects.create(
            lang=indonesian, name='Terjemahan Baru', abbreviation='TB')
        self.book = bible.Book.objects.create(
            name='Yoh', testament='new', number_of_chapters=21)
        self.translation = bible.BookTranslation.objects.create(
            version=version, book=self.book, translation='Yohanes')
        genesis = bible.Book.objects.create(
            name='Kej', testament='old', number_of_chapters=50)
        bible.BookTranslation.objects.create(
            version=version, book=genesis, translation='Kejadian')
        for n in range(1, 11):
            bible.Verse.objects.create(
                book_translation=self.translation, chapter=3, verse=n,
                text='Ayat %d pasal tiga.' % n)
        ordinary = songs.Book.objects.create(name='Buku Ende', short_name='BE')
        self.song = songs.Song.objects.create(book=ordinary, title='Sihol Pujionku')
        songs.Verse.objects.create(song=self.song, number=1, lyric='Bait satu')
        self.service = tatib.TataIbadah.objects.create(
            name='Ibadah Minggu', date=date(2026, 12, 20), is_active=True)
        self.template = tatib.TataIbadah.objects.create(
            name='Minggu Biasa', kind=TataIbadahKind.TEMPLATE, is_active=True)
        tatib.ServiceEntry.objects.create(
            tatib=self.template, kind=tatib.ServiceEntryKind.TEXT, order_number=1,
            title='Pembuka', text='Isi pembuka.')
        tatib.ServiceEntry.objects.create(
            tatib=self.service, kind=tatib.ServiceEntryKind.SCRIPTURE, order_number=1,
            title='Bacaan', book_translation=self.translation, chapter=3,
            verse_start=1, verse_end=5)

        self._playwright = sync_playwright().start()
        try:
            self.browser = self._playwright.chromium.launch()
        except Exception as error:  # pragma: no cover - depends on environment
            self._playwright.stop()
            raise unittest.SkipTest(f'playwright browser unavailable: {error}')
        self.context = self.browser.new_context(
            viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True)
        self.page = self.context.new_page()
        self.page.set_default_timeout(8000)

    def tearDown(self):
        self.browser.close()
        self._playwright.stop()
        super().tearDown()

    def open_editor(self, kind):
        self.page.goto(self.live_server_url + reverse('web-tatib-service', args=[self.service.id]))
        self.page.wait_for_load_state('networkidle')
        self.page.evaluate(
            "(kind) => document.querySelector(`[data-entry-open=\"${kind}\"]`).click()", kind)
        self.page.wait_for_selector('#editorModal[open]')
        self.page.wait_for_timeout(400)

    def menu_box(self, sel):
        return self.page.evaluate("""(sel) => {
          const el = document.querySelector(sel);
          const r = el.getBoundingClientRect();
          return {top: r.top, bottom: r.bottom, left: r.left, right: r.right,
                  vh: window.innerHeight, vw: window.innerWidth};
        }""", sel)

    # -- Book / Song sheets ---------------------------------------------------

    def test_book_picker_is_a_bottom_sheet_with_pinned_search(self):
        self.open_editor('scripture')
        # new passage opens the book menu by itself (spec 272)
        menu = self.page.locator('#entry-book-menu')
        expect(menu).to_be_visible()
        self.page.wait_for_timeout(600)  # entrance animation settled
        box = self.menu_box('#entry-book-menu')
        self.assertGreaterEqual(box['bottom'], box['vh'] - 4)
        self.assertLessEqual(box['left'], 4)
        # the search field stays in the form above the sheet (owner review:
        # lifting it into the sheet left an empty slot in the modal)
        expect(self.page.locator('#entry-book-search')).to_be_visible()
        self.assertEqual(self.page.evaluate(
            "() => document.querySelector('#entry-book-menu')"
            ".contains(document.querySelector('#entry-book-search'))"), False)
        first = self.page.locator('#entry-book-menu .editor__songoption').first
        self.assertGreaterEqual(first.bounding_box()['height'], 44)
        # pick Yohanes: sheet closes and the chapter cascade arms
        self.page.locator('#entry-book-menu .editor__songoption', has_text='Yohanes').tap()
        self.page.wait_for_timeout(400)
        expect(menu).to_be_hidden()
        self.page.locator('#entry-chapter-trigger').tap()
        self.page.wait_for_selector('#entry-chapter-menu:not([hidden])')

    def test_search_field_stays_visible_above_the_open_sheet(self):
        # Owner screenshot: with few filtered options the sheet is short
        # and the modal behind it stays visible — the field must not
        # leave an empty slot in the form; the sheet hangs below it.
        self.open_editor('scripture')
        expect(self.page.locator('#entry-book-menu')).to_be_visible()
        self.page.wait_for_timeout(600)  # entrance animation settled
        geo = self.page.evaluate("""() => {
          const input = document.querySelector('#entry-book-search');
          const m = document.querySelector('#entry-book-menu');
          const ir = input.getBoundingClientRect(), mr = m.getBoundingClientRect();
          return {
            inputInMenu: m.contains(input),
            inputTop: ir.top, inputBottom: ir.bottom,
            menuTop: mr.top, menuBottom: mr.bottom,
            vh: window.innerHeight,
          };
        }""")
        self.assertFalse(geo['inputInMenu'], geo)
        self.assertGreaterEqual(geo['inputTop'], 0, geo)
        self.assertLessEqual(geo['inputBottom'], geo['vh'], geo)
        self.assertGreaterEqual(geo['menuTop'], geo['inputBottom'] - 1, geo)
        self.assertGreaterEqual(geo['menuBottom'], geo['vh'] - 2, geo)

    def test_sheet_search_filters_and_form_field_keeps_last_pick(self):
        # Owner review: the sheet carries its own editable search, and
        # the form field stays intact holding the last selected value
        # until a pick replaces it.
        self.open_editor('scripture')
        expect(self.page.locator('#entry-book-menu')).to_be_visible()
        sheet_search = self.page.locator('#entry-book-menu .editor__picker-sheetsearch')
        expect(sheet_search).to_be_visible()
        sheet_search.fill('Yohanes')
        self.page.wait_for_timeout(400)
        expect(self.page.locator(
            '#entry-book-menu .editor__songoption--book', has_text='Yohanes')).to_be_visible()
        expect(self.page.locator(
            '#entry-book-menu .editor__songoption--book', has_text='Kejadian')).to_be_hidden()
        # typing in the sheet search does not rewrite the form field
        self.assertEqual(self.page.locator('#entry-book-search').input_value(), '')
        self.page.locator(
            '#entry-book-menu .editor__songoption--book', has_text='Yohanes').tap()
        self.page.wait_for_timeout(400)
        expect(self.page.locator('#entry-book-menu')).to_be_hidden()
        self.assertEqual(self.page.locator('#entry-book-search').input_value(), 'Yohanes')
        # reopening clears the sheet search and shows the full list again
        self.page.locator('#entry-book-search').tap()
        expect(self.page.locator('#entry-book-menu')).to_be_visible()
        self.assertEqual(sheet_search.input_value(), '')
        expect(self.page.locator(
            '#entry-book-menu .editor__songoption--book', has_text='Kejadian')).to_be_visible()

    def test_backdrop_tap_closes_sheet_without_pressing_the_field(self):
        # Owner's Chrome Android: tapping the form field while the sheet
        # is open hits the popover backdrop (target = the menu element).
        # That tap must close the sheet and be spent — the synthesized
        # click that follows must not reach the field beneath (which
        # would refocus/reopen it: the tap-through).
        self.open_editor('scripture')
        menu = self.page.locator('#entry-book-menu')
        expect(menu).to_be_visible()
        self.page.locator('#entry-book-menu').evaluate(
            """el => {
              const o = {bubbles: true, cancelable: true, pointerType: 'touch',
                         clientX: 100, clientY: 100, pointerId: 9, isPrimary: true,
                         button: 0, buttons: 1};
              el.dispatchEvent(new PointerEvent('pointerdown', o));
              el.dispatchEvent(new PointerEvent('pointerup', {...o, buttons: 0}));
              document.querySelector('#entry-book-search').dispatchEvent(
                new PointerEvent('click', {bubbles: true, cancelable: true, button: 0}));
            }""")
        self.page.wait_for_timeout(700)
        expect(menu).to_be_hidden()
        self.assertNotEqual(
            self.page.evaluate("() => document.activeElement.id"), 'entry-book-search')
        self.page.wait_for_timeout(400)
        expect(menu).to_be_hidden()

    def test_tap_on_field_with_sheet_open_closes_without_pressing_it(self):
        # Owner device: tapping the form field while the sheet is open
        # hits the overlay above the field. It must just close the sheet,
        # without the tap action reaching the field underneath (no focus,
        # no reopen). Tapping the field again reopens normally, with
        # focus handed to the sheet search.
        self.open_editor('scripture')
        menu = self.page.locator('#entry-book-menu')
        expect(menu).to_be_visible()
        self.page.locator('#entry-book-search').tap()
        self.page.wait_for_timeout(700)
        expect(menu).to_be_hidden()
        self.assertNotEqual(
            self.page.evaluate("() => document.activeElement.id"), 'entry-book-search')
        self.page.locator('#entry-book-search').tap()
        self.page.wait_for_timeout(700)
        expect(menu).to_be_visible()
        self.assertEqual(
            self.page.evaluate(
                "() => document.activeElement.className.includes('editor__picker-sheetsearch')"),
            True)

    def test_book_option_press_without_click_still_chooses(self):
        # Owner's phone: tapping a book in the open dropdown neither
        # selected it nor closed the menu — its browser spends the first
        # click after a layer opens on focus and delivers none. A clean
        # press (down+up, no click follows) must still choose.
        self.open_editor('scripture')
        expect(self.page.locator('#entry-book-menu')).to_be_visible()
        self.page.locator('#entry-book-menu .editor__songoption--book').first.evaluate(
            """el => {
              const r = el.getBoundingClientRect();
              const o = {bubbles: true, cancelable: true, pointerType: 'touch',
                         clientX: r.left + r.width / 2, clientY: r.top + r.height / 2,
                         pointerId: 9, isPrimary: true, button: 0, buttons: 1};
              el.dispatchEvent(new PointerEvent('pointerdown', o));
              el.dispatchEvent(new PointerEvent('pointerup', {...o, buttons: 0}));
            }""")
        expect(self.page.locator('#entry-book-menu')).to_be_hidden()
        self.assertEqual(
            self.page.locator('#entry-book-search').input_value(), 'Yohanes')

    def test_book_option_retargeted_release_still_chooses(self):
        # Owner's phone again: the release can be retargeted to the menu
        # surface instead of the option (the sheet-button quirk), so the
        # list never sees the pointerup. The menu level resolves the
        # option at the lift point and chooses it.
        self.open_editor('scripture')
        expect(self.page.locator('#entry-book-menu')).to_be_visible()
        self.page.locator('#entry-book-menu .editor__songoption--book').first.evaluate(
            """el => {
              const r = el.getBoundingClientRect();
              const o = {bubbles: true, cancelable: true, pointerType: 'touch',
                         clientX: r.left + r.width / 2, clientY: r.top + r.height / 2,
                         pointerId: 9, isPrimary: true, button: 0, buttons: 1};
              el.dispatchEvent(new PointerEvent('pointerdown', o));
              document.getElementById('entry-book-menu').dispatchEvent(
                new PointerEvent('pointerup', {...o, buttons: 0}));
            }""")
        expect(self.page.locator('#entry-book-menu')).to_be_hidden()
        self.assertEqual(
            self.page.locator('#entry-book-search').input_value(), 'Yohanes')

    def test_book_option_spent_press_still_chooses(self):
        # Chrome Android (owner): the tap's events can be spent on the
        # popover layer itself, never reaching the option or the list.
        # A press resolved by coordinates at the document level must
        # still choose the book under the finger.
        self.open_editor('scripture')
        expect(self.page.locator('#entry-book-menu')).to_be_visible()
        self.page.locator('#entry-book-menu .editor__songoption--book').first.evaluate(
            """el => {
              const r = el.getBoundingClientRect();
              const o = {bubbles: true, cancelable: true, pointerType: 'touch',
                         clientX: r.left + r.width / 2, clientY: r.top + r.height / 2,
                         pointerId: 9, isPrimary: true, button: 0, buttons: 1};
              document.body.dispatchEvent(new PointerEvent('pointerdown', o));
              document.body.dispatchEvent(new PointerEvent('pointerup', {...o, buttons: 0}));
            }""")
        expect(self.page.locator('#entry-book-menu')).to_be_hidden()
        self.assertEqual(
            self.page.locator('#entry-book-search').input_value(), 'Yohanes')

    def test_book_option_press_survives_layout_shift(self):
        # Owner's Chrome Android: tapping a row blurs the search field,
        # the keyboard dismisses, and the sheet jumps — the release lands
        # over whatever moved under the finger. The press recorded at
        # finger-down must still choose, by identity within tap tolerance.
        self.open_editor('scripture')
        expect(self.page.locator('#entry-book-menu')).to_be_visible()
        self.page.locator('#entry-book-menu .editor__songoption--book').first.evaluate(
            """el => {
              const r = el.getBoundingClientRect();
              const o = {bubbles: true, cancelable: true, pointerType: 'touch',
                         clientX: r.left + r.width / 2, clientY: r.top + r.height / 2,
                         pointerId: 9, isPrimary: true, button: 0, buttons: 1};
              el.dispatchEvent(new PointerEvent('pointerdown', o));
              const menu = document.getElementById('entry-book-menu');
              menu.style.transform = 'translateY(120px)';  // keyboard-dismiss shift
              document.body.dispatchEvent(
                new PointerEvent('pointerup', {...o, buttons: 0}));
            }""")
        expect(self.page.locator('#entry-book-menu')).to_be_hidden()
        self.assertEqual(
            self.page.locator('#entry-book-search').input_value(), 'Yohanes')

    def test_filtered_out_book_options_are_not_displayed(self):
        # Regression (owner device): the phone flex-centring rule for
        # picker rows outranked the [hidden] rule by order, resurrecting
        # filtered-out books as visible-but-hidden rows whose taps every
        # handler rightly rejected — book changes appeared dead.
        self.open_editor('scripture')
        expect(self.page.locator('#entry-book-menu')).to_be_visible()
        self.page.evaluate("""() => {
          const inp = document.getElementById('entry-book-search');
          inp.value = 'zzz-no-match';
          inp.dispatchEvent(new Event('input', {bubbles: true}));
        }""")
        self.page.wait_for_timeout(400)
        disp = self.page.evaluate("""() => {
          const el = document.querySelector('#entry-book-menu .editor__songoption--book');
          return {hidden: el.hidden, display: getComputedStyle(el).display};
        }""")
        self.assertTrue(disp['hidden'], disp)
        self.assertEqual(disp['display'], 'none', disp)

    def test_field_tap_retargeted_click_does_not_close_menu(self):
        # Owner's Chrome Android: the opening tap's click retargets
        # outside the picker after the keyboard shifts layout, so the
        # outside-click closer dismissed the menu a millisecond after it
        # opened. A click whose press started inside a picker is never an
        # outside click. (With the sheet already open, a field tap now
        # closes it instead — see the overlay-tap test above.)
        self.open_editor('scripture')
        self.page.keyboard.press('Escape')
        self.page.wait_for_timeout(400)
        expect(self.page.locator('#entry-book-menu')).to_be_hidden()
        self.page.evaluate("""() => {
          const inp = document.getElementById('entry-book-search');
          const r = inp.getBoundingClientRect();
          inp.dispatchEvent(new PointerEvent('pointerdown', {
            bubbles: true, cancelable: true, pointerType: 'touch',
            clientX: r.left + r.width / 2, clientY: r.top + r.height / 2,
            pointerId: 9, isPrimary: true, button: 0, buttons: 1}));
          inp.focus();
          document.body.dispatchEvent(new MouseEvent(
            'click', {bubbles: true, cancelable: true}));
        }""")
        self.page.wait_for_timeout(600)
        expect(self.page.locator('#entry-book-menu')).to_be_visible()

    def test_edit_book_dropdown_opens_unfiltered(self):
        # Owner review: on edit the field holds the current book's name;
        # opening the dropdown must show every book, not filter down to
        # the current one behind text the user cannot easily clear.
        self.page.goto(self.live_server_url + reverse('web-tatib-service', args=[self.service.id]))
        self.page.wait_for_load_state('networkidle')
        self.page.evaluate(
            "() => document.querySelector('[data-entry-edit]').click()")
        self.page.wait_for_selector('#editorModal[open]')
        self.page.wait_for_timeout(500)
        self.page.locator('#entry-book-search').tap()
        expect(self.page.locator('#entry-book-menu')).to_be_visible()
        kejadian = self.page.locator(
            '#entry-book-menu .editor__songoption--book', has_text='Kejadian')
        expect(kejadian).to_be_visible()

    def test_book_option_text_is_vertically_centred(self):
        self.open_editor('scripture')
        expect(self.page.locator('#entry-book-menu')).to_be_visible()
        delta = self.page.evaluate("""() => {
          const row = document.querySelector('#entry-book-menu .editor__songoption--book');
          const name = row.querySelector('.book__n');
          const rr = row.getBoundingClientRect();
          const range = document.createRange();
          range.selectNodeContents(name);
          const tr = range.getClientRects()[0];
          return Math.abs((tr.top + tr.height / 2) - (rr.top + rr.height / 2));
        }""")
        self.assertLessEqual(delta, 2.5, delta)

    def test_song_picker_is_a_sheet_and_commits(self):
        self.open_editor('song')
        search = self.page.locator('#entry-song-search')
        search.tap()
        self.page.wait_for_selector('#entry-song-menu:not([hidden])')
        expect(search).to_be_visible()
        self.assertEqual(self.page.evaluate(
            "() => document.querySelector('#entry-song-menu')"
            ".contains(document.querySelector('#entry-song-search'))"), False)
        # filtering happens in the sheet's own search field
        sheet_search = self.page.locator('#entry-song-menu .editor__picker-sheetsearch')
        expect(sheet_search).to_be_visible()
        sheet_search.fill('sihol')
        option = self.page.locator('#entry-song-menu .editor__songoption', has_text='Sihol')
        expect(option).to_be_visible()
        option.tap()
        self.page.wait_for_function(
            "() => document.getElementById('id_song').value === '%d'" % self.song.id)

    def test_song_option_text_is_vertically_centred(self):
        self.open_editor('song')
        self.page.locator('#entry-song-search').tap()
        self.page.wait_for_selector('#entry-song-menu:not([hidden])')
        geo = self.page.evaluate("""() => {
          const row = document.querySelector('#entry-song-menu .editor__songoption');
          const rr = row.getBoundingClientRect();
          const cs = getComputedStyle(row);
          const text = [...row.childNodes].find(n => n.nodeType === 3 && n.textContent.trim());
          const range = document.createRange();
          range.selectNode(text);
          const tr = range.getClientRects()[0];
          return {delta: Math.abs((tr.top + tr.height / 2) - (rr.top + rr.height / 2)),
                  display: cs.display, align: cs.alignItems};
        }""")
        self.assertLessEqual(geo['delta'], 2.5, geo)
        # centring is explicit flex, not UA button behaviour (owner's phone)
        self.assertEqual(geo['display'], 'flex', geo)
        self.assertEqual(geo['align'], 'center', geo)

    # -- Chapter / verse grids --------------------------------------------------

    def test_chapter_picker_is_a_number_grid_without_filter(self):
        self.open_editor('scripture')
        self.page.locator('#entry-book-menu .editor__songoption', has_text='Yohanes').tap()
        self.page.locator('#entry-chapter-trigger').tap()
        self.page.wait_for_selector('#entry-chapter-menu:not([hidden])')
        expect(self.page.locator('#entry-chapter-menu input[type="search"]')).to_be_hidden()
        geo = self.page.evaluate("""() => {
          const tiles = [...document.querySelectorAll('#entry-chapter-options .editor__picker-option')];
          const rs = tiles.slice(0, 4).map((el) => { const r = el.getBoundingClientRect();
            return {x: Math.round(r.x), y: Math.round(r.y), h: Math.round(r.height)}; });
          return {count: tiles.length, rs};
        }""")
        self.assertEqual(geo['count'], 21)
        self.assertEqual(geo['rs'][0]['y'], geo['rs'][1]['y'])
        self.assertGreaterEqual(geo['rs'][0]['h'], 44)
        self.page.locator('#entry-chapter-options .editor__picker-option[data-value="3"]').tap()
        expect(self.page.locator('#entry-chapter-trigger')).to_contain_text('3')

    def test_verse_range_paints_between_from_and_to(self):
        self.open_editor('scripture')
        self.page.locator('#entry-book-menu .editor__songoption', has_text='Yohanes').tap()
        self.page.locator('#entry-chapter-trigger').tap()
        self.page.locator('#entry-chapter-options .editor__picker-option[data-value="3"]').tap()
        self.page.locator('#entry-verse_start-trigger').tap()
        self.page.locator('#entry-verse_start-options .editor__picker-option[data-value="2"]').tap()
        self.page.locator('#entry-verse_end-trigger').tap()
        self.page.locator('#entry-verse_end-options .editor__picker-option[data-value="5"]').tap()
        # reopen To: 3 and 4 are painted as the range between 2 and 5
        self.page.locator('#entry-verse_end-trigger').tap()
        ranged = self.page.evaluate("""() => [...document.querySelectorAll(
          '#entry-verse_end-options .editor__picker-option.is-range')].map((el) => el.dataset.value)""")
        self.assertEqual(ranged, ['3', '4'])

    # -- Date modal -------------------------------------------------------------

    def test_date_picker_is_a_modal_with_ok_cancel_on_phone(self):
        self.page.goto(self.live_server_url + reverse('web-tatib-service', args=[self.template.id]))
        self.page.wait_for_load_state('networkidle')
        self.page.locator('[data-generate-open]').tap()
        self.page.wait_for_selector('#generateModal[open]')
        self.page.locator('[data-generate-next]').tap()
        self.page.locator('[data-date-picker-trigger]').tap()
        cal = self.page.locator('.editor__date-calendar')
        expect(cal).to_have_class('editor__date-calendar is-modal')
        ok = cal.locator('[data-date-modal-ok]')
        cancel = cal.locator('[data-date-modal-cancel]')
        expect(ok).to_be_visible()
        expect(cancel).to_be_visible()
        before = self.page.locator('[data-date-picker-value]').input_value()
        cal.locator('[data-date$="-25"]').tap(force=True)
        self.page.wait_for_timeout(300)
        self.assertEqual(
            cal.locator('[data-date$="-25"]').get_attribute('aria-selected'), 'true')
        # pending only: committed value unchanged until OK
        self.assertEqual(self.page.locator('[data-date-picker-value]').input_value(), before)
        ok.evaluate('el => el.click()')
        self.page.wait_for_timeout(300)
        self.assertTrue(self.page.locator('[data-date-picker-value]').input_value().endswith('-25'))
        # reopening and cancelling discards the pending day
        self.page.locator('[data-date-picker-trigger]').tap()
        cal.locator('[data-date$="-26"]').tap(force=True)
        cancel.evaluate('el => el.click()')
        self.assertTrue(self.page.locator('[data-date-picker-value]').input_value().endswith('-25'))

    # -- Desktop guardrail -------------------------------------------------------

    def test_desktop_book_menu_stays_anchored_with_field_in_form(self):
        self.page.set_viewport_size({'width': 1440, 'height': 900})
        self.open_editor('scripture')
        expect(self.page.locator('#entry-book-menu')).to_be_visible()
        self.assertEqual(self.page.locator('#entry-book-menu #entry-book-search').count(), 0)
        box = self.menu_box('#entry-book-menu')
        self.assertLess(box['bottom'], box['vh'] - 100)
