"""Spec 259: the projector and dock follow a changed service in a real browser."""
import unittest
from concurrent.futures import ThreadPoolExecutor
from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import override_settings, tag
from django.urls import reverse

from datetime import date

from multimedia.bible import models as bible
from multimedia.songs import models as songs
from multimedia.tatib import models as tatib
from multimedia.web.reading import versions

try:
    from tests.e2e.browser import sync_playwright
    HAS_PLAYWRIGHT = True
except ImportError:  # pragma: no cover
    HAS_PLAYWRIGHT = False


class Fixtures:
    def make_fixtures(self):
        self.service = tatib.TataIbadah.objects.create(name='Ibadah', date=date(2026, 11, 1))
        tatib.TataIbadah.objects.filter(pk=self.service.pk).update(version=5)
        self.entry = tatib.ServiceEntry.objects.create(
            tatib=self.service, kind=tatib.ServiceEntryKind.TEXT, order_number=1,
            title='Votum', text='Pertolongan kita')

    def add_entry(self, **fields):
        values = dict(tatib=self.service, kind=tatib.ServiceEntryKind.TEXT,
                      order_number=2, title='Doa', text='Amin')
        values.update(fields)
        with ThreadPoolExecutor(max_workers=1) as pool:
            pool.submit(tatib.ServiceEntry.objects.create, **values).result()
            pool.submit(versions.bump_service, self.service).result()
            pool.submit(self.service.refresh_from_db).result()


@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
@tag('e2e')
class ProjectorDetectsServiceChangeTests(Fixtures, StaticLiveServerTestCase):
    def setUp(self):
        super().setUp()
        self.make_fixtures()
        self.playwright = sync_playwright().start()
        try:
            self.browser = self.playwright.chromium.launch()
        except Exception as error:  # pragma: no cover
            self.playwright.stop()
            raise unittest.SkipTest(f'playwright browser unavailable: {error}')

    def tearDown(self):
        self.browser.close()
        self.playwright.stop()
        super().tearDown()

    def _page(self, url, extra_script=None):
        page = self.browser.new_page(viewport={'width': 1280, 'height': 800})
        page.add_init_script('window.GKPS_FRESHNESS_INTERVAL = 100;')
        if extra_script:
            page.add_init_script(extra_script)
        page.goto(self.live_server_url + url)
        page.wait_for_selector('#projectorScreens', state='attached')
        return page

    def _projector_url(self):
        return reverse('web-projector') + f'?service={self.service.pk}'

    def test_a_version_change_from_another_client_refreshes_the_entry_list(self):
        page = self._page(self._projector_url())
        before = page.locator('#projectorScreens section[data-screen]').count()
        self.assertEqual(before, 2)
        self.add_entry()
        page.wait_for_function(
            "n => document.querySelectorAll('#projectorScreens section[data-screen]').length > n",
            arg=before, timeout=5000)
        self.assertGreater(page.locator('#projectorScreens section[data-screen]').count(), before)
        page.close()

    def test_a_bare_projector_does_not_refetch_without_a_change(self):
        """An adopted service is current from adoption, even at a bare address."""
        page = self._page(reverse('web-projector'))
        page.evaluate(
            "id => {const s = window.GKPSDisplaySession.stamp();"
            "localStorage.setItem('gkps-display', JSON.stringify({"
            "service: id, screen: 0, on: true, translation: null, at: Date.now(),"
            " goto: null, session: s}));}", self.service.pk)
        page.reload()
        page.wait_for_function(
            "document.querySelectorAll('#projectorScreens section[data-screen]').length === 2")
        self.assertEqual(page.locator('body').get_attribute('data-page-version'), '5')
        refetches = []
        page.on('request', lambda request: refetches.append(request.url)
                if '/projector?service=' in request.url else None)
        page.wait_for_timeout(1500)
        self.assertEqual(refetches, [])
        self.assertEqual(page.locator('#projectorScreens section[data-screen]').count(), 2)

    def test_a_failed_poll_keeps_what_is_on_screen(self):
        offline = ("const realFetch = window.fetch.bind(window);"
                   "window.__displayPolls = 0;"
                   "window.fetch = function (url, options) {"
                   "  if (String(url).includes('/freshness/page/')) {"
                   "    window.__displayPolls += 1;"
                   "    return Promise.reject(new Error('offline'));"
                   "  }"
                   "  return realFetch(url, options);"
                   "};")
        page = self._page(self._projector_url(), offline)
        page.wait_for_function("window.__displayPolls > 1", timeout=15000)
        self.assertGreater(page.evaluate('window.__displayPolls'), 1)
        self.assertEqual(page.locator('#projectorScreens section[data-screen]').count(), 2)
        self.assertEqual(page.locator('#projectorScreens section[data-screen].is-active').count(), 1)
        page.close()

    def test_only_one_refresh_is_in_flight(self):
        counted = ("window.__displayPolls = 0; window.__inFlight = 0; window.__maxInFlight = 0;"
                   "const realFetch = window.fetch.bind(window);"
                   "window.fetch = function (url, options) {"
                   "  if (!String(url).includes('/freshness/page/')) return realFetch(url, options);"
                   "  window.__displayPolls += 1; window.__inFlight += 1;"
                   "  window.__maxInFlight = Math.max(window.__maxInFlight, window.__inFlight);"
                   "  return realFetch(url, options).finally(function () {"
                   "    window.__inFlight -= 1; });"
                   "};")
        page = self._page(self._projector_url(), counted)
        page.wait_for_function("window.__displayPolls >= 3", timeout=15000)
        counts = page.evaluate("[window.__displayPolls, window.__maxInFlight]")
        self.assertGreater(counts[0], 1)
        self.assertEqual(counts[1], 1, 'more than one freshness refresh was in flight')
        page.close()

