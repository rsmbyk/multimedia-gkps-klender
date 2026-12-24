"""The shared backdrop sheet and hold gesture on phone (spec 296, foundational + US3).

Phone viewport 390x844 with a touch context. A hold is driven with real
PointerEvents dispatched at the row's centre in Chromium (Playwright's
touchscreen has tap only) — the page's own timer/movement logic is the real
code under test. Skips cleanly without Playwright.
"""
import unittest

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import override_settings, tag
from django.urls import reverse

from multimedia.songs import models as songs
from multimedia.tatib import models as tatib
from datetime import date

try:
    from playwright.sync_api import expect
    from tests.e2e.browser import sync_playwright
    HAS_PLAYWRIGHT = True
except ImportError:  # pragma: no cover - depends on environment
    HAS_PLAYWRIGHT = False


def pointer(kind, x, y):
    return """([x, y]) => {
      const t = document.elementFromPoint(x, y);
      const o = {bubbles: true, cancelable: true, pointerType: 'touch',
                 clientX: x, clientY: y, screenX: x, screenY: y,
                 pointerId: 7, isPrimary: true, button: 0, buttons: 1};
      t.dispatchEvent(new PointerEvent('%s', o));
    }""" % kind


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class MobileSheetE2ETests(StaticLiveServerTestCase):
    def setUp(self):
        self.hymn_book = songs.Book.objects.create(
            name='Kidung Jemaat', short_name='KJ', is_hymn_book=True)
        self.book = songs.Book.objects.create(name='Buku Ende', short_name='BE')
        self.song = songs.Song.objects.create(book=self.book, title='Sihol Pujionku')
        songs.Verse.objects.create(song=self.song, number=1, lyric='Bait satu')
        self.service = tatib.TataIbadah.objects.create(
            name='Ibadah Minggu', date=date(2026, 12, 20), is_active=True)
        self.template = tatib.TataIbadah.objects.create(
            name='Minggu Biasa', kind=tatib.TataIbadahKind.TEMPLATE, is_active=True)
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

    # -- helpers ---------------------------------------------------------

    def open_kidung(self):
        self.page.goto(self.live_server_url + reverse('web-books'))
        self.page.wait_for_load_state('networkidle')
        self.page.locator('#drawerControl').tap()
        self.page.locator('[data-panel="kidung"]').tap()
        self.page.wait_for_selector('#panelBody .book')

    def centre(self, locator):
        locator.scroll_into_view_if_needed()
        box = locator.bounding_box()
        return box['x'] + box['width'] / 2, box['y'] + box['height'] / 2

    def fire(self, locator, kind, x, y):
        locator.evaluate(
            """(el, args) => {
              const [kind, x, y] = args;
              const o = {bubbles: true, cancelable: true, pointerType: 'touch',
                         clientX: x, clientY: y, screenX: x, screenY: y,
                         pointerId: 7, isPrimary: true, button: 0, buttons: 1};
              el.dispatchEvent(new PointerEvent(kind, o));
            }""", [kind, x, y])

    def hold(self, locator):
        x, y = self.centre(locator)
        self.fire(locator, 'pointerdown', x, y)
        self.page.wait_for_timeout(650)
        self.fire(locator, 'pointerup', x, y)
        # a real browser fires click right after pointerup; simulate that
        # release click so the hold's suppression is spent on it, as in life.
        locator.evaluate("el => el.dispatchEvent(new MouseEvent('click', {bubbles: true, cancelable: true}))")

    # -- foundational sheet contract -------------------------------------

    def test_hold_on_songbook_row_opens_sheet_without_navigating(self):
        self.open_kidung()
        row = self.page.locator('#panelBody .book', has_text='Buku Ende')
        self.hold(row)
        sheet = self.page.locator('#actionSheet[open]')
        expect(sheet).to_be_visible()
        expect(self.page.locator('#actionSheet')).to_contain_text('Buku Ende')
        # released hold must not navigate to the songbook page
        self.assertTrue(self.page.url.endswith('/songs/'))

    def test_sheet_actions_are_edit_and_delete_for_the_row(self):
        self.open_kidung()
        self.hold(self.page.locator('#panelBody .book', has_text='Buku Ende'))
        actions = self.page.locator('#actionSheet [data-sheet-action]')
        expect(actions).to_have_count(2)
        expect(actions.nth(0)).to_contain_text('Edit')
        expect(actions.nth(1)).to_contain_text('Delete')

    def test_row_buttons_are_not_drawn_on_phone(self):
        self.open_kidung()
        expect(self.page.locator('#panelBody .row-edit').first).to_be_hidden()
        expect(self.page.locator('#panelBody .row-delete').first).to_be_hidden()

    def test_movement_cancels_the_hold_into_scroll(self):
        self.open_kidung()
        row = self.page.locator('#panelBody .book', has_text='Buku Ende')
        x, y = self.centre(row)
        self.fire(row, 'pointerdown', x, y)
        self.fire(row, 'pointermove', x, y + 40)
        self.page.wait_for_timeout(650)
        self.fire(row, 'pointerup', x, y)
        expect(self.page.locator('#actionSheet[open]')).to_have_count(0)

    def test_sheet_animates_open_and_close(self):
        self.open_kidung()
        self.hold(self.page.locator('#panelBody .book', has_text='Buku Ende'))
        expect(self.page.locator('#actionSheet[open]')).to_be_visible()
        anim = self.page.evaluate(
            "() => getComputedStyle(document.getElementById('actionSheet')).animationName")
        self.assertIn('sheet-in', anim)
        self.page.keyboard.press('Escape')
        # the exit animation plays before the native close lands
        self.page.wait_for_function(
            "() => document.getElementById('actionSheet').classList.contains('closing')")
        self.page.wait_for_selector('#actionSheet[open]', state='detached', timeout=3000)

    def test_escape_closes_sheet_and_returns_focus_to_row(self):
        self.open_kidung()
        row = self.page.locator('#panelBody .book', has_text='Buku Ende')
        self.hold(row)
        expect(self.page.locator('#actionSheet[open]')).to_be_visible()
        self.page.keyboard.press('Escape')
        expect(self.page.locator('#actionSheet[open]')).to_have_count(0)
        self.page.wait_for_function(
            "() => document.activeElement?.classList?.contains('book') === true")

    def test_hold_on_song_row_opens_sheet_and_tap_navigates(self):
        self.open_kidung()
        self.page.locator('#panelBody .book', has_text='Buku Ende').tap()
        self.page.wait_for_selector('#chList .songrow')
        expect(self.page.locator('#chList .row-edit').first).to_be_hidden()
        self.hold(self.page.locator('#chList .songrow', has_text='Sihol Pujionku'))
        sheet = self.page.locator('#actionSheet[open]')
        expect(sheet).to_be_visible()
        expect(sheet).to_contain_text('Sihol Pujionku')
        # the songbook name rides along as the sheet subheader
        expect(self.page.locator('#sheetSub')).to_contain_text('Buku Ende')
        expect(sheet).to_contain_text('Edit song')
        expect(sheet).to_contain_text('Delete song')
        self.page.keyboard.press('Escape')
        self.page.locator('#chList .songrow', has_text='Sihol Pujionku').tap()
        self.page.wait_for_function(
            "() => location.pathname === '/songs/%d/'" % self.song.id)

    def test_hold_on_service_row_opens_sheet_and_tap_navigates(self):
        self.page.goto(self.live_server_url + reverse('web-tatib'))
        self.page.wait_for_load_state('networkidle')
        self.page.locator('#drawerControl').tap()
        self.page.locator('[data-panel="tatib"]').tap()
        self.page.wait_for_selector('#panelBody .book')
        expect(self.page.locator('#panelBody .row-edit').first).to_be_hidden()
        self.hold(self.page.locator('#panelBody .book', has_text='Ibadah Minggu'))
        sheet = self.page.locator('#actionSheet[open]')
        expect(sheet).to_be_visible()
        expect(sheet).to_contain_text('Edit Tata Ibadah')
        expect(sheet).to_contain_text('Delete Tata Ibadah')
        self.page.keyboard.press('Escape')
        self.page.locator('#panelBody .book', has_text='Ibadah Minggu').tap()
        self.page.wait_for_function(
            "() => location.pathname === '/tatib/%d/'" % self.service.id)

    def test_hold_on_template_row_says_delete_tata_ibadah(self):
        self.page.goto(self.live_server_url + reverse('web-tatib') + '?mode=template')
        self.page.wait_for_load_state('networkidle')
        self.page.locator('#drawerControl').tap()
        self.page.locator('[data-panel="tatib"]').tap()
        self.page.wait_for_selector('#panelBody .book')
        self.hold(self.page.locator('#panelBody .book', has_text='Minggu Biasa'))
        sheet = self.page.locator('#actionSheet[open]')
        expect(sheet).to_be_visible()
        expect(sheet).to_contain_text('Edit Tata Ibadah')
        expect(sheet).to_contain_text('Delete Tata Ibadah')
        expect(sheet).not_to_contain_text('Delete template')

    def test_tap_on_songbook_row_still_navigates(self):
        self.open_kidung()
        self.page.locator('#panelBody .book', has_text='Buku Ende').tap()
        self.page.wait_for_selector('#chList .songrow')
        expect(self.page.locator('#actionSheet[open]')).to_have_count(0)

    def test_real_touch_hold_then_single_scrim_tap_closes(self):
        self.open_kidung()
        row = self.page.locator('#panelBody .book', has_text='Buku Ende')
        x, y = self.centre(row)
        session = self.page.context.new_cdp_session(self.page)

        def touch(typ, tx, ty):
            points = [{'x': tx, 'y': ty, 'id': 1}] if typ != 'touchEnd' else []
            session.send('Input.dispatchTouchEvent',
                         {'type': typ, 'touchPoints': points})

        touch('touchStart', x, y)
        self.page.wait_for_timeout(700)
        touch('touchEnd', x, y)
        expect(self.page.locator('#actionSheet[open]')).to_be_visible()
        self.assertTrue(self.page.url.endswith('/songs/'))
        # one tap on the scrim above the sheet closes it
        touch('touchStart', 195, 110)
        touch('touchEnd', 195, 110)
        self.page.wait_for_selector('#actionSheet[open]', state='detached')
        session.detach()

    def test_real_touch_backdrop_tap_leaks_no_events_underneath(self):
        # Owner's phone: dismissing via the scrim showed the pressed effect
        # on the control underneath (compat mouse events hit-tested after
        # the dialog closed). No pointer/mouse event may reach the tile,
        # and a deliberate tap right after dismissal must still work.
        self.open_kidung()
        row = self.page.locator('#panelBody .book', has_text='Buku Ende')
        bx, by = self.centre(row)
        session = self.page.context.new_cdp_session(self.page)

        def touch(typ, tx, ty):
            points = [{'x': tx, 'y': ty, 'id': 1}] if typ != 'touchEnd' else []
            session.send('Input.dispatchTouchEvent',
                         {'type': typ, 'touchPoints': points})

        touch('touchStart', bx, by)
        self.page.wait_for_timeout(700)
        touch('touchEnd', bx, by)
        expect(self.page.locator('#actionSheet[open]')).to_be_visible()
        self.page.evaluate("""() => {
          window.__tileEvents = {pointerdown: 0, mousedown: 0, click: 0};
          const panel = document.getElementById('panelBody');
          ['pointerdown', 'mousedown', 'click'].forEach((name) => {
            panel.addEventListener(name, (e) => {
              if (e.target.closest('.book')) window.__tileEvents[name]++;
            });
          });
        }""")
        touch('touchStart', bx, by)
        touch('touchEnd', bx, by)
        self.page.wait_for_selector('#actionSheet[open]', state='detached')
        self.page.wait_for_timeout(400)
        leaked = self.page.evaluate("() => window.__tileEvents")
        self.assertEqual(leaked, {'pointerdown': 0, 'mousedown': 0, 'click': 0}, leaked)
        # a deliberate tap immediately afterwards still activates the tile
        touch('touchStart', bx, by)
        touch('touchEnd', bx, by)
        self.page.wait_for_timeout(400)
        after = self.page.evaluate("() => window.__tileEvents")
        self.assertGreaterEqual(after['pointerdown'], 1, after)
        session.detach()

    def test_sheet_header_breathes_and_actions_have_icons(self):
        self.open_kidung()
        self.hold(self.page.locator('#panelBody .book', has_text='Buku Ende'))
        geo = self.page.evaluate("""() => {
          const sheet = document.getElementById('actionSheet').getBoundingClientRect();
          const title = document.getElementById('sheetTitle');
          const range = document.createRange();
          range.selectNodeContents(title);
          const tr = range.getClientRects()[0];
          const firstAction = document.querySelector('#sheetActions .sheet__action');
          const icon = firstAction && firstAction.querySelector('svg');
          const ir = icon ? icon.getBoundingClientRect() : null;
          const sub = document.getElementById('sheetSub');
          const subBottom = sub && !sub.hidden ? sub.getBoundingClientRect().bottom : tr.bottom;
          const actTop = firstAction ? firstAction.getBoundingClientRect().top : tr.bottom;
          return {titleTopGap: Math.round(tr.top - sheet.top),
                  belowGap: Math.round(actTop - subBottom),
                  sheetLeft: Math.round(sheet.left), sheetW: Math.round(sheet.width),
                  innerW: window.innerWidth,
                  iconW: ir ? Math.round(ir.width) : 0};
        }""")
        self.assertGreaterEqual(geo['titleTopGap'], 30, geo)
        self.assertGreaterEqual(geo['belowGap'], 8, geo)
        self.assertLessEqual(geo['belowGap'], 14, geo)
        # full-bleed like the preview: no inset from either edge
        self.assertLessEqual(geo['sheetLeft'], 1, geo)
        self.assertGreaterEqual(geo['sheetW'], geo['innerW'] - 1, geo)
        self.assertGreaterEqual(geo['iconW'], 16, geo)
        # no close button in the header: the scrim tap dismisses (owner review)
        expect(self.page.locator('#sheetClose')).to_have_count(0)

    def test_first_action_tap_after_eaten_release_click_still_fires(self):
        # Owner's phone: the hold opens the sheet but the browser never
        # delivers the release click (the same first-click-after-dialog
        # behaviour as the backdrop). The suppression armed for that click
        # must not leak onto the first deliberate tap inside the sheet.
        self.open_kidung()
        row = self.page.locator('#panelBody .book', has_text='Buku Ende')
        x, y = self.centre(row)
        self.fire(row, 'pointerdown', x, y)
        self.page.wait_for_timeout(650)
        self.fire(row, 'pointerup', x, y)  # no click follows: it was eaten
        expect(self.page.locator('#actionSheet[open]')).to_be_visible()
        self.page.locator('[data-sheet-action="edit"]').tap()
        expect(self.page.locator('#editorModal[open]')).to_be_visible()

    def test_action_fires_on_clean_press_even_if_click_is_eaten(self):
        # Same device behaviour, one step later: a tap on a sheet button
        # may deliver no click at all. A clean press (down+up on the same
        # button) must still trigger the action exactly once.
        self.open_kidung()
        self.hold(self.page.locator('#panelBody .book', has_text='Buku Ende'))
        expect(self.page.locator('#actionSheet[open]')).to_be_visible()
        self.page.evaluate("""() => {
          document.addEventListener('click', (e) => {
            const b = e.target.closest && e.target.closest('[data-sheet-action]');
            if (b) { e.preventDefault(); e.stopPropagation(); }
          }, true);
        }""")
        btn = self.page.locator('[data-sheet-action="edit"]')
        x, y = self.centre(btn)
        self.fire(btn, 'pointerdown', x, y)
        self.fire(btn, 'pointerup', x, y)
        expect(self.page.locator('#editorModal[open]')).to_be_visible()

    def test_backdrop_tap_close_does_not_click_through(self):
        # Owner's phone: tapping the scrim to dismiss also activated the
        # control underneath. The synthesized click that follows the
        # dismissing press must be swallowed, not delivered below.
        self.open_kidung()
        self.hold(self.page.locator('#panelBody .book', has_text='Buku Ende'))
        expect(self.page.locator('#actionSheet[open]')).to_be_visible()
        self.page.evaluate("""() => {
          window.__tileClicks = 0;
          document.getElementById('panelBody').addEventListener('click', (e) => {
            if (e.target.closest('.book')) window.__tileClicks++;
          });
          const sheet = document.getElementById('actionSheet');
          const touchEv = new TouchEvent('touchstart', {bubbles: true, cancelable: true});
          sheet.dispatchEvent(touchEv);
          window.__touchPrevented = touchEv.defaultPrevented;
          const o = {bubbles: true, cancelable: true, pointerType: 'touch',
                     clientX: 195, clientY: 110, pointerId: 7, button: 0};
          sheet.dispatchEvent(new PointerEvent('pointerdown', o));
          sheet.dispatchEvent(new PointerEvent('pointerup', {...o, buttons: 0}));
        }""")
        expect(self.page.locator('#actionSheet[open]')).to_have_count(0)
        # the click a browser synthesizes right after that press, retargeted
        # to the tile underneath: it must not reach the tile's handler
        self.page.locator('#panelBody .book', has_text='Kidung Jemaat').evaluate(
            "el => el.dispatchEvent(new MouseEvent('click', {bubbles: true, cancelable: true}))")
        self.page.wait_for_timeout(400)
        self.assertEqual(self.page.evaluate("() => window.__tileClicks"), 0)
        self.assertTrue(self.page.evaluate("() => window.__touchPrevented"))

    def test_hold_on_hymn_row_opens_nothing(self):
        self.open_kidung()
        self.hold(self.page.locator('#panelBody .book', has_text='Kidung Jemaat'))
        expect(self.page.locator('#actionSheet[open]')).to_have_count(0)
