"""The sidebars are one stop per list, plus one for the row's actions (spec 273, US2).

A service list of 278 rows cost 839 Tab presses — the row link, then the two
hover-revealed actions of every row, plus the list container — and the panel
alone sat between the rail and the stage. Each list is now arrived at once and
walked with Arrow Up/Down; the row the ring is on lends its Edit/Delete pair the
next stop, walked with Arrow Left/Right.

The ordered stop sequence is what the owner specified, per sidebar, so these
tests walk from the rail's own stop — "when a sidebar is open, the next focus
should be that sidebar" — and assert the sequence: the filter, the toggle, the
chevron, the add button, the list, the group.

Run under Django's runner through ``StaticLiveServerTestCase``; skips cleanly when
Playwright is absent.
"""
import re
import unittest
from datetime import date

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import override_settings, tag
from django.urls import reverse

from multimedia.bible import models as bible
from multimedia.songs import models as songs
from multimedia.tatib import models as tatib

try:
    from playwright.sync_api import expect
    from tests.e2e.browser import sync_playwright
    HAS_PLAYWRIGHT = True
except ImportError:  # pragma: no cover - depends on environment
    HAS_PLAYWRIGHT = False

DESC = r"""
() => {
  const el = document.activeElement;
  if (!el || el === document.body) return {zone: 'body', name: '', cls: '', editorId: ''};
  const zone = el.closest('.chapters') ? 'chapters'
      : el.closest('.panel') ? 'panel'
      : el.closest('.rail') ? 'rail'
      : el.closest('.stage') ? 'stage' : 'other';
  return {
    zone,
    name: el.id || el.getAttribute('aria-label') || el.placeholder
        || (el.textContent || '').trim().slice(0, 40),
    cls: (el.className || '').toString().slice(0, 28),
    editorId: el.dataset ? (el.dataset.editorId || '') : '',
    href: el.getAttribute ? (el.getAttribute('href') || '') : '',
  };
}
"""