@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
@tag('e2e')
class ProjectorPlaceTests(Fixtures, StaticLiveServerTestCase):
    def setUp(self):
        super().setUp()
        self.service = tatib.TataIbadah.objects.create(name='Ibadah', date=date(2026, 11, 1))
        tatib.TataIbadah.objects.filter(pk=self.service.pk).update(version=5)
        self.lang = bible.Language.objects.create(name='Indonesia')
        version = bible.Version.objects.create(lang=self.lang, name='TB', abbreviation='TB')
        book = bible.Book.objects.create(name='Mat', testament='new', number_of_chapters=28)
        self.translation = bible.BookTranslation.objects.create(
            version=version, book=book, translation='Matius')
        for number in (2, 3, 5):
            bible.Verse.objects.create(book_translation=self.translation, chapter=5,
                                       verse=number, text=f'ayat {number}')
        self.book = songs.Book.objects.create(name='Kidung', short_name='KJ')
        self.song = songs.Song.objects.create(book=self.book, number=1, title='Satu')
        self.verse1 = songs.Verse.objects.create(song=self.song, number=1, lyric='bait satu')
        self.verse2 = songs.Verse.objects.create(song=self.song, number=2, lyric='bait dua')
        self.playwright = sync_playwright().start()
        try:
            self.browser = self.playwright.chromium.launch()
        except Exception as error:  # pragma: no cover
            self.playwright.stop()
            raise unittest.SkipTest(f'playwright browser unavailable: {error}')

    def tearDown(self):
        self.browser.close()
        self.playwright.stop()
        super().tearDown()

    def entry(self, order, **fields):
        values = dict(kind=tatib.ServiceEntryKind.TEXT, order_number=order,
                      title='Judul', text='baris satu\nbaris dua')
        values.update(fields)
        made = {}
        def create():
            made['entry'] = tatib.ServiceEntry.objects.create(tatib=self.service, **values)
        with ThreadPoolExecutor(max_workers=1) as pool:
            pool.submit(create).result()
        return made['entry']

    def change(self, callback):
        with ThreadPoolExecutor(max_workers=1) as pool:
            pool.submit(callback).result()
            pool.submit(versions.bump_service, self.service).result()
            pool.submit(self.service.refresh_from_db).result()

    def _page(self, extra_script=None):
        page = self.browser.new_page(viewport={'width': 1280, 'height': 800})
        page.add_init_script('window.GKPS_FRESHNESS_INTERVAL = 100;')
        if extra_script:
            page.add_init_script(extra_script)
        page.goto(self.live_server_url + reverse('web-projector') +
                  f'?service={self.service.pk}')
        page.wait_for_selector('#projectorScreens section[data-screen]', state='attached')
        return page

    def place(self, page):
        return page.evaluate("""() => {
          const active = document.querySelector('#projectorScreens section.is-active');
          return {screen: Number(active.dataset.screen),
                  key: active.dataset.entryKey,
                  verse: active.dataset.verse || ''};
        }""")

    def moved(self, page, before, field='key'):
        page.wait_for_function(
            """([before, field]) => {
              const active = document.querySelector('#projectorScreens section.is-active');
              return active && active.dataset[field] !== before;
            }""", arg=[before, field], timeout=5000)

    def test_a_go_to_detour_survives_a_service_change(self):
        entry = self.entry(1, title='Votum', text='satu\ndua')
        script = ("document.cookie = 'gkps-session=test; path=/';"
                  "localStorage.setItem('gkps-display', JSON.stringify({"
                  "service:" + str(self.service.pk) + ",screen:0,on:true,"
                  "translation:null,at:Date.now(),"
                  "goto:{kind:'song',song_id:" + str(self.song.pk) + ",index:0},"
                  "session:'test'}));")
        page = self._page(script)
        page.wait_for_selector('.projector-detour.is-active', timeout=5000)
        self.change(lambda: tatib.ServiceEntry.objects.filter(pk=entry.pk).update(title='Baru'))
        page.wait_for_function(
            "t => document.getElementById('projectorEntryData').textContent.includes(t)",
            arg='Baru', timeout=5000)
        self.assertEqual(page.locator('.projector-detour.is-active').count(), 1)
        page.close()

    def test_add_and_reorder_keep_the_current_entry_and_screen(self):
        first = self.entry(1, title='Votum', text='satu\ndua')
        self.entry(2, title='Doa', text='amin')
        page = self._page()
        before = self.place(page)
        self.assertEqual((before['screen'], before['key']), (0, f'entry-{first.pk}'))
        self.change(lambda: tatib.ServiceEntry.objects.filter(pk=first.pk).update(order_number=3))
        page.wait_for_function(
            "key => Array.from(document.querySelectorAll('#projectorScreens section[data-screen]')).some(s => s.dataset.entryKey === key)",
            arg=f'entry-{first.pk}', timeout=5000)
        after = self.place(page)
        self.assertEqual((after['screen'], after['key']), (before['screen'], before['key']))
        page.close()

    def test_title_only_edit_keeps_the_screen(self):
        first = self.entry(1)
        page = self._page()
        page.keyboard.press('ArrowRight')
        before = self.place(page)
        self.assertEqual(before['screen'], 1)
        self.change(lambda: tatib.ServiceEntry.objects.filter(pk=first.pk).update(title='Judul baru'))
        page.wait_for_function(
            "t => document.getElementById('projectorEntryData').textContent.includes(t)",
            arg='Judul baru', timeout=5000)
        self.assertEqual(self.place(page)['screen'], 1)
        page.close()

    def test_content_edit_restarts_the_entry(self):
        first = self.entry(1)
        page = self._page()
        page.keyboard.press('ArrowRight')
        self.assertEqual(self.place(page)['screen'], 1)
        self.change(lambda: tatib.ServiceEntry.objects.filter(pk=first.pk).update(text='baris baru\ndua'))
        page.wait_for_function(
            "t => document.getElementById('projectorEntryData').textContent.includes(t)",
            arg='baris baru', timeout=5000)
        self.assertEqual(self.place(page)['screen'], 0)
        page.close()

    def test_a_verse_still_in_range_keeps_its_screen(self):
        entry = self.entry(1, kind=tatib.ServiceEntryKind.SCRIPTURE,
                           title='', text='', book_translation=self.translation,
                           chapter=5, verse_start=2, verse_end=3)
        page = self._page()
        page.keyboard.press('ArrowRight')
        before = self.place(page)
        self.assertEqual(before['verse'], '3')
        self.change(lambda: tatib.ServiceEntry.objects.filter(pk=entry.pk).update(verse_end=5))
        page.wait_for_function(
            "n => document.getElementById('projectorEntryData').textContent.includes('5')",
            arg=entry.pk, timeout=5000)
        self.assertEqual(self.place(page)['verse'], '3')
        page.close()

    def test_a_verse_outside_the_new_range_restarts_the_passage(self):
        entry = self.entry(1, kind=tatib.ServiceEntryKind.SCRIPTURE,
                           title='', text='', book_translation=self.translation,
                           chapter=5, verse_start=2, verse_end=3)
        page = self._page()
        page.keyboard.press('ArrowRight')
        self.assertEqual(self.place(page)['verse'], '3')
        self.change(lambda: tatib.ServiceEntry.objects.filter(pk=entry.pk).update(verse_end=2))
        page.wait_for_function(
            "() => JSON.parse(document.getElementById('projectorEntryData').textContent)[0].verse_end === 2",
            timeout=5000)
        after = self.place(page)
        self.assertEqual((after['screen'], after['verse']), (0, '2'))
        page.close()

    def test_a_lyric_edit_starts_the_current_verse(self):
        entry = self.entry(1, kind=tatib.ServiceEntryKind.SONG, title='', text='',
                           song=self.song, verses=[self.verse1.pk, self.verse2.pk])
        page = self._page()
        page.keyboard.press('ArrowRight')
        page.keyboard.press('ArrowRight')
        before = self.place(page)
        self.assertEqual(before['verse'], str(self.verse2.pk))
        self.change(lambda: songs.Verse.objects.filter(pk=self.verse2.pk).update(lyric='bait dua baru'))
        page.wait_for_function(
            "v => document.getElementById('projectorScreenData').textContent.includes('baru')",
            arg=self.verse2.pk, timeout=5000)
        after = self.place(page)
        self.assertEqual((after['screen'], after['verse']), (2, str(self.verse2.pk)))
        page.close()

    def test_a_deleted_verse_falls_back_to_the_previous_surviving_verse(self):
        self.entry(1, kind=tatib.ServiceEntryKind.SONG, title='', text='',
                   song=self.song, verses=[self.verse1.pk, self.verse2.pk])
        page = self._page()
        page.keyboard.press('ArrowRight')
        page.keyboard.press('ArrowRight')
        self.assertEqual(self.place(page)['verse'], str(self.verse2.pk))
        self.change(lambda: songs.Verse.objects.filter(pk=self.verse2.pk).update(is_deleted=True))
        page.wait_for_function(
            "v => !document.getElementById('projectorScreenData').textContent.includes('bait dua')",
            arg=self.verse2.pk, timeout=5000)
        after = self.place(page)
        self.assertEqual(after['verse'], str(self.verse1.pk))
        page.close()

    def test_a_deleted_current_entry_falls_back_to_the_previous_projectable_entry(self):
        self.entry(1, title='Votum', text='satu\ndua')
        second = self.entry(2, title='Doa', text='amin')
        third = self.entry(3, title='Berkaian', text='kasih')
        page = self._page()
        page.keyboard.press('ArrowRight')
        page.keyboard.press('ArrowRight')
        page.keyboard.press('ArrowRight')
        page.keyboard.press('ArrowRight')
        before = self.place(page)
        self.assertEqual(before['key'], f'entry-{third.pk}')
        self.change(lambda: tatib.ServiceEntry.objects.filter(pk=third.pk).delete())
        page.wait_for_function(
            "k => !Array.from(document.querySelectorAll('#projectorScreens section[data-screen]')).some(s => s.dataset.entryKey === k)",
            arg=f'entry-{third.pk}', timeout=5000)
        after = self.place(page)
        self.assertEqual(after['key'], f'entry-{second.pk}')
        page.close()
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
@tag('e2e')
class DockMirrorsProjectorTests(Fixtures, StaticLiveServerTestCase):
    def setUp(self):
        super().setUp()
        self.service = tatib.TataIbadah.objects.create(name='Ibadah', date=date(2026, 11, 1))
        tatib.TataIbadah.objects.filter(pk=self.service.pk).update(version=5)
        self.book = songs.Book.objects.create(name='Kidung', short_name='KJ')
        self.song = songs.Song.objects.create(book=self.book, number=1, title='Satu')
        self.verse1 = songs.Verse.objects.create(song=self.song, number=1, lyric='bait satu')
        self.verse2 = songs.Verse.objects.create(song=self.song, number=2, lyric='bait dua')
        self.playwright = sync_playwright().start()
        try:
            self.browser = self.playwright.chromium.launch()
        except Exception as error:  # pragma: no cover
            self.playwright.stop()
            raise unittest.SkipTest(f'playwright browser unavailable: {error}')

    def tearDown(self):
        self.browser.close()
        self.playwright.stop()
        super().tearDown()

    def entry(self, order, **fields):
        values = dict(kind=tatib.ServiceEntryKind.TEXT, order_number=order,
                      title='Judul', text='baris satu\nbaris dua')
        values.update(fields)
        made = {}
        def create():
            made['entry'] = tatib.ServiceEntry.objects.create(tatib=self.service, **values)
        with ThreadPoolExecutor(max_workers=1) as pool:
            pool.submit(create).result()
        return made['entry']

    def change(self, callback):
        with ThreadPoolExecutor(max_workers=1) as pool:
            pool.submit(callback).result()
            pool.submit(versions.bump_service, self.service).result()
            pool.submit(self.service.refresh_from_db).result()

    def _page(self):
        page = self.browser.new_page(viewport={'width': 1280, 'height': 800})
        page.add_init_script('window.GKPS_FRESHNESS_INTERVAL = 100;')
        page.goto(self.live_server_url + reverse('web-obs-dock'))
        page.wait_for_selector('.servicerow[data-service="' + str(self.service.pk) + '"]',
                               state='attached')
        page.click('.servicerow[data-service="' + str(self.service.pk) + '"]')
        page.wait_for_selector('.entryli', state='attached')
        page.evaluate('s => window.gkpsDisplay.show(s, 0)', self.service.pk)
        page.wait_for_selector('.entryli[data-live="true"]', timeout=5000)
        return page

    def place(self, page):
        return page.evaluate("""() => ({
          screen: window.gkpsDisplay.read().screen,
          key: document.querySelector('.entryli[data-live=\"true\"]').dataset.entryKey
        })""")

    def test_add_keeps_the_dock_live_entry(self):
        first = self.entry(1, title='Votum', text='satu\ndua')
        self.entry(2, title='Doa', text='amin')
        page = self._page()
        before = self.place(page)
        self.assertEqual(before['key'], f'entry-{first.pk}')
        self.change(lambda: tatib.ServiceEntry.objects.create(
            tatib_id=self.service.pk, kind=tatib.ServiceEntryKind.TEXT,
            order_number=3, title='Baru', text='baru'))
        page.wait_for_function(
            "n => document.querySelectorAll('.entryli').length > n", arg=2, timeout=5000)
        after = self.place(page)
        self.assertEqual(after, before)
        page.close()

    def test_title_only_edit_keeps_the_dock_screen(self):
        first = self.entry(1)
        page = self._page()
        page.evaluate('window.gkpsDisplay.screen(1)')
        before = self.place(page)
        self.assertEqual(before['screen'], 1)
        self.change(lambda: tatib.ServiceEntry.objects.filter(pk=first.pk).update(title='Judul baru'))
        page.wait_for_function(
            "t => document.getElementById('entryList').textContent.includes(t)",
            arg='Judul baru', timeout=5000)
        self.assertEqual(self.place(page)['screen'], 1)
        page.close()

    def test_content_edit_restarts_the_dock_entry(self):
        first = self.entry(1)
        page = self._page()
        page.evaluate('window.gkpsDisplay.screen(1)')
        self.change(lambda: tatib.ServiceEntry.objects.filter(pk=first.pk).update(text='baru\ndua'))
        page.wait_for_function(
            "t => document.getElementById('entryList').textContent.includes(t)",
            arg='baru', timeout=5000)
        self.assertEqual(self.place(page)['screen'], 0)
        page.close()

    def test_a_lyric_edit_starts_the_current_verse_in_the_dock(self):
        self.entry(1, kind=tatib.ServiceEntryKind.SONG, title='', text='',
                   song=self.song, verses=[self.verse1.pk, self.verse2.pk])
        page = self._page()
        page.evaluate('window.gkpsDisplay.screen(2)')
        self.change(lambda: songs.Verse.objects.filter(pk=self.verse2.pk).update(lyric='bait dua baru'))
        page.wait_for_function(
            "t => document.getElementById('entryList').textContent.includes(t)",
            arg='bait dua baru', timeout=5000)
        self.assertEqual(self.place(page)['screen'], 2)
        page.close()

    def test_a_deleted_entry_falls_back_in_the_dock(self):
        self.entry(1, title='Votum', text='satu\ndua')
        second = self.entry(2, title='Doa', text='amin')
        third = self.entry(3, title='Berkaian', text='kasih')
        page = self._page()
        page.evaluate('window.gkpsDisplay.screen(4)')
        self.change(lambda: tatib.ServiceEntry.objects.filter(pk=third.pk).delete())
        page.wait_for_function(
            "k => !Array.from(document.querySelectorAll('.entryli')).some(li => li.dataset.entryKey === k)",
            arg=f'entry-{third.pk}', timeout=5000)
        self.assertEqual(self.place(page)['key'], f'entry-{second.pk}')
        page.close()
