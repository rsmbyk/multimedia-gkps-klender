"""End-to-end tests for the public reading experience (spec 004).

Runs under Django's test runner (``python manage.py test``) via
``StaticLiveServerTestCase``. Skips cleanly when Playwright or its browser
binary is unavailable, so the unit suite stays runnable everywhere.

One-time setup::

    pip install -r requirements-dev.txt
    playwright install chromium
"""

import unittest
from datetime import date, datetime, timedelta, timezone
from unittest.mock import patch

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

# The eyebrow measurements that have to agree across pages and equal the frozen
# look (spec 123). Keep this in step with the keys _eyebrow_style returns.
EYEBROW_STYLE_KEYS = ('size', 'tracking', 'leading', 'weight', 'colour', 'opacity')

# The congregation day the spec 132 bucket test pins on both sides — the fixture
# dates and the server's present day — so the four buckets hold on any run. A
# today-minus-forty row crosses into the previous calendar year from 1 January to
# 9 February, which would empty `Earlier this year`.
TATIB_BUCKET_DAY = date(2026, 12, 20)


def click_section(page, name):
    """Reach a rail destination at any width.

    Below 720px the rail's strip is a drawer (spec 138), so a section is one
    gesture further away: the toolbar's control opens the menu first.
    """
    width = (page.viewport_size or {}).get('width') or 1440
    if width <= 720 and page.locator('html').get_attribute('data-rail') != 'open':
        page.locator('#drawerControl').click()
        page.wait_for_timeout(250)
    page.locator(f'.rail [data-panel="{name}"]').click()


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class ReadingE2ETests(StaticLiveServerTestCase):
    # LiveServerTestCase runs against a real server thread, so fixtures are
    # created per test (committed) rather than in setUpTestData, and Playwright
    # starts only after the ORM work — its event loop must not overlap Django's
    # database access (including the flush in teardown).

    def setUp(self):
        super().setUp()
        self.book = songs.Book.objects.create(
            name='Nyanyikanlah Kidung Baru', short_name='NKB', is_hymn_book=True)
        self.song = songs.Song.objects.create(book=self.book, number=12, title='Di Waktu Pagi', key='c')
        songs.Verse.objects.create(song=self.song, number=1, lyric='Di waktu pagi aku bersyukur')
        self.harian = songs.Book.objects.create(
            name='Kidung Harian', short_name='KH', is_hymn_book=False)
        # bulk first, so the reveal tests have a list long enough to travel
        for n in range(1, 31):
            songs.Song.objects.create(book=self.harian, title='Lagu %02d' % n)
        # Created last, so it is the newest by `modified`: the default order and the
        # alphabetical one have to be observably different.
        songs.Song.objects.create(book=self.harian, title='Alpha')
        songs.Song.objects.create(book=self.harian, title='Zebra')

        b_lang = bible.Language.objects.create(name='Indonesia')
        version = bible.Version.objects.create(lang=b_lang, name='Terjemahan Baru', abbreviation='TB')
        self.mat = bible.Book.objects.create(name='Mat', testament='new', number_of_chapters=28)
        mat_tb = bible.BookTranslation.objects.create(version=version, book=self.mat, translation='Matius')
        bible.Verse.objects.create(book_translation=mat_tb, chapter=5, verse=13, text='Kamu adalah garam dunia.')
        bible.Verse.objects.create(book_translation=mat_tb, chapter=5, verse=14, text='Kamu adalah terang dunia.')
        for verse in list(range(1, 13)) + list(range(15, 28)):   # a results page long enough to scroll
            bible.Verse.objects.create(book_translation=mat_tb, chapter=5, verse=verse,
                                       text='Kasih dan kasih %d' % verse)
        # a chapter deep in the list, so a reveal has somewhere to travel
        bible.Verse.objects.create(book_translation=mat_tb, chapter=20, verse=1,
                                   text='Janganlah kamu kuatir akan hidupmu.')

        self.service = tatib.TataIbadah.objects.create(
            name='Ibadah Minggu III', date=date(2026, 8, 23), is_active=True)
        tatib.TataIbadahItem.objects.create(
            tatib=self.service, item_type=tatib.TataIbadahItemType.TEXT,
            title='Nyanyian Pembukaan', text='KJ 120', order_number=1)
        if self._testMethodName in (
            # only the scroll test needs a list that overflows (spec 199 US1);
            # the wheel guard deliberately has none, so no late `scroll` can
            # restart the interval and the wheel alone explains its pin
            'test_panel_scroll_restarts_sidebar_idle_timeout',
        ):
            # A shelf tall enough for the first panel to scroll at 900 px. The
            # suite's baseline is one book; production carries 66 (spec 199 US1).
            for n in range(1, 41):
                shelf = bible.Book.objects.create(
                    name='X%02d' % n, testament='old' if n % 2 else 'new',
                    number_of_chapters=1)
                bible.BookTranslation.objects.create(
                    version=version, book=shelf, translation='Buku %02d' % n,
                    abbreviation='X%02d' % n)
        if self._testMethodName in (
            'test_tatib_quicklink_flash_repeats_after_animation_ends',
            'test_tatib_quicklink_during_flash_retargets_to_newest_pick',
            'test_tatib_quicklink_flash_releases_when_stage_is_replaced',
            'test_tatib_quicklink_keyboard_activation_starts_flash',
            'test_tatib_quicklink_respects_reduced_motion_without_locking',
            'test_tatib_quicklink_flash_uses_shared_soft_cue',
            'test_new_target_during_save_flash_keeps_save_cue',
            'test_same_url_reconcile_does_not_replay_the_target_cue',
            'test_tata_ibadah_item_result_in_place_flashes_stage_entry',
        ):
            self.flash_first = tatib.ServiceEntry.objects.create(
                tatib=self.service, kind=tatib.ServiceEntryKind.TEXT, order_number=2,
                title='First flash target', text='First flash body')
            self.flash_second = tatib.ServiceEntry.objects.create(
                tatib=self.service, kind=tatib.ServiceEntryKind.TEXT, order_number=3,
                title='Second flash target', text='Second flash body')
        if self._testMethodName in (
            'test_song_entry_header_flashes_named_verses_and_scrolls_first',
            'test_song_entry_header_without_named_verses_flashes_whole_lyric_body',
            'test_song_entry_header_with_no_active_verses_opens_without_flash',
            'test_song_search_result_opens_song_without_target_flash',
        ):
            # Spec 320 US3: a song long enough to need a scroll, its verses and
            # three service song entries (named verses, legacy, empty song).
            self.target_song = songs.Song.objects.create(
                book=self.harian, title='Lagu Sasaran')
            self.target_verses = [
                songs.Verse.objects.create(
                    song=self.target_song, number=n, lyric='Bait %d syukur' % n)
                for n in range(1, 41)]
            self.empty_song = songs.Song.objects.create(
                book=self.harian, title='Lagu Kosong')
            self.song_entry = tatib.ServiceEntry.objects.create(
                tatib=self.service, kind=tatib.ServiceEntryKind.SONG,
                order_number=2, song=self.target_song,
                verses=[self.target_verses[19].pk, self.target_verses[20].pk])
            self.song_entry_legacy = tatib.ServiceEntry.objects.create(
                tatib=self.service, kind=tatib.ServiceEntryKind.SONG,
                order_number=3, song=self.target_song, verses=[])
            self.song_entry_empty = tatib.ServiceEntry.objects.create(
                tatib=self.service, kind=tatib.ServiceEntryKind.SONG,
                order_number=4, song=self.empty_song, verses=[])
        if self._testMethodName in (
            'test_bible_entry_header_flashes_target_verses_and_clears',
            'test_bible_search_result_target_flashes_in_place',
            'test_bible_target_already_in_view_flashes_without_scroll_leap',
            'test_bible_hidden_edition_target_does_not_flash',
            'test_stale_target_url_opens_without_flash_or_error',
        ):
            # Spec 320 US2: a passage entry whose verses sit partway down
            # chapter 5 (25 verses), and a second edition hidden by default.
            self.mat_tb = mat_tb
            self.passage_entry = tatib.ServiceEntry.objects.create(
                tatib=self.service, kind=tatib.ServiceEntryKind.SCRIPTURE,
                order_number=2, book_translation=mat_tb, chapter=5,
                verse_start=21, verse_end=22)
            if self._testMethodName == 'test_bible_hidden_edition_target_does_not_flash':
                sim_lang = bible.Language.objects.create(name='Simalungun')
                sim_version = bible.Version.objects.create(
                    lang=sim_lang, name='Simalungun', abbreviation='SIM')
                sim_mat = bible.BookTranslation.objects.create(
                    version=sim_version, book=self.mat, translation='Mateus',
                    abbreviation='Mat')
                self._verse(sim_mat, 5, 13, 'Garam ni dunia.')
        if self._testMethodName == 'test_the_tata_ibadah_panel_buckets_its_services_by_age':
            # One service per bucket boundary, dated from a pinned day (spec 132) so
            # all four buckets hold however the calendar reads; the test pins the
            # server's present day to match. Created here because Playwright's loop is
            # live during the test body and must not overlap an ORM write.
            today = TATIB_BUCKET_DAY
            for name, offset in (('Hari Ini', 0), ('Dua Bulan Lagi', 60), ('Minggu Depan', 7),
                                 ('Sepuluh Hari Lalu', -10), ('Sebulan Lebih', -40),
                                 ('Tahun Lalu', -400)):
                tatib.TataIbadah.objects.create(
                    name=name, date=today + timedelta(days=offset), is_active=True)
        for n in range(1, 21):
            extra = tatib.TataIbadah.objects.create(
                name='Ibadah %02d' % n, date=date(2026, 1, 1) + timedelta(days=n), is_active=True)
            # a service is listed and searchable only while it has a public section
            tatib.TataIbadahItem.objects.create(
                tatib=extra, item_type=tatib.TataIbadahItemType.TEXT,
                title='Bagian %02d' % n, text='Isi ibadah %02d' % n, order_number=1)
        self.big = tatib.TataIbadah.objects.create(
            name='Susunan Panjang', date=date(2026, 6, 7), is_active=True)
        for n in range(1, 41):
            tatib.TataIbadahItem.objects.create(
                tatib=self.big, item_type=tatib.TataIbadahItemType.TEXT,
                title='Bagian %02d' % n, text='Isi bagian %02d' % n, order_number=n)
        if self._testMethodName == 'test_tatib_mode_switch_keeps_open_service_and_reveals_its_row':
            for n in range(20):
                tatib.TataIbadah.objects.create(name='Template %02d' % n, is_active=True)
        if self._testMethodName == 'test_tatib_mode_switch_keeps_template_and_no_page_state':
            self.mode_template = tatib.TataIbadah.objects.create(
                name='A Template', is_active=True)

        if self._testMethodName in (
            'test_drag_defers_sidebar_idle_collapse_then_restarts',
            'test_short_drag_restarts_sidebar_idle_timeout',
        ):
            self.idle_drag_entry = tatib.ServiceEntry.objects.create(
                tatib=self.service, kind=tatib.ServiceEntryKind.TEXT,
                order_number=2, text='Drag while the sidebar waits')

        if self._testMethodName in (
            'test_bible_sidebar_labels_follow_edition_and_reset_on_refresh',
            'test_bible_edition_survives_menu_switches_and_history',
            'test_bible_edition_preference_returns_after_unavailable_chapter',
            'test_bible_edition_is_local_to_tab_and_resets_on_reload',
            'test_sim_codes_titles_labels_and_fallback_follow_selected_edition',
            'test_bible_language_highlight_slides_without_reflow',
            'test_bible_language_highlight_static_and_reduced_motion',
            'test_bible_language_highlight_starts_in_place_without_travel',
            'test_bible_language_links_keep_keyboard_and_no_js_navigation',
            'test_the_translation_switch_fills_the_hovered_option',
            'test_same_name_edition_blocks_keep_the_verse_text',
        ):
            sim_lang = bible.Language.objects.create(name='Simalungun')
            sim_version = bible.Version.objects.create(lang=sim_lang, name='Simalungun', abbreviation='SIM')
            sim_book = bible.BookTranslation.objects.create(
                version=sim_version, book=self.mat, translation='Mateus', abbreviation='Mat')
            bible.Verse.objects.create(book_translation=sim_book, chapter=5, verse=13, text='Garam ni dunia.')
            if self._testMethodName == 'test_sim_codes_titles_labels_and_fallback_follow_selected_edition':
                self.kej = bible.Book.objects.create(
                    name='Kej', testament='old', number_of_chapters=2)
                kej_tb = bible.BookTranslation.objects.create(
                    version=version, book=self.kej, translation='Kejadian')
                kej_sim = bible.BookTranslation.objects.create(
                    version=sim_version, book=self.kej, translation='1 Musa', abbreviation='1Mu')
                bible.Verse.objects.create(
                    book_translation=kej_tb, chapter=1, verse=1, text='TB first chapter.')
                bible.Verse.objects.create(
                    book_translation=kej_sim, chapter=1, verse=1, text='SIM first chapter.')
                bible.Verse.objects.create(
                    book_translation=kej_tb, chapter=2, verse=1, text='TB-only chapter.')
            if self._testMethodName == 'test_bible_sidebar_labels_follow_edition_and_reset_on_refresh':
                bible.Verse.objects.create(
                    book_translation=sim_book, chapter=6, verse=1, text='Bapa nami SIM.')
                bible.Verse.objects.create(
                    book_translation=mat_tb, chapter=6, verse=1, text='Bapa kami TB.')
            elif self._testMethodName == 'test_bible_edition_survives_menu_switches_and_history':
                bible.Verse.objects.create(
                    book_translation=sim_book, chapter=6, verse=1, text='SIM-only chapter.')
            if self._testMethodName == 'test_same_name_edition_blocks_keep_the_verse_text':
                # The TB and SIM book translations of Rut share their name, so
                # the stage's two edition blocks carry the same label and are
                # told apart by their edition, not the label.
                rut = bible.Book.objects.create(name='Rut', testament='old', number_of_chapters=2)
                rut_tb = bible.BookTranslation.objects.create(
                    version=version, book=rut, translation='Rut')
                rut_sim = bible.BookTranslation.objects.create(
                    version=sim_version, book=rut, translation='Rut', abbreviation='Rut')
                self._verse(rut_tb, 1, 1, 'Pada zaman para hakim ada kelaparan di negeri itu.')
                self._verse(rut_sim, 1, 1, 'Bani parhukum ma manggomgomi huta i.')
                self._verse(rut_tb, 2, 1, 'Naomi mempunyai seorang sanak dari pihak suaminya.')
                self._verse(rut_sim, 2, 1, 'Adong ma donganna si Naomi sada halak.')
                self.rut = rut

        if self._testMethodName == 'test_hymn_song_order_is_visible_after_browsing_from_home':
            songs.Song.objects.create(book=self.book, number=10, title='Ten')
            songs.Song.objects.create(book=self.book, number=12, sub_number='B', title='Suffix B')
            songs.Song.objects.create(book=self.book, number=12, sub_number='a', title='Suffix a')
            songs.Song.objects.create(book=self.book, number=2, title='Two')
            songs.Song.objects.create(book=self.book, number=None, title='Legacy')

        if self._testMethodName in ('test_a_text_sidebar_row_is_three_lines_and_keeps_its_grip_centered',
                                    'test_no_row_label_overflows_the_panel'):
            self.preview_text_entry = tatib.ServiceEntry.objects.create(
                tatib=self.service, kind=tatib.ServiceEntryKind.TEXT, order_number=2,
                text='First line\nSecond line\nThird line\nFourth line')
            self.titled_text_entry = tatib.ServiceEntry.objects.create(
                tatib=self.service, kind=tatib.ServiceEntryKind.TEXT, default_screen_mode='single_screen',
                order_number=3, title='Kept sidebar title', text='Body should not replace title')
            self.blank_text_entry = tatib.ServiceEntry.objects.create(
                tatib=self.service, kind=tatib.ServiceEntryKind.TEXT, order_number=4,
                text='Keep this\n\nSkip this')
            # an unbroken run wider than the pane: a link a liturgist pasted as the body
            self.link_text_entry = tatib.ServiceEntry.objects.create(
                tatib=self.service, kind=tatib.ServiceEntryKind.TEXT, order_number=5,
                text='https://drive.google.com/drive/folders/18A0dI3cwJxzSGTxim3ENlj4GwrB2Yatd')
            # a title with no break opportunity at all, sixteen characters past the old cap
            self.unbroken_title_entry = tatib.ServiceEntry.objects.create(
                tatib=self.service, kind=tatib.ServiceEntryKind.TEXT, order_number=6,
                title='PengakuanImanRasuliDanDoaSyafaatBagiJemaatDanPelayananGereja',
                text='Short body')

        if self._testMethodName == 'test_every_row_kind_stays_within_three_lines':
            long_song = songs.Song.objects.create(
                book=self.book, number=77,
                title='Saudara, Mari Kita Menyanyikan Pujian bagi Tuhan yang Setia')  # 64 characters
            tatib.ServiceEntry.objects.create(
                tatib=self.service, kind=tatib.ServiceEntryKind.TEXT, order_number=2,
                text='One\nTwo\nThree\nFour\nFive')
            tatib.ServiceEntry.objects.create(
                tatib=self.service, kind=tatib.ServiceEntryKind.TEXT, order_number=3,
                title='Pengakuan Iman Rasuli dan Doa Syafaat bagi Jemaat dan Pelayanan')  # 60 characters
            tatib.ServiceEntry.objects.create(
                tatib=self.service, kind=tatib.ServiceEntryKind.SONG, order_number=4,
                song=long_song, verses=[1])
            tatib.ServiceEntry.objects.create(
                tatib=self.service, kind=tatib.ServiceEntryKind.SCRIPTURE, order_number=5,
                book_translation=bible.BookTranslation.objects.filter(book=self.mat).first(),
                chapter=5, verse_start=2)

        if self._testMethodName == 'test_the_panel_shows_its_empty_view_when_no_songbook_exists':
            songs.Book.objects.all().update(is_deleted=True)

        if self._testMethodName == 'test_stage_entry_links_read_as_ink_until_hovered':
            theme_song = songs.Song.objects.create(
                book=self.book, number=99, title='Nyanyian Tema')
            songs.Verse.objects.create(song=theme_song, number=1, lyric='Nyanyian tema')
            self.theme_service = tatib.TataIbadah.objects.create(
                name='Ibadah Tema', date=date(2026, 9, 6), is_active=True)
            tatib.ServiceEntry.objects.create(
                tatib=self.theme_service, kind=tatib.ServiceEntryKind.SONG,
                order_number=1, song=theme_song)

        if self._testMethodName == 'test_sidebar_empty_states_are_centred_and_typed':
            # created here, before Playwright starts: the ORM must not run inside
            # its event loop (see the class note)
            self.blank_service = tatib.TataIbadah.objects.create(
                name='Kosong', date=date(2026, 9, 13), is_active=True)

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

    def _page(self, width=1280, height=900):
        page = self.browser.new_page(viewport={'width': width, 'height': height})
        return page

    def _search(self, page, query):
        # reading.js injects a same-labelled placeholder field on return navigation;
        # target the live field by id so strict mode cannot see both.
        field = page.locator('#searchQuery')
        field.fill(query)
        field.press('Enter')

    def _verse(self, book_translation, chapter, verse, text):
        return bible.Verse.objects.create(
            book_translation=book_translation, chapter=chapter, verse=verse, text=text)

    # --- shell ---

    def test_search_first_home_renders(self):
        page = self._page()
        page.goto(self.live_server_url + reverse('web-index'))
        expect(page.locator('#homeLogo')).to_be_visible()
        expect(page.get_by_label('Search Alkitab, Kidung, and Tata Ibadah')).to_be_visible()
        expect(page.locator('.search-home__hint')).to_have_count(0)
        expect(page.locator('#railSearch[aria-current="page"]')).to_have_count(1)

    def test_search_finds_a_song(self):
        page = self._page()
        page.goto(self.live_server_url + reverse('web-index'))
        self._search(page, 'waktu pagi')
        expect(page.get_by_role('link', name='NKB 12')).to_be_visible()
        expect(page.locator('.result-group__title').filter(has_text='Kidung')).to_be_visible()
        self.assertEqual(page.url, self.live_server_url + reverse('web-search') + '?q=waktu%20pagi')

    def test_search_page_reads_the_query_grammar(self):
        page = self._page()
        page.goto(self.live_server_url + reverse('web-index'))

        # A quoted phrase matches only consecutively, and the status line shows it.
        self._search(page, '"Kasih dan kasih"')
        expect(page.locator('#searchStatus')).to_have_text("Results for “'Kasih dan kasih'”")
        expect(page.locator('.result-group[data-kind="bible"] .result-row').first).to_be_visible()

        # A dash excludes: 'terang dunia' lists, 'garam dunia' does not.
        self._search(page, 'dunia -garam')
        expect(page.locator('#searchStatus')).to_have_text('Results for “dunia -garam”')
        expect(page.locator('.result-group[data-kind="bible"] .result-row__title',
                            has_text='Matius 5:14')).to_have_count(1)
        expect(page.locator('.result-group[data-kind="bible"] .result-row__title',
                            has_text='Matius 5:13')).to_have_count(0)

        # A lone exclusion lists nothing and says why.
        self._search(page, '-garam')
        expect(page.locator('#searchStatus')).to_have_text(
            'Nothing to search — an exclusion like “-Israel” needs at least one other word.')
        expect(page.locator('.result-group')).to_have_count(0)

    def test_search_lists_no_bible_reference(self):
        page = self._page()
        page.goto(self.live_server_url + reverse('web-index'))
        self._search(page, 'Matius 5:13')
        # Digits are tokens (spec 105), so other verses can match '5'; the point is
        # that the reference itself resolves to no row.
        expect(page.locator('.result-group[data-kind="bible"] .result-row__title',
                            has_text='Matius 5:13')).to_have_count(0)
        expect(page.locator('.result-row[href*="v=13"]')).to_have_count(0)
        expect(page.get_by_text('Kamu adalah garam dunia.')).to_have_count(0)

    def test_short_query_searches_and_empty_submit_returns_to_index(self):
        page = self._page()
        page.goto(self.live_server_url + reverse('web-index'))
        self._search(page, 'waktu pagi')
        expect(page.get_by_text('Di Waktu Pagi', exact=True)).to_be_visible()
        field = page.get_by_label('Search Alkitab, Kidung, and Tata Ibadah')
        field.fill('di')                       # two characters search now
        field.press('Enter')
        page.wait_for_function("document.getElementById('searchStatus')?.textContent.includes('di')")
        field.fill('')                         # an empty submit resolves to the index
        field.press('Enter')
        expect(page).to_have_url(self.live_server_url + '/')
        expect(field).to_have_value('')
        expect(page.locator('.search-home__hint')).to_have_count(0)
        page.locator('#railSearch').click()
        expect(page.get_by_text('Results for').first).to_be_visible()
        expect(page.get_by_role('link', name='NKB 12')).to_be_visible()
        expect(field).to_have_value('')

    def test_search_keeps_last_result_set(self):
        page = self._page()
        page.goto(self.live_server_url + reverse('web-index'))
        self._search(page, 'waktu pagi')
        page.locator('.result-group[data-kind="songs"] .result-row').first.click()
        expect(page.get_by_text('Di waktu pagi aku bersyukur')).to_be_visible()
        page.locator('#railSearch').click()
        expect(page.get_by_role('link', name='NKB 12')).to_be_visible()
        # The brand returns to the empty index; the Search rail restores this tab's results.
        page.locator('.rail__logo').click()
        expect(page).to_have_url(self.live_server_url + '/')
        expect(page.get_by_label('Search Alkitab, Kidung, and Tata Ibadah')).to_have_value('')
        expect(page.locator('.search-home__hint')).to_have_count(0)
        page.locator('#railSearch').click()
        expect(page.get_by_role('link', name='NKB 12')).to_be_visible()
        expect(page.get_by_label('Search Alkitab, Kidung, and Tata Ibadah')).to_have_value(
            'waktu pagi')

    def test_search_icon_exclusive_to_closed_sidebars(self):
        page = self._page()
        page.goto(self.live_server_url + reverse('web-index'))
        expect(page.locator('#railSearch[aria-current="page"]')).to_have_count(1)
        click_section(page, 'alkitab')
        expect(page.locator('html')).to_have_attribute('data-nav', 'open')
        expect(page.locator('#railSearch[aria-current="page"]')).to_have_count(0)
        page.keyboard.press('Escape')
        # The Alkitab book sidebar minimizes, it does not close; a mini sidebar
        # still counts as open for the search rail.
        expect(page.locator('html')).to_have_attribute('data-nav', 'mini')
        expect(page.locator('#railSearch[aria-current="page"]')).to_have_count(0)
        # With focus on a mini book row, the next Escape closes it and the search
        # rail becomes current again.
        page.locator('#panelBody .book').first.focus()
        page.keyboard.press('Escape')
        expect(page.locator('html')).to_have_attribute('data-nav', 'closed')
        expect(page.locator('#railSearch[aria-current="page"]')).to_have_count(1)

    # --- spec 220: only the empty search landing takes focus ---

    LANDING_ROUTES = ('web-index', 'web-search', 'web-bible', 'web-books', 'web-tatib')

    def test_the_empty_search_landing_takes_focus(self):
        """SC-001: every route that paints the landing is ready for typing.

        `/`, `/search`, and the three section indexes paint the same stage
        (`#searchHome` is byte-identical on all five), so a reader who lands on
        any of them types without reaching for the mouse.
        """
        for name in self.LANDING_ROUTES:
            with self.subTest(route=name):
                page = self._page()
                page.goto(self.live_server_url + reverse(name))
                expect(page.locator('html')).to_have_attribute('data-home', 'landing')
                expect(page.locator('#searchQuery')).to_be_focused()
                # Typed straight in: no click, no locator.fill() to focus it for us.
                page.keyboard.type('garam')
                expect(page.locator('#searchQuery')).to_have_value('garam')
                self.assertEqual(page.evaluate('window.scrollY'), 0)
                page.close()

    def test_the_search_rail_opens_a_focused_landing(self):
        """SC-002: an in-page arrival focuses too, not only a full document load."""
        page = self._page()
        page.goto(self.live_server_url + reverse('web-bible-chapter', args=[self.mat.id, 5]))
        expect(page.locator('html')).to_have_attribute('data-read', 'on')
        page.locator('.rail__logo').click()
        expect(page.locator('html')).to_have_attribute('data-home', 'landing')
        expect(page.locator('#searchQuery')).to_be_focused()
        page.keyboard.type('terang')
        expect(page.locator('#searchQuery')).to_have_value('terang')

    def test_focusing_the_landing_keeps_the_page_still(self):
        """SC-004: focusing changes neither the value, the selection nor the scroll."""
        page = self._page(width=390, height=844)
        page.goto(self.live_server_url + reverse('web-index'))
        expect(page.locator('#searchQuery')).to_be_focused()
        state = page.evaluate("""() => {
            const q = document.getElementById('searchQuery');
            return {scrollY: window.scrollY, value: q.value,
                    start: q.selectionStart, end: q.selectionEnd,
                    docHeight: document.documentElement.scrollHeight,
                    docWidth: document.documentElement.scrollWidth,
                    innerHeight: window.innerHeight, innerWidth: window.innerWidth};
        }""")
        self.assertEqual(state['scrollY'], 0)
        self.assertEqual(state['value'], '')
        self.assertEqual(state['start'], 0)      # not selected for overtyping
        self.assertEqual(state['end'], 0)
        self.assertEqual(state['docHeight'], state['innerHeight'])   # still one window tall
        self.assertEqual(state['docWidth'], state['innerWidth'])     # and no sideways scroll

    def test_the_landing_hands_focus_over_when_results_open(self):
        """SC-003: results never hold automatic focus, whether submitted or restored.

        The search form survives the stage swap — `applyPage()` reconciles the same
        `#searchQuery` node into the results state — so nothing removes the focus by
        itself; the field has to be handed back.
        """
        page = self._page()
        page.goto(self.live_server_url + reverse('web-search') + '?q=garam')
        expect(page.locator('html')).to_have_attribute('data-home', 'results')
        expect(page.locator('#searchQuery')).to_have_value('garam')
        self.assertNotEqual(page.evaluate('document.activeElement.id'), 'searchQuery')

        # A submission from the focused landing leaves the compact field too.
        page.locator('.rail__logo').click()
        expect(page.locator('#searchQuery')).to_be_focused()
        page.keyboard.type('waktu pagi')
        page.keyboard.press('Enter')
        expect(page.locator('html')).to_have_attribute('data-home', 'results')
        expect(page.get_by_role('link', name='NKB 12')).to_be_visible()
        self.assertNotEqual(page.evaluate('document.activeElement.id'), 'searchQuery')
        expect(page.locator('#searchQuery')).to_have_value('waktu pagi')

    def test_reading_routes_never_take_search_focus(self):
        """SC-005: a reading page paints no landing, so nothing focuses its field."""
        for name, args in (('web-bible-chapter', [self.mat.id, 5]),
                           ('web-song', [self.song.id]),
                           ('web-tatib-service', [self.service.id])):
            with self.subTest(route=name):
                page = self._page()
                page.goto(self.live_server_url + reverse(name, args=args))
                expect(page.locator('html')).to_have_attribute('data-read', 'on')
                self.assertNotEqual(page.evaluate('document.activeElement.id'), 'searchQuery')
                page.close()

    def test_reader_can_browse_and_read_a_song(self):
        page = self._page()
        page.goto(self.live_server_url + reverse('web-books'))
        self.assertIn('Multimedia GKPS Klender', page.title())
        page.get_by_role('link', name='Nyanyikanlah Kidung Baru').first.click()
        expect(page.get_by_role('link', name='NKB 12').first).to_be_visible()
        page.get_by_role('link', name='NKB 12').first.click()
        expect(page.get_by_text('Di waktu pagi aku bersyukur')).to_be_visible()
        self.assertEqual(page.url, self.live_server_url + reverse('web-song', args=[self.song.id]))

    def test_matching_idle_bible_sidebar_collapses_to_mini(self):
        page = self._page()
        page.clock.install(time=datetime(2026, 10, 13, 12, tzinfo=timezone.utc))
        page.goto(self.live_server_url + reverse('web-bible-chapter', args=[self.mat.pk, 5]))
        expect(page.locator('html')).to_have_attribute('data-nav', 'open')
        page.clock.run_for(899000)
        expect(page.locator('html')).to_have_attribute('data-nav', 'open')
        page.clock.run_for(2000)
        expect(page.locator('html')).to_have_attribute('data-nav', 'mini')
        expect(page.get_by_text('Kamu adalah garam dunia.')).to_be_visible()

    def test_idle_collapsed_bible_sidebar_reopens_without_navigating(self):
        page = self._page()
        page.clock.install(time=datetime(2026, 10, 13, 12, tzinfo=timezone.utc))
        page.goto(self.live_server_url + reverse('web-bible-chapter', args=[self.mat.pk, 5]))
        current_url = page.url
        page.clock.run_for(900000)
        expect(page.locator('html')).to_have_attribute('data-nav', 'mini')

        click_section(page, 'alkitab')
        expect(page.locator('html')).to_have_attribute('data-nav', 'open')
        expect(page.get_by_text('Kamu adalah garam dunia.')).to_be_visible()
        self.assertEqual(page.url, current_url)

    def test_rail_activity_restarts_sidebar_idle_timeout(self):
        page = self._page()
        page.clock.install(time=datetime(2026, 10, 13, 12, tzinfo=timezone.utc))
        page.goto(self.live_server_url + reverse('web-bible-chapter', args=[self.mat.pk, 5]))

        page.clock.run_for(30000)
        page.mouse.move(16, 16)
        page.clock.run_for(899000)
        expect(page.locator('html')).to_have_attribute('data-nav', 'open')
        page.clock.run_for(2000)
        expect(page.locator('html')).to_have_attribute('data-nav', 'mini')

    def test_panel_scroll_restarts_sidebar_idle_timeout(self):
        page = self._page()
        page.clock.install(time=datetime(2026, 10, 13, 12, tzinfo=timezone.utc))
        page.goto(self.live_server_url + reverse('web-bible-chapter', args=[self.mat.pk, 5]))
        expect(page.locator('html')).to_have_attribute('data-nav', 'open')

        page.clock.run_for(30000)
        # A thumb drag emits a non-bubbling `scroll` at the scroller. The list
        # is a real scroller; dispatch that exact event rather than assigning
        # scrollTop, whose compositor flush can land at an arbitrary later frame.
        self.assertGreater(page.evaluate(
            "document.getElementById('panelBody').scrollHeight "
            "- document.getElementById('panelBody').clientHeight"), 0)
        page.evaluate("document.getElementById('panelBody').dispatchEvent(new Event('scroll'))")
        page.clock.fast_forward(899000)
        expect(page.locator('html')).to_have_attribute('data-nav', 'open')
        # cross the 900s deadline with a second to spare: landing exactly on
        # the expiry tick makes the flip depend on tick inclusivity/timing
        page.clock.run_for(2000)
        expect(page.locator('html')).to_have_attribute('data-nav', 'mini')

    def test_panel_wheel_restarts_sidebar_idle_timeout(self):
        page = self._page()
        page.clock.install(time=datetime(2026, 10, 13, 12, tzinfo=timezone.utc))
        page.goto(self.live_server_url + reverse('web-bible-chapter', args=[self.mat.pk, 5]))

        page.clock.run_for(30000)
        # directly on the descendant, as a wheel over the list bubbles there;
        # no mouse, because a real wheel through a faked clock is not repeatable
        page.evaluate("""document.getElementById('panelBody').dispatchEvent(
            new WheelEvent('wheel', { bubbles: true, deltaY: 240 }))""")
        # jump the quiet span: `run_for` would pump ~54 000 animation frames,
        # and a flushed scroll in any of them would restart the interval
        page.clock.fast_forward(899000)
        expect(page.locator('html')).to_have_attribute('data-nav', 'open')
        page.clock.run_for(2000)
        expect(page.locator('html')).to_have_attribute('data-nav', 'mini')

    def test_second_sidebar_and_stage_activity_does_not_restart_sidebar_idle_timeout(self):
        page = self._page()
        page.clock.install(time=datetime(2026, 10, 13, 12, tzinfo=timezone.utc))
        page.goto(self.live_server_url + reverse('web-bible-chapter', args=[self.mat.pk, 5]))
        page.clock.run_for(30000)

        # the second sidebar really scrolls; scroll does not bubble to #panel
        page.evaluate("document.getElementById('chBody').scrollTop = 240")
        self.assertGreater(page.evaluate("document.getElementById('chBody').scrollTop"), 0)
        # and the stage is not an activity surface either
        page.mouse.move(900, 450)
        page.mouse.wheel(0, 300)

        page.clock.fast_forward(869000)
        expect(page.locator('html')).to_have_attribute('data-nav', 'open')
        page.clock.run_for(2000)
        expect(page.locator('html')).to_have_attribute('data-nav', 'mini')

    def test_sidebar_timeout_waits_while_filter_has_focus(self):
        page = self._page()
        page.clock.install(time=datetime(2026, 10, 13, 12, tzinfo=timezone.utc))
        page.goto(self.live_server_url + reverse('web-bible-chapter', args=[self.mat.pk, 5]))

        page.locator('#bookFilter').focus()
        page.clock.run_for(900000)
        expect(page.locator('html')).to_have_attribute('data-nav', 'open')
        page.evaluate('document.activeElement.blur()')
        page.clock.run_for(899000)
        expect(page.locator('html')).to_have_attribute('data-nav', 'open')
        page.clock.run_for(2000)
        expect(page.locator('html')).to_have_attribute('data-nav', 'mini')

    def test_sidebar_for_other_section_stays_open_when_stage_is_bible(self):
        page = self._page()
        page.clock.install(time=datetime(2026, 10, 13, 12, tzinfo=timezone.utc))
        page.goto(self.live_server_url + reverse('web-bible-chapter', args=[self.mat.pk, 5]))
        click_section(page, 'kidung')
        expect(page.locator('html')).to_have_attribute('data-section', 'kidung')
        expect(page.locator('html')).to_have_attribute('data-nav', 'open')

        page.clock.run_for(900000)
        expect(page.locator('html')).to_have_attribute('data-nav', 'open')
        expect(page.get_by_text('Kamu adalah garam dunia.')).to_be_visible()

    def test_narrow_layout_keeps_matching_sidebar_open(self):
        page = self._page(width=390, height=844)
        page.clock.install(time=datetime(2026, 10, 13, 12, tzinfo=timezone.utc))
        page.goto(self.live_server_url + reverse('web-index'))
        # a phone boots on the page (spec 138): the drawer is the operator's own action
        click_section(page, 'tatib')
        expect(page.locator('html')).to_have_attribute('data-nav', 'open')
        # the open drawer is the first panel; scrolling it arms no timer at all
        page.evaluate("document.getElementById('panelBody').scrollTop = 120")
        self.assertGreater(page.evaluate("document.getElementById('panelBody').scrollTop"), 0)

        page.clock.run_for(900000)
        expect(page.locator('html')).to_have_attribute('data-nav', 'open')

    def test_matching_idle_tatib_sidebar_closes_without_navigating(self):
        page = self._page()
        page.clock.install(time=datetime(2026, 10, 13, 12, tzinfo=timezone.utc))
        page.goto(self.live_server_url + reverse('web-tatib-service', args=[self.service.pk]))
        current_url = page.url

        page.clock.run_for(900000)
        expect(page.locator('html')).to_have_attribute('data-nav', 'closed')
        expect(page.locator('html')).to_have_attribute('data-ch', 'open')
        self.assertEqual(page.url, current_url)
        expect(page.locator('#read[data-kind="tatib"]')).to_be_visible()

    def test_short_drag_restarts_sidebar_idle_timeout(self):
        page = self._page()
        page.clock.install(time=datetime(2026, 10, 13, 12, tzinfo=timezone.utc))
        page.goto(self.live_server_url + reverse('web-tatib-service', args=[self.service.pk]))
        grip = page.locator(f'[data-move-grip="{self.idle_drag_entry.pk}"]')
        box = grip.bounding_box()

        page.clock.fast_forward(840000)            # 14:00 — the old deadline is 15:00
        page.mouse.move(box['x'] + box['width'] / 2, box['y'] + box['height'] / 2)
        page.mouse.down()
        page.mouse.move(box['x'] + box['width'] / 2, box['y'] + box['height'] / 2 + 12)
        expect(page.locator('#chList.is-dragging')).to_have_count(1)
        page.clock.run_for(5000)                   # released at 14:05, before expiry
        page.mouse.up()
        expect(page.locator('#chList.is-dragging')).to_have_count(0)

        page.clock.fast_forward(899000)
        expect(page.locator('html')).to_have_attribute('data-nav', 'open')
        page.clock.run_for(2000)
        expect(page.locator('html')).to_have_attribute('data-nav', 'closed')

    def test_dialog_defers_sidebar_idle_collapse_then_restarts(self):
        page = self._page()
        page.clock.install(time=datetime(2026, 10, 13, 12, tzinfo=timezone.utc))
        page.goto(self.live_server_url + reverse('web-tatib-service', args=[self.service.pk]))
        page.click('#panelAdd')
        page.wait_for_selector('dialog[open]')

        page.clock.fast_forward(900000)
        expect(page.locator('html')).to_have_attribute('data-nav', 'open')
        page.keyboard.press('Escape')
        page.wait_for_function("!document.querySelector('dialog[open]')")
        page.evaluate('document.activeElement.blur()')
        page.clock.fast_forward(899000)
        expect(page.locator('html')).to_have_attribute('data-nav', 'open')
        # closing the dialog returns focus to its opener and the blur restarts
        # again; give those two restarts a few seconds to settle before the pin
        page.clock.run_for(5000)
        expect(page.locator('html')).to_have_attribute('data-nav', 'closed')

    def test_drag_defers_sidebar_idle_collapse_then_restarts(self):
        page = self._page()
        page.clock.install(time=datetime(2026, 10, 13, 12, tzinfo=timezone.utc))
        page.goto(self.live_server_url + reverse('web-tatib-service', args=[self.service.pk]))
        grip = page.locator(f'[data-move-grip="{self.idle_drag_entry.pk}"]')
        box = grip.bounding_box()
        page.mouse.move(box['x'] + box['width'] / 2, box['y'] + box['height'] / 2)
        page.mouse.down()
        page.mouse.move(box['x'] + box['width'] / 2, box['y'] + box['height'] / 2 + 12)
        expect(page.locator('#chList.is-dragging')).to_have_count(1)

        page.clock.fast_forward(900000)            # the drag outlives the interval
        expect(page.locator('html')).to_have_attribute('data-nav', 'open')
        page.mouse.up()
        expect(page.locator('#chList.is-dragging')).to_have_count(0)
        page.clock.fast_forward(899000)
        expect(page.locator('html')).to_have_attribute('data-nav', 'open')
        page.clock.run_for(2000)
        expect(page.locator('html')).to_have_attribute('data-nav', 'closed')

    def test_sidebar_restore_from_stage_content(self):
        page = self._page()
        page.goto(self.live_server_url + reverse('web-song', args=[self.song.id]))
        expect(page.locator(f'.songrow[data-i="{self.song.id}"][aria-current="true"]')).to_have_count(1)
        page.locator('#chCollapse').click()
        expect(page.locator('html')).to_have_attribute('data-ch', 'closed')
        click_section(page, 'kidung')      # closes the open panel
        expect(page.locator('html')).to_have_attribute('data-nav', 'closed')
        click_section(page, 'kidung')      # reopens from stage content
        expect(page.locator('html')).to_have_attribute('data-nav', 'open')
        expect(page.locator('html')).to_have_attribute('data-ch', 'open')
        expect(page.locator(f'.songrow[data-i="{self.song.id}"][aria-current="true"]')).to_have_count(1)

    def test_dark_mode_toggles_and_persists(self):
        page = self._page()
        page.goto(self.live_server_url + reverse('web-index'))
        # Default is now Day/night (spec 267); cycle to Dark and confirm it persists.
        page.locator('#themeBtn').click()  # daynight -> system
        page.locator('#themeBtn').click()  # system -> dark
        expect(page.locator('html')).to_have_attribute('data-theme', 'dark')
        expect(page.locator('html')).to_have_attribute('data-theme-mode', 'dark')
        page.reload()
        expect(page.locator('html')).to_have_attribute('data-theme', 'dark')

    def test_system_theme_follows_os_changes_when_selected(self):
        page = self._page()
        page.emulate_media(color_scheme='dark')
        page.goto(self.live_server_url + reverse('web-index'))
        # Default is Day/night (spec 267); select System explicitly.
        page.locator('#themeBtn').click()  # daynight -> system
        expect(page.locator('html')).to_have_attribute('data-theme-mode', 'system')
        expect(page.locator('html')).to_have_attribute('data-theme', 'dark')
        # The rail's foot holds the theme button alone since the offline control left
        # (spec 136); the media-transfer button stays hidden until there is a transfer.
        expect(page.locator('.rail__foot button:visible')).to_have_count(1)
        expect(page.locator('#themeBtn')).to_have_attribute('aria-label', 'System mode')
        expect(page.locator('#themeBtn')).to_have_attribute('data-tip', 'System mode')
        expect(page.locator('#themeBtn .system')).to_have_css('opacity', '1')
        page.emulate_media(color_scheme='light')
        expect(page.locator('html')).to_have_attribute('data-theme', 'light')
        expect(page.locator('#themeBtn')).to_have_attribute('aria-label', 'System mode')

    def test_theme_button_cycles_modes_and_current_labels(self):
        page = self._page()
        page.emulate_media(color_scheme='light')
        page.goto(self.live_server_url + reverse('web-index'))
        # Default is Day/night (spec 267): daynight -> system -> dark -> light.
        for mode, icon, label in [
            ('system', 'system', 'System mode'),
            ('dark', 'moon', 'Dark mode'),
            ('light', 'sun', 'Light mode'),
            ('daynight', 'daynight', 'Day/night mode'),
        ]:
            page.locator('#themeBtn').click()
            expect(page.locator('html')).to_have_attribute('data-theme-mode', mode)
            expect(page.locator('#themeBtn')).to_have_attribute('aria-label', label)
            expect(page.locator('#themeBtn')).to_have_attribute('data-tip', label)
            expect(page.locator(f'#themeBtn .{icon}')).to_have_css('opacity', '1')

    def test_theme_button_keeps_original_rail_style(self):
        for width, expected_size in [(1280, 44), (500, 40)]:
            page = self._page(width=width)
            page.goto(self.live_server_url + reverse('web-index'))
            button = page.locator('#themeBtn')
            self.assertEqual(button.bounding_box()['width'], expected_size)
            self.assertEqual(button.bounding_box()['height'], expected_size)
            expect(button).to_have_css('background-color', 'rgba(0, 0, 0, 0)')
            page.close()

    def test_system_mode_can_be_restored_after_manual_override(self):
        page = self._page()
        page.emulate_media(color_scheme='light')
        page.goto(self.live_server_url + reverse('web-index'))
        page.locator('#themeBtn').click()  # daynight -> system
        page.locator('#themeBtn').click()  # system -> dark
        expect(page.locator('html')).to_have_attribute('data-theme-mode', 'dark')
        page.emulate_media(color_scheme='dark')
        page.emulate_media(color_scheme='light')
        expect(page.locator('html')).to_have_attribute('data-theme', 'dark')
        page.locator('#themeBtn').click()  # dark -> light
        page.locator('#themeBtn').click()  # light -> daynight
        page.locator('#themeBtn').click()  # daynight -> system
        expect(page.locator('html')).to_have_attribute('data-theme-mode', 'system')
        expect(page.locator('html')).to_have_attribute('data-theme', 'light')
        page.reload()
        expect(page.locator('html')).to_have_attribute('data-theme-mode', 'system')
        page.emulate_media(color_scheme='dark')
        expect(page.locator('html')).to_have_attribute('data-theme', 'dark')

    def test_invalid_theme_storage_defaults_to_daynight(self):
        page = self._page()
        page.goto(self.live_server_url + reverse('web-index'))
        page.evaluate("localStorage.setItem('gkps-theme', 'unknown')")
        page.reload()
        expect(page.locator('html')).to_have_attribute('data-theme-mode', 'daynight')

    def test_unavailable_theme_storage_defaults_to_daynight(self):
        page = self._page()
        page.emulate_media(color_scheme='dark')
        page.add_init_script("Object.defineProperty(window, 'localStorage', {get: () => {throw new Error('blocked')}})")
        page.goto(self.live_server_url + reverse('web-index'))
        expect(page.locator('html')).to_have_attribute('data-theme-mode', 'daynight')
        # Clicking still moves the in-memory mode (spec 267 FR-013).
        for _ in range(3):  # daynight -> system -> dark -> light
            page.locator('#themeBtn').click()
        expect(page.locator('html')).to_have_attribute('data-theme-mode', 'light')
        expect(page.locator('html')).to_have_attribute('data-theme', 'light')

    def test_stage_entry_links_read_as_ink_until_hovered(self):
        # Spec 140: the stage's entry-title links are the heading's ink with no
        # resting underline. The underline is the whole affordance and appears on
        # hover and on keyboard focus, 3px under the text, without recolouring the
        # text. Retires spec 056's link colour.
        # 1440: at 1280 the pane is narrow enough that the entry's floating
        # controls sit on top of the title, so the title cannot be hovered at all.
        page = self._page(width=1440, height=900)
        page.add_init_script("if (!localStorage.getItem('gkps-theme')) "
                             "localStorage.setItem('gkps-theme', 'light')")
        page.emulate_media(color_scheme='light')
        page.goto(self.live_server_url + reverse(
            'web-tatib-service', args=[self.theme_service.pk]))
        links = page.locator('#readBody .entry__jump')
        expect(links.first).to_be_visible()
        self.assertGreaterEqual(links.count(), 1)

        def styles(index):
            return links.nth(index).evaluate("""el => {
                const s = getComputedStyle(el);
                return {
                    color: s.color,
                    line: s.textDecorationLine,
                    offset: s.textUnderlineOffset,
                    heading: getComputedStyle(el.closest('.read__sec')).color,
                };
            }""")

        # rest: every title wears its own heading's ink and draws no line
        for index in range(links.count()):
            rest = styles(index)
            self.assertEqual(rest['color'], rest['heading'])
            self.assertEqual(rest['line'], 'none')
        expect(links.first).to_have_css('color', 'rgb(31, 31, 29)')       # --ink, light

        # hover: one line 3px under the text, colour unchanged. Aim at the
        # title's left end: the entry's floating controls sit over its top-right
        # while shown, so a centre hover is intercepted by a button.
        links.first.hover(position={'x': 12, 'y': 8})
        expect(links.first).to_have_css('text-decoration-line', 'underline')
        expect(links.first).to_have_css('text-underline-offset', '3px')
        expect(links.first).to_have_css('color', 'rgb(31, 31, 29)')
        page.mouse.move(2, 2)
        expect(links.first).to_have_css('text-decoration-line', 'none')

        # keyboard: Tab reaches a title and draws the same line
        reached = False
        for _ in range(120):
            page.keyboard.press('Tab')
            if page.evaluate(
                    "document.activeElement && "
                    "document.activeElement.classList.contains('entry__jump')"):
                reached = True
                break
        self.assertTrue(reached, 'Tab never reached a stage entry link')
        focused = page.evaluate("""() => {
            const el = document.activeElement;
            const s = getComputedStyle(el);
            return {
                line: s.textDecorationLine,
                offset: s.textUnderlineOffset,
                color: s.color,
                focusVisible: el.matches(':focus-visible'),
            };
        }""")
        self.assertEqual(focused['line'], 'underline')
        self.assertEqual(focused['offset'], '3px')
        self.assertEqual(focused['color'], 'rgb(31, 31, 29)')
        self.assertTrue(focused['focusVisible'])

        # dark: the same two states with the dark ink. Set the palette directly
        # instead of cycling from daynight, whose resolved theme follows the clock.
        page.evaluate("localStorage.setItem('gkps-theme', 'dark')")
        page.reload()
        expect(page.locator('html')).to_have_attribute('data-theme', 'dark')
        page.mouse.move(2, 2)
        expect(links.first).to_have_css('color', 'rgb(245, 243, 238)')
        expect(links.first).to_have_css('text-decoration-line', 'none')
        links.first.hover(position={'x': 12, 'y': 8})
        expect(links.first).to_have_css('text-decoration-line', 'underline')
        expect(links.first).to_have_css('color', 'rgb(245, 243, 238)')

        # the controls own a column: the title ends before they begin. At 1440
        # with both sidebars open the pane is 400px, so the controls are icons.
        layout = page.evaluate("""() => {
            const item = document.querySelector('#readBody .tatib__item--acts');
            const link = item.querySelector('.entry__jump');
            const acts = item.querySelector('.entry__acts');
            const label = acts.querySelector('.entry__ctrl-label');
            const l = link.getBoundingClientRect(), a = acts.getBoundingClientRect();
            return {
                linkRight: l.right,
                actsLeft: a.left,
                paneWidth: document.querySelector('.read').getBoundingClientRect().width,
                labelPosition: getComputedStyle(label).position,
            };
        }""")
        self.assertLess(layout['paneWidth'], 700)
        self.assertLess(layout['linkRight'], layout['actsLeft'])
        self.assertEqual(layout['labelPosition'], 'absolute')    # icons, narrow pane

        # a pane wide enough for the words brings the labels back
        page.set_viewport_size({'width': 1920, 'height': 1000})
        expect(page.locator('#readBody .entry__ctrl-label').first).to_have_css(
            'position', 'static')
        wide = page.evaluate("""() => {
            const item = document.querySelector('#readBody .tatib__item--acts');
            const link = item.querySelector('.entry__jump');
            const acts = item.querySelector('.entry__acts');
            const l = link.getBoundingClientRect(), a = acts.getBoundingClientRect();
            return {
                linkRight: l.right, actsLeft: a.left,
                paneWidth: document.querySelector('.read').getBoundingClientRect().width,
            };
        }""")
        self.assertGreaterEqual(wide['paneWidth'], 700)
        self.assertLess(wide['linkRight'], wide['actsLeft'])

        # phone: spec 296 R91 draws no floating Preview/Edit/Delete cluster and
        # reserves no controls column, so there is no column for the title to clear.
        # (The sheet that replaces it, and its tap target, belong to the touch suite;
        # the underline above is the same rule at both widths.)
        page.set_viewport_size({'width': 390, 'height': 844})
        phone = page.evaluate("""() => {
            const item = document.querySelector('#readBody .tatib__item--acts');
            const link = item.querySelector('.entry__jump');
            const acts = item.querySelector('.entry__acts');
            return {
              actsDrawn: acts.getClientRects().length,
              color: getComputedStyle(link).color,
              line: getComputedStyle(link).textDecorationLine,
            };
        }""")
        self.assertEqual(phone['actsDrawn'], 0, phone)
        self.assertEqual(phone['color'], 'rgb(245, 243, 238)', phone)
        self.assertEqual(phone['line'], 'none', phone)

    def test_sidebar_selection_tint_matches_theme_for_all_current_rows(self):
        page = self._page()
        # spec 267's daynight default is sun-driven; pin the palette this test measures.
        page.add_init_script("if (!localStorage.getItem('gkps-theme')) "
                             "localStorage.setItem('gkps-theme', 'light')")
        home_url = self.live_server_url + reverse('web-index')
        expected = {
            'light': {'background': 'rgb(185, 215, 201)', 'color': 'rgb(31, 31, 29)'},
            'dark': {'background': 'rgb(57, 63, 79)', 'color': 'rgb(245, 243, 238)'},
        }

        def assert_selected_row(selector, theme):
            selected = page.locator(selector)
            expect(selected).to_have_count(1)
            actual = selected.evaluate("""el => ({
                background: getComputedStyle(el).backgroundColor,
                color: getComputedStyle(el).color,
                className: el.className,
                connected: el.isConnected,
                citation: el.querySelector('.songrow__c')
                  ? getComputedStyle(el.querySelector('.songrow__c')).color : null,
                secondary: el.querySelector('.book__s') ? {
                  color: getComputedStyle(el.querySelector('.book__s')).color,
                  opacity: getComputedStyle(el.querySelector('.book__s')).opacity
                } : null
            })""")
            detail = '%s theme=%s actual=%r token=%s' % (
                selector, theme, actual,
                page.locator('html').evaluate("el => ({token: getComputedStyle(el).getPropertyValue('--sidebar-selected-bg'), sheets: Array.from(document.styleSheets).map(sheet => sheet.href), path: location.pathname})"))
            self.assertEqual(actual['background'], expected[theme]['background'], detail)
            self.assertEqual(actual['color'], expected[theme]['color'], detail)
            if '.songrow[' in selector:
                self.assertEqual(actual['citation'], expected[theme]['color'])
            if actual['secondary']:
                self.assertEqual(actual['secondary']['color'], expected[theme]['color'])
                self.assertEqual(actual['secondary']['opacity'], '1')

        def open_sidebar_tile(section, title, theme):
            page.goto(home_url)
            expect(page.locator('html')).to_have_attribute('data-theme', theme)
            click_section(page, section)
            expect(page.locator('html')).to_have_attribute('data-nav', 'open')
            tile = page.locator('#panelBody .book').filter(has_text=title).first
            expect(tile).to_be_visible()
            tile.click()
            expected_url = (self.live_server_url + reverse('web-tatib-service', args=[self.service.pk])
                            if section == 'tatib' else home_url)
            expect(page).to_have_url(expected_url)
            return tile

        page.emulate_media(color_scheme='light')
        page.goto(home_url)
        expect(page.locator('html')).to_have_attribute('data-theme', 'light')

        for theme in ('light', 'dark'):
            if theme == 'dark':
                page.evaluate("localStorage.setItem('gkps-theme', 'dark')")
                page.reload()
                expect(page.locator('html')).to_have_attribute('data-theme', 'dark')

            open_sidebar_tile('alkitab', 'Matius', theme)
            assert_selected_row('#panelBody .book[aria-current="true"]', theme)

            open_sidebar_tile('alkitab', 'Matius', theme)
            expect(page.locator('html')).to_have_attribute('data-ch', 'open')
            page.get_by_role('link', name='Matius chapter 5').click()
            expect(page).to_have_url(self.live_server_url
                                     + reverse('web-bible-chapter', args=[self.mat.pk, 5]))
            assert_selected_row('#chList .ch-num[aria-current="true"]', theme)

            open_sidebar_tile('kidung', 'Nyanyikanlah Kidung Baru', theme)
            assert_selected_row('#panelBody .book[aria-current="true"]', theme)

            open_sidebar_tile('kidung', 'Nyanyikanlah Kidung Baru', theme)
            song = page.locator('#chList .songrow').filter(has_text='Di Waktu Pagi').first
            expect(song).to_be_visible()
            song.click()
            expect(page).to_have_url(self.live_server_url + reverse('web-song', args=[self.song.id]))
            assert_selected_row('#chList .songrow[aria-current="true"]', theme)

            open_sidebar_tile('tatib', 'Ibadah Minggu III', theme)
            assert_selected_row('#panelBody .book[aria-current="true"]', theme)

    def test_print_shows_reading_content_only(self):
        page = self._page()
        page.goto(self.live_server_url + reverse('web-song', args=[self.song.id]))
        page.emulate_media(media='print')
        expect(page.locator('.rail')).to_be_hidden()
        expect(page.locator('.chapters')).to_be_hidden()
        expect(page.get_by_text('Di waktu pagi aku bersyukur')).to_be_visible()
        page.emulate_media(media='screen')

    def test_no_horizontal_scroll(self):
        page = self._page()
        urls = [reverse('web-index'), reverse('web-search') + '?q=waktu pagi',
                reverse('web-song', args=[self.song.id])]
        for width in (320, 1440):
            page.set_viewport_size({'width': width, 'height': 900})
            for url in urls:
                page.goto(self.live_server_url + url)
                overflow = page.evaluate(
                    'document.documentElement.scrollWidth - window.innerWidth')
                self.assertLessEqual(overflow, 0, f'{url} overflows at {width}px')

    def test_maintenance_notice_at_root(self):
        with self.settings(MAINTENANCE_MODE=True):
            page = self._page()
            page.goto(self.live_server_url + '/')
            expect(page.get_by_text('pemeliharaan')).to_be_visible()

    # --- one-page shell (spec 004 review round) ---

    def test_shell_navigates_in_place(self):
        page = self._page()
        page.goto(self.live_server_url + reverse('web-index'))
        start = page.url
        click_section(page, 'alkitab')
        expect(page.locator('html')).to_have_attribute('data-nav', 'open')
        expect(page.locator('#panelBody .book').first).to_be_visible()
        page.locator('#panelBody .book').filter(has_text='Matius').first.click()
        expect(page.locator('html')).to_have_attribute('data-ch', 'open')
        page.locator('#chList .ch-num').nth(4).click()
        expect(page.get_by_text('Kamu adalah garam dunia.')).to_be_visible()
        self.assertEqual(page.url, self.live_server_url
                         + reverse('web-bible-chapter', args=[self.mat.pk, 5]))

    def test_empty_bible_header_row_does_not_reserve_space(self):
        for width in (1440, 390):
            with self.subTest(width=width):
                page = self._page(width=width)
                page.goto(self.live_server_url + reverse('web-index'))
                click_section(page, 'alkitab')
                page.locator('#panelBody .book').filter(has_text='Matius').first.click()
                page.locator('#chList .ch-num').nth(4).click()
                expect(page.get_by_text('Kamu adalah garam dunia.')).to_be_visible()
                self.assertEqual(page.url, self.live_server_url
                                 + reverse('web-bible-chapter', args=[self.mat.pk, 5]))
                geometry = page.evaluate('''() => {
                  const box = selector => document.querySelector(selector).getBoundingClientRect();
                  const stage = document.querySelector('.stage');
                  return {
                    rowHeight: box('.read__head-top').height,
                    titleTop: box('.read__title').top,
                    toggleTop: box('.read__lang').top,
                    stageTop: box('.stage').top,
                    paddingTop: parseFloat(getComputedStyle(stage).paddingTop),
                    titleVisible: box('.read__title').height > 0,
                    toggleVisible: box('.read__lang').height > 0
                  };
                }''')
                self.assertLessEqual(geometry['rowHeight'], 1, geometry)
                if width > 720:
                    self.assertTrue(geometry['titleVisible'] and geometry['toggleVisible'],
                                    geometry)
                    self.assertEqual(geometry['paddingTop'], 40, geometry)
                    self.assertAlmostEqual(min(geometry['titleTop'], geometry['toggleTop']),
                                           geometry['stageTop'] + geometry['paddingTop'],
                                           delta=1)
                else:
                    # Spec 296 R88: at <=720px the toolbar carries "<book> <chapter>"
                    # and the code button, and the stage head repeats neither -- so the
                    # empty row is empty there for the opposite reason.
                    self.assertFalse(geometry['titleVisible'], geometry)
                    self.assertFalse(geometry['toggleVisible'], geometry)
                    self.assertEqual(geometry['stageTop'], 58, geometry)
                    identity = page.evaluate("""() => {
                      const btn = document.getElementById('topbarLangBtn');
                      return {
                        shown: !document.getElementById('topbarId').hidden,
                        name: document.getElementById('topbarName').textContent.trim(),
                        head: [document.getElementById('readName').textContent.trim(),
                               document.getElementById('readNo').textContent.trim()]
                                .filter(Boolean).join(' '),
                        code: btn.hidden ? null : btn.textContent.trim(),
                      };
                    }""")
                    self.assertTrue(identity['shown'], identity)
                    self.assertEqual(identity['name'], identity['head'], identity)
                    self.assertEqual(identity['name'], 'Matius 5', identity)
                    self.assertEqual(identity['code'], 'TB', identity)
                page.close()

    def test_bible_sidebar_labels_follow_edition_and_reset_on_refresh(self):
        page = self._page()
        page.goto(self.live_server_url + reverse('web-bible-chapter', args=[self.mat.pk, 5]))
        row = page.locator(f'#panelBody .book[href="/bible/{self.mat.pk}/"]')
        expect(row.locator('.book__n')).to_have_text('Matius')
        expect(row.locator('.book__s')).to_have_text('Mateus')
        row.evaluate("el => { el.dataset.identityCheck = 'same-row'; }")

        page.locator('#langSim').click()
        expect(page.get_by_text('Garam ni dunia.')).to_be_visible()
        expect(row.locator('.book__n')).to_have_text('Mateus')
        expect(row.locator('.book__s')).to_have_text('Matius')
        self.assertEqual(row.get_attribute('data-identity-check'), 'same-row')
        self.assertEqual(row.get_attribute('aria-label'), 'Mateus (Matius)')
        self.assertEqual(row.get_attribute('data-tip'), 'Mateus — Matius')
        for name in ('Mateus', 'Matius'):
            page.locator('#bookFilter').fill(name)
            self.assertTrue(row.is_visible())
        page.locator('#bookFilter').fill('')
        page.locator('#panelCollapse').click()
        page.wait_for_function("document.documentElement.dataset.nav === 'mini'")
        self.assertEqual(row.locator('.book__a').inner_text(), 'Mat')
        self.assertTrue(row.locator('.book__a').is_visible())

        page.locator('#chList .ch-num').nth(5).click()
        expect(page.get_by_text('Bapa nami SIM.')).to_be_visible()
        row = page.locator(f'#panelBody .book[href="/bible/{self.mat.pk}/"]')
        expect(row.locator('.book__n')).to_have_text('Mateus')
        self.assertEqual(row.locator('.book__a').inner_text(), 'Mat')
        page.reload()
        expect(page.get_by_text('Bapa kami TB.')).to_be_visible()
        row = page.locator(f'#panelBody .book[href="/bible/{self.mat.pk}/"]')
        expect(row.locator('.book__n')).to_have_text('Matius')
        expect(row.locator('.book__s')).to_have_text('Mateus')
        expect(page.locator('#langTb')).to_have_attribute('aria-pressed', 'true')
        page.close()

    def test_same_name_edition_blocks_keep_the_verse_text(self):
        page = self._page()
        page.goto(self.live_server_url + reverse('web-index'))
        click_section(page, 'alkitab')
        page.locator('#panelBody .book').filter(has_text='Matius').first.click()
        page.locator('#chList .ch-num').nth(4).click()
        expect(page.get_by_text('Kamu adalah garam dunia.')).to_be_visible()

        # Open a book whose TB and SIM names match while the stage already reads
        # Bible text: both edition blocks must stay mounted.
        page.locator('#panelBody .book').filter(has_text='Rut').first.click()
        page.locator('#chList .ch-num').nth(0).click()
        blocks = page.locator('#readBody .read__ed')
        expect(blocks).to_have_count(2)
        expect(page.locator('#readBody .read__ed[data-ed="tb"]')).to_be_visible()
        expect(page.locator('#readBody .read__ed[data-ed="sim"]')).to_be_hidden()
        expect(page.get_by_text('Pada zaman para hakim ada kelaparan')).to_be_visible()
        self.assertEqual(page.url, self.live_server_url
                         + reverse('web-bible-chapter', args=[self.rut.pk, 1]))

        # Moving between chapters keeps both editions mounted.
        page.locator('#chList .ch-num').nth(1).click()
        expect(page.get_by_text('Naomi mempunyai seorang sanak')).to_be_visible()
        expect(blocks).to_have_count(2)
        self.assertEqual(page.url, self.live_server_url
                         + reverse('web-bible-chapter', args=[self.rut.pk, 2]))

        # The switch still reaches both editions after the in-page move.
        page.locator('#langSim').click()
        expect(page.get_by_text('Adong ma donganna si Naomi')).to_be_visible()
        page.locator('#langTb').click()
        expect(page.get_by_text('Naomi mempunyai seorang sanak')).to_be_visible()

        # A translation selected before the move stays selected, and only its
        # block is shown, for the same-name book.
        page.locator('#langSim').click()
        page.locator('#chList .ch-num').nth(0).click()
        expect(page.get_by_text('Bani parhukum ma manggomgomi huta i.')).to_be_visible()
        expect(page.locator('#readBody .read__ed[data-ed="sim"]')).to_be_visible()
        expect(page.locator('#readBody .read__ed[data-ed="tb"]')).to_be_hidden()
        page.close()

    def test_sim_codes_titles_labels_and_fallback_follow_selected_edition(self):
        no_js_context = self.browser.new_context(java_script_enabled=False)
        no_js_page = no_js_context.new_page()
        no_js_page.goto(self.live_server_url + reverse(
            'web-bible-chapter', args=[self.kej.pk, 1]) + '?ed=sim')
        expect(no_js_page.locator('#readName')).to_have_text('1 Musa')
        self.assertEqual(no_js_page.title(), '1 Musa 1 — Multimedia GKPS Klender')
        self.assertEqual(
            no_js_page.locator(f'#panelBody .book[href="/bible/{self.kej.pk}/"] .book__a').inner_text(),
            '1Mu')
        self.assertEqual(no_js_page.locator('html').get_attribute('data-bible-edition'), 'sim')
        self.assertEqual(no_js_page.locator('.rail [data-panel="alkitab"]').get_attribute('data-tip'), 'Bibel')
        no_js_context.close()

        page = self._page()
        page.goto(self.live_server_url + reverse(
            'web-bible-chapter', args=[self.kej.pk, 1]) + '?ed=sim')
        expect(page.locator('#readName')).to_have_text('1 Musa')
        self.assertEqual(page.title(), '1 Musa 1 — Multimedia GKPS Klender')
        self.assertEqual(page.locator('html').get_attribute('data-bible-edition'), 'sim')
        expect(page.get_by_text('SIM first chapter.')).to_be_visible()

        row = page.locator(f'#panelBody .book[href="/bible/{self.kej.pk}/"]')
        expect(row.locator('.book__n')).to_have_text('1 Musa')
        expect(row.locator('.book__s')).to_have_text('Kejadian')
        page.locator('#bookFilter').fill('Kej')
        expect(row).to_be_visible()
        page.locator('#bookFilter').fill('1Mu')
        expect(row).to_be_visible()
        page.locator('#bookFilter').fill('')

        page.locator('#langTb').click()
        expect(page.locator('#readName')).to_have_text('Kejadian')
        self.assertEqual(page.title(), 'Kejadian 1 — Multimedia GKPS Klender')
        for section, label in (('alkitab', 'Alkitab'), ('kidung', 'Kidung'),
                               ('tatib', 'Tata Ibadah')):
            button = page.locator(f'.rail [data-panel="{section}"]')
            self.assertEqual(button.get_attribute('data-tip'), label)
            self.assertEqual(button.get_attribute('aria-label'), label)
        for code in ('Kej', '1Mu'):
            page.locator('#bookFilter').fill(code)
            expect(row).to_be_visible()
        page.locator('#bookFilter').fill('')
        page.locator('#langSim').click()
        expect(page.locator('#readName')).to_have_text('1 Musa')
        self.assertEqual(page.title(), '1 Musa 1 — Multimedia GKPS Klender')

        expected_sim_labels = {
            'alkitab': ('Bibel', 'Bibel'),
            'kidung': ('Doding', 'Doding'),
            'tatib': ('Agenda', 'Agenda'),
        }
        for section, (tip, accessible_name) in expected_sim_labels.items():
            button = page.locator(f'.rail [data-panel="{section}"]')
            self.assertEqual(button.get_attribute('data-tip'), tip)
            self.assertEqual(button.get_attribute('aria-label'), accessible_name)
            button.hover()
            expect(button).to_have_attribute('data-tip-open', 'true')
            self.assertEqual(
                button.evaluate("el => getComputedStyle(el, '::after').content"),
                f'"{tip}"')

        page.locator('#panelCollapse').click()
        page.wait_for_function("document.documentElement.dataset.nav === 'mini'")
        expect(row.locator('.book__a')).to_have_text('1Mu')

        click_section(page, 'kidung')
        self.assertEqual(page.locator('html').get_attribute('data-bible-edition'), 'sim')
        self.assertEqual(page.locator('.rail [data-panel="kidung"]').get_attribute('data-tip'), 'Doding')
        self.assertEqual(page.locator('.rail [data-panel="kidung"]').get_attribute('aria-label'), 'Doding')
        page.goto(self.live_server_url + reverse(
            'web-bible-chapter', args=[self.kej.pk, 2]) + '?ed=sim')
        row = page.locator(f'#panelBody .book[href="/bible/{self.kej.pk}/"]')
        expect(page.get_by_text('TB-only chapter.')).to_be_visible()
        expect(page.locator('#readName')).to_have_text('Kejadian')
        self.assertEqual(page.title(), 'Kejadian 2 — Multimedia GKPS Klender')
        self.assertEqual(page.locator('html').get_attribute('data-bible-edition'), 'sim')
        expect(row.locator('.book__a')).to_have_text('1Mu')
        expect(page.locator('#panelBody [data-testament="old"] .group__head')).to_have_text(
            'Padan na Basaia')
        page.close()

    def test_rail_tooltip_opens_at_150ms_and_not_at_75ms(self):
        """A rail label opens after the shared 150 ms delay, not the old 600 ms."""
        page = self._page()
        page.goto(self.live_server_url + reverse('web-index'))
        button = page.locator('.rail [data-panel="alkitab"]')
        expect(button).to_be_visible()
        page.mouse.move(700, 500)
        page.evaluate("""() => {
            const el = document.querySelector('.rail [data-panel="alkitab"]');
            window.__tipStart = null;
            el.addEventListener('pointerenter',
                () => { window.__tipStart = performance.now(); }, {once: true});
        }""")
        button.hover()
        page.wait_for_timeout(75)
        self.assertIsNone(button.get_attribute('data-tip-open'))
        page.wait_for_function(
            "document.querySelector('.rail [data-panel=\\\"alkitab\\\"]')"
            ".getAttribute('data-tip-open') === 'true'", timeout=3000)
        elapsed = page.evaluate('performance.now() - window.__tipStart')
        self.assertGreaterEqual(elapsed, 120)
        self.assertLess(elapsed, 400)
        page.close()

    def test_mini_book_tip_opens_at_150ms(self):
        """The mini book tile uses the same 150 ms delay as the rail."""
        page = self._page()
        page.goto(self.live_server_url + reverse('web-bible'))
        page.locator('#panelCollapse').click()
        page.wait_for_function("document.documentElement.dataset.nav === 'mini'")
        tile = page.locator('#panelBody .book').first
        expect(tile).to_be_visible()
        page.mouse.move(700, 500)
        page.evaluate("""() => {
            const el = document.querySelector('#panelBody .book');
            window.__tileStart = null;
            el.addEventListener('pointerenter',
                () => { window.__tileStart = performance.now(); }, {once: true});
        }""")
        tile.hover()
        page.wait_for_function(
            "document.getElementById('ftip').classList.contains('show')", timeout=3000)
        elapsed = page.evaluate('performance.now() - window.__tileStart')
        self.assertGreaterEqual(elapsed, 120)
        self.assertLess(elapsed, 400)
        page.close()

    def test_bible_edition_survives_menu_switches_and_history(self):
        """Keep sidebar choice and chapter availability while the stage is non-Bible."""
        page = self._page()
        chapter_url = reverse('web-bible-chapter', args=[self.mat.pk, 5])
        songbook_url = reverse('web-book', args=[self.book.pk])
        song_url = reverse('web-song', args=[self.song.pk])
        book_url = reverse('web-bible-book', args=[self.mat.pk])

        def open_song_page_and_return_to_bible(edition):
            click_section(page, 'kidung')
            page.locator(f'#panelBody .book[href="{songbook_url}"]').click()
            page.locator(f'#chList .songrow[href="{song_url}"]').click()
            expect(page.get_by_text('Di waktu pagi aku bersyukur')).to_be_visible()
            click_section(page, 'alkitab')
            page.locator(f'#panelBody .book[href="{book_url}"]').click()
            row = page.locator(f'#panelBody .book[href="{book_url}"]')
            if edition == 'sim':
                expect(row.locator('.book__n')).to_have_text('Mateus')
                expect(row.locator('.book__s')).to_have_text('Matius')
                self.assertNotEqual(
                    page.locator('#chList .ch-num').nth(5).get_attribute('aria-disabled'),
                    'true', 'SIM-only chapter should stay available while Bible is open in the sidebar')
            else:
                expect(row.locator('.book__n')).to_have_text('Matius')
                expect(row.locator('.book__s')).to_have_text('Mateus')
            page.locator(f'#chList .ch-num[href="{chapter_url}"]').click()

        def open_service_page_and_return_to_bible():
            page.locator('#railSearch').click()
            self._search(page, 'Ibadah Minggu III')
            page.locator('.result-group[data-kind="tatib"] .result-row').first.click()
            expect(page.locator('#read[data-kind="tatib"]')).to_be_visible()
            click_section(page, 'alkitab')
            page.locator(f'#panelBody .book[href="{book_url}"]').click()
            row = page.locator(f'#panelBody .book[href="{book_url}"]')
            expect(row.locator('.book__n')).to_have_text('Matius')
            expect(row.locator('.book__s')).to_have_text('Mateus')
            page.locator(f'#chList .ch-num[href="{chapter_url}"]').click()

        page.goto(self.live_server_url + chapter_url)
        page.locator('#langSim').click()
        expect(page.get_by_text('Garam ni dunia.')).to_be_visible()

        open_song_page_and_return_to_bible('sim')
        expect(page.get_by_text('Garam ni dunia.')).to_be_visible()
        expect(page.locator('#langSim')).to_have_attribute('aria-pressed', 'true')
        row = page.locator(f'#panelBody .book[href="{book_url}"]')
        expect(row.locator('.book__n')).to_have_text('Mateus')
        expect(row.locator('.book__s')).to_have_text('Matius')

        page.go_back()
        expect(page.get_by_text('Di waktu pagi aku bersyukur')).to_be_visible()
        page.go_forward()
        expect(page.get_by_text('Garam ni dunia.')).to_be_visible()
        expect(page.locator('#langSim')).to_have_attribute('aria-pressed', 'true')

        page.locator('#langTb').click()
        expect(page.get_by_text('Kamu adalah garam dunia.')).to_be_visible()
        open_song_page_and_return_to_bible('tb')
        expect(page.get_by_text('Kamu adalah garam dunia.')).to_be_visible()
        expect(page.locator('#langTb')).to_have_attribute('aria-pressed', 'true')
        open_service_page_and_return_to_bible()
        expect(page.get_by_text('Kamu adalah garam dunia.')).to_be_visible()
        expect(page.locator('#langTb')).to_have_attribute('aria-pressed', 'true')
        expect(row.locator('.book__n')).to_have_text('Matius')
        expect(row.locator('.book__s')).to_have_text('Mateus')

    def test_bible_edition_is_local_to_tab_and_resets_on_reload(self):
        context = self.browser.new_context(viewport={'width': 1280, 'height': 900})
        page = context.new_page()
        chapter_url = reverse('web-bible-chapter', args=[self.mat.pk, 5])
        page.goto(self.live_server_url + chapter_url)
        page.locator('#langSim').click()
        expect(page.get_by_text('Garam ni dunia.')).to_be_visible()

        other_tab = page.context.new_page()
        other_tab.goto(self.live_server_url + chapter_url)
        expect(other_tab.get_by_text('Kamu adalah garam dunia.')).to_be_visible()
        expect(other_tab.locator('#langTb')).to_have_attribute('aria-pressed', 'true')
        expect(page.get_by_text('Garam ni dunia.')).to_be_visible()

        page.reload()
        expect(page.get_by_text('Kamu adalah garam dunia.')).to_be_visible()
        expect(page.locator('#langTb')).to_have_attribute('aria-pressed', 'true')
        other_tab.close()
        context.close()

    def test_bible_edition_preference_returns_after_unavailable_chapter(self):
        page = self._page()
        chapter_five = reverse('web-bible-chapter', args=[self.mat.pk, 5])
        page.goto(self.live_server_url + chapter_five)
        page.locator('#langSim').click()
        expect(page.get_by_text('Garam ni dunia.')).to_be_visible()

        page.locator('#railSearch').click()
        self._search(page, 'kuatir')
        page.locator('.result-group[data-kind="bible"] .result-row').first.click()
        expect(page.get_by_text('Janganlah kamu kuatir akan hidupmu.')).to_be_visible()
        expect(page.locator('#langTb')).to_have_attribute('aria-pressed', 'true')
        expect(page.locator('#langSim')).to_have_attribute('aria-disabled', 'true')

        page.locator('#railSearch').click()
        self._search(page, 'garam dunia')
        page.locator('.result-group[data-kind="bible"] .result-row').first.click()
        expect(page.get_by_text('Garam ni dunia.')).to_be_visible()
        expect(page.locator('#langSim')).to_have_attribute('aria-pressed', 'true')
        page.close()

    def test_bible_language_highlight_slides_without_reflow(self):
        page = self._page()
        page.goto(self.live_server_url + reverse('web-index'))
        click_section(page, 'alkitab')
        page.locator('#panelBody .book').filter(has_text='Matius').first.click()
        page.locator('#chList .ch-num').nth(4).click()
        expect(page.get_by_text('Kamu adalah garam dunia.')).to_be_visible()
        switch = page.locator('.read__lang')
        expect(switch.locator('.read__lang-thumb')).to_have_count(1)
        # The page's entry transitions still carry the stage's edge for ~320ms; a box
        # measured mid-transition is fractional and cannot equal its settled twin.
        page.wait_for_function(
            "() => document.getAnimations().every(a => a.playState !== 'running')",
            timeout=5000)
        geometry = switch.bounding_box()
        header = page.locator('.read__head').bounding_box()
        # stretch the travel to a known long duration so it can be paused and
        # sampled deterministically; the move stays transform-only
        switch.locator('.read__lang-thumb').evaluate('el => el.style.transitionDuration = "3000ms"')
        for label, text, pressed in [('SIM', 'Garam ni dunia.', '#langSim'),
                                      ('TB', 'Kamu adalah garam dunia.', '#langTb')]:
            switch.get_by_text(label, exact=True).click()
            expect(page.get_by_text(text)).to_be_visible()
            expect(page.locator(pressed)).to_have_attribute('aria-pressed', 'true')
            state = switch.evaluate('''el => {
              const thumb = el.querySelector('.read__lang-thumb');
              const animation = thumb.getAnimations().find(a => a.transitionProperty === 'transform');
              if (animation) { animation.pause(); animation.currentTime = animation.effect.getTiming().duration / 2; }
              return { animation: !!animation,
                       middle: thumb.getBoundingClientRect().left,
                       start: el.querySelector('#langTb').getBoundingClientRect().left,
                       end: el.querySelector('#langSim').getBoundingClientRect().left };
            }''')
            self.assertTrue(state['animation'], state)
            self.assertGreater(state['middle'], state['start'] + 3, state)
            self.assertLess(state['middle'], state['end'] - 3, state)
            self.assertEqual(switch.bounding_box(), geometry)
            self.assertEqual(page.locator('.read__head').bounding_box(), header)
            switch.locator('.read__lang-thumb').evaluate('el => el.getAnimations().forEach(a => a.finish())')
            end = switch.locator('.read__lang-thumb').bounding_box()
            target = page.locator(pressed).bounding_box()
            self.assertAlmostEqual(end['x'], target['x'], delta=1)
            self.assertAlmostEqual(end['width'], target['width'], delta=1)
        switch.locator('.read__lang-thumb').evaluate('el => el.style.transitionDuration = ""')
        page.close()

    def test_bible_language_highlight_static_and_reduced_motion(self):
        page = self._page()
        page.goto(self.live_server_url + reverse('web-index'))
        click_section(page, 'alkitab')
        page.locator('#panelBody .book').filter(has_text='Matius').first.click()
        page.locator('#chList .ch-num').nth(19).click()  # TB-only chapter
        switch = page.locator('.read__lang')
        expect(switch.locator('.read__lang-thumb')).to_have_count(1)
        expect(page.locator('#langSim')).to_have_attribute('aria-disabled', 'true')
        before = switch.locator('.read__lang-thumb').bounding_box()
        address = page.url
        page.locator('#langSim').dispatch_event('click')  # real click is disabled by aria-disabled
        expect(page.locator('#langTb')).to_have_attribute('aria-pressed', 'true')
        self.assertEqual(switch.get_attribute('data-edition'), 'tb')
        self.assertEqual(switch.locator('.read__lang-thumb').bounding_box(), before)
        self.assertEqual(page.url, address)
        page.close()

        page = self._page()
        page.emulate_media(reduced_motion='reduce')
        page.goto(self.live_server_url + reverse('web-index'))
        click_section(page, 'alkitab')
        page.locator('#panelBody .book').filter(has_text='Matius').first.click()
        page.locator('#chList .ch-num').nth(4).click()
        switch = page.locator('.read__lang')
        expect(switch.locator('.read__lang-thumb')).to_have_count(1)
        page.locator('#langSim').click()
        expect(page.get_by_text('Garam ni dunia.')).to_be_visible()
        expect(page.locator('#langSim')).to_have_attribute('aria-pressed', 'true')
        self.assertAlmostEqual(switch.locator('.read__lang-thumb').bounding_box()['x'],
                               page.locator('#langSim').bounding_box()['x'], delta=1)
        self.assertEqual(switch.locator('.read__lang-thumb').evaluate('el => el.getAnimations().length'), 0)
        self.assertEqual(switch.locator('.read__lang-thumb')
                         .evaluate('el => getComputedStyle(el).transitionDuration'), '0s')
        page.close()

    def test_the_translation_switch_fills_the_hovered_option(self):
        """The reading header's TB/SIM switch answers the pointer like the screen-mode one
        (spec 083)."""
        page = self._page()
        page.add_init_script("localStorage.setItem('gkps-theme', 'light')")
        page.goto(self.live_server_url + reverse('web-bible-chapter', args=[self.mat.pk, 5]))
        switch = page.locator('.read__lang')
        expect(switch.locator('.read__lang-thumb')).to_have_count(1)
        unselected = switch.locator('a[aria-pressed="false"]')
        selected = switch.locator('a[aria-pressed="true"]')

        resting = unselected.evaluate('el => getComputedStyle(el).backgroundColor')
        unselected.hover()
        # the fill fades in over --ease; poll for the settled colour instead
        # of sleeping a fixed slice of the transition
        page.wait_for_function(
            "() => getComputedStyle(document.querySelector("
            "'.read__lang a[aria-pressed=\"false\"]')).backgroundColor"
            " === 'rgba(31, 31, 29, 0.08)'")
        hovered = unselected.evaluate('el => getComputedStyle(el).backgroundColor')

        self.assertNotEqual(hovered, resting, 'the unselected option took no fill on hover')
        self.assertEqual(hovered, 'rgba(31, 31, 29, 0.08)')     # --icon-hover-bg, light theme

        selected.hover()
        page.wait_for_function(
            "() => getComputedStyle(document.querySelector("
            "'.read__lang a[aria-pressed=\"false\"]')).backgroundColor"
            " === 'rgba(0, 0, 0, 0)'")
        self.assertEqual(selected.evaluate('el => getComputedStyle(el).backgroundColor'),
                         'rgba(0, 0, 0, 0)', 'the selected option filled over its thumb')

    def test_bible_language_highlight_starts_in_place_without_travel(self):
        page = self._page()
        page.goto(self.live_server_url
                  + reverse('web-bible-chapter', args=[self.mat.pk, 5]) + '?ed=sim')
        expect(page.get_by_text('Garam ni dunia.')).to_be_visible()
        self.assertEqual(page.url, self.live_server_url
                         + reverse('web-bible-chapter', args=[self.mat.pk, 5]) + '?ed=sim')
        switch = page.locator('.read__lang')
        expect(switch.locator('.read__lang-thumb')).to_have_count(1)
        expect(page.locator('#langSim')).to_have_attribute('aria-pressed', 'true')
        self.assertEqual(switch.get_attribute('data-edition'), 'sim')
        thumb = switch.locator('.read__lang-thumb')
        self.assertAlmostEqual(thumb.bounding_box()['x'],
                               page.locator('#langSim').bounding_box()['x'], delta=1)
        self.assertEqual(thumb.evaluate('el => el.getAnimations().length'), 0)
        # the highlight must not carry the old state or slide in.
        page.locator('#langTb').click()
        page.locator('.read__lang-thumb').evaluate(
            'el => Promise.all(el.getAnimations().map(animation => animation.finished))')
        page.locator('#chList .ch-num').nth(19).click()  # chapter 20, TB only
        expect(page.get_by_text('Janganlah kamu kuatir')).to_be_visible()
        switch = page.locator('.read__lang')
        expect(page.locator('#langTb')).to_have_attribute('aria-pressed', 'true')
        expect(page.locator('#langSim')).to_have_attribute('aria-disabled', 'true')
        self.assertEqual(switch.get_attribute('data-edition'), 'tb')
        thumb = switch.locator('.read__lang-thumb')
        self.assertAlmostEqual(thumb.bounding_box()['x'],
                               page.locator('#langTb').bounding_box()['x'], delta=1)
        self.assertEqual(thumb.evaluate('el => el.getAnimations().length'), 0)
        page.close()

    def test_bible_language_links_keep_keyboard_and_no_js_navigation(self):
        page = self._page()
        page.goto(self.live_server_url + reverse('web-index'))
        click_section(page, 'alkitab')
        page.locator('#panelBody .book').filter(has_text='Matius').first.click()
        page.locator('#chList .ch-num').nth(4).click()
        sim = page.locator('#langSim')
        sim.focus()
        sim.press('Enter')
        expect(sim).to_have_attribute('aria-pressed', 'true')
        self.assertEqual(page.evaluate('document.activeElement.id'), 'langSim')
        expect(page.get_by_text('Garam ni dunia.')).to_be_visible()
        page.locator('#langTb').press('Enter')
        expect(page.locator('#langTb')).to_have_attribute('aria-pressed', 'true')
        self.assertEqual(page.evaluate('document.activeElement.id'), 'langTb')
        page.close()

        context = self.browser.new_context(java_script_enabled=False, viewport={'width': 1280, 'height': 900})
        page = context.new_page()
        chapter_url = self.live_server_url + reverse('web-bible-chapter', args=[self.mat.pk, 5])
        page.goto(chapter_url + '?ed=sim')
        expect(page.get_by_text('Garam ni dunia.')).to_be_visible()
        self.assertNotIn('is-enhanced', page.locator('.read__lang').get_attribute('class') or '')
        page.locator('#langTb').click()
        expect(page.get_by_text('Kamu adalah garam dunia.')).to_be_visible()
        self.assertIn('ed=tb', page.url)
        context.close()

    def test_populated_reading_headers_keep_their_space(self):
        page = self._page()
        page.goto(self.live_server_url + reverse('web-index'))
        self._search(page, 'waktu pagi')
        page.locator('.result-group[data-kind="songs"] .result-row').first.click()
        expect(page.get_by_text('Di waktu pagi aku bersyukur')).to_be_visible()
        expect(page.locator('#readEyebrow')).to_be_visible()
        self.assertEqual(page.locator('#readEyebrow').evaluate(
            "el => getComputedStyle(el).marginBottom"), '10px')
        self.assertGreaterEqual(page.locator('.read__head-top').bounding_box()['height'], 34)

        click_section(page, 'tatib')
        page.locator('#panelBody').get_by_text('Ibadah Minggu III').first.click()
        expect(page.locator('#readEyebrow')).to_have_text('23 Agustus 2026')
        expect(page.locator('.read__project-btn[data-project-open]')).to_be_visible()
        self.assertGreaterEqual(page.locator('.read__head-top').bounding_box()['height'], 34)

    def test_tatib_date_and_project_button_are_vertically_centered(self):
        for width in (1440, 390):
            with self.subTest(width=width):
                page = self._page(width=width)
                page.goto(self.live_server_url + reverse('web-index'))
                click_section(page, 'tatib')
                page.locator('#panelBody').get_by_text('Ibadah Minggu III').first.click()
                expect(page.locator('#readEyebrow')).to_have_text('23 Agustus 2026')
                if width > 720:
                    expect(page.locator('.read__project-btn[data-project-open]')).to_be_visible()
                self.assertEqual(page.locator('#readEyebrow').evaluate(
                    "el => getComputedStyle(el).marginBottom"), '0px')

                geometry = page.evaluate('''() => {
                  const box = selector => document.querySelector(selector).getBoundingClientRect();
                  const date = box('#readEyebrow');
                  const button = box('.read__project-btn[data-project-open]');
                  const row = box('.read__head-top');
                  const title = box('.read__title');
                  return {
                    centerDelta: (date.top + date.height / 2) - (button.top + button.height / 2),
                    dateRight: date.right,
                    buttonLeft: button.left,
                    rowBottom: row.bottom,
                    titleTop: title.top
                  };
                }''')
                if width > 720:
                    self.assertLessEqual(abs(geometry['centerDelta']), 1, geometry)
                    self.assertLessEqual(geometry['dateRight'], geometry['buttonLeft'], geometry)
                    self.assertGreaterEqual(geometry['titleTop'], geometry['rowBottom'],
                                            geometry)
                else:
                    # Spec 296 R88: the toolbar carries the service name and its long
                    # date; the stage head draws no identity and a dated service draws
                    # no Media files button at this width.
                    self.assertEqual(geometry['titleTop'], 0, geometry)
                    identity = page.evaluate("""() => {
                      const drawn = (selector) => {
                        const el = document.querySelector(selector);
                        return el ? el.getClientRects().length : 0;
                      };
                      return {
                        shown: !document.getElementById('topbarId').hidden,
                        name: document.getElementById('topbarName').textContent.trim(),
                        sub: document.getElementById('topbarSub').textContent.trim(),
                        title: drawn('.read__title'),
                        head: drawn('#readEyebrow'),
                        media: drawn('.read__project-btn[data-project-open]'),
                      };
                    }""")
                    self.assertTrue(identity['shown'], identity)
                    self.assertEqual(identity['name'], 'Ibadah Minggu III', identity)
                    self.assertEqual(identity['sub'], '23 Agustus 2026', identity)
                    self.assertEqual(identity['title'], 0, identity)
                    self.assertEqual(identity['head'], 0, identity)
                    self.assertEqual(identity['media'], 0, identity)
                page.close()

    def _eyebrow_style(self, page):
        """The header element's computed look, so two pages can be compared as rendered."""
        return page.locator('#readEyebrow').evaluate('''el => {
          const cs = getComputedStyle(el);
          return {text: el.textContent.trim(), size: cs.fontSize, tracking: cs.letterSpacing,
                  leading: cs.lineHeight, weight: cs.fontWeight, colour: cs.color,
                  opacity: cs.opacity};
        }''')

    def test_tatib_date_header_matches_songbook_header(self):
        """The service date and the songbook header are the same element and must read the same."""
        page = self._page()
        page.add_init_script("localStorage.setItem('gkps-theme', 'light')")
        page.goto(self.live_server_url + reverse('web-index'))
        self._search(page, 'waktu pagi')
        page.locator('.result-group[data-kind="songs"] .result-row').first.click()
        expect(page.locator('#readEyebrow')).to_be_visible()
        songbook = self._eyebrow_style(page)
        # The song header's own reference, which spec 126 shortened to the songbook's
        # short name; this pins the element under measurement, not the citation's wording.
        self.assertEqual(songbook['text'], 'NKB 12')

        click_section(page, 'tatib')
        page.locator('#panelBody').get_by_text('Ibadah Minggu III').first.click()
        expect(page.locator('#readEyebrow')).to_have_text('23 Agustus 2026')
        service_date = self._eyebrow_style(page)
        page.close()

        for key in EYEBROW_STYLE_KEYS:
            self.assertEqual(service_date[key], songbook[key],
                             '%s differs: date %s vs songbook %s' % (key, service_date, songbook))
        self.assertEqual(service_date['size'], '16.5px', service_date)
        self.assertEqual(service_date['weight'], '600', service_date)
        self.assertEqual(service_date['colour'], 'rgb(31, 31, 29)', service_date)
        self.assertEqual(service_date['opacity'], '0.78', service_date)
        self.assertAlmostEqual(float(service_date['tracking'].replace('px', '')), 16.5 * 0.12,
                               delta=0.01, msg=service_date)
        self.assertAlmostEqual(float(service_date['leading'].replace('px', '')), 16.5 * 1.65,
                               delta=0.01, msg=service_date)

    def test_tatib_date_header_reflows_at_a_narrow_stage(self):
        """A stage too narrow for the date and Project keeps the date whole and the page still."""
        for width in (1440, 1280, 390):
            with self.subTest(width=width):
                page = self._page(width=width)
                try:
                    page.goto(self.live_server_url + reverse('web-index'))
                    click_section(page, 'tatib')
                    page.locator('#panelBody').get_by_text('Ibadah Minggu III').first.click()
                    expect(page.locator('#readEyebrow')).to_have_text('23 Agustus 2026')
                    geometry = page.evaluate('''() => {
                      const eyebrow = document.querySelector('#readEyebrow');
                      const box = eyebrow.getBoundingClientRect();
                      const button = document.querySelector('.read__project-btn').getBoundingClientRect();
                      const row = document.querySelector('.read__head-top');
                      const range = document.createRange();
                      range.selectNodeContents(eyebrow);
                      return {
                        size: getComputedStyle(eyebrow).fontSize,
                        boxWidth: box.width,
                        inkWidth: range.getBoundingClientRect().width,
                        clipped: eyebrow.scrollWidth - eyebrow.clientWidth,
                        docOverflow: document.documentElement.scrollWidth - window.innerWidth,
                        rowWidth: row.getBoundingClientRect().width,
                        rowGap: parseInt(getComputedStyle(row).columnGap, 10) || 0,
                        buttonWidth: button.width,
                        buttonOnItsOwnLine: button.top >= box.bottom + 4
                      };
                    }''')
                    self.assertEqual(geometry['size'], '16.5px', geometry)
                    self.assertGreaterEqual(geometry['boxWidth'] + 1, geometry['inkWidth'], geometry)
                    self.assertLessEqual(geometry['clipped'], 0, geometry)
                    self.assertLessEqual(geometry['docOverflow'], 0, geometry)
                    # the rule: both on one row while they fit, the Project action beneath the date when not
                    cannot_fit = (geometry['boxWidth'] + geometry['rowGap']
                                  + geometry['buttonWidth'] > geometry['rowWidth'])
                    self.assertEqual(geometry['buttonOnItsOwnLine'], cannot_fit, geometry)
                finally:
                    page.close()

    def test_a_text_sidebar_row_is_three_lines_and_keeps_its_grip_centered(self):
        page = self._page()
        page.goto(self.live_server_url + reverse('web-index'))
        click_section(page, 'tatib')
        page.locator('#panelBody').get_by_text('Ibadah Minggu III').first.click()

        row = page.locator(f'#chList .songrow[data-i="e{self.preview_text_entry.pk}"]')
        label = row.locator('.songrow__t')
        expect(row).to_be_visible()
        self.assertTrue(label.inner_text().endswith('\u2026'), label.inner_text())
        self.assertEqual(label.locator('br').count(), 2)      # three lines, two breaks
        box = label.evaluate("""el => {
          const box = el.getBoundingClientRect();
          return {h: box.height, lh: parseFloat(getComputedStyle(el).lineHeight),
                  clipped: el.scrollHeight > el.clientHeight + 1};
        }""")
        self.assertLessEqual(box['h'], 3 * box['lh'] + 1, box)

        grip = row.locator('xpath=..').locator('.toc__grip')
        row.hover()
        expect(grip).to_be_visible()
        centers = row.evaluate("""row => {
          const grip = row.parentElement.querySelector('.toc__grip');
          const rowBox = row.getBoundingClientRect();
          const gripBox = grip.getBoundingClientRect();
          return {delta: (gripBox.top + gripBox.height / 2) - (rowBox.top + rowBox.height / 2)};
        }""")
        self.assertLessEqual(abs(centers['delta']), 1, f'grip is not centered: {centers}')

        blank_row = page.locator(f'#chList .songrow[data-i="e{self.blank_text_entry.pk}"]')
        blank_box = blank_row.locator('.songrow__t').evaluate(
            "el => ({h: el.getBoundingClientRect().height, "
            "lh: parseFloat(getComputedStyle(el).lineHeight)})")
        self.assertGreater(blank_box['h'], 2.5 * blank_box['lh'], blank_box)   # the blank line counts

        titled_row = page.locator(f'#chList .songrow[data-i="e{self.titled_text_entry.pk}"]')
        expect(titled_row.locator('.songrow__t')).to_have_text('Kept sidebar title')

    def test_every_row_kind_stays_within_three_lines(self):
        for width in (1440, 390):
            with self.subTest(width=width):
                page = self._page(width=width)
                page.goto(self.live_server_url + reverse('web-index'))
                click_section(page, 'tatib')
                page.locator('#panelBody').get_by_text('Ibadah Minggu III').first.click()
                page.wait_for_selector('#chList .songrow__t', state='attached')
                rows = page.evaluate("""() => [...document.querySelectorAll('#chList .songrow__t')].map(el => {
                  const cs = getComputedStyle(el);
                  return {text: el.textContent.slice(0, 40),
                          lines: el.getBoundingClientRect().height / parseFloat(cs.lineHeight),
                          overflow: el.scrollWidth - el.clientWidth};
                })""")
                self.assertTrue(rows, 'no contents rows rendered')
                for row in rows:
                    self.assertLessEqual(row['lines'], 3.05, row)

    def test_no_row_label_overflows_the_panel(self):
        for width in (1440, 390):
            with self.subTest(width=width):
                page = self._page(width=width)
                page.goto(self.live_server_url + reverse('web-index'))
                click_section(page, 'tatib')
                page.locator('#panelBody').get_by_text('Ibadah Minggu III').first.click()
                page.wait_for_selector('#chList .songrow__t', state='attached')
                overflowing = page.evaluate("""() => [...document.querySelectorAll('#chList .songrow__t')]
                  .filter(el => el.scrollWidth > el.clientWidth + 1)
                  .map(el => el.textContent.slice(0, 40))""")
                self.assertEqual(overflowing, [], overflowing)

    def test_sidebar_click_never_scrolls_the_list(self):
        page = self._page()
        page.goto(self.live_server_url + reverse('web-bible-chapter', args=[self.mat.id, 5]))
        expect(page.locator('html')).to_have_attribute('data-ch', 'open')
        body = "document.getElementById('chBody')"

        page.evaluate(body + '.scrollTop = 0')
        page.evaluate("document.querySelectorAll('#chList .ch-num')[4].click()")
        page.wait_for_timeout(300)
        self.assertEqual(page.evaluate(body + '.scrollTop'), 0)   # visible row: no move

        # a row clipped at the top edge is nudged just enough to be fully visible
        page.evaluate(
            "(() => { const b = document.getElementById('chBody');"
            " const t = document.querySelector('#chList .ch-num:not(.no-data)');"
            " b.scrollTop += t.getBoundingClientRect().top - b.getBoundingClientRect().top + 30; })()")
        before = page.evaluate(body + '.scrollTop')
        self.assertGreater(before, 0, 'fixture list did not scroll')
        page.evaluate("document.querySelector('#chList .ch-num:not(.no-data)').click()")
        page.wait_for_timeout(300)
        after = page.evaluate(body + '.scrollTop')
        self.assertLessEqual(after, before)
        self.assertLess(before - after, 45)      # nudged, never centred

    def test_clear_controls_in_search_and_filter_fields(self):
        page = self._page()
        page.goto(self.live_server_url + reverse('web-book', args=[self.harian.id]))
        clear = page.locator('.ch__search .field-clear')
        expect(clear).to_be_hidden()                              # nothing typed yet
        expect(clear).to_have_attribute('aria-label', 'Clear songs')
        total = page.locator('#chList .songrow').count()
        page.fill('#songFilter', 'Lagu 1')
        expect(clear).to_be_visible()
        filtered = page.evaluate(
            "Array.from(document.querySelectorAll('#chList .songrow'))"
            ".filter(r => !r.closest('.is-hidden')).length")
        self.assertLess(filtered, total, 'the filter did not filter')
        clear.click()
        expect(page.locator('#songFilter')).to_have_value('')
        expect(clear).to_be_hidden()
        self.assertEqual(page.evaluate(
            "Array.from(document.querySelectorAll('#chList .songrow'))"
            ".filter(r => !r.closest('.is-hidden')).length"), total)
        self.assertTrue(page.evaluate(
            "document.activeElement === document.getElementById('songFilter')"),
            'focus did not return to the field')

        # the panel filter names what it clears
        page.goto(self.live_server_url + reverse('web-tatib'))
        panel_clear = page.locator('.panel__filter .field-clear')
        expect(panel_clear).to_be_hidden()
        expect(panel_clear).to_have_attribute('aria-label', 'Clear Tata Ibadah')
        page.fill('#bookFilter', 'Ibadah')
        expect(panel_clear).to_be_visible()
        panel_clear.focus()
        page.keyboard.press('Enter')
        expect(page.locator('#bookFilter')).to_have_value('')
        expect(panel_clear).to_be_hidden()
        self.assertTrue(page.evaluate(
            "document.activeElement === document.getElementById('bookFilter')"))

        # the search field
        page.goto(self.live_server_url + reverse('web-index'))
        search_clear = page.locator('.search-home .field-clear')
        expect(search_clear).to_be_hidden()
        expect(search_clear).to_have_attribute('aria-label', 'Clear search')
        self._search(page, 'waktu pagi')
        page.wait_for_selector('#searchStatus')
        expect(search_clear).to_be_visible()
        search_clear.click()
        expect(page.locator('#searchQuery')).to_have_value('')
        expect(search_clear).to_be_hidden()
        expect(page.get_by_text('Di Waktu Pagi', exact=True)).to_be_visible()   # results stay

    def test_sidebar_empty_states_are_centred_and_typed(self):
        """Spec 129: a list with no rows invites the first one, a filter that matched
        nothing points at a search; both sit on the centre of their pane under a glyph.
        """
        blank = self.blank_service
        page = self._page()
        page.goto(self.live_server_url + reverse('web-tatib-service', args=[blank.pk]))

        empty = page.locator('#chEmpty')
        expect(empty).to_be_visible()
        expect(empty).to_have_attribute('data-state', 'empty')
        expect(empty.locator('.listempty__title')).to_have_text('No sections yet.')
        expect(empty.locator('.listempty__hint')).to_have_text(
            'Add the first item to start preparing the service.')
        expect(empty.locator('.listempty__icon[data-when="empty"]')).to_be_visible()
        expect(empty.locator('.listempty__icon[data-when="filter"]')).to_be_hidden()
        self._assert_ink_centred(page, '#chEmpty', '#chBody')

        # the same list holding sections, filtered to nothing
        page.goto(self.live_server_url + reverse('web-tatib-service', args=[self.big.pk]))
        page.fill('#songFilter', 'zzz')
        expect(empty).to_be_visible()
        expect(empty).to_have_attribute('data-state', 'filter')
        expect(empty.locator('.listempty__title')).to_have_text('No matching sections.')
        expect(empty.locator('.listempty__icon[data-when="filter"]')).to_be_visible()
        expect(empty.locator('.listempty__icon[data-when="empty"]')).to_be_hidden()
        self._assert_ink_centred(page, '#chEmpty', '#chBody')

        page.fill('#songFilter', '')
        expect(empty).to_be_hidden()

        # the first column says the same two things about its own list
        page.goto(self.live_server_url + reverse('web-bible'))
        panel = page.locator('#panelEmpty')
        page.fill('#bookFilter', 'zzz')
        expect(panel).to_have_attribute('data-state', 'filter')
        expect(panel.locator('.listempty__title')).to_have_text('No matching books.')
        expect(panel.locator('.listempty__hint')).to_have_text('Try a different search.')
        self._assert_ink_centred(page, '#panelEmpty', '.panel__scrollwrap')

    def _assert_ink_centred(self, page, block, pane):
        def offsets(selector_block, selector_pane):
            return page.evaluate(
                """([blockSelector, paneSelector]) => {
                    const block = document.querySelector(blockSelector);
                    const pane = document.querySelector(paneSelector).getBoundingClientRect();
                    const boxes = Array.from(block.children)
                      .map((node) => node.getBoundingClientRect())
                      .filter((box) => box.height > 0 && box.width > 0);
                    const top = Math.min(...boxes.map((box) => box.top));
                    const bottom = Math.max(...boxes.map((box) => box.bottom));
                    const left = Math.min(...boxes.map((box) => box.left));
                    const right = Math.max(...boxes.map((box) => box.right));
                    return [((top + bottom) / 2) - ((pane.top + pane.bottom) / 2),
                            ((left + right) / 2) - ((pane.left + pane.right) / 2)];
                }""", [selector_block, selector_pane])
        vertical, horizontal = offsets(block, pane)
        self.assertLessEqual(abs(vertical), 1.5, f'{block} is {vertical:.1f}px off centre')
        self.assertLessEqual(abs(horizontal), 1.5, f'{block} is {horizontal:.1f}px off centre')

    def test_tatib_mode_switch_keeps_open_service_and_reveals_its_row(self):
        page = self._page()
        page.goto(self.live_server_url + reverse('web-tatib-service', args=[self.big.pk]))
        original_stage = page.locator('#read').inner_text()
        page.fill('#songFilter', 'Bagian')
        page.evaluate("document.getElementById('chBody').scrollTop = 120")
        second_scroll = page.evaluate("document.getElementById('chBody').scrollTop")
        self.assertGreater(second_scroll, 0)
        page.fill('#bookFilter', 'no matching service')

        page.locator('#tatibMode').click()
        expect(page.locator('#tatibMode')).to_have_attribute('aria-pressed', 'true')
        expect(page.locator('html')).to_have_attribute('data-ch', 'open')
        expect(page.locator('#songFilter')).to_have_value('Bagian')
        self.assertEqual(page.locator('#read').inner_text(), original_stage)
        self.assertAlmostEqual(page.evaluate("document.getElementById('chBody').scrollTop"),
                               second_scroll, delta=2)
        # template mode does not hold this dated order: it is not listed, nothing is selected,
        # and no row is invented for it (spec 082)
        expect(page.locator('#panelBody .book[aria-current="true"]')).to_have_count(0)
        expect(page.locator('#panelBody')).not_to_contain_text('Currently open')

        # back in its own mode its own row is selected again, filtered back into view
        page.locator('#tatibMode').click()
        expect(page.locator('#tatibMode')).to_have_attribute('aria-pressed', 'false')
        expect(page.locator('#bookFilter')).to_have_value('')
        expect(page.locator('#songFilter')).to_have_value('Bagian')
        selected = page.locator('#panelBody .book[aria-current="true"]')
        expect(selected).to_have_count(1)
        expect(selected).to_have_attribute('data-name', str(self.big.pk))
        page.wait_for_function("document.documentElement.dataset.scrollAnim !== 'on'")
        visible = selected.evaluate("""row => {
            const r = row.getBoundingClientRect();
            const b = document.getElementById('panelBody').getBoundingClientRect();
            return r.top >= b.top + 7 && r.bottom <= b.bottom - 7;
        }""")
        self.assertTrue(visible, 'the selected row was not revealed')

        page.locator('#chCollapse').click()
        expect(page.locator('html')).to_have_attribute('data-ch', 'closed')
        page.locator('#tatibMode').click()
        expect(page.locator('html')).to_have_attribute('data-ch', 'closed')

    def test_tatib_mode_switch_keeps_template_and_no_page_state(self):
        template = self.mode_template
        page = self._page()
        page.goto(self.live_server_url + reverse('web-tatib-service', args=[template.pk]))
        # The mode toggle lives in the second-level list, which a phone does not
        # open for Tata Ibadah (spec 138, FR-018); the overlay width still has it.
        page.set_viewport_size({'width': 1024, 'height': 844})
        page.emulate_media(reduced_motion='reduce')
        # The first pane sits behind the open second pane at this width; its
        # state must still survive the mode action when that level is surfaced.
        page.locator('#tatibMode').evaluate('el => el.click()')
        # this template is not in the dated list: nothing is selected, and no row is invented
        expect(page.locator('#panelBody .book[aria-current="true"]')).to_have_count(0)
        expect(page.locator('#panelBody')).not_to_contain_text('Currently open')
        # the list you opened is still the drawer on screen (a phone offers one level)
        expect(page.locator('html')).to_have_attribute('data-nav', 'open')

        page.goto(self.live_server_url + reverse('web-tatib'))
        page.locator('#tatibMode').click()
        expect(page.locator('#panelBody .book[aria-current="true"]')).to_have_count(0)
        expect(page.locator('html')).to_have_attribute('data-ch', 'closed')

    def test_clear_controls_have_matching_hit_areas_and_centered_icons(self):
        page = self._page()
        for url, field, wrapper in (
            (reverse('web-book', args=[self.harian.id]), '#songFilter', '.ch__search .filter-box'),
            (reverse('web-tatib'), '#bookFilter', '.panel__filter .filter-box'),
            (reverse('web-index'), '#searchQuery', '.search-home__form'),
        ):
            page.goto(self.live_server_url + url)
            page.fill(field, 'test')
            geometry = page.locator(wrapper).evaluate("""box => {
                const button = box.querySelector('.field-clear');
                const input = box.querySelector('input');
                const svg = button.querySelector('svg');
                const b = button.getBoundingClientRect();
                const i = input.getBoundingClientRect();
                const s = svg.getBoundingClientRect();
                const w = box.getBoundingClientRect();
                return {
                    button: [b.width, b.height], icon: [s.width, s.height],
                    centered: [Math.abs((b.left + b.right - s.left - s.right) / 2),
                               Math.abs((b.top + b.bottom - s.top - s.bottom) / 2)],
                    right: w.right - b.right,
                    clearance: b.left - (i.right - parseFloat(getComputedStyle(input).paddingRight)),
                };
            }""")
            self.assertEqual(geometry['button'], [26, 26], field)
            self.assertEqual(geometry['icon'], [14, 14], field)
            self.assertLessEqual(max(geometry['centered']), 1, field)
            self.assertAlmostEqual(geometry['right'], 58 if field == '#searchQuery' else 8,
                                   delta=1, msg=field)
            self.assertGreaterEqual(geometry['clearance'], 4, field)
            button = page.locator(wrapper + ' .field-clear')
            button.hover()
            page.wait_for_function(
                "sel => getComputedStyle(document.querySelector(sel)).backgroundColor"
                " !== 'rgba(0, 0, 0, 0)'", arg=wrapper + ' .field-clear')
            self.assertNotEqual(button.evaluate(
                "el => getComputedStyle(el).backgroundColor"), 'rgba(0, 0, 0, 0)')
            page.locator(field).focus()
            page.keyboard.press('Tab')
            self.assertEqual(button.evaluate(
                "el => getComputedStyle(el).outlineStyle"), 'solid')
            page.set_viewport_size({'width': 390, 'height': 844})
            page.evaluate("document.documentElement.dataset.theme = 'dark'")
            self.assertEqual(button.evaluate(
                "el => [el.getBoundingClientRect().width, el.getBoundingClientRect().height]"),
                [26, 26])
            page.set_viewport_size({'width': 1280, 'height': 900})

    def test_sidebar_filters_reset_only_on_main_menu_switch(self):
        page = self._page()
        page.goto(self.live_server_url + reverse('web-book', args=[self.harian.id]))
        page.fill('#bookFilter', 'not a songbook')
        page.fill('#songFilter', 'Lagu 1')
        expect(page.locator('.panel__filter .field-clear')).to_be_visible()
        expect(page.locator('.ch__search .field-clear')).to_be_visible()

        # Closing and reopening the active menu keeps both filters.
        click_section(page, 'kidung')
        click_section(page, 'kidung')
        expect(page.locator('#bookFilter')).to_have_value('not a songbook')
        expect(page.locator('#songFilter')).to_have_value('Lagu 1')

        click_section(page, 'tatib')
        expect(page.locator('html')).to_have_attribute('data-section', 'tatib')
        expect(page.locator('#bookFilter')).to_have_value('')
        expect(page.locator('#songFilter')).to_have_value('')
        expect(page.locator('.panel__filter .field-clear')).to_be_hidden()
        expect(page.locator('.ch__search .field-clear')).to_be_hidden()
        self.assertGreater(page.locator('#panelBody .book:not(.is-hidden)').count(), 0)

        click_section(page, 'kidung')
        expect(page.locator('html')).to_have_attribute('data-section', 'kidung')
        self.assertGreater(page.locator('#panelBody .book:not(.is-hidden)').count(), 0)
        expect(page.locator('#bookFilter')).to_have_value('')

        page.set_viewport_size({'width': 390, 'height': 844})
        page.fill('#bookFilter', 'songbook')
        click_section(page, 'alkitab')
        expect(page.locator('html')).to_have_attribute('data-section', 'alkitab')
        expect(page.locator('#bookFilter')).to_have_value('')

    def test_search_menu_resets_sidebar_filters_without_erasing_query(self):
        page = self._page()
        page.goto(self.live_server_url + reverse('web-index'))
        self._search(page, 'kasih')
        page.wait_for_selector('#searchStatus')
        click_section(page, 'tatib')
        page.fill('#bookFilter', 'Ibadah')
        page.locator('#railSearch').click()
        expect(page.get_by_text('Results for').first).to_be_visible()
        expect(page.locator('#bookFilter')).to_have_value('')
        expect(page.locator('.panel__filter .field-clear')).to_be_hidden()
        expect(page.locator('#searchQuery')).to_have_value('kasih')

    def test_hymn_song_order_is_visible_after_browsing_from_home(self):
        page = self._page()
        page.goto(self.live_server_url + reverse('web-index'))
        click_section(page, 'kidung')
        page.locator('#panelBody .book').filter(has_text=self.book.name).first.click()

        rows = page.locator('#chList .songrow')
        expect(rows).to_have_count(6)
        self.assertEqual(
            rows.evaluate_all("els => els.map(el => el.dataset.num || "
                              "el.querySelector('.songrow__t').textContent.trim())"),
            ['NKB 2', 'NKB 10', 'NKB 12', 'NKB 12A', 'NKB 12B', 'Legacy'],
        )
        expect(page.locator('#songSort')).to_be_hidden()

    def test_song_sort_toggles_between_last_modified_and_alphabetical(self):
        page = self._page()
        page.goto(self.live_server_url + reverse('web-book', args=[self.harian.id]))
        sort = page.locator('#songSort')
        expect(sort).to_be_visible()
        rows = page.locator('#chList .songrow')
        expect(sort).to_have_attribute('data-order', 'm')
        expect(rows.first).to_contain_text('Zebra')      # last modified: Zebra is newest
        sort.click()
        expect(sort).to_have_attribute('data-order', 'title')
        expect(rows.first).to_contain_text('Alpha')      # alphabetical
        sort.click()
        expect(sort).to_have_attribute('data-order', 'm')
        expect(rows.first).to_contain_text('Zebra')      # and back again

    # --- sidebar reveals (owner review round 2) ---

    def _settle_reveal(self, page):
        """Wait for the reveal to start and its travel (plus the settle pass) to end."""
        try:
            page.wait_for_function(
                "document.documentElement.dataset.scrollAnim === 'on'", timeout=2500)
        except Exception:
            pass
        page.wait_for_function(
            "document.documentElement.dataset.scrollAnim !== 'on'", timeout=8000)

    def _at_edge(self, page, body_sel):
        return page.evaluate(
            """(sel) => {
              const b = document.querySelector(sel);
              return b.scrollTop <= 2 || b.scrollTop >= b.scrollHeight - b.clientHeight - 2;
            }""", body_sel)

    def _row_state(self, page, body_sel, row_sel, match=None):
        """Centre offset (px), visibility and flash state of a list row."""
        return page.evaluate(
            """([bodySel, rowSel, match]) => {
              const body = document.querySelector(bodySel);
              const b = body.getBoundingClientRect();
              const rows = Array.from(document.querySelectorAll(rowSel));
              const row = match
                ? rows.find(r => r.dataset.i === match || r.dataset.name === match)
                : rows.find(r => r.getAttribute('aria-current') === 'true');
              if (!row) return null;
              const rr = row.getBoundingClientRect();
              return {delta: Math.round((rr.top + rr.height / 2) - (b.top + b.height / 2)),
                      visible: rr.top >= b.top - 1 && rr.bottom <= b.bottom + 1,
                      flashed: row.classList.contains('target-flash')}
            }""", [body_sel, row_sel, match])

    def test_song_result_centres_the_sidebar_row(self):
        page = self._page()
        page.goto(self.live_server_url + reverse('web-index'))
        self._search(page, 'Lagu 17')
        row = page.locator('.result-group[data-kind="songs"] .result-row').first
        expect(row).to_contain_text('Lagu 17')
        row.click()
        expect(page.locator('html')).to_have_attribute('data-read', 'on')
        self._settle_reveal(page)
        state = self._row_state(page, '#chBody', '#chList .songrow')
        self.assertIsNotNone(state, 'no current song row')
        self.assertTrue(state['visible'], f'row not visible: {state}')
        if not self._at_edge(page, '#chBody'):
            self.assertLessEqual(abs(state['delta']), 30, f'row not centred: {state}')

    def test_tata_ibadah_service_result_centres_the_service_row(self):
        page = self._page()
        page.goto(self.live_server_url + reverse('web-index'))
        self._search(page, 'Ibadah 07')
        page.locator('.result-group[data-kind="tatib"] .result-row').first.click()
        expect(page.locator('html')).to_have_attribute('data-read', 'on')
        self._settle_reveal(page)
        state = self._row_state(page, '#panelBody', '#panelBody .book')
        self.assertIsNotNone(state, 'no current service row')
        self.assertTrue(state['visible'], f'service row not visible: {state}')
        if not self._at_edge(page, '#panelBody'):
            self.assertLessEqual(abs(state['delta']), 40, f'service row not centred: {state}')

    def test_tata_ibadah_item_result_centres_contents_row_and_flashes_stage_entry(self):
        page = self._page()
        page.goto(self.live_server_url + reverse('web-index'))
        self._search(page, 'Bagian 25')
        page.wait_for_function(
            "document.getElementById('searchStatus') && "
            "document.getElementById('searchStatus').textContent.includes('Bagian 25')")
        rows = page.locator('.result-group[data-kind="tatib"] .result-row')
        expect(rows.first).to_be_visible()
        target, anchor = None, None
        for index in range(rows.count()):
            href = rows.nth(index).get_attribute('href') or ''
            if '#ti-' in href:
                target, anchor = rows.nth(index), href.split('#ti-')[-1]
                break
        self.assertIsNotNone(target, 'no item-level Tata Ibadah result')
        target.click()
        expect(page.locator('html')).to_have_attribute('data-read', 'on')
        self._wait_for_stage_flash(page, anchor)
        self._settle_reveal(page)
        state = self._row_state(page, '#chBody', '#chList .songrow', anchor)
        self.assertIsNotNone(state, f'contents row {anchor} not found')
        self.assertFalse(state['flashed'],
                         'the contents quicklink flashed: spec 320 flashes the stage entry only')
        self.assertTrue(state['visible'], f'contents row not visible: {state}')
        if not self._at_edge(page, '#chBody'):
            self.assertLessEqual(abs(state['delta']), 30, f'contents row not centred: {state}')
        service = self._row_state(page, '#panelBody', '#panelBody .book')
        self.assertTrue(service['visible'], 'the service row was not revealed')

    def test_tata_ibadah_item_result_in_place_flashes_stage_entry(self):
        # Spec 320 (FR-006): an in-place arrival at an item anchor cues only the
        # stage entry; the contents row is centred and never flashes.
        page = self._page()
        page.goto(self.live_server_url + reverse('web-tatib-service',
                                                  args=[self.service.pk]))
        page.wait_for_function(
            "document.querySelector('#readName')?.textContent.trim()"
            + " === 'Ibadah Minggu III'", timeout=10000)
        anchor = 'e%d' % self.flash_first.pk
        url = (self.live_server_url
               + reverse('web-tatib-service', args=[self.service.pk])
               + '#ti-' + anchor)
        page.evaluate("(u) => { window.gkpsNavigate(u, {kind: 'service'}); }", url)
        self._wait_for_stage_flash(page, anchor)
        self._settle_reveal(page)
        state = self._row_state(page, '#chBody', '#chList .songrow', anchor)
        self.assertIsNotNone(state, f'contents row {anchor} not found')
        self.assertFalse(state['flashed'],
                         'the contents quicklink flashed on an in-place arrival')
        self.assertTrue(state['visible'], f'contents row not visible: {state}')

    def test_tatib_quicklink_flash_uses_shared_soft_cue(self):
        page = self._page()
        page.goto(self.live_server_url + reverse('web-tatib-service',
                                                  args=[self.service.pk]))
        page.wait_for_function(
            "document.querySelector('#readName')?.textContent.trim()"
            + " === 'Ibadah Minggu III'", timeout=10000)
        anchor = 'e%d' % self.flash_first.pk
        page.locator('#chList .songrow[data-i="%s"]' % anchor).click()
        self._wait_for_stage_flash(page, anchor)
        style = page.evaluate(
            "sel => { const s = getComputedStyle(document.querySelector(sel));"
            "return {name: s.animationName, duration: s.animationDuration,"
            " timing: s.animationTimingFunction, fill: s.animationFillMode}; }",
            '#ti-' + anchor)
        self.assertEqual(style['name'], 'targetFlash')
        self.assertEqual(style['duration'], '1.8s')
        # Soft cue: 1.8 s with the shared easing, no linear 2.6 s hold.
        self.assertNotEqual(style['duration'], '2.6s')
        self.assertIn('cubic-bezier', style['timing'])

    def test_new_target_during_save_flash_keeps_save_cue(self):
        # Spec 320: a target cue and a save cue use the same animation but not
        # the same class, so a new target pick during a save flash leaves the
        # save cue running; a same-URL reconcile then adds no target cue (D008).
        page = self._page()
        page.goto(self.live_server_url + reverse('web-tatib-service',
                                                  args=[self.service.pk]))
        page.wait_for_function(
            "document.querySelector('#readName')?.textContent.trim()"
            + " === 'Ibadah Minggu III'", timeout=10000)
        first_pk = str(self.flash_first.pk)
        second_anchor = 'e%d' % self.flash_second.pk
        first_entry = page.locator(
            '#readBody .tatib__item--entry[data-entry-pk="%s"]' % first_pk)
        first_entry.hover()
        page.wait_for_timeout(250)
        first_entry.locator('[data-entry-edit]').click()
        page.wait_for_selector('dialog[open]')
        page.fill('[name=text]', 'First flash body edited')
        page.click('.editor__save')
        page.wait_for_function("!document.querySelector('dialog[open]')", timeout=10000)
        page.wait_for_function(
            "document.querySelector("
            "'#readBody .tatib__item--entry.tatib__flash') !== null", timeout=10000)
        save_anim = page.evaluate(
            "sel => { const s = getComputedStyle(document.querySelector(sel));"
            "return {name: s.animationName, duration: s.animationDuration}; }",
            '#readBody .tatib__item--entry.tatib__flash')
        self.assertEqual(save_anim['name'], 'targetFlash')
        self.assertEqual(save_anim['duration'], '1.8s')
        # A new target pick starts its own cue and keeps the save cue.
        page.locator('#chList .songrow[data-i="%s"]' % second_anchor).click()
        self.assertTrue(page.locator('#ti-' + second_anchor).evaluate(
            "el => el.classList.contains('target-flash')"),
            'the new target pick did not start the target cue')
        self.assertTrue(page.locator(
            '#readBody .tatib__item--entry[data-entry-pk="%s"]' % first_pk).evaluate(
            "el => el.classList.contains('tatib__flash')"),
            'the target pick cut the save cue short')
        self._wait_for_stage_flash(page, second_anchor, active=False)
        # A1 (D008): an unrelated save on the page that still carries the
        # target URL re-renders the stage but adds no .target-flash.
        page.evaluate(
            "() => { window.gkpsNavigate(location.href,"
            " {kind: 'refresh', quiet: true, backgroundRefresh: true,"
            " skipHistory: true}); }")
        page.wait_for_timeout(800)
        self.assertEqual(page.evaluate(
            "() => document.querySelectorAll('#readBody .target-flash').length"), 0,
            'a same-URL reconcile replayed the target cue')

    def test_same_url_reconcile_does_not_replay_the_target_cue(self):
        # Spec 320 D008 (gate 2 finding A1): a target identity that is already
        # on stage does not play the cue again on a same-URL arrival or on a
        # freshness reconcile.
        page = self._page()
        page.goto(self.live_server_url + reverse('web-tatib-service',
                                                  args=[self.service.pk]))
        page.wait_for_function(
            "document.querySelector('#readName')?.textContent.trim()"
            + " === 'Ibadah Minggu III'", timeout=10000)
        anchor = 'e%d' % self.flash_first.pk
        url = (self.live_server_url
               + reverse('web-tatib-service', args=[self.service.pk])
               + '#ti-' + anchor)
        page.evaluate("(u) => { window.gkpsNavigate(u, {kind: 'service'}); }", url)
        self._wait_for_stage_flash(page, anchor)
        self._wait_for_stage_flash(page, anchor, active=False)
        # The same target arrival again: same identity, so no replay.
        page.evaluate("(u) => { window.gkpsNavigate(u, {kind: 'service'}); }", url)
        page.wait_for_timeout(600)
        self.assertFalse(page.locator('#ti-' + anchor).evaluate(
            "el => el.classList.contains('target-flash')"),
            'a same-URL arrival replayed the target cue')
        # A freshness reconcile on the target URL adds no cue either.
        page.evaluate(
            "(u) => { window.gkpsNavigate(u, {kind: 'refresh',"
            " quiet: true, backgroundRefresh: true, skipHistory: true}); }", url)
        page.wait_for_timeout(800)
        self.assertEqual(page.evaluate(
            "() => document.querySelectorAll('#readBody .target-flash').length"), 0,
            'a same-URL reconcile replayed the target cue')

    def _wait_for_stage_flash(self, page, anchor, active=True):
        # Spec 320: every target cue computes the shared 1.8 s keyframe.
        page.wait_for_function(
            "([anchor, active]) => {"
            "const row = document.getElementById('ti-' + anchor);"
            "return !!row && row.classList.contains('target-flash') === active;"
            "}", arg=[anchor, active], timeout=3500)
        if active:
            timing = page.evaluate(
                "sel => { const s = getComputedStyle(document.querySelector(sel));"
                "return {name: s.animationName, duration: s.animationDuration}; }",
                '#ti-' + anchor)
            self.assertEqual(timing['name'], 'targetFlash')
            self.assertEqual(timing['duration'], '1.8s')

    def test_tatib_quicklink_flash_repeats_after_animation_ends(self):
        page = self._page()
        page.goto(self.live_server_url + reverse('web-tatib-service', args=[self.service.pk]))
        anchor = 'e%d' % self.flash_first.pk
        row = page.locator('#chList .songrow[data-i="%s"]' % anchor)

        row.click()
        self._wait_for_stage_flash(page, anchor)
        self._wait_for_stage_flash(page, anchor, active=False)

        row.click()
        self._wait_for_stage_flash(page, anchor)

    def test_tatib_quicklink_during_flash_retargets_to_newest_pick(self):
        page = self._page()
        page.goto(self.live_server_url + reverse('web-tatib-service', args=[self.service.pk]))
        first_anchor = 'e%d' % self.flash_first.pk
        second_anchor = 'e%d' % self.flash_second.pk
        first = page.locator('#chList .songrow[data-i="%s"]' % first_anchor)
        second = page.locator('#chList .songrow[data-i="%s"]' % second_anchor)

        first.click()
        self._wait_for_stage_flash(page, first_anchor)
        first.click()
        # Spec 320 replaces the ignore rule: a pick during a flash retargets.
        second.click()
        self.assertFalse(page.locator('#ti-' + first_anchor).evaluate(
            "el => el.classList.contains('target-flash')"))
        self.assertTrue(page.locator('#ti-' + second_anchor).evaluate(
            "el => el.classList.contains('target-flash')"))
        self._wait_for_stage_flash(page, second_anchor)
        self._wait_for_stage_flash(page, second_anchor, active=False)
        self.assertFalse(page.locator('#ti-' + first_anchor).evaluate(
            "el => el.classList.contains('target-flash')"))

    def test_tatib_quicklink_flash_releases_when_stage_is_replaced(self):
        page = self._page()
        page.goto(self.live_server_url + reverse('web-tatib-service', args=[self.service.pk]))
        first_anchor = 'e%d' % self.flash_first.pk
        page.locator('#chList .songrow[data-i="%s"]' % first_anchor).click()
        self._wait_for_stage_flash(page, first_anchor)

        page.locator('#panelBody').get_by_text('Ibadah 01').click()
        expect(page.get_by_text('Isi ibadah 01')).to_be_visible()
        row = page.locator('#chList a.songrow[href^="#ti-"]').first
        anchor = row.get_attribute('href').split('#ti-')[-1]
        row.click()
        self._wait_for_stage_flash(page, anchor)

    def test_tatib_quicklink_keyboard_activation_starts_flash(self):
        page = self._page()
        page.goto(self.live_server_url + reverse('web-tatib-service', args=[self.service.pk]))
        anchor = 'e%d' % self.flash_first.pk
        row = page.locator('#chList .songrow[data-i="%s"]' % anchor)

        row.focus()
        page.keyboard.press('Enter')
        self._wait_for_stage_flash(page, anchor)

    def test_tatib_quicklink_respects_reduced_motion_without_locking(self):
        page = self._page()
        page.emulate_media(reduced_motion='reduce')
        page.goto(self.live_server_url + reverse('web-tatib-service', args=[self.service.pk]))
        anchor = 'e%d' % self.flash_first.pk
        row = page.locator('#chList .songrow[data-i="%s"]' % anchor)

        row.click()
        self.assertFalse(page.locator('#ti-' + anchor).evaluate(
            "el => el.classList.contains('target-flash')"))
        page.emulate_media(reduced_motion='no-preference')
        row.click()
        self._wait_for_stage_flash(page, anchor)

    def test_bible_entry_header_flashes_target_verses_and_clears(self):
        # Spec 320 US2/FR-004: a passage entry header opens the chapter at its
        # verse range, scrolls it into view, flashes the range once and clears.
        page = self._page()
        self._open_service_stage(page)
        page.locator(
            '#readBody .tatib__item--entry[data-entry-pk="%d"] a.entry__jump'
            % self.passage_entry.pk).click()
        page.wait_for_function(
            "document.querySelector('#readBody .v.target-flash') !== null",
            timeout=5000)
        state = page.evaluate(
            """() => {
              const rows = [...document.querySelectorAll('#readBody .v[data-search-target="true"]')];
              const s = getComputedStyle(rows[0]);
              return {count: rows.length,
                      flashed: document.querySelectorAll('#readBody .v.target-flash').length,
                      numbers: rows.map(el => el.querySelector('.v__n').textContent.trim()),
                      name: s.animationName, duration: s.animationDuration,
                      scrollY: Math.round(window.scrollY)};
            }""")
        self.assertEqual(state['count'], 2)
        self.assertEqual(state['flashed'], 2)
        self.assertEqual(state['numbers'], ['21', '22'])
        self.assertEqual(state['name'], 'targetFlash')
        self.assertEqual(state['duration'], '1.8s')
        self.assertGreater(state['scrollY'], 0)
        page.wait_for_function(
            "document.querySelectorAll('#readBody .v.target-flash').length === 0",
            timeout=4000)
        cleared = page.evaluate(
            """() => {
              const el = document.querySelector('#readBody .v[data-search-target="true"]');
              return {bg: getComputedStyle(el).backgroundColor,
                      left: document.querySelectorAll('#readBody .v.target-flash').length};
            }""")
        self.assertEqual(cleared['left'], 0)
        self.assertEqual(cleared['bg'], 'rgba(0, 0, 0, 0)')

    def test_bible_target_already_in_view_flashes_without_scroll_leap(self):
        # Spec 320 US2/AC2: a target already in view on arrival still flashes
        # once and clears, without scrolling the page.
        page = self._page()
        url = (self.live_server_url
               + reverse('web-bible-chapter', args=[self.mat.pk, 20])
               + '?v=1&to=1')
        page.goto(url)
        page.wait_for_function(
            "document.querySelector('#readBody .v.target-flash') !== null",
            timeout=5000)
        state = page.evaluate(
            """() => {
              const rows = [...document.querySelectorAll('#readBody .v[data-search-target="true"]')];
              const s = getComputedStyle(rows[0]);
              return {count: rows.length, name: s.animationName,
                      duration: s.animationDuration, scrollY: Math.round(window.scrollY)};
            }""")
        self.assertEqual(state['count'], 1)
        self.assertEqual(state['name'], 'targetFlash')
        self.assertEqual(state['duration'], '1.8s')
        self.assertLessEqual(state['scrollY'], 2)
        page.wait_for_function(
            "document.querySelectorAll('#readBody .v.target-flash').length === 0",
            timeout=4000)
        self.assertEqual(page.evaluate(
            "() => { const el = document.querySelector("
            "'#readBody .v[data-search-target=\"true\"]');"
            " return getComputedStyle(el).backgroundColor; }"),
            'rgba(0, 0, 0, 0)')

    def test_bible_search_result_target_flashes_in_place(self):
        # Spec 320 US2/AC4 + D008: a passage search result cues the target
        # verses in place; the same target arrival adds no cue; a new target does.
        page = self._page()
        page.goto(self.live_server_url + reverse('web-index'))
        self._search(page, 'Kasih dan kasih 21')
        rows = page.locator('.result-group[data-kind="bible"] .result-row')
        expect(rows.first).to_be_visible()
        hrefs = [rows.nth(i).get_attribute('href') or '' for i in range(rows.count())]
        index = next(i for i, h in enumerate(hrefs) if 'v=21' in h)
        self.assertIn('to=', hrefs[index])
        rows.nth(index).click()
        page.wait_for_function(
            "document.querySelector('#readBody .v.target-flash') !== null",
            timeout=5000)
        anim = page.evaluate(
            "() => { const s = getComputedStyle(document.querySelector("
            "'#readBody .v.target-flash'));"
            " return {name: s.animationName, duration: s.animationDuration}; }")
        self.assertEqual(anim['name'], 'targetFlash')
        self.assertEqual(anim['duration'], '1.8s')
        page.wait_for_function(
            "document.querySelectorAll('#readBody .v.target-flash').length === 0",
            timeout=4000)
        # D008 (A1): the same target arrival again adds no .target-flash.
        page.evaluate("(u) => { window.gkpsNavigate(u, {kind: 'result'}); }",
                      page.url)
        page.wait_for_timeout(600)
        self.assertEqual(page.locator('#readBody .v.target-flash').count(), 0,
                         'a same-URL arrival replayed the target cue')
        # A real arrival with a different target still flashes once.
        page.evaluate(
            "(u) => { window.gkpsNavigate(u, {kind: 'result'}); }",
            self.live_server_url + reverse('web-bible-chapter', args=[self.mat.pk, 5])
            + '?v=22&to=22')
        page.wait_for_function(
            "document.querySelectorAll('#readBody .v.target-flash').length === 1",
            timeout=5000)

    def test_bible_hidden_edition_target_does_not_flash(self):
        # Spec 320 FR-007: a target that exists only in the hidden edition
        # block flashes nothing and leaves no tint.
        page = self._page()
        url = (self.live_server_url
               + reverse('web-bible-chapter', args=[self.mat.pk, 5])
               + '?ed=sim&v=14&to=14')
        page.goto(url)
        page.wait_for_function(
            "document.querySelector('#readBody .read__ed:not([hidden]) .v') !== null",
            timeout=5000)
        page.wait_for_timeout(400)
        state = page.evaluate(
            """() => {
              const visible = document.querySelector('#readBody .read__ed:not([hidden])');
              return {text: visible ? visible.innerText : '',
                      visibleTargets: visible
                        ? visible.querySelectorAll('.v[data-search-target="true"]').length : -1,
                      flashed: document.querySelectorAll('#readBody .v.target-flash').length};
            }""")
        self.assertIn('Garam ni dunia.', state['text'])
        self.assertEqual(state['visibleTargets'], 0)
        self.assertEqual(state['flashed'], 0)

    def test_stale_target_url_opens_without_flash_or_error(self):
        # Spec 320 FR-007: an out-of-range verse target opens the chapter
        # normally with no flash and no error.
        page = self._page()
        url = (self.live_server_url
               + reverse('web-bible-chapter', args=[self.mat.pk, 5])
               + '?v=99&to=99')
        page.goto(url)
        page.wait_for_function(
            "document.querySelectorAll('#readBody .v').length > 0", timeout=5000)
        page.wait_for_timeout(400)
        state = page.evaluate(
            """() => ({
              verses: document.querySelectorAll('#readBody .v').length,
              marked: document.querySelectorAll('#readBody .v[data-search-target="true"]').length,
              flashed: document.querySelectorAll('#readBody .target-flash').length,
              text: document.getElementById('readBody')?.innerText || ''
            })""")
        self.assertEqual(state['verses'], 27)
        self.assertEqual(state['marked'], 0)
        self.assertEqual(state['flashed'], 0)
        self.assertIn('Kasih dan kasih 1', state['text'])

    def _open_service_stage(self, page):
        page.goto(self.live_server_url + reverse('web-tatib-service',
                                                  args=[self.service.pk]))
        page.wait_for_function(
            "document.querySelector('#readName')?.textContent.trim()"
            + " === 'Ibadah Minggu III'", timeout=10000)

    def _wait_for_song(self, page, song):
        page.wait_for_function(
            "(pk) => { const r = document.getElementById('read');"
            "return !!r && r.dataset.pageKind === 'song'"
            " && r.dataset.pageId === String(pk); }", arg=song.pk, timeout=10000)

    def _click_song_entry(self, page, entry):
        page.locator(
            '#readBody .tatib__item--entry[data-entry-pk="%d"] a.entry__jump'
            % entry.pk).click()

    def test_song_entry_header_flashes_named_verses_and_scrolls_first(self):
        # Spec 320 FR-005: a song entry opens at its first named verse and cues
        # every named verse together once.
        page = self._page()
        self._open_service_stage(page)
        self._click_song_entry(page, self.song_entry)
        self._wait_for_song(page, self.target_song)
        named = [self.target_verses[19].pk, self.target_verses[20].pk]
        page.wait_for_function(
            "(pks) => pks.every(pk => {"
            "const el = document.querySelector('#readBody .v[data-verse=\"' + pk + '\"]');"
            "return !!el && el.classList.contains('target-flash'); })",
            arg=named, timeout=5000)
        page.wait_for_function(
            "(pk) => { const el = document.querySelector('#readBody .v[data-verse=\"' + pk + '\"]');"
            "if (!el) return false; const top = el.getBoundingClientRect().top;"
            "return top >= -5 && top <= 160 && window.scrollY > 0; }",
            arg=self.target_verses[19].pk, timeout=3000)
        state = page.evaluate(
            """(pks) => {
              const at = pk => document.querySelector('#readBody .v[data-verse="' + pk + '"]');
              const first = at(pks[0]);
              const s = getComputedStyle(first);
              return {marked: pks.map(pk => at(pk).getAttribute('data-search-target')),
                      neighbour: at(%d).getAttribute('data-search-target'),
                      flashed: document.querySelectorAll('#readBody .v.target-flash').length,
                      name: s.animationName, duration: s.animationDuration};
            }""" % self.target_verses[18].pk, named)
        self.assertEqual(state['marked'], ['true', 'true'])
        self.assertIsNone(state['neighbour'])
        self.assertEqual(state['flashed'], 2)
        self.assertEqual(state['name'], 'targetFlash')
        self.assertEqual(state['duration'], '1.8s')

    def test_song_entry_header_without_named_verses_flashes_whole_lyric_body(self):
        # Spec 320 FR-005: a legacy song entry names no verse IDs, so the whole
        # lyric body is cued once with the shared cue.
        page = self._page()
        self._open_service_stage(page)
        self._click_song_entry(page, self.song_entry_legacy)
        self._wait_for_song(page, self.target_song)
        page.wait_for_function(
            "document.querySelectorAll('#readBody .v.target-flash').length === 40",
            timeout=5000)
        state = page.evaluate(
            """() => {
              const rows = [...document.querySelectorAll('#readBody .v')];
              const s = getComputedStyle(rows[0]);
              return {rows: rows.length,
                      marked: rows.filter(el => el.getAttribute('data-search-target') === 'true').length,
                      flashed: rows.filter(el => el.classList.contains('target-flash')).length,
                      name: s.animationName, duration: s.animationDuration};
            }""")
        self.assertEqual(state['rows'], 40)
        self.assertEqual(state['marked'], 40)
        self.assertEqual(state['flashed'], 40)
        self.assertEqual(state['name'], 'targetFlash')
        self.assertEqual(state['duration'], '1.8s')

    def test_song_entry_header_with_no_active_verses_opens_without_flash(self):
        # Spec 320 FR-007: a song with no active verses opens with no flash.
        page = self._page()
        self._open_service_stage(page)
        self._click_song_entry(page, self.song_entry_empty)
        self._wait_for_song(page, self.empty_song)
        page.wait_for_timeout(400)
        self.assertIn('?verses=all', page.url)
        self.assertEqual(page.locator('#readBody .v').count(), 0)
        self.assertEqual(page.locator('#readBody .target-flash').count(), 0)

    def test_song_search_result_opens_song_without_target_flash(self):
        # Spec 320 FR-006: a song match carries no verse target, so it opens
        # normally and no target flash runs.
        page = self._page()
        page.goto(self.live_server_url + reverse('web-index'))
        self._search(page, 'Lagu Sasaran')
        row = page.locator('.result-group[data-kind="songs"] .result-row').first
        expect(row).to_contain_text('Lagu Sasaran')
        row.click()
        self._wait_for_song(page, self.target_song)
        page.wait_for_timeout(400)
        self.assertNotIn('verses=', page.url)
        self.assertEqual(page.locator('#readBody .v.target-flash').count(), 0)
        self.assertEqual(
            page.locator('#readBody .v[data-search-target="true"]').count(), 0)

    def test_sidebar_open_centres_the_row_shown_on_stage(self):
        page = self._page()
        page.goto(self.live_server_url + reverse('web-bible-chapter', args=[self.mat.id, 20]))
        expect(page.locator('#chList .ch-num[data-n="20"]')).to_have_attribute('aria-current', 'true')
        page.locator('#chCollapse').click()
        click_section(page, 'alkitab')      # close both levels
        expect(page.locator('html')).to_have_attribute('data-nav', 'closed')
        click_section(page, 'alkitab')      # reopen -> restore + reveal
        expect(page.locator('html')).to_have_attribute('data-ch', 'open')
        self._settle_reveal(page)
        state = self._row_state(page, '#chBody', '#chList .ch-num')
        self.assertIsNotNone(state, 'no current chapter row')
        self.assertTrue(state['visible'], f'chapter row not visible: {state}')
        self.assertLessEqual(abs(state['delta']), 30, f'chapter row not centred: {state}')

    def test_reveal_travel_is_animated(self):
        page = self._page()
        page.goto(self.live_server_url + reverse('web-bible-chapter', args=[self.mat.id, 20]))
        page.locator('#chCollapse').click()
        click_section(page, 'alkitab')      # close both levels
        expect(page.locator('html')).to_have_attribute('data-nav', 'closed')
        out = page.evaluate("""() => new Promise(resolve => {
          const body = document.getElementById('chBody');
          body.scrollTop = 0;
          const seen = [];
          let flag = false;
          document.querySelector('.rail [data-panel="alkitab"]').click();
          const t0 = performance.now();
          function tick() {
            seen.push(body.scrollTop);
            if (document.documentElement.dataset.scrollAnim === 'on') flag = true;
            if (performance.now() - t0 < 1200) requestAnimationFrame(tick);
            else resolve({distinct: new Set(seen).size, flag: flag, last: seen[seen.length - 1]});
          }
          requestAnimationFrame(tick);
        })""")
        self.assertTrue(out['flag'], 'the reveal never marked itself as animating')
        self.assertGreater(out['distinct'], 4, f'the reveal jumped instead of travelling: {out}')

    def test_search_icon_never_opens_a_stale_stored_url(self):
        page = self._page()
        page.goto(self.live_server_url + reverse('web-index'))
        page.evaluate("localStorage.setItem('gkps-search', '/tatib/1/')")   # what an older build wrote
        page.reload()
        expect(page.locator('#railSearch')).to_have_attribute('href', '/')
        page.locator('#railSearch').click()
        page.wait_for_function("document.documentElement.dataset.home === 'landing'")
        expect(page).to_have_url(self.live_server_url + '/')
        expect(page.locator('html')).to_have_attribute('data-section', 'alkitab')
        expect(page.locator('.search-home__hint')).to_have_count(0)
        self.assertEqual(page.evaluate("localStorage.getItem('gkps-search')"), '/tatib/1/')
        # The logo opens a blank index; legacy shared state stays present but ignored.
        page.locator('.rail__logo').click()
        page.wait_for_function("document.documentElement.dataset.home === 'landing'")
        expect(page).to_have_url(self.live_server_url + '/')
        expect(page.locator('.search-home__hint')).to_have_count(0)

    def test_index_is_empty_but_search_restores_tab_local_state(self):
        page = self._page()
        page.goto(self.live_server_url + '/')
        self._search(page, 'kasih')
        page.wait_for_selector('#searchStatus')
        page.locator('#searchQuery').fill('unsent text')
        page.locator('.rail__logo').click()
        expect(page).to_have_url(self.live_server_url + '/')
        expect(page.locator('#searchQuery')).to_have_value('')
        page.locator('#railSearch').click()
        expect(page.get_by_text('Results for').first).to_be_visible()
        expect(page.locator('#searchQuery')).to_have_value('unsent text')

        # A pasted search URL replaces this tab's latest search snapshot.
        direct_url = self.live_server_url + reverse('web-search') + '?q=Di%20Waktu%20Pagi'
        page.goto(direct_url)
        page.wait_for_selector('#searchStatus')
        expect(page.locator('#searchQuery')).to_have_value('Di Waktu Pagi')
        expect(page.locator('#railSearch')).to_have_attribute(
            'href', reverse('web-search') + '?q=Di%20Waktu%20Pagi')
        page.locator('#railSearch').click()
        expect(page.locator('#searchQuery')).to_have_value('Di Waktu Pagi')
        expect(page.get_by_text('Results for').first).to_be_visible()

    def test_search_state_survives_sidebar_browsing(self):
        page = self._page()
        page.goto(self.live_server_url + reverse('web-index'))
        self._search(page, 'kasih')
        page.wait_for_selector('#searchStatus')
        for _ in range(3):                       # make the result page tall enough to scroll
            more = page.locator('.result-more')
            if not more.count():
                break
            before_rows = page.locator('.result-row').count()
            more.first.click()
            page.wait_for_function(
                "n => document.querySelectorAll('.result-row').length > n"
                " || !document.querySelector('.result-more')", arg=before_rows)
        page.evaluate('window.scrollTo(0, 400)')
        page.wait_for_function("window.scrollY > 0")
        offset = page.evaluate('window.scrollY')
        self.assertGreater(offset, 0, 'the result page did not scroll')
        # leave through the sidebars, never through a result
        click_section(page, 'alkitab')
        page.locator('#panelBody .book').filter(has_text='Matius').first.click()
        page.locator('#chList .ch-num').nth(4).click()
        page.wait_for_function("document.documentElement.dataset.read === 'on'")
        stored_id = page.evaluate("sessionStorage.getItem('gkps-search-last-tab')")
        self.assertTrue(stored_id)
        snapshot = page.evaluate(
            "id => sessionStorage.getItem('gkps-search-entry:' + id)", stored_id)
        self.assertIn('/search?q=kasih', snapshot)
        self.assertIn('kasih', snapshot)
        page.locator('#railSearch').click()
        page.wait_for_selector('#searchStatus')
        expect(page.get_by_text('Results for').first).to_be_visible()
        # The remembered offset is restored with an animation: wait for the scroll to
        # settle before reading it, rather than racing a fixed pause.
        page.wait_for_function('''() => {
          const y = window.scrollY;
          if (window.__lastY === y) { window.__stable = (window.__stable || 0) + 1; }
          else { window.__stable = 0; }
          window.__lastY = y;
          return window.__stable >= 5 && y > 100;
        }''', timeout=5000)
        resumed = page.evaluate('window.scrollY')
        self.assertGreater(resumed, 100, f'the result set was not resumed at an offset: {resumed}')
        self.assertLessEqual(resumed, offset)
        self.assertGreaterEqual(resumed, offset - 60, f'resumed far from the remembered offset: {resumed} vs {offset}')

    def test_the_tata_ibadah_panel_buckets_its_services_by_age(self):
        """Spec 132: four age buckets, today's rows pinned first and carrying the badge.

        The services come from setUp — one per boundary, dated from a pinned day — and
        the server's present day is pinned to match, so all four buckets hold on any run.
        """
        page = self._page()
        with patch('multimedia.web.reading.date_buckets.present_day',
                   return_value=TATIB_BUCKET_DAY):
            page.goto(self.live_server_url + reverse('web-tatib'))

        expect(page.locator('#panelBody .group__head')).to_have_text(
            ['Upcoming', 'Last 30 days', 'Earlier this year', 'Older'])
        upcoming = page.locator('#panelBody .group').first
        self.assertEqual(upcoming.locator('a.book .book__n').all_text_contents(),
                         ['Hari Ini', 'Dua Bulan Lagi', 'Minggu Depan'])
        expect(page.locator('#panelBody .book__today')).to_have_count(1)

    def test_the_songbook_panel_draws_one_divider_between_the_groups(self):
        page = self._page()
        page.goto(self.live_server_url + reverse('web-books'))

        groups = page.locator('#panelBody .group')
        expect(groups).to_have_count(2)
        expect(page.locator('#panelBody .group__head')).to_have_count(0)
        self.assertEqual(groups.nth(0).locator('a.book .book__n').first.text_content(),
                         'Nyanyikanlah Kidung Baru')
        self.assertEqual(groups.nth(1).locator('a.book .book__n').first.text_content(),
                         'Kidung Harian')
        open_box = groups.nth(1).evaluate(
            "el => { const s = getComputedStyle(el);"
            " return [s.borderTopWidth, s.marginTop, s.paddingTop]; }")
        self.assertEqual(open_box, ['2px', '10px', '10px'])

    def test_filtering_the_hymn_group_away_takes_the_divider(self):
        page = self._page()
        page.goto(self.live_server_url + reverse('web-books'))

        page.fill('#bookFilter', 'harian')
        expect(page.locator('#panelBody .group:not(.is-hidden) li:not(.is-hidden) a.book')).to_have_count(1)
        self.assertTrue(page.locator('#panelBody .group').first.evaluate(
            "el => el.classList.contains('is-hidden')"))
        surviving = page.locator('#panelBody .group:not(.is-hidden)')
        expect(surviving).to_have_count(1)
        box = surviving.evaluate(
            "el => { const s = getComputedStyle(el);"
            " return [s.borderTopWidth, s.marginTop, s.paddingTop]; }")
        self.assertEqual(box, ['0px', '0px', '0px'])

    def test_filtering_both_groups_keeps_the_divider_between_them(self):
        page = self._page()
        page.goto(self.live_server_url + reverse('web-books'))

        page.fill('#bookFilter', 'kidung')
        expect(page.locator('#panelBody .group:not(.is-hidden) li:not(.is-hidden) a.book')).to_have_count(2)
        surviving = page.locator('#panelBody .group:not(.is-hidden)')
        expect(surviving).to_have_count(2)
        box = surviving.nth(1).evaluate(
            "el => { const s = getComputedStyle(el);"
            " return [s.borderTopWidth, s.marginTop, s.paddingTop]; }")
        self.assertEqual(box, ['2px', '10px', '10px'])

    def test_the_panel_shows_its_empty_view_when_no_songbook_exists(self):
        page = self._page()
        page.goto(self.live_server_url + reverse('web-books'))

        expect(page.locator('#panelBody .group')).to_have_count(0)
        empty = page.locator('#panelEmpty')
        expect(empty).to_be_visible()
        # Spec 129: a list with no rows at all invites its first one; only a filter
        # that matched nothing offers another search. This panel has no songbook in
        # the database, so it is the empty copy, not the filter one.
        self.assertEqual(empty.locator('.listempty__title').text_content().strip(),
                         'No songbooks yet.')
        self.assertEqual(empty.locator('.listempty__hint').text_content().strip(),
                         'Add a songbook to start collecting songs.')
        self.assertEqual(empty.get_attribute('data-filter-title'), 'No matching songbooks.')


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class SidebarStateOnItemOpenTests(StaticLiveServerTestCase):
    """Opening a page from a second-level list keeps the first sidebar as it was (spec 080).

    Every reading page is rendered with `data-nav="open"`, so copying the arriving page's
    value over the live one is what sprang a collapsed (or mini) first panel open.
    """

    def setUp(self):
        super().setUp()
        language = bible.Language.objects.create(name='Indonesia')
        version = bible.Version.objects.create(
            lang=language, name='Terjemahan Baru', abbreviation='TB')
        self.mat = bible.Book.objects.create(name='Mat', testament='new', number_of_chapters=28)
        translation = bible.BookTranslation.objects.create(
            version=version, book=self.mat, translation='Matius')
        for chapter in (5, 20):
            bible.Verse.objects.create(book_translation=translation, chapter=chapter, verse=1,
                                       text='Isi pasal %d' % chapter)
        self.mar = bible.Book.objects.create(name='Mar', testament='new', number_of_chapters=16)
        bible.BookTranslation.objects.create(
            version=version, book=self.mar, translation='Markus')
        self.songbook = songs.Book.objects.create(
            name='Kidung Jemaat', short_name='KJ', is_hymn_book=True)
        for number in (1, 2):
            song = songs.Song.objects.create(
                book=self.songbook, number=number, title='Nyanyian %d' % number)
            songs.Verse.objects.create(song=song, number=1, lyric='Bait pertama')
        # An empty service, so its pane offers the empty state's Add Text
        self.service = tatib.TataIbadah.objects.create(
            name='Ibadah Minggu', date=date(2026, 8, 23), is_active=True)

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

    def _page(self, width=1280, height=900):
        return self.browser.new_page(viewport={'width': width, 'height': height})

    def _add_text_entry(self, page):
        page.locator('.entry__empty-btn', has_text='Add Text').click()
        expect(page.locator('#id_text')).to_be_visible()
        page.fill('#id_text', 'L : Marilah kita bangun berdiri.')
        page.click('.editor__save')
        page.wait_for_function(
            "() => document.getElementById('readBody').innerText.indexOf('Marilah kita bangun berdiri') !== -1")

    def test_a_collapsed_tata_ibadah_panel_survives_adding_an_entry(self):
        page = self._page()
        page.goto(self.live_server_url + reverse('web-tatib-service', args=[self.service.pk]))
        expect(page.locator('html')).to_have_attribute('data-nav', 'open')
        page.locator('#panelCollapse').click()
        expect(page.locator('html')).to_have_attribute('data-nav', 'closed')

        self._add_text_entry(page)

        expect(page.locator('html')).to_have_attribute('data-nav', 'closed')
        expect(page.locator('#read')).to_contain_text('Marilah kita bangun berdiri')

    def test_a_collapsed_songbook_panel_survives_opening_a_song(self):
        page = self._page()
        page.goto(self.live_server_url + reverse('web-book', args=[self.songbook.pk]))
        expect(page.locator('html')).to_have_attribute('data-ch', 'open')
        page.locator('#panelCollapse').click()
        expect(page.locator('html')).to_have_attribute('data-nav', 'closed')

        page.locator('#chList a.songrow').first.click()

        expect(page.locator('#read')).to_contain_text('Nyanyian 1')
        expect(page.locator('html')).to_have_attribute('data-nav', 'closed')
        expect(page.locator('html')).to_have_attribute('data-ch', 'open')
        expect(page.locator('#chList a.songrow[aria-current="true"]')).to_have_count(1)

    def test_a_mini_bible_panel_survives_opening_a_chapter(self):
        page = self._page()
        page.goto(self.live_server_url + reverse('web-bible-chapter', args=[self.mat.pk, 5]))
        page.locator('#panelCollapse').click()
        expect(page.locator('html')).to_have_attribute('data-nav', 'mini')

        page.locator('#chList a.ch-num', has_text='20').first.click()

        expect(page.locator('#read')).to_contain_text('Isi pasal 20')
        expect(page.locator('html')).to_have_attribute('data-nav', 'mini')

    def test_selecting_a_bible_book_preserves_the_mini_panel(self):
        page = self._page()
        page.goto(self.live_server_url + reverse('web-bible-chapter', args=[self.mat.pk, 5]))
        page.locator('#panelCollapse').click()
        expect(page.locator('html')).to_have_attribute('data-nav', 'mini')

        mar = page.locator('#panelBody a.book[href="%s"]' % reverse('web-bible-book', args=[self.mar.pk]))
        mar.click()
        expect(page.locator('html')).to_have_attribute('data-nav', 'mini')
        expect(page.locator('html')).to_have_attribute('data-ch', 'open')
        expect(page.locator('#panelBody a.book[aria-current="true"]')).to_have_attribute(
            'href', reverse('web-bible-book', args=[self.mar.pk]))
        expect(page.locator('#chTitle')).to_contain_text('Markus')
        expect(page.locator('#chList a.ch-num')).to_have_count(16)

        mar.click()
        expect(page.locator('html')).to_have_attribute('data-ch', 'closed')
        expect(page.locator('html')).to_have_attribute('data-nav', 'mini')
        mar.click()
        expect(page.locator('html')).to_have_attribute('data-ch', 'open')
        expect(page.locator('html')).to_have_attribute('data-nav', 'mini')

        page.locator('#panelExpand').click()
        expect(page.locator('html')).to_have_attribute('data-nav', 'open')
        page.locator('#panelBody a.book[href="%s"]' % reverse('web-bible-book', args=[self.mat.pk])).click()
        expect(page.locator('html')).to_have_attribute('data-nav', 'open')
        expect(page.locator('#chTitle')).to_contain_text('Matius')
        expect(page.locator('#chList a.ch-num')).to_have_count(28)

    def test_a_main_menu_switch_still_opens_the_arriving_panel(self):
        page = self._page()
        page.goto(self.live_server_url + reverse('web-tatib-service', args=[self.service.pk]))
        page.locator('#panelCollapse').click()
        expect(page.locator('html')).to_have_attribute('data-nav', 'closed')

        page.locator('a.rail__btn[data-panel="kidung"]').click()

        expect(page.locator('html')).to_have_attribute('data-nav', 'open')
        expect(page.locator('#panelBody')).to_contain_text('Kidung Jemaat')
        expect(page.locator('html')).to_have_attribute('data-ch', 'closed')

    def test_a_collapsed_panel_survives_opening_a_song_at_a_narrow_width(self):
        # A collapsed panel must survive opening a song. Below 1272px there is no
        # collapsed panel to survive — the drawers cover their neighbours instead of
        # shrinking (spec 138, R14) — so the invariant lives at the desktop width,
        # where a closed panel still has a state to keep.
        page = self._page(width=1440, height=900)
        page.goto(self.live_server_url + reverse('web-book', args=[self.songbook.pk]))
        expect(page.locator('html')).to_have_attribute('data-ch', 'open')
        page.locator('#panelCollapse').click()
        expect(page.locator('html')).to_have_attribute('data-nav', 'closed')

        page.locator('#chList a.songrow').first.click()

        expect(page.locator('#read')).to_contain_text('Nyanyian 1')
        expect(page.locator('html')).to_have_attribute('data-nav', 'closed')


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class ScrollbarE2ETests(StaticLiveServerTestCase):
    """The reading UI's scrollbars (specs 087/270): flat 3px, custom path, bare ends.

    The mechanism is the point. Chromium takes the custom ``::-webkit-scrollbar``
    path only while the standard properties are absent; set them and the native
    thin bar is painted instead -- 10px, with a stepper glyph at each end. So the
    occupied width and the computed ``scrollbar-width`` together say which bar the
    app is actually getting.
    """

    def setUp(self):
        super().setUp()
        # enough songbooks that the panel's list overflows its pane
        for number in range(1, 41):
            songs.Book.objects.create(name='Kidung %02d' % number, is_hymn_book=False)
        self._playwright = sync_playwright().start()
        try:
            # Playwright hides the scrollbars by default (`--hide-scrollbars`), which
            # would make every bar measure 0px and this module prove nothing.
            self.browser = self._playwright.chromium.launch(
                ignore_default_args=['--hide-scrollbars'])
        except Exception as error:  # pragma: no cover - depends on environment
            self._playwright.stop()
            raise unittest.SkipTest(f'playwright browser unavailable: {error}')

    def tearDown(self):
        self.browser.close()
        self._playwright.stop()
        super().tearDown()

    def _page(self):
        page = self.browser.new_page(viewport={'width': 1440, 'height': 720})
        page.goto(self.live_server_url + reverse('web-index'))
        page.wait_for_load_state('networkidle')
        page.click('.rail__btn[aria-label="Kidung"]')
        page.wait_for_selector('#panelBody li')
        page.wait_for_function(
            "() => { const b = document.getElementById('panelBody');"
            " return b.scrollHeight > b.clientHeight; }")
        return page

    def _metrics(self, page):
        return page.evaluate("""() => {
          const body = document.getElementById('panelBody');
          const style = getComputedStyle(body);
          const borders = parseFloat(style.borderLeftWidth) + parseFloat(style.borderRightWidth);
          return {
            occupied: body.offsetWidth - body.clientWidth - borders,
            scrollbarWidth: style.scrollbarWidth,
            overflows: body.scrollHeight > body.clientHeight,
          };
        }""")

    def test_the_panel_scrollbar_takes_three_pixels_and_the_custom_path(self):
        page = self._page()
        metrics = self._metrics(page)
        self.assertTrue(metrics['overflows'], 'the fixture list did not overflow')
        self.assertEqual(metrics['occupied'], 3, 'the bar is not the custom 3px one')
        self.assertEqual(metrics['scrollbarWidth'], 'auto',
                         'the standard properties are in play: this is the native bar')

        page.evaluate("() => { document.documentElement.dataset.theme = 'dark'; }")
        dark = self._metrics(page)
        self.assertEqual(dark['occupied'], 3, 'the bar changes width with the theme')
        self.assertEqual(dark['scrollbarWidth'], 'auto')

        # the control: with the standard properties put back, the engine takes the
        # native bar -- 10px here -- so the two measures above do tell them apart
        page.add_style_tag(content='#panelBody { scrollbar-width: thin; }')
        native = self._metrics(page)
        self.assertEqual(native['occupied'], 10, 'the control did not reach the native bar')
        self.assertEqual(native['scrollbarWidth'], 'thin')

    def test_the_bar_has_no_stepper_glyph_at_its_ends(self):
        """Scrolled mid-list the bar's top end paints nothing but its transparent
        track, so it matches the surface beside it -- a stepper button would not."""
        page = self._page()
        bar_top, beside = self._ends(page)
        self.assertEqual(bar_top, beside,
                         "something is painted over the track at the bar's top end")

        # the control: on the native path the same two strips differ, since that bar
        # paints its stepper button at the end
        page.add_style_tag(content='#panelBody { scrollbar-width: thin; }')
        native_bar_top, native_beside = self._ends(page)
        self.assertNotEqual(native_bar_top, native_beside,
                            'the strips cannot tell the two bars apart')

    def _ends(self, page):
        """The bar's top 3px column, and the 3px of surface just inside it."""
        box = page.evaluate("""() => {
          const body = document.getElementById('panelBody');
          body.scrollTop = (body.scrollHeight - body.clientHeight) / 2;
          const r = body.getBoundingClientRect();
          return {right: Math.round(r.right), top: Math.round(r.top)};
        }""")
        clip = {'y': box['top'] + 4, 'width': 3, 'height': 12}
        return (page.screenshot(clip=dict(clip, x=box['right'] - 3)),
                page.screenshot(clip=dict(clip, x=box['right'] - 6)))

    _THUMB_CHANNEL_JS = (
        "() => { const raw = getComputedStyle(document.getElementById('panelBody'),"
        " '::-webkit-scrollbar-thumb').backgroundColor;"
        " const v = raw.match(/[0-9]*\\.?[0-9]+/g).slice(0, 3).map(Number);"
        " return Math.max(...v) > 1 ? v[0] / 255 : v[0]; }")

    def _thumb_channels(self, page):
        """The panel thumb's computed colour as (r, g, b) floats in 0..1, whichever
        serialisation the engine returns (`rgb(201, 195, 178)` or `color(srgb …)`)."""
        import re
        raw = page.evaluate(
            "() => getComputedStyle(document.getElementById('panelBody'),"
            " '::-webkit-scrollbar-thumb').backgroundColor")
        values = [float(v) for v in re.findall(r'[0-9]*\.?[0-9]+', raw)][:3]
        if max(values) > 1:  # 0..255 channels
            values = [v / 255 for v in values]
        return tuple(values)

    def test_the_panel_thumb_morphs_when_the_list_scrolls(self):
        """Spec 270: scrolling morphs the thumb from the dim resting tone toward the active
        tone over 200ms (never a snap); with the 100ms activity window (revision 7) it pulses
        part-way bright and morphs back, fully dim again within ~300ms of stopping."""
        page = self._page()
        # pin the light theme: the harness otherwise inherits the OS colour scheme,
        # which flipped this test to the dark resting tone (0.227) on 2026-12-11
        page.evaluate("() => { document.documentElement.dataset.theme = 'light'; }")
        page.wait_for_function(
            "() => Math.abs((" + self._THUMB_CHANNEL_JS + ")() - 0.878) < 0.005")
        resting = self._thumb_channels(page)
        self.assertAlmostEqual(resting[0], 0.878, places=2)

        page.evaluate("() => { document.getElementById('panelBody').scrollTop += 140; }")
        # capture the channel inside the poll: re-reading after the wait races
        # the morph back toward resting and can land outside the window
        page.wait_for_function(
            "limit => { const ch = (" + self._THUMB_CHANNEL_JS + ")();"
            " if (ch < limit && ch > 0.574) { window.__thumbMid = ch; return true; }"
            " return false; }", arg=resting[0] - 0.08)
        mid = page.evaluate("window.__thumbMid")
        self.assertLess(mid, resting[0] - 0.08, 'the thumb did not start morphing')
        self.assertGreater(mid, 0.569 + 0.005, 'the thumb snapped instead of morphing')

        page.wait_for_function(
            "r => Math.abs((" + self._THUMB_CHANNEL_JS + ")() - r) < 0.005", arg=resting[0])
        back = self._thumb_channels(page)
        self.assertAlmostEqual(back[0], resting[0], places=2)

    def test_the_panel_thumb_can_be_dragged(self):
        """Spec 270: the flat 3px thumb is grabbable — a press on it drags the list."""
        page = self._page()
        # the panel clip-wipes in on open; drag only once its box has settled, or the
        # press lands where the lane is still travelling to (probed live: dx2 -> 191px)
        page.wait_for_function(
            "() => getComputedStyle(document.getElementById('panelBody').closest('.panel')).clipPath"
            " === 'inset(0px)'")
        box = page.locator('#panelBody').bounding_box()
        x = box['x'] + box['width'] - 2
        y0 = box['y'] + 14
        page.mouse.move(x, y0)
        page.mouse.down()
        page.mouse.move(x, y0 + 60, steps=12)
        page.wait_for_function(
            "() => document.getElementById('panelBody').scrollTop > 50")
        page.mouse.up()
        scrolled = page.evaluate("() => document.getElementById('panelBody').scrollTop")
        self.assertGreater(scrolled, 50, 'dragging the thumb did not scroll the list')

    def test_the_panel_can_be_dragged_by_its_grab_strip(self):
        """Spec 270 revision 10: a press in the 10px strip beside the painted thumb,
        level with it, drags proportionally instead of track-clicking a page jump."""
        page = self._page()
        page.wait_for_function(
            "() => getComputedStyle(document.getElementById('panelBody').closest('.panel')).clipPath"
            " === 'inset(0px)'")
        box = page.locator('#panelBody').bounding_box()
        x = box['x'] + box['width'] - 6  # assist zone: left of the painted 3px lane
        y0 = box['y'] + 14
        page.mouse.move(x, y0)
        page.mouse.down()
        page.wait_for_timeout(200)
        self.assertEqual(page.evaluate("() => document.getElementById('panelBody').scrollTop"), 0,
                         'a press in the grab strip page-jumped instead of arming a drag')
        page.mouse.move(x, y0 + 60, steps=12)
        page.wait_for_function(
            "() => document.getElementById('panelBody').scrollTop > 50")
        page.mouse.up()
        scrolled = page.evaluate("() => document.getElementById('panelBody').scrollTop")
        self.assertGreater(scrolled, 50, 'dragging the grab strip did not scroll the list')
        self.assertLess(scrolled, 400, 'the grab strip page-jumped instead of dragging')

    def test_the_song_list_sidebar_paints_its_scrollbar(self):
        """Spec 270 revision 13: in song mode the second sidebar (song lists, tatib
        entries) paints the shared 3px bar — its chevrons stay off in this mode."""
        page = self._page()
        page.locator('#panelBody .book').first.click()
        page.wait_for_function(
            "() => document.documentElement.dataset.chMode === 'song'")
        metrics = page.evaluate("""() => {
          const body = document.getElementById('chBody');
          const bar = getComputedStyle(body, '::-webkit-scrollbar');
          const ind = document.querySelector('.ch__ind');
          return {display: bar.display, width: bar.width,
                  indDisplay: ind ? getComputedStyle(ind).display : null};
        }""")
        self.assertEqual(metrics['display'], 'block', 'the song-mode sidebar hides its bar')
        self.assertEqual(metrics['width'], '3px')
        self.assertEqual(metrics['indDisplay'], 'none', 'the chevrons returned in song mode')

    def test_the_panel_thumb_snaps_bright_while_being_dragged(self):
        """Spec 270 revision 11: during a drag the thumb snaps to the active tone instead
        of morphing (the colour trail reads as friction); the morph resumes on release."""
        page = self._page()
        page.evaluate("() => { document.documentElement.dataset.theme = 'light'; }")
        page.wait_for_function(
            "() => getComputedStyle(document.getElementById('panelBody').closest('.panel')).clipPath"
            " === 'inset(0px)'"
            " && Math.abs((" + self._THUMB_CHANNEL_JS + ")() - 0.878) < 0.005")
        box = page.locator('#panelBody').bounding_box()
        x = box['x'] + box['width'] - 6  # grab-assist strip, left of the painted lane
        y0 = box['y'] + 14
        page.mouse.move(x, y0)
        page.mouse.down()
        page.mouse.move(x, y0 + 30, steps=3)
        page.wait_for_function(
            "() => document.getElementById('panelBody').classList.contains('is-scrolldragging')"
            " && Math.abs((" + self._THUMB_CHANNEL_JS + ")() - 0.569) < 0.005")
        snapped = self._thumb_channels(page)
        self.assertAlmostEqual(snapped[0], 0.569, places=2,
                               msg='the thumb morphed during the drag instead of snapping bright')
        self.assertTrue(page.evaluate(
            "() => document.getElementById('panelBody').classList.contains('is-scrolldragging')"))
        page.mouse.move(x, y0 + 60, steps=6)
        page.mouse.up()
        page.mouse.move(5, 5)
        page.wait_for_function(
            "() => !document.getElementById('panelBody').classList.contains('is-scrolldragging')"
            " && Math.abs((" + self._THUMB_CHANNEL_JS + ")() - 0.878) < 0.005")
        self.assertFalse(page.evaluate(
            "() => document.getElementById('panelBody').classList.contains('is-scrolldragging')"))
        back = self._thumb_channels(page)
        self.assertAlmostEqual(back[0], 0.878, places=2)