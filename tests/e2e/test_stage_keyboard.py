"""A stage group is one Tab stop, walked with the arrows (spec 273, US4).

The stage's clusters — a Bible's TB/SIM toggle, a service's four add tiles, an
entry's Preview/Edit/Delete, the Media Library's pills — were one stop per button,
so a three-entry service cost 27 presses. Each cluster now answers Tab once and
the arrows move inside it. The Media Library's file list is its own shape since
spec 282: the list is one stop on the focused row, arrows move between rows, and
Tab enters that row's buttons.

The song page is the exception the owner asked for: its grip and edit alternate,
one stop each, and the grip reorders the verse with Arrow Up/Down the way a
service entry's grip does.

Run under Django's runner through ``StaticLiveServerTestCase``; skips cleanly when
Playwright is absent.
"""
import json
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
  if (!el || el === document.body) return {zone: 'body', name: '', cls: '', pressed: ''};
  const zone = el.closest('dialog') ? 'dialog'
      : el.closest('#read') ? 'stage'
      : el.closest('.chapters') ? 'chapters'
      : el.closest('.panel') ? 'panel'
      : el.closest('.rail') ? 'rail' : 'other';
  return {
    zone,
    name: el.getAttribute('aria-label') || el.id || el.placeholder
        || (el.textContent || '').trim().slice(0, 30),
    cls: (el.className || '').toString().slice(0, 30),
    pressed: el.getAttribute('aria-pressed') || el.getAttribute('aria-checked') || '',
    tabindex: el.getAttribute('tabindex'),
  };
}
"""

# A group's own state: how many of its members are stops, and where the ring is.
GROUP = r"""
(sel) => {
  const box = document.querySelector(sel);
  if (!box) return null;
  const painted = (el) => !!(el.offsetWidth || el.offsetHeight || el.getClientRects().length);
  const members = [...box.querySelectorAll('a[href], button:not([disabled]), input:not([disabled])')]
      .filter(painted);
  const a = document.activeElement;
  return {
    count: members.length,
    stops: members.filter((el) => el.tabIndex >= 0).length,
    owner: (a && box.contains(a)) ? (a.getAttribute('aria-label') || (a.textContent || '').trim().slice(0, 18)) : '',
    pressed: (a && box.contains(a)) ? (a.getAttribute('aria-pressed') || '') : '',
  };
}
"""


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class StageKeyboardE2ETests(StaticLiveServerTestCase):
    def setUp(self):
        super().setUp()
        language = bible.Language.objects.create(name='Indonesia')
        version = bible.Version.objects.create(lang=language, name='Terjemahan Baru',
                                               abbreviation='TB')
        self.book = bible.Book.objects.create(name='Mat', testament='new', number_of_chapters=28)
        translation = bible.BookTranslation.objects.create(
            version=version, book=self.book, translation='Matius', abbreviation='Mat')
        for chapter in (1, 2):
            bible.Verse.objects.create(book_translation=translation, chapter=chapter, verse=1,
                                       text='Kasih karunia %d' % chapter)

        # An ordinary songbook: its verses carry the grip and the edit.
        self.songbook = songs.Book.objects.create(
            name='Kidung Harian', short_name='KH', is_hymn_book=False)
        self.song = songs.Song.objects.create(book=self.songbook, number=7, title='Pagi')
        self.verses = [songs.Verse.objects.create(song=self.song, number=n, lyric='Bait %d' % n)
                       for n in (1, 2, 3)]

        self.service = tatib.TataIbadah.objects.create(
            name='Ibadah Tiga', date=date(2026, 12, 13), is_active=True)
        for order, text in enumerate(('Salam', 'Doa'), 1):
            tatib.ServiceEntry.objects.create(
                tatib=self.service, kind=tatib.ServiceEntryKind.TEXT, order_number=order,
                title=text, text='%s umat Tuhan.' % text)

        self._playwright = sync_playwright().start()
        try:
            self.browser = self._playwright.chromium.launch()
        except Exception as error:  # pragma: no cover - depends on environment
            self._playwright.stop()
            raise unittest.SkipTest(f'playwright browser unavailable: {error}')

    def tearDown(self):
        self.browser.close()
        self._playwright.stop()
        super().tearDown()

    # -- helpers ---------------------------------------------------------

    def page_for(self, path, media=True):
        page = self.browser.new_page(viewport={'width': 1440, 'height': 900})
        sample = {'sha256': 'a' * 64, 'name': 'notes.pdf', 'family': 'pdf', 'size': 2048,
                  'uploaded_at': '2026-12-10T12:00:00+00:00', 'unused_since': None,
                  'delete_at': None}

        def companion(route):
            url = route.request.url
            if url.endswith('/status'):
                payload = {'connection': 'connected', 'file_count': 1, 'total_size': 2048,
                           'retention': '30', 'write_token': 'test-token'}
            elif url.endswith('/files') or url.endswith('/references'):
                payload = {'files': [sample]}
            elif url.endswith('/unused'):
                payload = {'files': []}
            else:
                payload = {'error': 'Not found'}
            route.fulfill(status=200, content_type='application/json', body=json.dumps(payload),
                          headers={'Access-Control-Allow-Origin': self.live_server_url})
        page.route('http://127.0.0.1:63174/**', companion if media else (lambda route: route.abort()))
        page.goto(self.live_server_url + path)
        page.wait_for_load_state('networkidle')
        expect(page.locator('#read')).to_be_visible()
        return page

    def stops(self, page, presses=30):
        """Every stop from the rail onwards, until the page runs out."""
        page.evaluate(
            "() => { const rail = document.querySelector('.rail');"
            " const tile = rail.querySelector('[tabindex=\"0\"]') || rail.querySelector('a[href]');"
            " tile.focus(); }")
        page.wait_for_timeout(20)
        reached = []
        for _ in range(presses):
            page.keyboard.press('Tab')
            page.wait_for_timeout(20)
            info = page.evaluate(DESC)
            reached.append(info)
            if info['zone'] == 'body':
                break
        return reached

    def stage_only(self, page):
        return [stop for stop in self.stops(page) if stop['zone'] == 'stage']

    # -- US4.1: the Bible stage -------------------------------------------

    def test_the_bible_stage_is_the_project_button_and_one_toggle(self):
        page = self.page_for(reverse('web-bible-chapter', args=[self.book.pk, 1]))
        stage = self.stage_only(page)
        self.assertEqual([stop['name'] for stop in stage], ['langTb', 'Project'],
                         ('the Bible stage is the toggle and the Project button', stage))
        self.assertEqual(stage[0]['pressed'], 'true',
                         ('the toggle opens on the edition the page is showing', stage[0]))

        page.evaluate("() => document.getElementById('langTb').focus()")
        page.keyboard.press('ArrowRight')                     # TB -> SIM
        page.wait_for_timeout(30)
        moved = page.evaluate(DESC)
        self.assertEqual(moved['name'], 'langSim', ('ArrowRight is not SIM', moved))
        self.assertEqual(moved['pressed'], 'false',
                         ('an unselected toggle refused the ring', moved))
        group = page.evaluate(GROUP, '.read__lang')
        self.assertEqual((group['count'], group['stops']), (2, 1),
                         ('the toggle is not one stop', group))
        page.close()

    # -- US4.2: the service stage ------------------------------------------

    def test_the_service_stage_groups_its_add_row_and_its_entry_actions(self):
        page = self.page_for(reverse('web-tatib-service', args=[self.service.pk]))
        stage = self.stage_only(page)
        self.assertEqual(stage[0]['name'], 'Project', stage)
        kinds = ['add' if 'entry__add' in stop['cls'] else 'acts' for stop in stage[1:]]
        # Project, then (add row, entry actions) per entry, and the closing add row:
        # two entries cost six stops where they cost thirteen before.
        self.assertGreaterEqual(len(stage), 5,
                                ('the stage did not collapse to its clusters', stage))
        self.assertTrue(all(left != right for left, right in zip(kinds, kinds[1:])),
                        ('the add row and the entry actions do not alternate', stage))
        self.assertEqual(sorted(set(kinds)), ['acts', 'add'], stage)
        for selector in ('.entry__add', '.entry__acts'):
            group = page.evaluate(GROUP, selector)
            self.assertEqual(group['stops'], 1, ('%s is not one stop' % selector, group))
            self.assertGreater(group['count'], 1, ('%s has nothing to walk' % selector, group))

        stage_target = page.evaluate(
            "() => { const b = document.querySelector('.entry__add .entry__add-btn');"
            " b.focus(); return true; }")
        self.assertTrue(stage_target)
        page.keyboard.press('ArrowRight')
        page.wait_for_timeout(30)
        moved = page.evaluate(DESC)
        self.assertEqual(moved['name'], '+ Song', ('ArrowRight did not walk the add row', moved))
        self.assertEqual(page.evaluate(GROUP, '.entry__add')['stops'], 1,
                         'the add row lost its single stop')

        page.keyboard.press('Tab')                            # leaves the add row
        page.wait_for_timeout(30)
        landed = page.evaluate(DESC)
        self.assertIn('entry__ctrl', landed['cls'],
                      ('Tab did not leave the add row for the entry actions', landed))
        page.close()

    # -- US4.3: the song stage ---------------------------------------------

    def test_the_song_stage_alternates_the_grip_and_the_edit_per_verse(self):
        page = self.page_for(reverse('web-song', args=[self.song.pk]))
        stage = self.stage_only(page)
        self.assertEqual([stop['name'] for stop in stage[:2]], ['Add verse', 'Project'], stage)
        self.assertEqual([stop['cls'] for stop in stage[2:]],
                         ['v__grip', 'v__edit', 'v__grip', 'v__edit', 'v__grip', 'v__edit'],
                         ('the verse stops alternate grip, edit', stage))
        page.close()

    def test_the_verse_grip_reorders_with_the_arrow_keys(self):
        page = self.page_for(reverse('web-song', args=[self.song.pk]))
        before = page.evaluate("() => [...document.querySelectorAll('#readBody .v')]"
                               ".map((row) => row.dataset.verseNumber)")
        self.assertEqual(before, ['1', '2', '3'], before)

        page.evaluate("() => { document.querySelectorAll('#readBody .v')[1]"
                      ".querySelector('.v__grip').focus(); }")
        page.keyboard.press('ArrowUp')
        page.wait_for_timeout(400)
        after = page.evaluate("() => [...document.querySelectorAll('#readBody .v')]"
                              ".map((row) => row.dataset.verseNumber)")
        self.assertEqual(after, ['2', '1', '3'], ('ArrowUp did not move the verse', before, after))
        numbers = page.evaluate("() => [...document.querySelectorAll('#readBody .v__n')]"
                                ".map((n) => n.textContent)")
        self.assertEqual(numbers, ['1', '2', '3'], ('the verse numbers did not repaint', numbers))
        held = page.evaluate(DESC)
        self.assertIn('v__grip', held['cls'], ('the ring left the grip', held))

        page.keyboard.press('ArrowDown')
        page.wait_for_timeout(400)
        back = page.evaluate("() => [...document.querySelectorAll('#readBody .v')]"
                             ".map((row) => row.dataset.verseNumber)")
        self.assertEqual(back, ['1', '2', '3'], ('ArrowDown did not move it back', back))
        page.close()

    # -- US4.4: the Media Library stage -------------------------------------

    def test_the_media_library_groups_its_pills_and_a_files_own_buttons(self):
        page = self.page_for(reverse('web-media-library'))
        expect(page.locator('.media-library__file')).to_have_count(1)
        stage = self.stage_only(page)
        names = [stop['name'] for stop in stage]
        # Spec 294 added "Add from link" as the first media-library action.
        self.assertEqual(names[:6], ['Add from link', 'Transfers', 'Media Library settings',
                                     'Local media status', 'Images',
                                     'Sort files: Upload date, newest'],
                         ('the Media Library stage reads as groups', stage))
        # spec 282: the file list itself is one stop, on the row, before its Share button
        row_stops = [stop for stop in stage
                     if (stop['cls'].split() or [''])[0] == 'media-library__file']
        self.assertEqual(len(row_stops), 1, ('the file row is not the list stop', stage))
        self.assertEqual(names[stage.index(row_stops[0]) + 1], 'Share notes.pdf online',
                         ('Tab from the row does not reach its buttons', stage))
        pills = page.evaluate(GROUP, '.media-library__chips')
        self.assertEqual(pills['stops'], 1, ('the pills are not one stop', pills))
        self.assertEqual(pills['count'], 6, ('the pills are not six', pills))

        page.evaluate("() => document.querySelector('.media-library__chips button').focus()")
        for _ in range(5):
            page.keyboard.press('ArrowRight')
            page.wait_for_timeout(20)
        page.wait_for_timeout(30)
        walked = page.evaluate(DESC)
        self.assertEqual(walked['name'], 'mediaUnusedFilter',
                         ('the pills did not walk to their last', walked))
        self.assertEqual(page.evaluate(GROUP, '.media-library__chips')['stops'], 1,
                         'the pills lost their single stop')

        acts = page.evaluate(GROUP, '.media-library__acts')
        self.assertEqual(acts['stops'], 1, ('the file actions are not one stop', acts))
        page.evaluate("() => document.querySelector('.media-library__share, .media-library__acts button').focus()")
        page.keyboard.press('ArrowRight')
        page.wait_for_timeout(30)
        next_action = page.evaluate(DESC)
        self.assertIn('media-library__remove', next_action['cls'],
                      ('ArrowRight did not reach the file\'s remove', next_action))
        page.close()