# The list's own state: which row holds the stop, which action holds the next.
LIST = r"""
(sel) => {
  const box = document.querySelector(sel);
  if (!box) return null;
  const painted = (el) => !!(el.offsetWidth || el.offsetHeight || el.getClientRects().length);
  const rows = [...box.querySelectorAll('li')].filter(painted);
  const links = rows.map((row) => row.querySelector('a[href]')).filter(Boolean);
  const buttons = [...box.querySelectorAll('button')].filter(painted);
  const active = document.activeElement;
  const row = active && active.closest('li');
  return {
    rowCount: rows.length,
    rowStops: links.filter((link) => link.tabIndex >= 0)
        .map((link) => link.dataset.name || link.textContent.trim()),
    actionStops: buttons.filter((button) => button.tabIndex >= 0)
        .map((button) => (button.dataset.editorId || '') + ':' + button.className),
    boxTabIndex: box.getAttribute('tabindex'),
    focused: active ? (active.id || active.getAttribute('aria-label') || '') : '',
    focusedEditorId: active && active.dataset ? (active.dataset.editorId || '') : '',
    focusedRowId: row ? (((row.querySelector('a[href]') || {}).dataset || {}).name
        || ((row.querySelector('a[href]') || {}).dataset || {}).i
        || ((row.querySelector('a[href]') || {}).textContent || '').trim().slice(0, 20)) : '',
    focusedGrip: !!(active && active.dataset && active.dataset.moveGrip),
  };
}
"""


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class SidebarKeyboardE2ETests(StaticLiveServerTestCase):
    def setUp(self):
        super().setUp()
        language = bible.Language.objects.create(name='Indonesia')
        version = bible.Version.objects.create(lang=language, name='Terjemahan Baru',
                                               abbreviation='TB')
        self.book = bible.Book.objects.create(name='Mat', testament='new', number_of_chapters=28)
        translation = bible.BookTranslation.objects.create(
            version=version, book=self.book, translation='Matius', abbreviation='Mat')
        for chapter in (1, 2, 3):
            bible.Verse.objects.create(book_translation=translation, chapter=chapter, verse=1,
                                       text='Kasih karunia %d' % chapter)

        # An ordinary songbook, so its rows carry the Edit/Delete pair.
        self.songbook = songs.Book.objects.create(
            name='Kidung Harian', short_name='KH', is_hymn_book=False)
        for number, title in enumerate(('Alpha', 'Beta', 'Gamma'), 1):
            song = songs.Song.objects.create(book=self.songbook, number=number, title=title)
            songs.Verse.objects.create(song=song, number=1, lyric='Bait %d' % number)

        self.service = tatib.TataIbadah.objects.create(
            name='Ibadah Sabar', date=date(2026, 12, 13), is_active=True)
        # A list long enough to arrow through: the ring needs somewhere to go.
        for offset, name in enumerate(('Ibadah Dua', 'Ibadah Tiga'), 1):
            tatib.TataIbadah.objects.create(
                name=name, date=date(2026, 12, 13 - offset), is_active=True)
        for order, text in enumerate(('Salam', 'Doa', 'Firman'), 1):
            tatib.ServiceEntry.objects.create(
                tatib=self.service, kind=tatib.ServiceEntryKind.TEXT, order_number=order,
                title=text, text='%s umat Tuhan.' % text)

        self._playwright = sync_playwright().start()
        try:
            self.browser = self._playwright.chromium.launch()
        except Exception as error:  # pragma: no cover - depends on environment
            self._playwright.stop()
            raise unittest.SkipTest(f'playwright browser unavailable: {error}')
        self.page = self.browser.new_page(viewport={'width': 1440, 'height': 900})

    def tearDown(self):
        self.browser.close()
        self._playwright.stop()
        super().tearDown()

    # -- helpers ---------------------------------------------------------

    def open(self, path):
        self.page.goto(self.live_server_url + path)
        self.page.wait_for_load_state('networkidle')
        expect(self.page.locator('.panel')).to_be_visible()

    def open_bible(self):
        self.open(reverse('web-bible-book', args=[self.book.pk]))

    def open_songbooks(self):
        self.open(reverse('web-books'))

    def open_songs(self):
        self.open(reverse('web-book', args=[self.songbook.pk]))

    def open_service(self):
        self.open(reverse('web-tatib-service', args=[self.service.pk]))

    def rail_stop(self):
        """Put the ring on the rail's own stop: the sidebars come after it."""
        self.page.evaluate(
            "() => { const rail = document.querySelector('.rail');"
            " const tile = rail.querySelector('[tabindex=\"0\"]')"
            "   || rail.querySelector('a[href], button');"
            " tile.focus(); }")
        self.page.wait_for_timeout(20)

    def stops(self, presses=24):
        """Every stop the keyboard reaches from the rail, up to the stage."""
        self.rail_stop()
        reached = []
        for _ in range(presses):
            self.page.keyboard.press('Tab')
            self.page.wait_for_timeout(20)
            info = self.page.evaluate(DESC)
            reached.append(info)
            if info['zone'] in ('stage', 'body'):
                break
        return reached

    def zone(self, name):
        return [stop for stop in self.stops() if stop['zone'] == name]

    def list_state(self, selector):
        return self.page.evaluate(LIST, selector)

    def tab_until(self, predicate, presses=14):
        """Press Tab from the rail until the predicate holds; returns the stop."""
        self.rail_stop()
        for _ in range(presses):
            self.page.keyboard.press('Tab')
            self.page.wait_for_timeout(20)
            info = self.page.evaluate(DESC)
            if predicate(info):
                return info
        raise AssertionError('never reached the wanted stop')

    # -- US2: the ordered stop sequence, per sidebar ----------------------

    def test_the_bible_book_sidebar_is_the_filter_the_chevron_and_the_list(self):
        self.open_bible()
        panel = self.zone('panel')
        self.assertEqual([stop['name'] for stop in panel[:2]],
                         ['bookFilter', 'panelCollapse'],
                         ('the panel opens with the filter and the chevron', panel))
        self.assertEqual(len(panel), 3, ('filter, chevron, list — three stops', panel))
        self.assertIn('book', panel[2]['cls'], ('the third stop is not a list row', panel[2]))
        state = self.list_state('#panelBody')
        self.assertEqual(len(state['rowStops']), 1,
                         ('the book list holds exactly one stop', state))

    def test_the_bible_chapter_sidebar_is_the_chevron_and_the_list(self):
        self.open_bible()
        chapters = self.zone('chapters')
        self.assertEqual([stop['name'] for stop in chapters[:1]], ['chCollapse'],
                         ('the chapter sidebar opens with the chevron', chapters))
        self.assertEqual(len(chapters), 2, ('chevron, list — two stops', chapters))
        state = self.list_state('#chBody')
        self.assertEqual(len(state['rowStops']), 1,
                         ('the chapter list holds exactly one stop', state))

    def test_the_songbook_sidebar_is_filter_chevron_add_list_and_group(self):
        self.open_songbooks()
        panel = self.zone('panel')
        self.assertEqual([stop['name'] for stop in panel[:3]],
                         ['bookFilter', 'panelCollapse', 'panelAdd'],
                         ('the songbook sidebar order', panel))
        self.assertEqual(len(panel), 5, ('filter, chevron, add, list, group', panel))
        self.assertIn('row-edit', panel[4]['cls'], ('the fifth stop is not the row group', panel[4]))

    def test_the_song_sidebar_is_filter_sort_chevron_add_list_and_group(self):
        self.open_songs()
        chapters = self.zone('chapters')
        self.assertEqual([stop['name'] for stop in chapters[:4]],
                         ['songFilter', 'songSort', 'chCollapse', 'songAdd'],
                         ('the song sidebar order', chapters))
        self.assertEqual(len(chapters), 6, ('filter, sort, chevron, add, list, group', chapters))
        self.assertIn('row-edit', chapters[5]['cls'],
                      ('the sixth stop is not the row group', chapters[5]))

    def test_the_service_sidebar_is_filter_toggle_chevron_add_list_and_group(self):
        self.open_service()
        panel = self.zone('panel')
        self.assertEqual([stop['name'] for stop in panel[:4]],
                         ['bookFilter', 'tatibMode', 'panelCollapse', 'panelAdd'],
                         ('the service sidebar order', panel))
        self.assertEqual(len(panel), 6, ('filter, toggle, chevron, add, list, group', panel))
        self.assertIn('row-edit', panel[5]['cls'],
                      ('the sixth stop is not the row group', panel[5]))

    # -- US2: the arrows, and the group that follows the ring -------------

    def test_the_arrows_walk_the_list_and_its_actions_follow(self):
        self.open_service()
        self.tab_until(lambda info: 'book' in info['cls'] and info['zone'] == 'panel')
        first = self.list_state('#panelBody')

        for _ in range(2):                       # two rows down
            self.page.keyboard.press('ArrowDown')
            self.page.wait_for_timeout(20)
        moved = self.list_state('#panelBody')
        self.assertEqual(len(moved['rowStops']), 1,
                         ('the list holds one stop after arrowing', moved))
        self.assertNotEqual(moved['focusedRowId'], first['focusedRowId'],
                            ('ArrowDown did not move the ring', first, moved))

        self.page.keyboard.press('Tab')
        self.page.wait_for_timeout(20)
        group = self.list_state('#panelBody')
        self.assertIn('row-edit', self.page.evaluate(DESC)['cls'],
                      ('Tab did not land on the row group', group))
        self.assertEqual(group['focusedEditorId'], group['focusedRowId'],
                         ('the group belongs to another row than the ring', group))

        self.page.keyboard.press('ArrowRight')
        self.page.wait_for_timeout(20)
        right = self.list_state('#panelBody')
        self.assertIn('row-delete', self.page.evaluate(DESC)['cls'],
                      ('ArrowRight did not move within the group', right))
        self.assertEqual(right['focusedEditorId'], group['focusedEditorId'],
                         ('ArrowRight left the row', right))

        self.page.keyboard.press('ArrowLeft')
        self.page.wait_for_timeout(20)
        back = self.list_state('#panelBody')
        self.assertIn('row-edit', self.page.evaluate(DESC)['cls'],
                      ('ArrowLeft did not come back to Edit', back))

    # -- US3: the service's entries list ---------------------------------

    def test_the_service_entries_sidebar_is_one_list_stop(self):
        self.open_service()
        state = self.list_state('#chBody')
        self.assertGreater(state['rowCount'], 2, 'the fixture needs an entries list')
        self.assertEqual(len(state['rowStops']), 1,
                         ('the entries list is not one stop', state))
        self.assertEqual(state['boxTabIndex'], '-1',
                         ('the entries list container is a stop of its own', state))

    def test_the_arrows_walk_the_service_entries_and_tab_takes_the_grip(self):
        self.open_service()
        self.tab_until(lambda info: info['zone'] == 'chapters' and 'songrow' in info['cls'])
        first = self.list_state('#chBody')
        self.assertEqual(len(first['rowStops']), 1, ('the entries list is not one stop', first))

        self.page.keyboard.press('ArrowDown')
        self.page.wait_for_timeout(30)
        second = self.list_state('#chBody')
        self.assertNotEqual(second['focusedRowId'], first['focusedRowId'],
                            ('ArrowDown did not walk the entries', first, second))
        self.assertEqual(len(second['rowStops']), 1,
                         ('the entries list lost its single stop', second))
        self.assertTrue(second['rowStops'][0].lstrip().startswith('2'),
                        ('the ring is not on the second entry', second))

        self.page.keyboard.press('Tab')
        self.page.wait_for_timeout(30)
        group = self.list_state('#chBody')
        self.assertTrue(group['focusedGrip'],
                        ('Tab did not land on the entry\'s reorder grip', group))

    def test_the_grip_keeps_the_arrow_keys_for_the_reorder(self):
        """On a grip, Up/Down moves the row: reorder.js owns the keys there."""
        self.open_service()
        self.tab_until(lambda info: info['zone'] == 'chapters' and 'songrow' in info['cls'])
        self.page.keyboard.press('Tab')                       # onto the grip
        self.page.wait_for_timeout(30)
        self.assertTrue(self.list_state('#chBody')['focusedGrip'], 'not on a grip')
        order = self.page.evaluate(
            "() => [...document.querySelectorAll('#chList li')].map((li) => li.dataset.num || '')")
        self.page.keyboard.press('ArrowDown')
        self.page.wait_for_timeout(600)
        moved = self.page.evaluate(
            "() => [...document.querySelectorAll('#chList li')].map((li) => li.dataset.num || '')")
        after = self.list_state('#chBody')
        self.assertNotEqual(moved, order, ('ArrowDown on the grip did not reorder', order, moved))
        self.assertTrue(after['focusedGrip'],
                        ('the ring left the grip instead of holding the row', after))

    # -- US2: the list survives an in-page navigation ----------------------

    def test_the_list_keeps_one_stop_after_a_row_opens_a_page(self):
        """A row that navigates in place must not hand the list back to Tab.

        The shell reconciles a swapped page into the live rows and mirrors the
        fresh node's attributes onto them (reading.js `reconcileNode`), which
        drops the `tabindex` the list put there; without re-applying it, every
        row is a stop again and Tab walks the list row by row.
        """
        self.open(reverse('web-bible-chapter', args=[self.book.pk, 1]))
        expect(self.page.locator('#chBody li a.ch-num')).to_have_count(self.book.number_of_chapters)
        self.rail_stop()
        self.tab_until(lambda info: 'ch-num' in info['cls'])

        # a chapter other than the one on the stage, so the swap is observable
        self.page.evaluate(
            "() => [...document.querySelectorAll('#chBody a.ch-num')]"
            ".filter((a) => a.getAttribute('aria-current') !== 'true')[0].focus()")
        target = self.page.evaluate("() => document.activeElement.getAttribute('href')")
        self.page.keyboard.press('Enter')
        self.page.wait_for_url(re.compile(re.escape(target)), timeout=5000)
        self.page.wait_for_timeout(400)

        state = self.list_state('#chBody')
        self.assertEqual(len(state['rowStops']), 1,
                         ('the chapter list is not one stop after the swap', state))
        self.assertEqual(state['boxTabIndex'], '-1',
                         ('the list container became a stop again', state))
        before = state['focused']
        self.page.keyboard.press('Tab')
        self.page.wait_for_timeout(30)
        after = self.list_state('#chBody')
        self.assertNotIn('ch-num', self.page.evaluate(DESC)['cls'],
                         ('Tab walked to the next row instead of leaving the list',
                          before, after))