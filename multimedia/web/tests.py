from datetime import date, datetime, timedelta
import json
import re
from unittest.mock import patch
import xml.etree.ElementTree as ET

from django.conf import settings
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator
from django.db import OperationalError
from django.http import Http404
from django.test import Client, RequestFactory, TestCase, override_settings
from django.urls import reverse

from multimedia import retirement
from multimedia.bible import models as bible
from multimedia.songs import models as songs
from multimedia.tatib import models as tatib
from multimedia.web.reading import entries as entry_forms
from multimedia.web.reading import views as reading_views


@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class ReadingViewTests(TestCase):
    """The public reading pages (spec 004): the search-first shell, Alkitab, Kidung, Tata
    Ibadah, and the manage redirects.

    Named for what it tests on purpose. It was called `EditorViewTests` -- the same name as
    the sidebar editors' class further down this module -- so Python kept only the later
    binding and these 23 tests had not run since spec 005 landed (the file's 100 tests
    collected as 77). Two test classes in one module must never share a name.
    """

    @classmethod
    def setUpTestData(cls):
        cls.nkb = songs.Book.objects.create(
            name='Nyanyikanlah Kidung Baru', short_name='NKB', is_hymn_book=True)
        cls.song = songs.Song.objects.create(book=cls.nkb, number=12, title='Di Waktu Pagi', key='c')
        songs.Verse.objects.create(song=cls.song, number=1, lyric='Di waktu pagi aku bersyukur')
        songs.Verse.objects.create(song=cls.song, number=2, lyric='Bersama seluruh ciptaan')
        cls.next_song = songs.Song.objects.create(book=cls.nkb, number=13, title='Di Waktu Malam')
        cls.harian = songs.Book.objects.create(
            name='Kidung Harian', short_name='', is_hymn_book=False)
        songs.Song.objects.create(book=cls.harian, title='Alpha')
        songs.Song.objects.create(book=cls.harian, title='Zebra')

        # The Kidung panel's two groups (spec 128): a hymn book larger than NKB so the
        # count order is visible, and ordinary names that separate folding from case.
        cls.haleluya = songs.Book.objects.create(
            name='Haleluya', short_name='HAL', is_hymn_book=True)
        for number in (1, 2, 3):
            songs.Song.objects.create(book=cls.haleluya, number=number,
                                      title='Nyanyian %d' % number)
        cls.buku_ende = songs.Book.objects.create(name='buku ende', is_hymn_book=False)
        songs.Song.objects.create(book=cls.buku_ende, title='Ende Satu')
        songs.Song.objects.create(book=cls.buku_ende, title='Ende Dua')
        cls.zebra = songs.Book.objects.create(name='Zebra', is_hymn_book=False)
        songs.Song.objects.create(book=cls.zebra, title='Zebra Satu')

        b_lang = bible.Language.objects.create(name='Indonesia')
        version = bible.Version.objects.create(lang=b_lang, name='Terjemahan Baru', abbreviation='TB')
        cls.mat = bible.Book.objects.create(name='Mat', testament='new', number_of_chapters=28)
        mat_tb = bible.BookTranslation.objects.create(version=version, book=cls.mat, translation='Matius')
        bible.Verse.objects.create(book_translation=mat_tb, chapter=5, verse=13, text='Kamu adalah garam dunia.')
        bible.Verse.objects.create(book_translation=mat_tb, chapter=5, verse=14, text='Kamu adalah terang dunia.')

        cls.service = tatib.TataIbadah.objects.create(
            name='Ibadah Minggu III', date=date(2026, 8, 23), is_active=True)
        tatib.TataIbadahItem.objects.create(
            tatib=cls.service, item_type=tatib.TataIbadahItemType.TEXT,
            title='Nyanyian Pembukaan', text='KJ 120\nL. Liturgis memimpin', order_number=1)
        tatib.TataIbadahItem.objects.create(
            tatib=cls.service, item_type=tatib.TataIbadahItemType.END_OF_SECTION,
            title='', text='Catatan privat', order_number=2)

    # --- shell ---

    def test_home_is_search_first(self):
        response = self.client.get(reverse('web-index'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'name="q"')
        self.assertContains(response, 'class="field-clear"')          # the clear control
        self.assertContains(response, 'Search Alkitab, Kidung, and Tata Ibadah')
        self.assertNotContains(response, 'search-home__hint')
        self.assertContains(response, 'data-tip="Alkitab"')
        self.assertContains(response, 'id="railSearch"')
        self.assertContains(response, 'aria-current="page"')

    def test_the_index_tab_names_the_site_and_stops_there(self):
        """The tab is the site name alone: the search-first tagline it used to carry is
        repeated by the page's own field, and it only spent the tab's width."""
        response = self.client.get(reverse('web-index'))
        self.assertEqual(response.context['page_title'], 'Multimedia GKPS Klender')
        self.assertContains(response, '<title>Multimedia GKPS Klender</title>')

    def test_a_section_landing_puts_the_site_name_last(self):
        response = self.client.get(reverse('web-bible'))
        self.assertEqual(response.context['page_title'],
                         'Alkitab — Multimedia GKPS Klender')

    def test_reading_pages_do_not_use_fomantic(self):
        self.assertNotContains(self.client.get(reverse('web-index')), 'semantic.min.css')

    # --- sidebar empty states (spec 129) ---

    def test_the_first_list_names_the_empty_and_the_filtered_case(self):
        """One block per list, centred in its pane, carrying both copies and both
        glyphs so script only has to pick: what the section has, and what a filter
        that matched nothing has."""
        html = self.client.get(reverse('web-bible')).content.decode()
        self.assertIn('class="listempty" id="panelEmpty"', html)
        self.assertIn('data-empty-title="No books yet."', html)
        self.assertIn('data-empty-hint="Add a Bible edition to start reading."', html)
        self.assertIn('data-filter-title="No matching books."', html)
        self.assertIn('data-when="empty"', html)
        self.assertIn('data-when="filter"', html)

    def test_each_section_names_its_own_first_list(self):
        cases = (
            (reverse('web-bible'), 'No books yet.', 'No matching books.'),
            (reverse('web-books'), 'No songbooks yet.', 'No matching songbooks.'),
            (reverse('web-tatib'), 'No Tata Ibadah yet.', 'No matching Tata Ibadah.'),
        )
        for url, empty, filtered in cases:
            html = self.client.get(url).content.decode()
            self.assertIn(f'data-empty-title="{empty}"', html, url)
            self.assertIn(f'data-filter-title="{filtered}"', html, url)

    def test_a_songbook_with_no_songs_says_no_songs_yet(self):
        blank = songs.Book.objects.create(name='Kosong', short_name='KOS', is_hymn_book=False)
        html = self.client.get(reverse('web-book', args=[blank.pk])).content.decode()
        self.assertIn('class="listempty" id="chEmpty"', html)
        self.assertIn('data-empty-title="No songs yet."', html)
        self.assertIn('data-filter-title="No matching songs."', html)

    def test_a_service_with_no_sections_says_no_sections_yet(self):
        blank = tatib.TataIbadah.objects.create(name='Kosong', date=date(2026, 9, 6))
        html = self.client.get(reverse('web-tatib-service', args=[blank.pk])).content.decode()
        self.assertIn('data-empty-title="No sections yet."', html)
        self.assertIn('data-empty-hint="Add the first item to start preparing the service."', html)
        self.assertIn('data-filter-title="No matching sections."', html)

    # --- search page ---

    def test_search_page_groups_song_hits(self):
        response = self.client.get(reverse('web-search'), {'q': 'waktu pagi'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Results for')
        self.assertContains(response, 'Di Waktu Pagi')
        self.assertContains(response, 'result-group__title')
        self.assertContains(response, reverse('web-song', args=[self.song.id]))

    def test_search_page_lists_no_bible_reference(self):
        response = self.client.get(reverse('web-search'), {'q': 'Matius 5:13'})
        self.assertContains(response, 'No results for')
        self.assertNotContains(response, 'Kamu adalah garam dunia.')
        self.assertNotContains(response, '?v=13')

    def test_search_page_shows_the_canonical_status_line(self):
        typed = 'Allah, "Tuhan. Yesus:Kristus" -kasih'
        response = self.client.get(reverse('web-search'), {'q': typed})
        self.assertEqual(response.context['query'], typed)
        self.assertEqual(response.context['canonical'], "Allah 'Tuhan Yesus Kristus' -kasih")
        self.assertTrue(response.context['page_title'].startswith('Results for “Allah'))
        self.assertContains(response, 'Results for')
        self.assertContains(response, 'Tuhan Yesus Kristus')

    def test_search_page_explains_a_lone_exclusion(self):
        response = self.client.get(reverse('web-search'), {'q': '-Israel'})
        self.assertContains(response, 'Nothing to search')
        self.assertContains(response, 'needs at least one other word')
        self.assertEqual(response.context['result_groups'], [])

    def test_search_page_lists_partial_matches_below_full_ones(self):
        response = self.client.get(reverse('web-search'), {'q': 'terang dunia'})
        body = response.content.decode()
        self.assertIn('Matius 5:13', body)          # only 'dunia' -- still listed
        self.assertLess(body.index('Matius 5:14'), body.index('Matius 5:13'))

    def test_search_field_has_a_clear_control(self):
        response = self.client.get(reverse('web-search'), {'q': 'kasih'})
        self.assertContains(response, 'field-clear')
        self.assertContains(response, 'type="button" aria-label="Clear the filter" hidden')

    def test_search_page_searches_short_queries(self):
        response = self.client.get(reverse('web-search'), {'q': 'di'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Results for')
        self.assertContains(response, 'Di Waktu Pagi')
        self.assertNotContains(response, 'at least 3')

    # --- Alkitab ---

    def test_bible_root_lists_testaments(self):
        response = self.client.get(reverse('web-bible'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Perjanjian Baru')
        self.assertContains(response, 'Matius')

    def test_bible_chapter_renders_verses_and_marks_target(self):
        response = self.client.get(
            reverse('web-bible-chapter', args=[self.mat.id, 5]), {'v': 13, 'to': 13})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Kamu adalah garam dunia.')
        self.assertContains(response, 'data-search-target="true"')
        self.assertContains(response, 'data-n="5"')

    def test_bible_unknown_chapter_is_404(self):
        response = self.client.get(reverse('web-bible-chapter', args=[self.mat.id, 99]))
        self.assertEqual(response.status_code, 404)

    def test_explicit_sim_page_uses_sim_book_name_code_and_testament_labels(self):
        sim_language = bible.Language.objects.create(name='Simalungun')
        sim_version = bible.Version.objects.create(
            lang=sim_language, name='Bibel', abbreviation='SIM')
        kej = bible.Book.objects.create(name='Kej', testament='old', number_of_chapters=2)
        kej_tb = bible.BookTranslation.objects.create(
            version=bible.Version.objects.get(abbreviation='TB'),
            book=kej, translation='Kejadian')
        kej_sim = bible.BookTranslation.objects.create(
            version=sim_version, book=kej, translation='1 Musa', abbreviation='1Mu')
        bible.Verse.objects.create(
            book_translation=kej_tb, chapter=1, verse=1, text='Pada mulanya.')
        bible.Verse.objects.create(
            book_translation=kej_sim, chapter=1, verse=1, text='Bani mula.')
        bible.Verse.objects.create(
            book_translation=kej_tb, chapter=2, verse=1, text='TB-only chapter.')

        sim_response = self.client.get(
            reverse('web-bible-chapter', args=[kej.pk, 1]), {'ed': 'sim'})
        self.assertEqual(sim_response.status_code, 200)
        self.assertEqual(sim_response.context['bible_edition'], 'sim')
        self.assertEqual(sim_response.context['read_lang'], 'sim')
        self.assertEqual(sim_response.context['read_name'], '1 Musa')
        self.assertEqual(sim_response.context['page_title'], '1 Musa 1 — Multimedia GKPS Klender')
        self.assertContains(sim_response, 'data-bible-edition="sim"')
        self.assertContains(sim_response, 'data-tip="Bibel"')
        old_group = next(group for group in sim_response.context['books_groups']
                         if group['testament'] == 'old')
        self.assertEqual(old_group['label'], 'Padan na Basaia')
        sim_row = next(row for row in old_group['books'] if row['id'] == kej.pk)
        self.assertEqual(sim_row['display'], '1 Musa')
        self.assertEqual(sim_row['abbr'], '1Mu')

        fallback = self.client.get(
            reverse('web-bible-chapter', args=[kej.pk, 2]), {'ed': 'sim'})
        self.assertEqual(fallback.status_code, 200)
        self.assertEqual(fallback.context['bible_edition'], 'sim')
        self.assertEqual(fallback.context['read_lang'], 'tb')
        self.assertEqual(fallback.context['read_name'], 'Kejadian')
        self.assertEqual(fallback.context['page_title'], 'Kejadian 2 — Multimedia GKPS Klender')
        fallback_group = next(group for group in fallback.context['books_groups']
                              if group['testament'] == 'old')
        self.assertEqual(fallback_group['label'], 'Padan na Basaia')
        fallback_row = next(row for row in fallback_group['books'] if row['id'] == kej.pk)
        self.assertEqual(fallback_row['abbr'], '1Mu')

    # --- Kidung ---

    def panel_groups(self, response):
        """The panel's rows as ``[[hymn names], [ordinary names]]`` (spec 128)."""
        return [[row['name'] for row in group]
                for group in response.context['songbook_groups']]

    def test_book_index_lists_songbooks(self):
        response = self.client.get(reverse('web-books'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Nyanyikanlah Kidung Baru')
        self.assertContains(response, 'Kidung Harian')

    def test_songbook_panel_puts_hymn_books_before_the_ordinary_ones(self):
        groups = self.panel_groups(self.client.get(reverse('web-books')))

        self.assertEqual(len(groups), 2)
        self.assertEqual(set(groups[0]), {'Haleluya', 'Nyanyikanlah Kidung Baru'})
        self.assertEqual(set(groups[1]), {'Kidung Harian', 'buku ende', 'Zebra'})

    def test_songbook_panel_keeps_the_hymn_order_by_song_count(self):
        groups = self.panel_groups(self.client.get(reverse('web-books')))

        self.assertEqual(groups[0], ['Haleluya', 'Nyanyikanlah Kidung Baru'])

    def test_songbook_panel_orders_ordinary_songbooks_by_folded_name(self):
        groups = self.panel_groups(self.client.get(reverse('web-books')))

        # folded, so the lowercase book sorts under "b"; case never decides the order.
        self.assertEqual(groups[1], ['buku ende', 'Kidung Harian', 'Zebra'])

    def test_songbook_panel_has_no_group_heading(self):
        html = self.client.get(reverse('web-books')).content.decode()
        panel = html.split('id="panelBody"')[1]

        self.assertEqual(panel.count('<section class="group">'), 2)
        self.assertNotIn('class="group__head"', panel)

    def test_songbook_panel_omits_the_separator_when_only_one_group_has_rows(self):
        songs.Book.objects.filter(is_hymn_book=True).update(is_deleted=True)

        groups = self.panel_groups(self.client.get(reverse('web-books')))

        self.assertEqual(groups, [['buku ende', 'Kidung Harian', 'Zebra']])

    def test_songbook_panel_omits_the_separator_when_only_hymn_books_have_rows(self):
        songs.Book.objects.filter(is_hymn_book=False).update(is_deleted=True)

        groups = self.panel_groups(self.client.get(reverse('web-books')))

        self.assertEqual(groups, [['Haleluya', 'Nyanyikanlah Kidung Baru']])

    def test_songbook_panel_marks_the_current_row_in_either_group(self):
        response = self.client.get(reverse('web-book', args=[self.harian.pk]))

        current = [row['name'] for group in response.context['songbook_groups']
                   for row in group if row['current']]
        self.assertEqual(current, ['Kidung Harian'])

    def test_song_detail_and_book_detail_panels_use_the_same_groups(self):
        index = self.panel_groups(self.client.get(reverse('web-books')))
        book = self.panel_groups(self.client.get(reverse('web-book', args=[self.harian.pk])))
        song = self.panel_groups(self.client.get(reverse('web-song', args=[self.song.pk])))

        self.assertEqual(book, index)
        self.assertEqual(song, index)

    def test_book_detail_lists_its_songs(self):
        response = self.client.get(reverse('web-book', args=[self.nkb.id]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Di Waktu Pagi')
        self.assertContains(response, reverse('web-song', args=[self.song.id]))
        self.assertContains(response, 'Song list')
        self.assertFalse(response.context['show_song_sort'])   # hymns keep number order

    def test_hymn_songs_are_ordered_by_number_then_casefolded_sub_number(self):
        songs.Song.objects.create(book=self.nkb, number=10, title='Ten')
        songs.Song.objects.create(book=self.nkb, number=12, sub_number='B', title='Suffix B')
        songs.Song.objects.create(book=self.nkb, number=12, sub_number='a', title='Suffix a')
        songs.Song.objects.create(book=self.nkb, number=2, title='Two')
        songs.Song.objects.create(book=self.nkb, number=None, title='Legacy')

        response = self.client.get(reverse('web-book', args=[self.nkb.id]))

        self.assertEqual(
            [row['title'] for row in response.context['songs']],
            ['Two', 'Ten', 'Di Waktu Pagi', 'Suffix a', 'Suffix B',
             'Di Waktu Malam', 'Legacy'],
        )
        self.assertFalse(response.context['show_song_sort'])

    def test_non_hymn_book_offers_the_sort_toggle(self):
        response = self.client.get(reverse('web-book', args=[self.harian.id]))
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context['show_song_sort'])
        self.assertContains(response, 'data-m="')              # the default's key
        self.assertContains(response, 'data-o="')              # its tiebreak
        self.assertEqual(response.context['songs'][0]['sort_title'], 'zebra')   # newest first

    def test_song_rows_carry_last_modified_and_an_az_key_without_the_number(self):
        # The corpus titles carry their own "435. ", which must not decide A-Z: every
        # song imports with one `modified` timestamp, so with that prefix in the key
        # the alphabetical order would be identical to the last-modified one and the
        # toggle could not be observed to do anything (spec 005).
        book = songs.Book.objects.create(name='Uji Urutan', is_hymn_book=False)
        songs.Song.objects.create(book=book, number=2, title='15. Alfabet')
        songs.Song.objects.create(book=book, number=1, title='9. Zebra')
        response = self.client.get(reverse('web-book', args=[book.pk]))
        rows = response.context['songs']
        self.assertEqual([r['title'] for r in rows], ['9. Zebra', '15. Alfabet'])   # newest first
        self.assertEqual([r['sort_title'] for r in rows], ['zebra', 'alfabet'])     # A-Z
        self.assertContains(response, 'data-m="')               # the default's key
        self.assertContains(response, 'data-o="0"')             # and the tiebreak

    def test_a_hymn_book_offers_no_add_song_button_and_refuses_the_create(self):
        # The first round's rule: a hymn', and a hymn's songs, are never editable.
        page = self.client.get(reverse('web-book', args=[self.nkb.pk]))
        self.assertEqual(page.status_code, 200)
        self.assertNotContains(page, 'id="songAdd"')
        # (#panelAdd is the songbook section's, which stays available: a new songbook
        # is not a hymn-book write)
        url = reverse('web-editor-save-new', kwargs={'kind': tatib.ServiceEntryKind.SONG})
        post = self.client.post(url, {'book': self.nkb.pk, 'title': 'Diselundupkan'})
        self.assertEqual(post.status_code, 404)
        self.assertFalse(songs.Song.objects.filter(title='Diselundupkan').exists())
        form = self.client.get(reverse('web-editor-new', kwargs={'kind': tatib.ServiceEntryKind.SONG}),
                               {'book': self.nkb.pk})
        self.assertEqual(form.status_code, 404)

    def test_song_detail_shows_lyrics_and_citation(self):
        response = self.client.get(reverse('web-song', args=[self.song.id]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Di Waktu Pagi')
        self.assertContains(response, 'NKB 12')
        self.assertContains(response, 'Di waktu pagi aku bersyukur')
        self.assertContains(response, 'read__eyebrow')

    # --- the song header's citation (spec 126) ---
    #
    # `assertContains(response, 'NKB 12')` cannot pin these: the sidebar row already
    # prints that reference, so the assertion passes whichever name the *header* uses.
    # These read the header paragraph itself.

    def _eyebrow(self, response):
        match = re.search(
            r'<p class="read__eyebrow" id="readEyebrow"[^>]*>([^<]*)</p>',
            response.content.decode())
        if not match:
            self.fail('the song page has no header paragraph')
        return match.group(1)

    def test_song_detail_header_cites_the_short_songbook_reference(self):
        response = self.client.get(reverse('web-song', args=[self.song.id]))
        self.assertEqual(self._eyebrow(response), 'NKB 12')

    def test_a_sub_number_follows_the_short_reference(self):
        sub = songs.Song.objects.create(
            book=self.nkb, number=12, sub_number='b', title='Di Waktu Pagi, bait kedua')
        response = self.client.get(reverse('web-song', args=[sub.id]))
        self.assertEqual(self._eyebrow(response), 'NKB 12B')

    def test_an_unnumbered_hymn_song_shows_the_reference_alone(self):
        legacy = songs.Song.objects.create(book=self.nkb, number=None, title='Tanpa Nomor')
        response = self.client.get(reverse('web-song', args=[legacy.id]))
        self.assertEqual(self._eyebrow(response), 'NKB')

    def test_song_detail_header_falls_back_to_the_full_songbook_name(self):
        book = songs.Book.objects.create(
            name='Kidung Tanpa Singkatan', short_name='', is_hymn_book=True)
        numbered = songs.Song.objects.create(book=book, number=4, title='Lagu Empat')
        response = self.client.get(reverse('web-song', args=[numbered.id]))
        self.assertEqual(self._eyebrow(response), 'Kidung Tanpa Singkatan 4')

    def test_song_detail_tab_title_uses_the_short_reference(self):
        response = self.client.get(reverse('web-song', args=[self.song.id]))
        self.assertEqual(response.context['page_title'], 'NKB 12 — Multimedia GKPS Klender')

    def test_an_ordinary_songbook_header_keeps_its_full_name(self):
        ordinary_song = self.harian.song_set.order_by('title').first()
        response = self.client.get(reverse('web-song', args=[ordinary_song.id]))
        self.assertEqual(self._eyebrow(response), 'Kidung Harian')

    def test_an_ordinary_songbook_with_a_short_name_still_shows_its_full_name(self):
        book = songs.Book.objects.create(name='Kidung Harian Baru', short_name='KH')
        song = songs.Song.objects.create(book=book, title='Zebra Baru')
        response = self.client.get(reverse('web-song', args=[song.id]))
        self.assertEqual(self._eyebrow(response), 'Kidung Harian Baru')

    # --- the Project control (spec 193) ---

    def test_song_page_draws_project_control(self):
        response = self.client.get(reverse('web-song', args=[self.song.pk]))
        self.assertContains(response, 'data-project-goto')
        self.assertContains(response, f'data-goto-song="{self.song.pk}"')
        self.assertContains(response, 'aria-label="Project"')

    def test_bible_chapter_draws_project_control_beside_the_switch(self):
        response = self.client.get(reverse('web-bible-chapter', args=[self.mat.pk, 5]))
        self.assertContains(response, 'data-project-goto')
        self.assertContains(response, f'data-goto-book="{self.mat.pk}"')
        self.assertContains(response, 'data-goto-chapter="5"')
        self.assertContains(response, 'data-goto-edition="TB"')
        html = response.content.decode()
        self.assertLess(html.index('id="langSim"'), html.index('data-project-goto'),
                        'the control sits right of the translation switch')

    def test_project_control_is_absent_where_it_has_nothing_to_say(self):
        # NKB 13 holds no verses: a detour with nothing to paint is not offered.
        self.assertNotContains(self.client.get(reverse('web-song', args=[self.next_song.pk])),
                               'data-project-goto')
        # A book landing names no chapter to paint.
        self.assertNotContains(self.client.get(reverse('web-bible-book', args=[self.mat.pk])),
                               'data-project-goto')
        # The landing Bible page has neither chapter nor control.
        self.assertNotContains(self.client.get(reverse('web-bible')),
                               'data-project-goto')

    def test_the_bible_control_carries_the_shown_edition(self):
        response = self.client.get(
            reverse('web-bible-chapter', args=[self.mat.pk, 5]), {'ed': 'tb'})
        self.assertContains(response, 'data-goto-edition="TB"')

    def test_deleted_song_is_hidden_from_song_detail_and_search(self):
        self.next_song.delete()
        detail = self.client.get(reverse('web-song', args=[self.next_song.pk]))
        search = self.client.get(reverse('web-search'), {'q': 'Di Waktu Malam'})
        self.assertEqual(detail.status_code, 404)
        self.assertFalse(any(
            row['url'] == reverse('web-song', args=[self.next_song.pk])
            for group in search.context['result_groups'] for row in group['rows']))

    def test_deleted_songbook_is_hidden_with_its_songs(self):
        self.nkb.delete()
        self.assertNotContains(self.client.get(reverse('web-books')), 'Nyanyikanlah Kidung Baru')
        self.assertEqual(self.client.get(reverse('web-book', args=[self.nkb.pk])).status_code, 404)
        self.assertEqual(self.client.get(reverse('web-song', args=[self.song.pk])).status_code, 404)

    def test_deleted_verse_is_hidden_from_song_detail_and_search(self):
        self.song.verse_set.get(number=1).delete()
        detail = self.client.get(reverse('web-song', args=[self.song.pk]))
        search = self.client.get(reverse('web-search'), {'q': 'aku bersyukur'})
        self.assertNotContains(detail, 'Di waktu pagi aku bersyukur')
        self.assertNotContains(search, 'Di Waktu Pagi')

    def test_unknown_song_is_404(self):
        self.assertEqual(self.client.get(reverse('web-song', args=[9999])).status_code, 404)

    def test_unknown_book_is_404(self):
        self.assertEqual(self.client.get(reverse('web-book', args=[9999])).status_code, 404)

    # --- Tata Ibadah ---

    def test_tatib_service_renders_order(self):
        response = self.client.get(reverse('web-tatib-service', args=[self.service.id]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Nyanyian Pembukaan')
        self.assertContains(response, '23 Agu 2026')
        self.assertContains(response, 'tatib__sp')   # speaker marks
        self.assertContains(response, 'tatib__eos')  # quiet end-of-section note

    def test_tatib_service_header_uses_full_indonesian_month_name(self):
        response = self.client.get(reverse('web-tatib-service', args=[self.service.id]))
        self.assertContains(response,
                            '<p class="read__eyebrow" id="readEyebrow">23 Agustus 2026</p>',
                            html=True)

    def test_undated_tatib_header_keeps_its_label(self):
        service = tatib.TataIbadah.objects.create(name='Recurring service', date=None)
        response = self.client.get(reverse('web-tatib-service', args=[service.pk]))
        self.assertContains(response,
                            '<p class="read__eyebrow" id="readEyebrow">Tata Ibadah</p>',
                            html=True)

    def test_tatib_service_and_template_emit_distinct_page_kind_and_preserve_data_kind(self):
        service_resp = self.client.get(reverse('web-tatib-service', args=[self.service.id]))
        self.assertContains(service_resp, 'data-page-kind="service"')
        self.assertContains(service_resp, 'data-kind="tatib"')

        template = tatib.TataIbadah.objects.create(name='Template Ibadah', date=None, is_active=True)
        template_resp = self.client.get(reverse('web-tatib-service', args=[template.pk]))
        self.assertEqual(template_resp.status_code, 200)
        self.assertContains(template_resp, 'data-page-kind="template"')
        self.assertContains(template_resp, 'data-kind="tatib"')
        self.assertContains(template_resp, f'data-page-id="{template.pk}"')
        self.assertContains(template_resp, f'data-page-version="{template.version}"')

    def test_tatib_list_buckets_its_services_by_age(self):
        """The panel asks how old a service is, not which month it fell in (spec 132)."""
        today = date(2026, 10, 25)
        for name, day in (('Hari ini', today),
                          ('Dua bulan lagi', today + timedelta(days=60)),
                          ('Minggu depan', today + timedelta(days=7)),
                          ('Sepuluh hari lalu', today - timedelta(days=10)),
                          ('Sebulan lebih', today - timedelta(days=40)),
                          ('Tahun lalu', date(2025, 12, 24))):
            tatib.TataIbadah.objects.create(name=name, date=day, is_active=True)
        with patch('multimedia.web.reading.date_buckets.present_day', return_value=today):
            response = self.client.get(reverse('web-tatib'))
        groups = response.context['tatib_groups']
        self.assertEqual([(group['key'], group['label']) for group in groups], [
            ('upcoming', 'Upcoming'),
            ('last-30-days', 'Last 30 days'),
            ('earlier-this-year', 'Earlier this year'),
            ('older', 'Older'),
        ])
        self.assertEqual([row['name'] for row in groups[0]['services']],
                         ['Hari ini', 'Dua bulan lagi', 'Minggu depan'])
        self.assertEqual([row['name'] for row in groups[1]['services']], ['Sepuluh hari lalu'])
        self.assertEqual([row['name'] for row in groups[2]['services']],
                         ['Sebulan lebih', 'Ibadah Minggu III'])
        self.assertEqual([row['name'] for row in groups[3]['services']], ['Tahun lalu'])
        html = response.content.decode()
        self.assertIn('<h3 class="group__head">Upcoming</h3>', html)
        self.assertIn('data-bucket="upcoming"', html)
        self.assertNotIn('Agustus 2026', html)          # the month heading is gone
        self.assertNotIn('data-month=', html)

    def test_tatib_list_draws_no_heading_for_a_bucket_without_rows(self):
        today = date(2026, 8, 24)                      # the fixture service is one day back
        with patch('multimedia.web.reading.date_buckets.present_day', return_value=today):
            response = self.client.get(reverse('web-tatib'))
        self.assertEqual([group['label'] for group in response.context['tatib_groups']],
                         ['Last 30 days'])
        html = response.content.decode()
        self.assertEqual(html.count('class="group__head"'), 1)
        self.assertNotIn('data-bucket="upcoming"', html)

    def test_a_today_row_carries_the_today_badge_and_no_other_row_does(self):
        """Spec 132: today leads Upcoming, and the badge is what says why."""
        today = date(2026, 10, 25)
        tatib.TataIbadah.objects.create(
            name='Hari Ini', date=today, is_active=True)
        tatib.TataIbadah.objects.create(
            name='Besok', date=today + timedelta(days=1), is_active=True)
        with patch('multimedia.web.reading.date_buckets.present_day', return_value=today):
            html = self.client.get(reverse('web-tatib')).content.decode()
        self.assertEqual(html.count('<span class="book__today">Today</span>'), 1)
        self.assertIn('aria-label="Hari Ini (25 Okt 2026) — today"', html)
        self.assertIn('aria-label="Besok (26 Okt 2026)"', html)
        self.assertIn('aria-label="Ibadah Minggu III (23 Agu 2026)"', html)


@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class MaintenanceModeTests(TestCase):
    """The site root shows a maintenance notice while MAINTENANCE_MODE is on."""

    @classmethod
    def setUpTestData(cls):
        cls.book = songs.Book.objects.create(
            name='Nyanyikanlah Kidung Baru', short_name='NKB', is_hymn_book=True)

    @override_settings(MAINTENANCE_MODE=True)
    def test_root_shows_maintenance_when_on(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 503)
        self.assertIn('Retry-After', response)
        self.assertContains(response, 'pemeliharaan', status_code=503)
        self.assertContains(response, 'noindex', status_code=503)
        self.assertNotContains(response, 'name="q"', status_code=503)

    @override_settings(MAINTENANCE_MODE=False)
    def test_root_shows_home_when_off(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'name="q"')
        self.assertContains(response, 'Search Alkitab, Kidung, and Tata Ibadah')

    @override_settings(MAINTENANCE_MODE=True)
    def test_other_surfaces_unaffected(self):
        for url in ('/songs/', '/tatib/'):
            with self.subTest(url=url):
                self.assertNotEqual(self.client.get(url).status_code, 503)


@override_settings(DEBUG=False, STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class ErrorPageTests(TestCase):
    """Site-wide custom error pages (spec 294): honest statuses in the design
    language for browser navigations, JSON detail for machine requests."""

    def setUp(self):
        self.factory = RequestFactory()

    def test_unknown_address_answers_custom_404_to_a_browser_navigation(self):
        response = self.client.get('/no-such-page/', HTTP_ACCEPT='text/html')
        self.assertEqual(response.status_code, 404)
        content = response.content.decode()
        self.assertIn('Page not found', content)
        self.assertIn('The address you opened does not exist on this site.', content)
        self.assertIn('Back to home', content)
        self.assertIn('href="/"', content)
        self.assertNotIn('Django tried these URL patterns', content)

    def test_error_on_home_path_omits_back_to_home_link(self):
        """Spec 301 FR-004: an error answered for `/` itself carries no way
        home — the link would only reload the page being viewed."""
        from multimedia.web import errors
        request = self.factory.get('/', HTTP_ACCEPT='text/html')
        response = errors.server_error(request)
        self.assertEqual(response.status_code, 500)
        content = response.content.decode()
        self.assertIn('Something went wrong', content)
        self.assertNotIn('Back to home', content)
        self.assertNotIn('error__home', content)

    def test_error_off_home_path_keeps_back_to_home_link(self):
        """Spec 301 FR-004: off-home errors keep the link exactly as spec 294
        shipped it."""
        from multimedia.web import errors
        request = self.factory.get('/no-such-page/', HTTP_ACCEPT='text/html')
        response = errors.page_not_found(request, exception=Http404())
        self.assertEqual(response.status_code, 404)
        content = response.content.decode()
        self.assertIn('Back to home', content)
        self.assertIn('href="/"', content)

    def test_page_not_found_handler_answers_custom_404_for_a_view_raised_404(self):
        from multimedia.web import errors
        request = self.factory.get('/', HTTP_ACCEPT='text/html')
        response = errors.page_not_found(request, exception=Http404())
        self.assertEqual(response.status_code, 404)
        content = response.content.decode()
        self.assertIn('Page not found', content)
        self.assertIn('>404<', content)

    def test_server_error_handler_answers_custom_500_without_leaking(self):
        from multimedia.web import errors
        request = self.factory.get('/', HTTP_ACCEPT='text/html')
        response = errors.server_error(request)
        self.assertEqual(response.status_code, 500)
        content = response.content.decode()
        self.assertIn('Something went wrong', content)
        self.assertIn('>500<', content)
        for leaked in ('Traceback', 'RuntimeError', 'SECRET_KEY', 'DJANGO_SETTINGS_MODULE'):
            self.assertNotIn(leaked, content)

    def _handler_response(self, handler, **kwargs):
        from multimedia.web import errors
        request = self.factory.get('/', HTTP_ACCEPT='text/html')
        return handler(request, **kwargs)

    def test_permission_denied_handler_answers_custom_403(self):
        from django.core.exceptions import PermissionDenied
        from multimedia.web import errors
        response = self._handler_response(errors.permission_denied, exception=PermissionDenied())
        self.assertEqual(response.status_code, 403)
        content = response.content.decode()
        self.assertIn('Access denied', content)
        self.assertIn('You do not have permission to view this page.', content)
        self.assertIn('>403<', content)

    def test_bad_request_handler_answers_custom_400(self):
        from multimedia.web import errors
        response = self._handler_response(errors.bad_request)
        self.assertEqual(response.status_code, 400)
        content = response.content.decode()
        self.assertIn('Bad request', content)
        self.assertIn('The request sent could not be understood.', content)
        self.assertIn('>400<', content)

    def test_gone_handler_answers_custom_410(self):
        from multimedia.web import errors
        response = self._handler_response(errors.gone)
        self.assertEqual(response.status_code, 410)
        content = response.content.decode()
        self.assertIn('Gone', content)
        self.assertIn('This page is no longer available on this site.', content)
        self.assertIn('>410<', content)

    def test_csrf_refusal_answers_custom_403(self):
        client = Client(enforce_csrf_checks=True)
        response = client.post('/', HTTP_ACCEPT='text/html')
        self.assertEqual(response.status_code, 403)
        content = response.content.decode()
        self.assertIn('Access denied', content)
        self.assertIn('You do not have permission to view this page.', content)

    def test_unmatched_api_address_answers_json_detail_not_html(self):
        response = self.client.get('/api/no-such-thing/', HTTP_ACCEPT='application/json')
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json(), {'detail': 'Not found.'})
        self.assertIn('application/json', response['Content-Type'])

    @override_settings(DEBUG=True)
    def test_debug_on_still_answers_djangos_technical_404(self):
        response = self.client.get('/no-such-page/', HTTP_ACCEPT='text/html')
        self.assertEqual(response.status_code, 404)
        content = response.content.decode()
        self.assertIn('Page not found at /no-such-page/', content)
        self.assertNotIn('Back to home', content)

    def test_non_browser_request_answers_json_detail(self):
        for accept in ('application/json', '*/*'):
            with self.subTest(accept=accept):
                response = self.client.get('/no-such-page/', HTTP_ACCEPT=accept)
                self.assertEqual(response.status_code, 404)
                self.assertEqual(response.json(), {'detail': 'Not found.'})


@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class PublicEndpointTests(TestCase):
    """Core public operational and discovery endpoints (spec 297, routing R5)."""

    def test_healthz_answers_ok_without_db_queries(self):
        with self.assertNumQueries(0):
            response = self.client.get('/healthz')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'].split(';', 1)[0], 'application/json')
        self.assertEqual(response['Cache-Control'], 'no-store')
        self.assertEqual(response.json(), {'status': 'ok'})

    @override_settings(MAINTENANCE_MODE=True)
    def test_healthz_stays_ok_during_maintenance_mode(self):
        self.assertEqual(self.client.get('/').status_code, 503)
        response = self.client.get('/healthz')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {'status': 'ok'})

    @override_settings(
        DEBUG=False,
        ALLOWED_HOSTS=['multimedia-gkps-klender.up.railway.app'],
    )
    def test_healthz_accepts_railway_healthcheck_host_when_allowed_hosts_restricted(self):
        health = self.client.get('/healthz', HTTP_HOST='healthcheck.railway.app')
        self.assertEqual(health.status_code, 200)
        self.assertEqual(health.json(), {'status': 'ok'})
        other = self.client.get('/', HTTP_HOST='healthcheck.railway.app')
        self.assertEqual(other.status_code, 400)

    def test_status_answers_200_with_version_and_db_ok(self):
        expected_version = (settings.BASE_DIR / 'VERSION').read_text(encoding='utf-8').strip()
        response = self.client.get('/status')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'].split(';', 1)[0], 'application/json')
        self.assertEqual(response['Cache-Control'], 'no-store')
        self.assertEqual(response.json(), {
            'status': 'ok',
            'version': expected_version,
            'maintenance': False,
            'checks': {'database': 'ok'},
        })

    def test_status_answers_503_degraded_without_leaking_when_db_fails(self):
        expected_version = (settings.BASE_DIR / 'VERSION').read_text(encoding='utf-8').strip()
        with patch(
            'multimedia.public_endpoints.connection.cursor',
            side_effect=OperationalError('secret-dsn-password-xyz@db.internal'),
        ):
            response = self.client.get('/status')
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response['Cache-Control'], 'no-store')
        self.assertEqual(response.json(), {
            'status': 'degraded',
            'version': expected_version,
            'maintenance': False,
            'checks': {'database': 'error'},
        })
        body = response.content.decode()
        self.assertNotIn('secret-dsn-password-xyz', body)
        self.assertNotIn('db.internal', body)
        self.assertNotIn('OperationalError', body)

    @override_settings(MAINTENANCE_MODE=True)
    def test_status_reflects_maintenance_mode_flag(self):
        response = self.client.get('/status')
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()['maintenance'])
        self.assertEqual(response.json()['status'], 'ok')

    def test_robots_txt_disallows_all_by_default(self):
        response = self.client.get('/robots.txt')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'text/plain; charset=utf-8')
        self.assertEqual(response['Cache-Control'], 'public, max-age=3600')
        text = response.content.decode('utf-8')
        self.assertEqual(text, 'User-agent: *\nDisallow: /\n')
        self.assertNotIn('Sitemap:', text)

    @override_settings(SITE_INDEXABLE=True, ALLOWED_HOSTS=['multimedia-gkps-klender.up.railway.app'])
    def test_robots_txt_scopes_public_paths_and_sitemap_when_indexable(self):
        response = self.client.get(
            '/robots.txt',
            HTTP_HOST='multimedia-gkps-klender.up.railway.app',
            HTTP_X_FORWARDED_PROTO='https',
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'text/plain; charset=utf-8')
        self.assertEqual(response['Cache-Control'], 'public, max-age=3600')
        lines = response.content.decode('utf-8').splitlines()
        for expected in (
            'User-agent: *',
            'Allow: /',
            'Allow: /bible/',
            'Allow: /songs/',
            'Disallow: /tatib/',
            'Disallow: /admin/',
            'Disallow: /api/',
            'Disallow: /editor/',
            'Disallow: /obs/',
            'Disallow: /projector',
            'Disallow: /media-library/',
            'Disallow: /freshness/',
            'Disallow: /archive/',
            'Disallow: /search',
            'Sitemap: https://multimedia-gkps-klender.up.railway.app/sitemap.xml',
        ):
            self.assertIn(expected, lines)

    def test_sitemap_xml_answers_404_when_not_indexable(self):
        response = self.client.get('/sitemap.xml')
        self.assertEqual(response.status_code, 404)

    @override_settings(SITE_INDEXABLE=True, ALLOWED_HOSTS=['multimedia-gkps-klender.up.railway.app'])
    def test_sitemap_xml_lists_active_bible_and_song_urls_only(self):
        book = bible.Book.objects.create(name='Mat', testament='new', number_of_chapters=2)
        active_book = songs.Book.objects.create(
            name='Kidung Jemaat', short_name='KJ', is_hymn_book=True)
        active_song = songs.Song.objects.create(book=active_book, number=1, title='Aktif')
        deleted_song = songs.Song.objects.create(
            book=active_book, number=2, title='Terhapus', is_deleted=True)
        deleted_book = songs.Book.objects.create(
            name='Buku Terhapus', short_name='BT', is_deleted=True)
        orphan_song = songs.Song.objects.create(
            book=deleted_book, number=1, title='Aktif Di Buku Terhapus', is_deleted=False)
        service = tatib.TataIbadah.objects.create(
            name='Ibadah Minggu', date=date(2026, 12, 15))

        response = self.client.get(
            '/sitemap.xml',
            HTTP_HOST='multimedia-gkps-klender.up.railway.app',
            HTTP_X_FORWARDED_PROTO='https',
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'application/xml; charset=utf-8')
        self.assertEqual(response['Cache-Control'], 'public, max-age=3600')

        root = ET.fromstring(response.content)
        ns = {'sm': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
        urls = {
            url_el.findtext('sm:loc', default='', namespaces=ns): url_el.findtext(
                'sm:lastmod', default=None, namespaces=ns)
            for url_el in root.findall('sm:url', ns)
        }
        origin = 'https://multimedia-gkps-klender.up.railway.app'
        for expected in (
            f'{origin}/',
            f'{origin}/bible/',
            f'{origin}/bible/{book.id}/',
            f'{origin}/bible/{book.id}/1/',
            f'{origin}/bible/{book.id}/2/',
            f'{origin}/songs/',
            f'{origin}/songs/book/{active_book.id}/',
            f'{origin}/songs/{active_song.id}/',
        ):
            self.assertIn(expected, urls)
        song_lastmod = urls[f'{origin}/songs/{active_song.id}/']
        self.assertIsNotNone(song_lastmod)
        datetime.fromisoformat(song_lastmod.replace('Z', '+00:00'))

        for excluded in (
            f'{origin}/songs/{deleted_song.id}/',
            f'{origin}/songs/book/{deleted_book.id}/',
            f'{origin}/songs/{orphan_song.id}/',
            f'{origin}/tatib/',
            f'{origin}/tatib/{service.id}/',
        ):
            self.assertNotIn(excluded, urls)

    def test_favicon_serves_ico_bytes_directly_without_db_queries(self):
        with self.assertNumQueries(0):
            response = self.client.get('/favicon.ico')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'image/x-icon')
        self.assertEqual(response['Cache-Control'], 'public, max-age=86400')
        self.assertEqual(response.content[:4], b'\x00\x00\x01\x00')
        expected = (settings.BASE_DIR / 'static' / 'assets' / 'favicon.ico').read_bytes()
        self.assertEqual(response.content, expected)

    @override_settings(ALLOWED_HOSTS=['multimedia-gkps-klender.up.railway.app'])
    def test_security_txt_answers_rfc9116_document(self):
        response = self.client.get(
            '/.well-known/security.txt',
            HTTP_HOST='multimedia-gkps-klender.up.railway.app',
            HTTP_X_FORWARDED_PROTO='https',
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'text/plain; charset=utf-8')
        self.assertEqual(response['Cache-Control'], 'public, max-age=86400')
        lines = response.content.decode('utf-8').splitlines()
        self.assertEqual(lines, [
            'Contact: mailto:ronaldsumbayak611@gmail.com',
            'Contact: https://github.com/rsmbyk/multimedia-gkps-klender/security/advisories/new',
            'Expires: 2027-12-31T23:59:59.000Z',
            'Preferred-Languages: id, en',
            'Canonical: https://multimedia-gkps-klender.up.railway.app/.well-known/security.txt',
        ])

    @override_settings(SITE_INDEXABLE=True)
    def test_endpoints_reject_non_get_head_methods_with_405(self):
        routes = (
            '/healthz',
            '/status',
            '/robots.txt',
            '/sitemap.xml',
            '/favicon.ico',
            '/.well-known/security.txt',
        )
        for route in routes:
            for method in ('post', 'put', 'patch', 'delete'):
                with self.subTest(route=route, method=method):
                    response = getattr(self.client, method)(route)
                    self.assertEqual(response.status_code, 405)
                    allow = {m.strip() for m in response['Allow'].split(',')}
                    self.assertIn('GET', allow)
                    self.assertIn('HEAD', allow)

    @override_settings(SITE_INDEXABLE=True)
    def test_endpoints_support_head_with_empty_body(self):
        routes = (
            '/healthz',
            '/status',
            '/robots.txt',
            '/sitemap.xml',
            '/favicon.ico',
            '/.well-known/security.txt',
        )
        for route in routes:
            with self.subTest(route=route):
                get_resp = self.client.get(route)
                head_resp = self.client.head(route)
                self.assertEqual(head_resp.status_code, 200)
                self.assertEqual(head_resp.content, b'')
                self.assertEqual(head_resp['Content-Type'], get_resp['Content-Type'])
                self.assertEqual(head_resp['Cache-Control'], get_resp['Cache-Control'])

    @override_settings(SITE_INDEXABLE=True)
    def test_trailing_slash_variants_answer_404(self):
        routes = (
            '/healthz/',
            '/status/',
            '/robots.txt/',
            '/sitemap.xml/',
            '/favicon.ico/',
            '/.well-known/security.txt/',
        )
        for route in routes:
            with self.subTest(route=route):
                self.assertEqual(self.client.get(route).status_code, 404)

    @override_settings(SITE_INDEXABLE=True, ALLOWED_HOSTS=['multimedia-gkps-klender.up.railway.app'])
    def test_absolute_urls_honour_forwarded_https_proto(self):
        kwargs = {
            'HTTP_HOST': 'multimedia-gkps-klender.up.railway.app',
            'HTTP_X_FORWARDED_PROTO': 'https',
        }
        robots = self.client.get('/robots.txt', **kwargs).content.decode('utf-8')
        sitemap = self.client.get('/sitemap.xml', **kwargs).content.decode('utf-8')
        security = self.client.get('/.well-known/security.txt', **kwargs).content.decode('utf-8')
        self.assertIn('Sitemap: https://multimedia-gkps-klender.up.railway.app/sitemap.xml', robots)
        self.assertIn('<loc>https://multimedia-gkps-klender.up.railway.app/</loc>', sitemap)
        self.assertIn(
            'Canonical: https://multimedia-gkps-klender.up.railway.app/.well-known/security.txt',
            security,
        )


@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class EditorViewTests(TestCase):
    """Sidebar editors (spec 005): the forms, the endpoints, and the two gates."""

    @classmethod
    def setUpTestData(cls):
        cls.nkb = songs.Book.objects.create(
            name='Nyanyikanlah Kidung Baru', short_name='NKB', is_hymn_book=True)
        songs.Song.objects.create(book=cls.nkb, number=12, title='Di Waktu Pagi')
        cls.harian = songs.Book.objects.create(
            name='Kidung Harian', short_name='KH', is_hymn_book=False)
        cls.service = tatib.TataIbadah.objects.create(
            name='Ibadah Minggu III', date=date(2026, 8, 23), is_active=True)
        tatib.TataIbadahItem.objects.create(
            tatib=cls.service, item_type=tatib.TataIbadahItemType.TEXT,
            title='Nyanyian Pembukaan', text='KJ 120', order_number=1)

    def new_url(self, kind):
        return reverse('web-editor-new', kwargs={'kind': kind})

    def save_url(self, kind, pk=None):
        if pk:
            return reverse('web-editor-save', kwargs={'kind': kind, 'pk': pk})
        return reverse('web-editor-save-new', kwargs={'kind': kind})

    # --- the form fragment ---

    def test_new_songbook_form_omits_language_and_hidden_metadata(self):
        response = self.client.get(self.new_url('songbook'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'name="name"')
        for field in ('lang', 'short_name', 'is_hymn_book'):
            self.assertNotContains(response, 'name="%s"' % field)
        self.assertContains(response, 'csrfmiddlewaretoken')
        self.assertContains(response, 'New songbook')

    def test_edit_form_is_prefilled(self):
        response = self.client.get(
            reverse('web-editor-edit', kwargs={'kind': 'songbook', 'pk': self.harian.pk}))
        self.assertContains(response, 'value="Kidung Harian"')
        self.assertNotContains(response, 'name="lang"')
        self.assertContains(response, 'name="name"')
        self.assertContains(response, 'csrfmiddlewaretoken')

    def test_new_song_form_carries_its_songbook_id_to_save(self):
        response = self.client.get(self.new_url('song'), {'book': self.harian.pk})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, f'name="book" value="{self.harian.pk}"')

    def test_tatib_forms_render_hidden_iso_value_and_custom_date_picker(self):
        response = self.client.get(self.new_url('tatib'))
        self.assertContains(response, 'name="date"')
        self.assertContains(response, 'data-date-picker-value')
        self.assertContains(response, 'data-date-picker-trigger')
        self.assertContains(response, 'data-date-picker-calendar')
        self.assertNotContains(response, 'type="date"')

    def test_tatib_create_and_edit_forms_omit_legacy_and_activation_fields(self):
        for url in (self.new_url('tatib'), reverse(
                'web-editor-edit', kwargs={'kind': 'tatib', 'pk': self.service.pk})):
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 200)
                self.assertContains(response, 'name="name"')
                self.assertContains(response, 'name="date"')
                for field in ('first_title', 'first_text', 'is_active'):
                    self.assertNotContains(response, 'name="%s"' % field)

    def test_unknown_kind_is_404(self):
        self.assertEqual(self.client.get(self.new_url('bible')).status_code, 404)

    # --- songbooks ---

    def test_create_songbook_ignores_hidden_metadata_and_forged_language(self):
        response = self.client.post(self.save_url('songbook'), {
            'name': 'Kidung Baru', 'short_name': 'KB', 'lang': 'forged',
            'is_hymn_book': 'on'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['kind'], 'songbook')
        book = songs.Book.objects.get(name='Kidung Baru')
        self.assertEqual(book.short_name, '')
        self.assertFalse(book.is_hymn_book)

    def test_editing_a_songbook_ignores_forged_language_and_hidden_values(self):
        response = self.client.post(
            self.save_url('songbook', self.harian.pk),
            {'name': 'Kidung Harian Baru', 'short_name': 'FORGED',
             'is_hymn_book': 'on', 'lang': 'forged'})
        self.assertEqual(response.status_code, 200, response.content[:400])
        self.harian.refresh_from_db()
        self.assertEqual(self.harian.name, 'Kidung Harian Baru')
        self.assertEqual(self.harian.short_name, 'KH')
        self.assertFalse(self.harian.is_hymn_book)

    def test_deleted_songbook_and_song_targets_cannot_be_edited_or_created_into(self):
        deleted_book = songs.Book.objects.create(
            name='Deleted editor book', short_name='DEB')
        deleted_song = songs.Song.objects.create(book=self.harian, title='Deleted editor song')
        deleted_book_song = songs.Song.objects.create(book=deleted_book, title='Child song')
        deleted_book.delete()
        deleted_song.delete()

        self.assertEqual(self.client.get(reverse(
            'web-editor-edit', kwargs={'kind': 'songbook', 'pk': deleted_book.pk})).status_code, 404)
        self.assertEqual(self.client.post(self.save_url('songbook', deleted_book.pk), {
            'name': 'Restored by edit', 'short_name': 'DEB', 'lang': 'forged',
        }).status_code, 404)
        self.assertEqual(self.client.get(reverse(
            'web-editor-edit', kwargs={'kind': 'song', 'pk': deleted_song.pk})).status_code, 404)
        self.assertEqual(self.client.post(self.save_url('song', deleted_song.pk), {
            'title': 'Restored by edit',
        }).status_code, 404)
        self.assertEqual(self.client.post(self.save_url('song'), {
            'book': deleted_book.pk, 'title': 'Created under deleted book',
        }).status_code, 404)
        self.assertFalse(songs.Song.objects.filter(title='Created under deleted book').exists())
        self.assertTrue(songs.Song.objects.filter(pk=deleted_book_song.pk).exists())

    def test_hymn_songbook_cannot_be_edited(self):
        self.assertEqual(self.client.get(reverse(
            'web-editor-edit', kwargs={'kind': 'songbook', 'pk': self.nkb.pk})).status_code, 404)
        self.assertEqual(self.client.post(self.save_url('songbook', self.nkb.pk), {
            'name': 'Changed', 'short_name': 'NKB', 'lang': 'forged'}).status_code, 404)

    # --- songs ---

    def test_create_song_in_the_open_songbook(self):
        response = self.client.post(self.save_url('song'), {
            'book': self.harian.pk, 'title': 'Lagu Baru'})
        self.assertEqual(response.status_code, 200)
        self.assertTrue(songs.Song.objects.filter(book=self.harian, title='Lagu Baru').exists())

    def test_a_hymn_book_refuses_new_songs_entirely(self):
        # A hymn corpus is published work: no new songs, with a number or without.
        response = self.client.post(self.save_url('song'), {
            'book': self.nkb.pk, 'title': 'Hymn Baru'})
        self.assertEqual(response.status_code, 404)
        self.assertFalse(songs.Song.objects.filter(title='Hymn Baru').exists())

    def test_song_without_a_songbook_is_404(self):
        self.assertEqual(self.client.get(self.new_url('song')).status_code, 404)

    def test_a_hymn_song_cannot_be_edited(self):
        song = songs.Song.objects.get(book=self.nkb, number=12)
        self.assertEqual(self.client.get(reverse(
            'web-editor-edit', kwargs={'kind': tatib.ServiceEntryKind.SONG, 'pk': song.pk})).status_code, 404)

    def test_editing_a_free_song(self):
        song = songs.Song.objects.create(book=self.harian, title='Alpha')
        response = self.client.post(self.save_url('song', song.pk), {
            'title': 'Alpha Baru'})
        self.assertEqual(response.status_code, 200, response.content[:400])
        song.refresh_from_db()
        self.assertEqual(song.title, 'Alpha Baru')

    # --- Tata Ibadah ---

    def test_create_tatib_ignores_legacy_fields_and_uses_active_default(self):
        response = self.client.post(self.save_url('tatib'), {
            'name': 'Ibadah Baru', 'date': '2026-11-01', 'is_active': '',
            'first_title': 'Pembukaan', 'first_text': 'KJ 1'})
        self.assertEqual(response.status_code, 200, response.content[:400])
        service = tatib.TataIbadah.objects.get(name='Ibadah Baru')
        self.assertTrue(service.is_active)
        self.assertEqual(service.tataibadahitem_set.count(), 0)

    def test_edit_tatib_ignores_activation_post_and_preserves_existing_state(self):
        inactive_service = tatib.TataIbadah.objects.create(
            name='Inactive service', date=date(2026, 8, 30), is_active=False)
        response = self.client.post(self.save_url('tatib', self.service.pk), {
            'name': 'Ibadah Minggu IV', 'date': '2026-08-30', 'is_active': ''})
        self.assertEqual(response.status_code, 200, response.content[:400])
        self.service.refresh_from_db()
        self.assertEqual(self.service.name, 'Ibadah Minggu IV')
        self.assertTrue(self.service.is_active)

        # Spec 167: a normal Tata Ibadah never loses its date through an edit. The type
        # is chosen once, so the empty date is refused and the row keeps what it had.
        response = self.client.post(self.save_url('tatib', inactive_service.pk), {
            'name': 'Inactive service edited', 'date': '', 'is_active': 'on'})
        self.assertEqual(response.status_code, 400, response.content[:400])
        inactive_service.refresh_from_db()
        self.assertEqual(inactive_service.name, 'Inactive service')
        self.assertEqual(inactive_service.date, date(2026, 8, 30))
        self.assertFalse(inactive_service.is_active)

    # --- the gates ---

    def test_csrf_is_enforced(self):
        strict = Client(enforce_csrf_checks=True)
        response = strict.post(self.save_url('songbook'), {
            'name': 'X', 'short_name': 'X', 'lang': 'forged'})
        self.assertEqual(response.status_code, 403)
        self.assertFalse(songs.Book.objects.filter(name='X').exists())

    def test_endpoints_are_post_only(self):
        response = self.client.get(self.save_url('tatib'))
        self.assertEqual(response.status_code, 405)

    def test_login_hook_hides_the_controls_and_refuses_writes(self):
        with self.settings(SIDEBAR_EDITORS_REQUIRE_LOGIN=True):
            page = self.client.get(reverse('web-tatib'))
            self.assertContains(page, 'data-panel="tatib"')       # the sidebar itself
            self.assertNotContains(page, 'editor-add')
            self.assertNotContains(page, 'row-edit')
            self.assertEqual(self.client.get(self.new_url('tatib')).status_code, 403)
            self.assertEqual(self.client.post(self.save_url('tatib'), {'name': 'X'}).status_code, 403)
            self.assertFalse(tatib.TataIbadah.objects.filter(name='X').exists())

    def test_login_hook_lets_staff_through(self):
        staff = User.objects.create_user('editor', password='secret', is_staff=True)
        self.client.force_login(staff)
        with self.settings(SIDEBAR_EDITORS_REQUIRE_LOGIN=True):
            self.assertContains(self.client.get(reverse('web-tatib')), 'editor-add')
        self.assertEqual(self.client.get(self.new_url('tatib')).status_code, 200)

    # --- what the shell renders by default ---

    def test_controls_appear_for_editable_rows_only(self):
        free = self.client.get(reverse('web-book', args=[self.harian.pk]))
        self.assertContains(free, 'data-editor-open="songbook"')
        self.assertContains(free, 'data-editor-open="song"')
        hymn = self.client.get(reverse('web-book', args=[self.nkb.pk]))
        # no row control for its songs (the add button is allowed and carries no id)
        self.assertNotContains(hymn, 'data-editor-open="song" data-editor-id')
        self.assertNotContains(hymn, 'data-editor-id="%d"' % self.nkb.pk)  # its own row

    def test_add_buttons_render_per_section(self):
        self.assertContains(self.client.get(reverse('web-books')),
                            'data-editor-open="songbook"')
        self.assertContains(self.client.get(reverse('web-tatib')),
                            'data-editor-open="tatib"')
        self.assertNotContains(self.client.get(reverse('web-bible')), 'data-editor-open')


class SidebarRecordDeleteTests(TestCase):
    """Sidebar record deletes (spec 190): the confirm fragment and the endpoints."""

    @classmethod
    def setUpTestData(cls):
        cls.nkb = songs.Book.objects.create(
            name='Nyanyikanlah Kidung Baru', short_name='NKB', is_hymn_book=True)
        songs.Song.objects.create(book=cls.nkb, number=12, title='Di Waktu Pagi')
        cls.harian = songs.Book.objects.create(
            name='Kidung Harian', short_name='KH', is_hymn_book=False)
        cls.harian_song = songs.Song.objects.create(book=cls.harian, title='Lagu Harian')
        cls.service = tatib.TataIbadah.objects.create(
            name='Ibadah Minggu Delete', date=date(2026, 8, 23), is_active=True)
        cls.template = tatib.TataIbadah.objects.create(name='Liturgi Template')

    def confirm_url(self, kind, pk):
        return reverse('web-editor-delete-confirm', kwargs={'kind': kind, 'pk': pk})

    def delete_url(self, kind, pk):
        return reverse('web-editor-delete', kwargs={'kind': kind, 'pk': pk})

    def test_confirm_fragment_names_the_record_and_the_noun(self):
        response = self.client.get(self.confirm_url('songbook', self.harian.pk))
        self.assertContains(response, 'Delete songbook')
        self.assertContains(response, 'Kidung Harian')
        self.assertContains(response, 'data-editor-delete-kind="songbook"')
        self.assertContains(response, 'csrfmiddlewaretoken')

    def test_confirm_fragment_uses_the_template_noun(self):
        response = self.client.get(self.confirm_url('template', self.template.pk))
        self.assertContains(response, 'Delete template')
        self.assertNotContains(response, 'Delete Tata Ibadah')

    def test_a_service_is_not_deletable_as_a_template_nor_the_other_way(self):
        self.assertEqual(
            self.client.get(self.confirm_url('template', self.service.pk)).status_code, 404)
        self.assertEqual(
            self.client.get(self.confirm_url('tatib', self.template.pk)).status_code, 404)
        self.assertEqual(
            self.client.post(self.delete_url('template', self.service.pk)).status_code, 404)
        self.assertTrue(
            tatib.TataIbadah.objects.filter(pk=self.service.pk, is_active=True).exists())

    def test_deleting_a_songbook_soft_deletes_it(self):
        response = self.client.post(self.delete_url('songbook', self.harian.pk))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {'ok': True, 'id': self.harian.pk, 'kind': 'songbook'})
        self.harian.refresh_from_db()
        self.assertTrue(self.harian.is_deleted)
        self.assertFalse(songs.Book.objects.active().filter(pk=self.harian.pk).exists())

    def test_deleting_a_song_soft_deletes_it(self):
        response = self.client.post(self.delete_url('song', self.harian_song.pk))
        self.assertEqual(response.status_code, 200)
        self.harian_song.refresh_from_db()
        self.assertTrue(self.harian_song.is_deleted)

    def test_deleting_a_service_deactivates_it(self):
        response = self.client.post(self.delete_url('tatib', self.service.pk))
        self.assertEqual(response.status_code, 200)
        self.service.refresh_from_db()
        self.assertFalse(self.service.is_active)

    def test_deleting_a_template_deactivates_it(self):
        response = self.client.post(self.delete_url('template', self.template.pk))
        self.assertEqual(response.status_code, 200)
        self.template.refresh_from_db()
        self.assertFalse(self.template.is_active)

    def test_hymn_songbook_and_hymn_song_are_not_deletable(self):
        self.assertEqual(self.client.get(
            self.confirm_url('songbook', self.nkb.pk)).status_code, 404)
        self.assertEqual(self.client.post(
            self.delete_url('songbook', self.nkb.pk)).status_code, 404)
        hymn_song = songs.Song.objects.get(book=self.nkb, number=12)
        self.assertEqual(self.client.post(
            self.delete_url('song', hymn_song.pk)).status_code, 404)
        self.assertTrue(songs.Book.objects.filter(pk=self.nkb.pk, is_deleted=False).exists())

    def test_a_song_of_a_deleted_songbook_is_not_deletable(self):
        deleted_book = songs.Book.objects.create(name='Buku Mati', short_name='MT')
        orphan = songs.Song.objects.create(book=deleted_book, title='Anak')
        deleted_book.delete()
        self.assertEqual(self.client.post(
            self.delete_url('song', orphan.pk)).status_code, 404)

    def test_confirm_is_get_only_and_delete_is_post_only(self):
        self.assertEqual(
            self.client.post(self.confirm_url('songbook', self.harian.pk)).status_code, 405)
        self.assertEqual(
            self.client.get(self.delete_url('songbook', self.harian.pk)).status_code, 405)

    def test_unknown_kind_is_404(self):
        self.assertEqual(self.client.get(self.confirm_url('bible', 1)).status_code, 404)


@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class ServiceEntryViewTests(TestCase):
    """The service entry endpoints (spec 006, slice 2).

    Written before the endpoints exist: every one names the URL it expects, so the
    red run is a page of NoReverseMatch until the wiring lands.
    """

    @classmethod
    def setUpTestData(cls):
        cls.tatib = tatib.TataIbadah.objects.create(name='Ibadah Minggu III')

        b_lang = bible.Language.objects.create(name='Indonesia')
        version = bible.Version.objects.create(lang=b_lang, name='Terjemahan Baru', abbreviation='TB')
        book = bible.Book.objects.create(name='Mat', testament='new', number_of_chapters=28)
        cls.matius = bible.BookTranslation.objects.create(
            version=version, book=book, translation='Matius')
        bible.BookTranslation.objects.create(
            version=version, book=bible.Book.objects.create(
                name='Mrk', testament='new', number_of_chapters=16), translation='Markus')
        for number in range(1, 6):
            bible.Verse.objects.create(book_translation=cls.matius, chapter=5, verse=number,
                                       text=f'ayat {number}')

        cls.songbook = songs.Book.objects.create(
            name='Kidung Jemaat', short_name='KJ', is_hymn_book=True)
        cls.song = songs.Song.objects.create(book=cls.songbook, number=152,
                                             title='Ada Kuasa dalam DarahNya')
        for number in (1, 2, 3):
            songs.Verse.objects.create(song=cls.song, number=number, lyric=f'bait {number}')

    def new_url(self, kind):
        return reverse('web-entry-new') + f'?kind={kind}&tatib={self.tatib.pk}'

    def save_new_url(self):
        return reverse('web-entry-save-new') + f'?tatib={self.tatib.pk}'

    def make(self, **fields):
        fields.setdefault('order_number', 1)
        return tatib.ServiceEntry.objects.create(tatib=self.tatib, **fields)

    def html(self):
        return self.client.get(reverse('web-tatib-service',
                                       args=[self.tatib.pk])).content.decode()

    def pane(self):
        return self.html().split('id="readBody"')[1]

    def test_preview_breaks_save_and_reset_without_editing_the_text(self):
        entry = self.make(kind=tatib.ServiceEntryKind.TEXT, title='Prayer',
                          text='one\ntwo\nthree\nfour')
        url = reverse('web-entry-screen-breaks', args=[entry.pk])
        signature = reading_views._text_signature(entry.text)
        response = self.client.post(
            url, data=json.dumps({'breaks': [1, 3], 'text_signature': signature, 'screen_state_signature': reading_views._screen_state_signature(entry)}),
            content_type='application/json')
        self.assertEqual(response.status_code, 200, response.content)
        entry.refresh_from_db()
        self.assertEqual(entry.screen_breaks, [1, 3])
        self.assertEqual(entry.text, 'one\ntwo\nthree\nfour')
        self.assertIn('data-screen-breaks="[1, 3]"', self.html())
        response = self.client.post(
            url, data=json.dumps({'breaks': None, 'text_signature': signature, 'screen_state_signature': reading_views._screen_state_signature(entry)}),
            content_type='application/json')
        self.assertEqual(response.status_code, 200)
        entry.refresh_from_db()
        self.assertIsNone(entry.screen_breaks)

    def test_single_screen_preview_breaks_cross_paragraphs_and_reset(self):
        entry = self.make(kind=tatib.ServiceEntryKind.TEXT, default_screen_mode='single_screen',
                          title='Prayer', text='one\ntwo\n\nthree\nfour')
        html = self.html()
        self.assertIn('data-default-screen-mode="single_screen"', html)
        self.assertIn('data-break-after="2"', html)
        self.assertNotIn('data-break-after="3"', html)
        url = reverse('web-entry-screen-breaks', args=[entry.pk])
        signature = reading_views._text_signature(entry.text)
        for breaks in ([3], [2, 2]):
            response = self.client.post(url, data=json.dumps({
                'breaks': breaks, 'text_signature': signature, 'screen_state_signature': reading_views._screen_state_signature(entry)}),
                content_type='application/json')
            self.assertEqual(response.status_code, 400)
        response = self.client.post(url, data=json.dumps({
            'breaks': [2], 'text_signature': signature, 'screen_state_signature': reading_views._screen_state_signature(entry)}), content_type='application/json')
        self.assertEqual(response.status_code, 200, response.content)
        entry.refresh_from_db()
        self.assertEqual(entry.screen_breaks, [2])
        response = self.client.post(url, data=json.dumps({
            'breaks': None, 'text_signature': signature, 'screen_state_signature': reading_views._screen_state_signature(entry)}), content_type='application/json')
        self.assertEqual(response.status_code, 200)
        entry.refresh_from_db()
        self.assertIsNone(entry.screen_breaks)

    def test_single_screen_breaks_reject_stale_text_and_viewer_changes(self):
        entry = self.make(kind=tatib.ServiceEntryKind.TEXT, default_screen_mode='single_screen',
                          text='one\n\ntwo')
        url = reverse('web-entry-screen-breaks', args=[entry.pk])
        response = self.client.post(url, data=json.dumps({
            'breaks': [1], 'text_signature': 'outdated', 'screen_state_signature': reading_views._screen_state_signature(entry)}),
            content_type='application/json')
        self.assertEqual(response.status_code, 409)
        with override_settings(SIDEBAR_EDITORS_REQUIRE_LOGIN=True):
            self.assertIn('data-can-edit="false"', self.html())
            response = self.client.post(url, data=json.dumps({
                'breaks': [1], 'text_signature': reading_views._text_signature(entry.text), 'screen_state_signature': reading_views._screen_state_signature(entry)}),
                content_type='application/json')
            self.assertEqual(response.status_code, 403)

    def test_single_screen_edit_shape_reset_and_wording_preservation(self):
        entry = self.make(kind=tatib.ServiceEntryKind.TEXT, default_screen_mode='single_screen',
                          text='one\ntwo\nthree', screen_breaks=[1])
        url = reverse('web-entry-save', args=[entry.pk])
        response = self.client.post(url, {'kind': entry.kind, 'title': 'Prayer',
                                          'text': 'first\nsecond\nthird'})
        self.assertEqual(response.status_code, 200, response.content[:500])
        entry.refresh_from_db()
        self.assertEqual(entry.screen_breaks, [1])
        response = self.client.post(url, {'kind': entry.kind, 'title': 'Prayer',
                                          'text': 'first\n\nsecond\nthird'})
        self.assertEqual(response.status_code, 200, response.content[:500])
        entry.refresh_from_db()
        self.assertIsNone(entry.screen_breaks)
        self.assertTrue(entry.screen_breaks_reset)

    def test_preview_breaks_reject_invalid_and_stale_positions(self):
        entry = self.make(kind=tatib.ServiceEntryKind.TEXT, text='one\ntwo\n\nthree')
        url = reverse('web-entry-screen-breaks', args=[entry.pk])
        signature = reading_views._text_signature(entry.text)
        for breaks in ([2], [3], [1, 1], ['1'], [True]):
            with self.subTest(breaks=breaks):
                response = self.client.post(
                    url, data=json.dumps({'breaks': breaks, 'text_signature': signature, 'screen_state_signature': reading_views._screen_state_signature(entry)}),
                    content_type='application/json')
                self.assertEqual(response.status_code, 400)
        response = self.client.post(
            url, data=json.dumps({'breaks': [1], 'text_signature': 'stale', 'screen_state_signature': reading_views._screen_state_signature(entry)}),
            content_type='application/json')
        self.assertEqual(response.status_code, 409)

    @override_settings(SIDEBAR_EDITORS_REQUIRE_LOGIN=True)
    def test_viewer_can_read_preview_but_cannot_change_breaks(self):
        entry = self.make(kind=tatib.ServiceEntryKind.TEXT, text='one\ntwo')
        single = self.make(kind=tatib.ServiceEntryKind.TEXT, title='Doa Lain',
                           text='Satu\nDua\nTiga',
                           default_screen_mode='single_screen', order_number=2)
        html = self.html()
        self.assertIn('data-preview-open', html)
        self.assertIn('data-can-edit="false"', html)
        single_split = re.search(
            r'data-default-screen-mode="single_screen".*?data-can-edit="([^"]+)"',
            html, re.S)
        self.assertIsNotNone(single_split, 'single-screen preview source missing')
        self.assertEqual(single_split.group(1), 'false')
        single_scripts = re.findall(
            r'<script type="text/template" class="entry__preview-src"[^>]*>.*?</script>',
            html, re.S)
        single_script = next(
            (s for s in single_scripts
             if 'data-default-screen-mode="single_screen"' in s), None)
        self.assertIsNotNone(single_script, 'single-screen preview script missing')
        self.assertNotIn('data-break-after', single_script,
                         'a read-only single-screen source must have no gap rows')
        response = self.client.post(
            reverse('web-entry-screen-breaks', args=[entry.pk]),
            data=json.dumps({'breaks': [1],
                             'text_signature': reading_views._text_signature(entry.text), 'screen_state_signature': reading_views._screen_state_signature(entry)}),
            content_type='application/json')
        self.assertEqual(response.status_code, 403)
        response = self.client.post(
            reverse('web-entry-screen-breaks', args=[single.pk]),
            data=json.dumps({'breaks': [1],
                             'text_signature': reading_views._text_signature(single.text), 'screen_state_signature': reading_views._screen_state_signature(single)}),
            content_type='application/json')
        self.assertEqual(response.status_code, 403)

    @override_settings(SIDEBAR_EDITORS_REQUIRE_LOGIN=True)
    def test_viewer_chooser_option_is_read_only(self):
        template = tatib.TataIbadah.objects.create(
            name='Viewer chooser', kind=tatib.TataIbadahKind.TEMPLATE)
        choice = tatib.ServiceEntry.objects.create(
            tatib=template, kind=tatib.ServiceEntryKind.CHOICE, title='Doa', order_number=1)
        option = tatib.ServiceEntry.objects.create(
            tatib=template, kind=tatib.ServiceEntryKind.TEXT, parent=choice,
            order_number=2, title='Doa Damai', text='one\ntwo',
            default_screen_mode='multi_line')
        html = self.client.get(
            reverse('web-tatib-service', args=[template.pk])).content.decode()
        script = re.search(
            rf'<script type="text/template" class="entry__preview-src" '
            rf'data-preview-for="e{option.pk}"[^>]*>.*?</script>',
            html, re.S)
        self.assertIsNotNone(script, 'chooser option preview script missing')
        source = script.group(0) if script else ''
        self.assertIn('data-can-edit="false"', source)
        self.assertIn('data-default-screen-mode="multi_line"', source)

    def test_editing_the_line_shape_resets_saved_breaks(self):
        entry = self.make(kind=tatib.ServiceEntryKind.TEXT, text='one\ntwo\nthree',
                          screen_breaks=[1])
        response = self.client.post(reverse('web-entry-save', args=[entry.pk]), {
            'kind': tatib.ServiceEntryKind.TEXT, 'title': 'Prayer',
            'text': 'one\ntwo\nthree\nfour',
        })
        self.assertEqual(response.status_code, 200, response.content[:500])
        entry.refresh_from_db()
        self.assertIsNone(entry.screen_breaks)
        self.assertTrue(entry.screen_breaks_reset)
        self.assertIn('custom breaks were reset', self.html())

    def test_editing_words_without_changing_lines_keeps_saved_breaks(self):
        entry = self.make(kind=tatib.ServiceEntryKind.TEXT, text='one\ntwo\nthree',
                          screen_breaks=[1])
        response = self.client.post(reverse('web-entry-save', args=[entry.pk]), {
            'kind': tatib.ServiceEntryKind.TEXT, 'title': 'Prayer',
            'text': 'first\nsecond\nthird',
        })
        self.assertEqual(response.status_code, 200, response.content[:500])
        entry.refresh_from_db()
        self.assertEqual(entry.screen_breaks, [1])
        self.assertFalse(entry.screen_breaks_reset)

    # --- the form fragment per kind ----------------------------------------

    def test_the_new_fragment_offers_the_fields_its_kind_needs(self):
        cases = {
            'text': ['name="title"', 'name="text"'],
            'scripture': ['name="book_translation"', 'name="chapter"', 'name="verse_start"',
                          'name="verse_end"'],
            'song': ['name="song"', 'id="entry-verses"'],
        }
        for kind, needles in cases.items():
            with self.subTest(kind=kind):
                response = self.client.get(self.new_url(kind))
                self.assertEqual(response.status_code, 200)
                self.assertContains(response, f'data-entry-form="{kind}"')   # the kind is the form's
                for needle in needles:
                    self.assertContains(response, needle)

    def test_the_large_frame_is_marked_for_both_text_forms(self):
        """Spec 133: the dialog's frame is chosen by what the form is, not by its kind's script."""
        for url in (self.new_url('text'),
                    reverse('web-entry-edit', args=[self.make(
                        kind=tatib.ServiceEntryKind.TEXT, text='Salam').pk])):
            with self.subTest(url=url.split('?')[0]):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 200)
                self.assertContains(response, 'data-editor-size="large"')
                self.assertContains(response, 'data-editor-grow')

    def test_the_large_frame_is_not_marked_for_the_other_forms(self):
        """Only text and the media forms are large; everything else keeps its compact dialog."""
        text_entry = self.make(kind=tatib.ServiceEntryKind.TEXT, text='Salam')
        media = tatib.MediaIdentity.objects.create(
            sha256='a' * 64, byte_count=120, family=tatib.MediaFamily.IMAGE,
            display_filename='slide.png')
        media_entry = self.make(kind=tatib.ServiceEntryKind.MEDIA, order_number=2,
                                media_id=media.sha256, media_filename='slide.png')
        compact = {
            'new passage': self.new_url('scripture'),
            'new song': self.new_url('song'),
            'edit passage': reverse('web-entry-edit', args=[self.make(
                kind=tatib.ServiceEntryKind.SCRIPTURE, order_number=3,
                book_translation=self.matius, chapter=5, verse_start=2).pk]),
        }
        for name, url in compact.items():
            with self.subTest(form=name):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 200)
                self.assertNotContains(response, 'data-editor-size')
        # the media forms keep the frame, so the marker is not text-only
        self.assertContains(self.client.get(self.new_url('media')), 'data-editor-size="large"')
        self.assertContains(self.client.get(reverse('web-entry-edit', args=[media_entry.pk])),
                           'data-editor-size="large"')
        # ...and the growing field belongs to text alone
        self.assertNotContains(self.client.get(reverse('web-entry-edit', args=[media_entry.pk])),
                               'data-editor-grow')
        self.assertContains(self.client.get(reverse('web-entry-edit', args=[text_entry.pk])),
                            'data-editor-grow')

    def test_the_scripture_fragment_groups_searchable_books_by_testament(self):
        response = self.client.get(self.new_url('scripture'))
        self.assertContains(response, 'Matius')
        self.assertContains(response, 'data-chapters="28"')
        self.assertContains(response, 'Perjanjian Baru')
        self.assertContains(response, 'data-entry-picker="book"')
        # the entry form labels the book picker "Search books...", not the
        # reading sidebar's "Filter books..."
        self.assertContains(response, 'placeholder="Search books..."')

    def test_scripture_fragment_uses_custom_range_pickers_for_add_and_edit(self):
        entry = self.make(kind=tatib.ServiceEntryKind.SCRIPTURE, book_translation=self.matius,
                          chapter=5, verse_start=2, verse_end=4)
        responses = (
            self.client.get(self.new_url('scripture')),
            self.client.get(reverse('web-entry-edit', kwargs={'pk': entry.pk})),
        )
        for response in responses:
            self.assertEqual(response.status_code, 200)
            for name in ('chapter', 'verse_start', 'verse_end'):
                with self.subTest(response=response, field=name):
                    self.assertContains(response, f'data-entry-picker="{name}"')
                    self.assertContains(response, f'id="entry-{name}-trigger"')
                    self.assertContains(response, f'id="entry-{name}-menu"')
                    self.assertContains(response, f'id="id_{name}" hidden')
        edit_html = responses[1].content.decode()
        self.assertIn('data-initial="5"', edit_html)
        self.assertIn('data-initial="2"', edit_html)
        self.assertIn('data-initial="4"', edit_html)

    def test_scripture_books_use_one_tb_row_with_both_translation_names(self):
        sim_language = bible.Language.objects.create(name='Simalungun')
        sim_version = bible.Version.objects.create(
            lang=sim_language, name='Bible Simalungun', abbreviation='SIM')
        sim_matius = bible.BookTranslation.objects.create(
            version=sim_version, book=self.matius.book, translation='Mateus', abbreviation='Mat')

        rows = entry_forms.scripture_books()
        self.assertEqual(len(rows), 2)
        row = next(row for row in rows if row['id'] == self.matius.pk)
        self.assertEqual(row['display'], 'Matius')
        self.assertEqual(row['other'], 'Mateus')
        self.assertEqual(row['tb_id'], self.matius.pk)
        self.assertEqual(row['sim_id'], sim_matius.pk)
        self.assertEqual(row['tb_name'], 'Matius')
        self.assertEqual(row['sim_name'], 'Mateus')
        self.assertEqual(row['testament_label'], 'Perjanjian Baru')
        self.assertEqual(row['testament_sim_label'], 'Padan na Baru')
        self.assertEqual(row['tb_abbr'], 'Mat')
        self.assertEqual(row['sim_abbr'], 'Mat')
        self.assertEqual(row['chapters'], 28)

    def test_editing_a_saved_sim_passage_keeps_its_translation_selected(self):
        sim_language = bible.Language.objects.create(name='Simalungun')
        sim_version = bible.Version.objects.create(
            lang=sim_language, name='Bible Simalungun', abbreviation='SIM')
        sim_matius = bible.BookTranslation.objects.create(
            version=sim_version, book=self.matius.book, translation='Mateus')
        bible.Verse.objects.create(
            book_translation=sim_matius, chapter=5, verse=2, text='Ayat Simalungun')
        entry = self.make(kind=tatib.ServiceEntryKind.SCRIPTURE,
                          book_translation=sim_matius, chapter=5, verse_start=2)

        response = self.client.get(reverse('web-entry-edit', kwargs={'pk': entry.pk}))
        self.assertEqual(response.status_code, 200)
        html = response.content.decode()
        self.assertEqual(html.count(f'data-book="{self.matius.pk}"'), 1)
        self.assertRegex(
            html, rf'<button[^>]*data-book="{self.matius.pk}"[^>]*aria-selected="true"')
        self.assertRegex(
            html, rf'<option value="{sim_matius.pk}"[^>]*data-primary-book="{self.matius.pk}"'
                 rf'[^>]*selected>Mateus</option>')

        response = self.client.post(reverse('web-entry-save', kwargs={'pk': entry.pk}), {
            'kind': tatib.ServiceEntryKind.SCRIPTURE, 'book_translation': sim_matius.pk,
            'chapter': 5, 'verse_start': 2, 'verse_end': '',
        })
        self.assertEqual(response.status_code, 200, response.content[:500])
        entry.refresh_from_db()
        self.assertEqual(entry.book_translation_id, sim_matius.pk)

    def test_scripture_translation_toggle_renders_both_ids_and_initial_edition(self):
        sim_language = bible.Language.objects.create(name='Simalungun')
        sim_version = bible.Version.objects.create(
            lang=sim_language, name='Bible Simalungun', abbreviation='SIM')
        sim_matius = bible.BookTranslation.objects.create(
            version=sim_version, book=self.matius.book, translation='Mateus')

        new_response = self.client.get(self.new_url('scripture'))
        self.assertEqual(new_response.status_code, 200)
        new_html = new_response.content.decode()
        self.assertIn('data-entry-translation-toggle', new_html)
        self.assertIn('data-edition="tb"', new_html)
        self.assertIn(f'data-book-tb="{self.matius.pk}"', new_html)
        self.assertIn(f'data-book-sim="{sim_matius.pk}"', new_html)
        self.assertRegex(new_html, rf'<option value="{self.matius.pk}"[^>]*data-edition="tb"')
        self.assertRegex(new_html, rf'<option value="{sim_matius.pk}"[^>]*data-edition="sim"')

        entry = self.make(kind=tatib.ServiceEntryKind.SCRIPTURE,
                          book_translation=sim_matius, chapter=5, verse_start=1)
        edit_response = self.client.get(reverse('web-entry-edit', kwargs={'pk': entry.pk}))
        self.assertEqual(edit_response.status_code, 200)
        edit_html = edit_response.content.decode()
        self.assertRegex(edit_html, r'data-entry-translation-toggle[^>]*data-edition="sim"')
        self.assertRegex(
            edit_html, rf'<option value="{sim_matius.pk}"[^>]*data-edition="sim"[^>]*selected')

    def test_invalid_scripture_form_keeps_selected_sim_edition(self):
        sim_language = bible.Language.objects.create(name='Simalungun')
        sim_version = bible.Version.objects.create(
            lang=sim_language, name='Bible Simalungun', abbreviation='SIM')
        sim_matius = bible.BookTranslation.objects.create(
            version=sim_version, book=self.matius.book, translation='Mateus')
        bible.Verse.objects.create(
            book_translation=sim_matius, chapter=1, verse=1, text='Ayat Simalungun')

        response = self.client.post(self.save_new_url(), {
            'kind': tatib.ServiceEntryKind.SCRIPTURE,
            'book_translation': sim_matius.pk,
            'chapter': 'not-a-number',
            'verse_start': 1,
        })

        self.assertEqual(response.status_code, 400)
        self.assertContains(response, 'aria-invalid="true"', status_code=400)
        html = response.content.decode()
        self.assertRegex(html, r'data-entry-translation-toggle[^>]*data-edition="sim"')
        self.assertRegex(
            html, rf'<option value="{sim_matius.pk}"[^>]*data-edition="sim"[^>]*selected')

    def test_invalid_oversized_book_translation_id_renders_a_validation_error(self):
        response = self.client.post(self.save_new_url(), {
            'kind': tatib.ServiceEntryKind.SCRIPTURE,
            'book_translation': '9' * 5000,
            'chapter': 1,
            'verse_start': 1,
        })
        self.assertEqual(response.status_code, 400)
        self.assertContains(response, 'Select a valid choice', status_code=400)
        self.assertFalse(self.tatib.service_entries.exists())

    def test_out_of_range_translation_pk_is_rejected_before_model_lookup(self):
        max_pk = next(validator.limit_value for validator in bible.BookTranslation._meta.pk.validators
                      if isinstance(validator, MaxValueValidator))
        field = entry_forms.ScriptureEntryForm().fields['book_translation']
        with patch.object(field.queryset, 'get', side_effect=AssertionError('unexpected lookup')):
            with self.assertRaises(ValidationError):
                field.clean(str(max_pk + 1))

    def test_out_of_range_book_translation_pk_renders_a_validation_error(self):
        max_pk = next(validator.limit_value for validator in bible.BookTranslation._meta.pk.validators
                      if isinstance(validator, MaxValueValidator))
        response = self.client.post(self.save_new_url(), {
            'kind': tatib.ServiceEntryKind.SCRIPTURE,
            'book_translation': str(max_pk + 1),
            'chapter': 1,
            'verse_start': 1,
        })
        self.assertEqual(response.status_code, 400)
        self.assertContains(response, 'Select a valid choice', status_code=400)
        self.assertFalse(self.tatib.service_entries.exists())

    def test_the_chapter_endpoint_returns_actual_verse_numbers(self):
        response = self.client.get(reverse('web-entry-chapter-verses',
                                           kwargs={'pk': self.matius.pk, 'chapter': 5}))
        self.assertEqual(response.json()['verses'], [1, 2, 3, 4, 5])

    def test_song_picker_and_verse_checkboxes_live_in_dropdowns(self):
        response = self.client.get(self.new_url('song'))
        self.assertContains(response, 'data-entry-picker="song"')
        self.assertContains(response, 'placeholder="Search songs..."')
        self.assertContains(response, 'data-verses-summary')
        self.assertNotContains(response, 'data-verses-toggle')

    def _verse_less_song(self):
        return songs.Song.objects.create(book=self.songbook, number=901, title='Kosong')

    def test_an_edit_form_for_a_verse_less_song_states_it_in_the_markup(self):
        """The server's own fragment says it, before any script runs (spec 162)."""
        entry = tatib.ServiceEntry.objects.create(
            tatib=self.tatib, order_number=1, kind=tatib.ServiceEntryKind.SONG,
            song=self._verse_less_song(), verses=[])
        html = self.client.get(reverse('web-entry-edit', args=[entry.pk])).content.decode()
        self.assertIn('This song has no verses', html)
        self.assertNotIn('Pick a song first', html)
        # spec 235: the section is present on first paint, collapsed to its summary row
        match = re.search(r'<div class="editor__verse-panel"[^>]*>', html)
        tag = match.group(0) if match else ''
        self.assertNotIn(' hidden', tag)
        self.assertIn('data-empty="true"', tag)
        self.assertIn('data-settled="true"', tag)

    def test_an_edit_form_keeps_the_verses_an_entry_stored(self):
        """Stored numbers stay choices even when the song has none, so the entry is saveable."""
        entry = tatib.ServiceEntry.objects.create(
            tatib=self.tatib, order_number=1, kind=tatib.ServiceEntryKind.SONG,
            song=self._verse_less_song(), verses=[1, 2])
        html = self.client.get(reverse('web-entry-edit', args=[entry.pk])).content.decode()
        self.assertNotIn('This song has no verses', html)
        self.assertIn('name="verses" value="1"', html)
        self.assertIn('name="verses" value="2"', html)

    def test_only_a_text_title_says_optional(self):
        self.assertContains(self.client.get(self.new_url('text')), 'Title <span class="editor__hint">(optional)</span>')
        break_form = self.client.get(self.new_url('section_break')).content.decode()
        self.assertNotIn('name="title"', break_form)          # a break has no label (spec 038)
        self.assertNotIn('Label', break_form)

    def test_empty_text_is_rejected_and_field_marked(self):
        for mode in ('multi_line', 'single_screen'):
            with self.subTest(mode=mode):
                response = self.client.post(self.save_new_url(), {
                    'kind': tatib.ServiceEntryKind.TEXT, 'default_screen_mode': mode,
                    'title': 'Heading', 'text': '   ',
                })
                self.assertEqual(response.status_code, 400)
                self.assertContains(response, 'is-invalid', status_code=400)
                self.assertContains(response, 'aria-invalid="true"', status_code=400)
        self.assertFalse(self.tatib.service_entries.exists())

    def test_shared_dialog_has_cancel_but_no_x_button(self):
        html = self.client.get(reverse('web-tatib-service', args=[self.tatib.pk])).content.decode()
        self.assertNotIn('class="editor__close"', html)
        self.assertIn('data-editor-close', self.client.get(self.new_url('text')).content.decode())

    # --- creating ----------------------------------------------------------

    def test_creating_a_text_entry_appends_it_to_the_service(self):
        response = self.client.post(self.save_new_url(),
                                    {'kind': tatib.ServiceEntryKind.TEXT, 'title': 'Salam', 'text': 'Kasih karunia'})
        self.assertEqual(response.status_code, 200)
        entry = self.tatib.service_entries.get()
        self.assertEqual(response.json()['id'], entry.pk)
        self.assertEqual(entry.order_number, 1)

    def test_one_text_form_creates_both_default_modes_and_edit_cannot_change_mode(self):
        create = self.client.get(self.new_url('text')).content.decode()
        self.assertIn('data-create-screen-mode', create)
        self.assertNotIn('data-entry-open="single_screen_text"', self.html())
        self.assertEqual(self.client.get(self.new_url('single_screen_text')).status_code, 404)
        response = self.client.post(self.save_new_url(), {
            'kind': tatib.ServiceEntryKind.TEXT, 'text': 'one\ntwo\nthree',
            'default_screen_mode': 'single_screen',
        })
        self.assertEqual(response.status_code, 200, response.content[:500])
        entry = self.tatib.service_entries.get()
        self.assertEqual(entry.kind, tatib.ServiceEntryKind.TEXT)
        self.assertEqual(entry.default_screen_mode, 'single_screen')
        edit = self.client.get(reverse('web-entry-edit', args=[entry.pk])).content.decode()
        self.assertNotIn('data-create-screen-mode', edit)
        response = self.client.post(reverse('web-entry-save', args=[entry.pk]), {
            'kind': tatib.ServiceEntryKind.TEXT, 'text': 'first\nsecond\nthird',
            'default_screen_mode': 'multi_line',
        })
        self.assertEqual(response.status_code, 200, response.content[:500])
        entry.refresh_from_db()
        self.assertEqual(entry.default_screen_mode, 'single_screen')

    def test_preview_switches_defaults_and_rejects_stale_screen_state(self):
        entry = self.make(kind=tatib.ServiceEntryKind.TEXT, text='one\ntwo\nthree')
        url = reverse('web-entry-screen-breaks', args=[entry.pk])
        signature = reading_views._text_signature(entry.text)
        initial_state = reading_views._screen_state_signature(entry)
        response = self.client.post(url, data=json.dumps({
            'breaks': None, 'default_screen_mode': 'single_screen',
            'text_signature': signature, 'screen_state_signature': initial_state,
        }), content_type='application/json')
        self.assertEqual(response.status_code, 200, response.content)
        entry.refresh_from_db()
        self.assertEqual(entry.default_screen_mode, 'single_screen')
        self.assertIsNone(entry.screen_breaks)
        stale = self.client.post(url, data=json.dumps({
            'breaks': [1], 'default_screen_mode': 'multi_line',
            'text_signature': signature, 'screen_state_signature': initial_state,
        }), content_type='application/json')
        self.assertEqual(stale.status_code, 409)
        self.assertIsNone(tatib.ServiceEntry.objects.get(pk=entry.pk).screen_breaks)
        current_state = reading_views._screen_state_signature(entry)
        custom = self.client.post(url, data=json.dumps({
            'breaks': [1], 'default_screen_mode': 'single_screen',
            'text_signature': signature, 'screen_state_signature': current_state,
        }), content_type='application/json')
        self.assertEqual(custom.status_code, 200, custom.content)
        entry.refresh_from_db()
        self.assertEqual(entry.screen_breaks, [1])
        self.assertEqual(entry.default_screen_mode, 'single_screen')
        stale_break = self.client.post(url, data=json.dumps({
            'breaks': [2], 'default_screen_mode': 'single_screen',
            'text_signature': signature, 'screen_state_signature': current_state,
        }), content_type='application/json')
        self.assertEqual(stale_break.status_code, 409)
        self.assertEqual(tatib.ServiceEntry.objects.get(pk=entry.pk).screen_breaks, [1])
        clear = self.client.post(url, data=json.dumps({
            'breaks': None, 'default_screen_mode': 'multi_line',
            'text_signature': signature,
            'screen_state_signature': reading_views._screen_state_signature(entry),
        }), content_type='application/json')
        self.assertEqual(clear.status_code, 200, clear.content)
        entry.refresh_from_db()
        self.assertEqual((entry.default_screen_mode, entry.screen_breaks), ('multi_line', None))

    def test_creating_a_scripture_entry(self):
        response = self.client.post(self.save_new_url(), {
            'kind': tatib.ServiceEntryKind.SCRIPTURE, 'book_translation': self.matius.pk, 'chapter': 5,
            'verse_start': 2, 'verse_end': 4})
        self.assertEqual(response.status_code, 200)
        entry = self.tatib.service_entries.get()
        self.assertEqual(entry.resolve(), ('Matius 5:2-4', '2 ayat 2\n\n3 ayat 3\n\n4 ayat 4'))

    def test_creating_a_song_entry_stores_the_verses_it_includes(self):
        ids = [str(verse.pk) for verse in
               self.song.verse_set.filter(is_deleted=False).order_by('number') if verse.number in (1, 3)]
        response = self.client.post(self.save_new_url(),
                                    {'kind': tatib.ServiceEntryKind.SONG, 'song': self.song.pk, 'verses': ids})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.tatib.service_entries.get().verses, [int(value) for value in ids])

    def _offset_song(self):
        """A song whose live verse IDs differ from their numbers, so the two can
        never be confused in an assertion (the picker speaks IDs; numbers are labels)."""
        offset = songs.Song.objects.create(book=self.songbook, number=999, title='Offset song')
        return (offset, [songs.Verse.objects.create(song=offset, number=number, lyric=f'bait {number}')
                         for number in (1, 2, 3)])

    def test_the_song_verses_picker_answers_id_and_number_pairs(self):
        offset, verses = self._offset_song()
        self.assertTrue(min(verse.pk for verse in verses) > 3)   # ids genuinely differ from numbers
        response = self.client.get(reverse('web-entry-song-verses', args=[offset.pk]))
        self.assertEqual(response.json(), {
            'verses': [{'id': verses[0].pk, 'number': 1},
                       {'id': verses[1].pk, 'number': 2},
                       {'id': verses[2].pk, 'number': 3}],
            'title': 'Offset song'})

    def test_a_song_entry_saves_verse_ids_and_refuses_verse_numbers(self):
        offset, verses = self._offset_song()
        verse_two = verses[1]

        response = self.client.post(self.save_new_url(), {
            'kind': tatib.ServiceEntryKind.SONG, 'song': offset.pk, 'verses': [str(verse_two.pk)]})
        self.assertEqual(response.status_code, 200, response.content[:500])
        self.assertEqual(self.tatib.service_entries.get().verses, [verse_two.pk])

        self.tatib.service_entries.all().delete()
        response = self.client.post(self.save_new_url(), {
            'kind': tatib.ServiceEntryKind.SONG, 'song': offset.pk, 'verses': ['2']})
        self.assertEqual(response.status_code, 400)
        self.assertContains(response, 'Select a valid choice', status_code=400)
        self.assertFalse(self.tatib.service_entries.exists())

    def test_the_verses_checkbox_names_its_number_beside_its_id(self):
        offset, verses = self._offset_song()
        entry = self.make(kind=tatib.ServiceEntryKind.SONG, song=offset, verses=[verses[1].pk])
        html = self.client.get(reverse('web-entry-edit', args=[entry.pk])).content.decode()
        self.assertRegex(html, 'name="verses" value="%d"[^>]*data-number="2"' % verses[1].pk)
        self.assertRegex(html, 'name="verses" value="%d"[^>]*data-number="1"' % verses[0].pk)

    def test_a_server_rendered_verses_list_is_already_the_tile_grid(self):
        """The widget drops Django's wrapper and label, so the server render matches
        the client-built grid (spec 210): Edit and an error re-render would otherwise
        nest the tiles inside `#id_verses` and stack them down the panel."""
        offset, verses = self._offset_song()
        entry = self.make(kind=tatib.ServiceEntryKind.SONG, song=offset, verses=[verses[1].pk])
        html = self.client.get(reverse('web-entry-edit', args=[entry.pk])).content.decode()
        self.assertIn('<label class="editor__verse-tile" for="id_verses_0">', html)
        self.assertIn('<span>1</span>', html)
        self.assertNotIn('id="id_verses"', html)

    def test_a_section_break_cannot_be_created_any_more(self):
        """Spec 131 retired the kind; the write path refuses it and writes nothing."""
        response = self.client.post(self.save_new_url(),
                                    {'kind': tatib.ServiceEntryKind.SECTION_BREAK, 'title': ''})
        self.assertEqual(response.status_code, 404)
        self.assertFalse(self.tatib.service_entries.exists())

    def test_deleted_song_cannot_be_added_as_a_new_service_entry(self):
        deleted_song = songs.Song.objects.create(
            book=self.songbook, number=153, title='Deleted entry target')
        songs.Verse.objects.create(song=deleted_song, number=1, lyric='Do not include')
        deleted_song.delete()
        response = self.client.post(self.save_new_url(), {
            'kind': tatib.ServiceEntryKind.SONG, 'song': deleted_song.pk, 'verses': ['1'],
        })
        self.assertEqual(response.status_code, 400)
        self.assertFalse(self.tatib.service_entries.filter(song=deleted_song).exists())

    def test_the_next_entry_lands_after_the_last_one(self):
        self.make(kind=tatib.ServiceEntryKind.TEXT, text='a', order_number=1)
        self.client.post(self.save_new_url(), {'kind': tatib.ServiceEntryKind.TEXT, 'text': 'b'})
        self.assertEqual([e.order_number for e in self.tatib.service_entries.all()], [1, 2])

    def test_a_new_entry_can_be_inserted_at_the_beginning(self):
        legacy = tatib.TataIbadahItem.objects.create(
            tatib=self.tatib, order_number=1, item_type=tatib.TataIbadahItemType.TEXT,
            title='Old', text='old')
        self.make(kind=tatib.ServiceEntryKind.TEXT, text='a', order_number=2)
        self.client.post(self.save_new_url(),
                         {'kind': tatib.ServiceEntryKind.TEXT, 'text': 'b', 'after': 'start'})
        legacy.refresh_from_db()
        self.assertEqual(self.tatib.service_entries.get(text='b').order_number, 1)
        self.assertEqual(legacy.order_number, 2)              # the legacy row shifted up too
        self.assertEqual(self.tatib.service_entries.get(text='a').order_number, 3)
        order = sorted([legacy.order_number]
                       + [e.order_number for e in self.tatib.service_entries.all()])
        self.assertEqual(order, [1, 2, 3])                    # still contiguous

    # --- refusing ----------------------------------------------------------

    def test_a_song_entry_without_verses_is_refused_and_writes_nothing(self):
        response = self.client.post(self.save_new_url(),
                                    {'kind': tatib.ServiceEntryKind.SONG, 'song': self.song.pk, 'verses': []})
        self.assertEqual(response.status_code, 400)
        self.assertContains(response, 'at least one verse', status_code=400)
        self.assertFalse(self.tatib.service_entries.exists())

    def test_a_passage_without_a_chapter_is_refused(self):
        response = self.client.post(self.save_new_url(), {
            'kind': tatib.ServiceEntryKind.SCRIPTURE, 'book_translation': self.matius.pk, 'verse_start': 2})
        self.assertEqual(response.status_code, 400)
        self.assertFalse(self.tatib.service_entries.exists())

    def test_the_endpoints_are_post_only(self):
        entry = self.make(kind=tatib.ServiceEntryKind.TEXT, text='a')
        self.assertEqual(self.client.get(reverse('web-entry-save-new')).status_code, 405)
        self.assertEqual(self.client.get(reverse('web-entry-save',
                                                 kwargs={'pk': entry.pk})).status_code, 405)

    def test_editing_an_entry_keeps_its_place(self):
        entry = self.make(kind=tatib.ServiceEntryKind.TEXT, text='a', order_number=3)
        response = self.client.post(reverse('web-entry-save', kwargs={'pk': entry.pk}),
                                    {'kind': tatib.ServiceEntryKind.TEXT, 'title': 'Baru', 'text': 'b'})
        self.assertEqual(response.status_code, 200)
        entry.refresh_from_db()
        self.assertEqual((entry.order_number, entry.title), (3, 'Baru'))

    def test_deleting_an_entry_closes_the_gap_across_both_tables(self):
        first = tatib.TataIbadahItem.objects.create(
            tatib=self.tatib, item_type=tatib.TataIbadahItemType.TEXT,
            title='Opening', text='First', order_number=1)
        entry = self.make(kind=tatib.ServiceEntryKind.TEXT, text='a', order_number=2)
        last = tatib.TataIbadahItem.objects.create(
            tatib=self.tatib, item_type=tatib.TataIbadahItemType.TEXT,
            title='Closing', text='Last', order_number=3)
        response = self.client.post(reverse('web-entry-delete', kwargs={'pk': entry.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertFalse(tatib.ServiceEntry.objects.filter(pk=entry.pk).exists())
        first.refresh_from_db()
        last.refresh_from_db()
        self.assertEqual((first.order_number, last.order_number), (1, 2))

    @override_settings(SIDEBAR_EDITORS_REQUIRE_LOGIN=True)
    def test_the_editor_gate_covers_entries(self):
        self.assertEqual(self.client.get(self.new_url('text')).status_code, 403)
        self.assertEqual(self.client.post(self.save_new_url(), {'kind': tatib.ServiceEntryKind.TEXT}).status_code, 403)

    # --- the song entry's target verses (spec 320) ---

    def _entry_jump_href(self, title):
        # The page prints a song entry as 'KJ 152 — <song title>' and puts its
        # jump link in the same section, so take the link from that section.
        section = re.search(r'<section[^>]*data-entry-pk="[0-9]+"[^>]*>.*?</section>',
                           self.html(), re.S)
        if not section:
            self.fail('the service page has no entry sections')
        # The page prints a song entry as 'KJ 152 — <song title>' and puts its
        # jump link in the same section, so take the link from that section.
        if len(section.groups()):
            self.fail('unexpected capture groups')
        match = re.search(r'<a class="entry__jump" href="([^"]*)"[^>]*>',
                         section.group(0))
        if not match:
            self.fail(f'the service page has no jump link for {title!r}')
        return match.group(1)

    def test_song_entry_jump_carries_named_verse_ids(self):
        verses = [self.song.verse_set.get(number=n).pk for n in (1, 3)]
        self.make(kind=tatib.ServiceEntryKind.SONG, song=self.song,
                  verses=verses, title='Opening Song')
        self.assertEqual(
            self._entry_jump_href('Opening Song'),
            reverse('web-song', args=[self.song.pk])
            + '?verses=%d,%d' % (verses[0], verses[1]))

    def test_song_entry_jump_without_named_verses_targets_whole_body(self):
        self.make(kind=tatib.ServiceEntryKind.SONG, song=self.song, title='Legacy Song')
        self.assertEqual(
            self._entry_jump_href('Legacy Song'),
            reverse('web-song', args=[self.song.pk]) + '?verses=all')

    def test_song_detail_marks_only_target_verses(self):
        first, third = (self.song.verse_set.get(number=n) for n in (1, 3))
        response = self.client.get(reverse('web-song', args=[self.song.pk]),
                                   {'verses': f'{first.pk},{third.pk}'})
        self.assertEqual(response.context['target_verse_ids'], {first.pk, third.pk})
        self.assertEqual(
            re.findall(r'data-verse="(\d+)"[^>]*data-search-target="true"',
                       response.content.decode()),
            [str(first.pk), str(third.pk)])

    def test_song_detail_marks_all_verses_for_whole_body_target(self):
        response = self.client.get(reverse('web-song', args=[self.song.pk]),
                                   {'verses': 'all'})
        expected = [str(verse.pk) for verse in
                    self.song.verse_set.filter(is_deleted=False).order_by('number')]
        self.assertEqual(
            re.findall(r'data-verse="(\d+)"[^>]*data-search-target="true"',
                       response.content.decode()), expected)

    def test_song_detail_ignores_unknown_or_deleted_target_verses(self):
        deleted_pk = self.song.verse_set.get(number=2).pk
        self.song.verse_set.get(number=2).delete()
        for raw in ('999999', 'nonsense', str(deleted_pk), '1,,2'):
            response = self.client.get(reverse('web-song', args=[self.song.pk]),
                                       {'verses': raw})
            self.assertEqual(response.context['target_verse_ids'], set(), raw)
            self.assertNotContains(response, 'data-search-target="true"', msg_prefix=raw)
        plain = self.client.get(reverse('web-song', args=[self.song.pk]))
        self.assertEqual(plain.context['target_verse_ids'], set())

    def test_song_search_result_url_has_no_verse_target(self):
        html = self.client.get(reverse('web-search'), {'q': 'bait'}).content.decode()
        self.assertIn(reverse('web-song', args=[self.song.pk]), html)
        self.assertNotIn('verses=', html)

    # --- what the pickers need ---------------------------------------------

    def test_a_deleted_saved_song_remains_available_when_editing_its_existing_entry(self):
        entry = self.make(kind=tatib.ServiceEntryKind.SONG, song=self.song, verses=[self.song.verse_set.get(number=n).pk for n in [1, 2, 3]])
        self.song.delete()
        form = self.client.get(reverse('web-entry-edit', kwargs={'pk': entry.pk}))
        self.assertEqual(form.status_code, 200)
        response = self.client.post(reverse('web-entry-save', kwargs={'pk': entry.pk}), {
            'kind': tatib.ServiceEntryKind.SONG, 'song': self.song.pk,
            'verses': [str(verse.pk) for verse in
                       self.song.verse_set.filter(is_deleted=False).order_by('number')],
        })
        self.assertEqual(response.status_code, 200, response.content[:500])
        entry.refresh_from_db()
        self.assertEqual(entry.song_id, self.song.pk)

    def test_song_options_sort_and_label_by_songbook_type(self):
        haleluya = songs.Book.objects.create(
            name='Haleluya', short_name='HAL', is_hymn_book=True)
        zeta = songs.Book.objects.create(name='Zeta Songs')
        alpha = songs.Book.objects.create(name='Alpha Songs')

        for number, sub_number, title in (
                (4, 'B', 'Number Four B'), (4, 'a', 'Number Four A'),
                (2, '', 'Number Two'), (None, 'a', 'Unnumbered Z'),
                (None, 'z', 'Unnumbered A')):
            songs.Song.objects.create(
                book=self.songbook, number=number, sub_number=sub_number, title=title)
        songs.Song.objects.create(book=haleluya, number=1, title='Hal Song')
        songs.Song.objects.create(book=zeta, number=1, title='Zulu Song')
        songs.Song.objects.create(book=zeta, number=2, title='Aardvark Song')
        songs.Song.objects.create(book=alpha, number=2, title='Beta Song')
        songs.Song.objects.create(book=alpha, number=1, title='Alpha Song')

        response = self.client.get(reverse('web-entry-song-options'))
        self.assertEqual(response.status_code, 200)
        html = response.content.decode()
        group_labels = ['Kidung Jemaat', 'Haleluya', 'Alpha Songs', 'Zeta Songs']
        group_positions = [html.index(label) for label in group_labels]
        self.assertEqual(group_positions, sorted(group_positions))

        option_labels = [
            'KJ 2 Number Two', 'KJ 4A Number Four A', 'KJ 4B Number Four B',
            'KJ 152 Ada Kuasa dalam DarahNya', 'KJ Unnumbered A', 'KJ Unnumbered Z',
            'HAL 1 Hal Song', 'Alpha Song', 'Beta Song', 'Aardvark Song', 'Zulu Song',
        ]
        option_positions = [html.index(label) for label in option_labels]
        self.assertEqual(option_positions, sorted(option_positions))

    def test_the_song_options_are_grouped_by_songbook_and_searchable(self):
        response = self.client.get(reverse('web-entry-song-options') + '?q=kuasa')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Kidung Jemaat')
        self.assertContains(response, f'data-song="{self.song.pk}"')

    def test_the_song_options_match_the_songbook_short_name(self):
        response = self.client.get(reverse('web-entry-song-options') + '?q=kj')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, f'data-song="{self.song.pk}"')

    def test_song_options_filter_songs_by_songbook_name(self):
        response = self.client.get(reverse('web-entry-song-options'), {'q': 'kidung jemaat'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Kidung Jemaat')
        self.assertContains(response, f'data-song="{self.song.pk}"')

    def test_song_options_filter_songs_by_songbook_name_substring(self):
        pelengkap = songs.Book.objects.create(
            name='Pelengkap Kidung Jemaat', short_name='PKJ', is_hymn_book=True)
        pelengkap_song = songs.Song.objects.create(
            book=pelengkap, number=5, title='Pelengkap Target')
        haleluya = songs.Book.objects.create(
            name='Haleluya', short_name='HAL', is_hymn_book=True)
        other_song = songs.Song.objects.create(
            book=haleluya, number=1, title='Hal Song')
        response = self.client.get(reverse('web-entry-song-options'), {'q': 'maat'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, f'data-song="{self.song.pk}"')
        self.assertContains(response, f'data-song="{pelengkap_song.pk}"')
        self.assertNotContains(response, f'data-song="{other_song.pk}"')

    def test_song_options_book_filter_keeps_title_matches(self):
        lagu = songs.Book.objects.create(name='Lagu')
        titled = songs.Song.objects.create(book=lagu, number=None, title='Kidung Malam')
        response = self.client.get(reverse('web-entry-song-options'), {'q': 'kidung'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, f'data-song="{self.song.pk}"')
        self.assertContains(response, f'data-song="{titled.pk}"')

    def test_song_options_book_filter_ignores_non_hymn_book_names(self):
        lagu = songs.Book.objects.create(name='Lagu', short_name='LAGU')
        songs.Song.objects.create(book=lagu, number=None, title='Beta Song')
        response = self.client.get(reverse('web-entry-song-options'), {'q': 'lagu'})
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, 'data-song=')

    def test_song_options_book_filter_keeps_the_result_limit(self):
        for number in range(1000, 1210):
            songs.Song.objects.create(
                book=self.songbook, number=number, title=f'Bulk {number}')
        response = self.client.get(reverse('web-entry-song-options'), {'q': 'kidung jemaat'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.content.decode().count('class="editor__songoption"'), 200)

    def test_song_options_reference_zero_does_not_match_other_single_digit_numbers(self):
        zero = songs.Song.objects.create(book=self.songbook, number=0, title='Number Zero')
        one = songs.Song.objects.create(book=self.songbook, number=1, title='Number One')
        response = self.client.get(reverse('web-entry-song-options'), {'q': 'kj 0'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, f'data-song="{zero.pk}"')
        self.assertNotContains(response, f'data-song="{one.pk}"')

    def test_song_options_reference_number_is_a_prefix(self):
        created = {
            number: songs.Song.objects.create(
                book=self.songbook, number=number, title=f'Number {number}')
            for number in (12, 120, 123, 129, 130)}
        variant = songs.Song.objects.create(
            book=self.songbook, number=12, sub_number='a', title='Number 12A')
        sub_number_b = songs.Song.objects.create(
            book=self.songbook, number=12, sub_number='b', title='Number 12B')
        pelengkap = songs.Book.objects.create(
            name='Pelengkap Kidung Jemaat', short_name='PKJ', is_hymn_book=True)
        pkj_song = songs.Song.objects.create(book=pelengkap, number=12, title='Pelengkap Twelve')
        pkj_prefix_song = songs.Song.objects.create(
            book=pelengkap, number=123, title='Pelengkap One Twenty Three')
        response = self.client.get(reverse('web-entry-song-options'), {'q': 'kj 12'})
        self.assertEqual(response.status_code, 200)
        for number in (12, 120, 123, 129):
            self.assertContains(response, f'data-song="{created[number].pk}"')
        self.assertContains(response, f'data-song="{variant.pk}"')
        self.assertContains(response, f'data-song="{sub_number_b.pk}"')
        self.assertContains(response, f'data-song="{pkj_song.pk}"')
        self.assertContains(response, f'data-song="{pkj_prefix_song.pk}"')
        self.assertNotContains(response, f'data-song="{created[130].pk}"')
        self.assertNotContains(response, f'data-song="{self.song.pk}"')

    def test_song_options_reference_book_part_is_a_substring(self):
        kj_song = songs.Song.objects.create(
            book=self.songbook, number=12, title='KJ Twelve')
        pkj = songs.Book.objects.create(
            name='Pelengkap Kidung Jemaat', short_name='PKJ', is_hymn_book=True)
        pkj_song = songs.Song.objects.create(book=pkj, number=12, title='PKJ Twelve')
        nkb = songs.Book.objects.create(
            name='Nyanyikanlah Kidung Baru', short_name='NKB', is_hymn_book=True)
        nkb_song = songs.Song.objects.create(book=nkb, number=12, title='NKB Twelve')
        response = self.client.get(reverse('web-entry-song-options'), {'q': 'kidu 12'})
        self.assertEqual(response.status_code, 200)
        for song in (kj_song, pkj_song, nkb_song):
            self.assertContains(response, f'data-song="{song.pk}"')

    def test_song_options_reference_number_prefix_can_include_the_sub_number(self):
        variant = songs.Song.objects.create(
            book=self.songbook, number=12, sub_number='a', title='Twelve A')
        other = songs.Song.objects.create(
            book=self.songbook, number=12, sub_number='b', title='Twelve B')
        response = self.client.get(reverse('web-entry-song-options'), {'q': 'kj 12a'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, f'data-song="{variant.pk}"')
        self.assertNotContains(response, f'data-song="{other.pk}"')

    def test_song_options_match_short_name_and_number(self):
        song = songs.Song.objects.create(
            book=self.songbook, number=123, title='Short Reference Target')
        variant = songs.Song.objects.create(
            book=self.songbook, number=123, sub_number='a', title='Short Reference Variant')
        response = self.client.get(reverse('web-entry-song-options') + '?q=kj+123')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, f'data-song="{song.pk}"')
        self.assertContains(response, f'data-song="{variant.pk}"')
        self.assertNotContains(response, f'data-song="{self.song.pk}"')

    def test_song_options_match_full_book_name_and_number(self):
        song = songs.Song.objects.create(
            book=self.songbook, number=235, title='Full Name Reference Target')
        response = self.client.get(
            reverse('web-entry-song-options') + '?q=kidung+jemaat+235')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, f'data-song="{song.pk}"')
        self.assertNotContains(response, f'data-song="{self.song.pk}"')

    def test_song_options_match_reference_followed_by_title(self):
        title = 'Reference Title Target'
        song = songs.Song.objects.create(book=self.songbook, number=235, title=title)
        other_book = songs.Book.objects.create(
            name='Other Hymns', short_name='OH', is_hymn_book=True)
        other_song = songs.Song.objects.create(book=other_book, number=9, title=title)
        response = self.client.get(
            reverse('web-entry-song-options') + '?q=Kidung+Jemaat+235+Reference+Title+Target')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, f'data-song="{song.pk}"')
        self.assertNotContains(response, f'data-song="{other_song.pk}"')

    def test_song_options_match_accented_title_after_reference(self):
        song = songs.Song.objects.create(
            book=self.songbook, number=236, title='Señor, yo te alabaré')
        response = self.client.get(reverse('web-entry-song-options'), {'q': 'KJ 236 Señor'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, f'data-song="{song.pk}"')

    def test_song_options_ignore_non_decimal_reference_number(self):
        response = self.client.get(reverse('web-entry-song-options'), {'q': 'KJ ²'})
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, 'data-song=')

    def test_song_options_ignore_out_of_range_reference_number(self):
        query = 'KJ 999999999999999999999999999999999999'
        self.assertIsNone(reading_views._entry_song_reference_filter(query))
        response = self.client.get(reverse('web-entry-song-options'), {'q': query})
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, 'data-song=')

    def test_song_picker_and_verse_picker_exclude_deleted_rows_and_parents(self):
        deleted_song = songs.Song.objects.create(
            book=self.songbook, number=154, title='Deleted picker song')
        deleted_book = songs.Book.objects.create(
            name='Deleted picker book', short_name='DPB')
        child_song = songs.Song.objects.create(book=deleted_book, title='Child of deleted book')
        deleted_verse = self.song.verse_set.get(number=2)
        deleted_song.delete()
        deleted_book.delete()
        deleted_verse.delete()

        options = self.client.get(reverse('web-entry-song-options'))
        verses = self.client.get(reverse('web-entry-song-verses', kwargs={'pk': self.song.pk}))
        self.assertNotContains(options, f'data-song="{deleted_song.pk}"')
        self.assertNotContains(options, f'data-song="{child_song.pk}"')
        live = [verse for verse in self.song.verse_set.filter(is_deleted=False).order_by('number')]
        self.assertEqual(verses.json()['verses'],
                         [{'id': verse.pk, 'number': verse.number} for verse in live])

    def test_the_song_fragment_checks_every_verse_of_its_song(self):
        entry = self.make(kind=tatib.ServiceEntryKind.SONG, song=self.song, verses=[self.song.verse_set.get(number=n).pk for n in [1, 2, 3]])
        response = self.client.get(reverse('web-entry-edit', kwargs={'pk': entry.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'name="verses"')
        html = response.content.decode()
        for verse in self.song.verse_set.filter(is_deleted=False).order_by('number'):
            # the ID is the value, the number sits beside it (spec 189's storage)
            self.assertRegex(html, rf'value="{verse.pk}"[^>]*data-number="{verse.number}"')
            self.assertRegex(html, rf'value="{verse.pk}"[^>]*checked')

    def test_song_edit_fragment_shows_the_hymn_reference_as_its_label(self):
        entry = self.make(kind=tatib.ServiceEntryKind.SONG, song=self.song, verses=[self.song.verse_set.get(number=n).pk for n in [1, 2, 3]])
        response = self.client.get(reverse('web-entry-edit', kwargs={'pk': entry.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'KJ 152 Ada Kuasa dalam DarahNya')

    def test_an_untitled_text_row_carries_three_body_lines(self):
        entry = self.make(kind=tatib.ServiceEntryKind.TEXT, order_number=1,
                          text='First line\nSecond line\nThird line\nFourth line')
        row = self._toc_row(entry.pk)
        self.assertEqual(row['label_lines'], ['First line', 'Second line', 'Third line\u2026'])
        self.assertEqual(row['label'], 'First line Second line Third line\u2026')

    def test_a_titled_text_row_carries_its_title_alone(self):
        entry = self.make(kind=tatib.ServiceEntryKind.TEXT, title='Kept title',
                          text='Body one\nBody two')
        self.assertEqual(self._toc_row(entry.pk)['label_lines'], ['Kept title'])

    def test_a_row_label_is_no_longer_cut_at_sixty_characters(self):
        entry = self.make(kind=tatib.ServiceEntryKind.TEXT,
                          default_screen_mode='single_screen', title='T' * 64, text='Short body')
        row = self._toc_row(entry.pk)
        self.assertEqual(row['label_lines'], ['T' * 64])
        self.assertEqual(row['label'], 'T' * 64)

    def test_a_row_that_fits_carries_no_ellipsis(self):
        entry = self.make(kind=tatib.ServiceEntryKind.TEXT, text='One\nTwo\nThree')
        self.assertEqual(self._toc_row(entry.pk)['label_lines'], ['One', 'Two', 'Three'])

    def test_a_blank_body_line_keeps_its_line(self):
        entry = self.make(kind=tatib.ServiceEntryKind.TEXT, text='Keep this\n\nSkip this')
        self.assertEqual(self._toc_row(entry.pk)['label_lines'], ['Keep this', '', 'Skip this'])

    def test_the_filter_text_keeps_the_whole_entry(self):
        entry = self.make(kind=tatib.ServiceEntryKind.TEXT,
                          text='\n'.join(f'Line {n}' for n in range(1, 7)))
        self.assertIn('Line 6', self._toc_row(entry.pk)['txt'])

    def test_a_legacy_row_follows_the_text_entry_shape(self):
        untitled = tatib.TataIbadahItem.objects.create(
            tatib=self.tatib, item_type=tatib.TataIbadahItemType.TEXT, order_number=1,
            text='Legacy one\nLegacy two\nLegacy three\nLegacy four')
        titled = tatib.TataIbadahItem.objects.create(
            tatib=self.tatib, item_type=tatib.TataIbadahItemType.TEXT, order_number=2,
            title='Legacy title', text='Legacy body')
        rows = [row for row in self._toc_rows() if not row.get('entry')]
        self.assertEqual([row['label_lines'] for row in rows],
                         [['Legacy one', 'Legacy two', 'Legacy three\u2026'],
                          ['Legacy title']])

    def test_a_song_row_sends_its_heading_and_bait_line_separately(self):
        entry = self.make(kind=tatib.ServiceEntryKind.SONG, song=self.song, verses=[self.song.verse_set.get(number=n).pk for n in [1, 2, 3]])
        row = self._toc_row(entry.pk)
        self.assertEqual(row['label_lines'], [f'{self.song.book_number} {self.song.title}'])
        self.assertEqual(row['verse_line'], 'Bait 1–3')
        self.assertTrue(row['song_label'])
        self.assertNotIn('two_line_label', row)

    def test_a_song_without_a_verse_line_has_three_lines_for_its_heading(self):
        entry = self.make(kind=tatib.ServiceEntryKind.SONG, song=self.song, verses=[])
        row = self._toc_row(entry.pk)
        self.assertEqual(row['verse_line'], '')
        self.assertEqual(row['label_lines'], [f'{self.song.book_number} {self.song.title}'])

    def test_a_passage_row_carries_its_citation_as_one_line(self):
        entry = self.make(kind=tatib.ServiceEntryKind.SCRIPTURE, order_number=1,
                          book_translation=self.matius, chapter=5, verse_start=2)
        self.assertEqual(self._toc_row(entry.pk)['label_lines'], ['Matius 5:2'])

    def _toc_rows(self):
        return self.client.get(reverse('web-tatib-service',
                                       args=[self.tatib.pk])).context['toc_items']

    def _toc_row(self, pk):
        return next(row for row in self._toc_rows() if row.get('pk') == pk)

    # --- the pane: entries in the service's own stage ----------------------

    def test_the_service_stage_renders_its_entries_after_its_legacy_items(self):
        tatib.TataIbadahItem.objects.create(
            tatib=self.tatib, item_type=tatib.TataIbadahItemType.TEXT,
            title='PAMUNGKAHNI', text='Paragenda: ...', order_number=1)
        self.make(kind=tatib.ServiceEntryKind.TEXT, title='Salam', text='Kasih karunia')
        response = self.client.get(reverse('web-tatib-service', args=[self.tatib.pk]))
        self.assertEqual(response.status_code, 200)
        html = response.content.decode()
        self.assertIn('PAMUNGKAHNI', html)                       # the legacy item, untouched
        self.assertIn('Kasih karunia', html)
        self.assertIn('tatib__item--entry', html)
        self.assertLess(html.index('PAMUNGKAHNI'), html.index('Kasih karunia'))

    def test_a_service_without_entries_renders_as_it_did_before(self):
        tatib.TataIbadahItem.objects.create(
            tatib=self.tatib, item_type=tatib.TataIbadahItemType.TEXT,
            title='PAMUNGKAHNI', text='Paragenda: ...', order_number=1)
        html = self.client.get(reverse('web-tatib-service',
                                       args=[self.tatib.pk])).content.decode()
        self.assertIn('PAMUNGKAHNI', html)
        self.assertNotIn('tatib__item--entry', html)
        pane = html.split('id="readBody"')[1]
        self.assertIn('data-entry-start', pane)              # the start bar rides above it
        self.assertLess(pane.index('data-entry-start'), pane.index('PAMUNGKAHNI'))

    def test_a_scripture_entry_offers_a_jump_to_its_passage(self):
        self.make(kind=tatib.ServiceEntryKind.SCRIPTURE, book_translation=self.matius,
                  chapter=5, verse_start=2, verse_end=4)
        html = self.client.get(reverse('web-tatib-service',
                                       args=[self.tatib.pk])).content.decode()
        self.assertIn(f'/bible/{self.matius.book_id}/5/', html)
        self.assertIn('?v=2&amp;to=4', html)

    def test_a_song_entry_offers_a_jump_to_its_song(self):
        self.make(kind=tatib.ServiceEntryKind.SONG, song=self.song, verses=[self.song.verse_set.get(number=n).pk for n in [1, 2, 3]])
        html = self.client.get(reverse('web-tatib-service',
                                       args=[self.tatib.pk])).content.decode()
        pane = html.split('id="readBody"')[1]
        self.assertIn(reverse('web-song', args=[self.song.pk]), pane)
        self.assertIn('KJ 152 — Ada Kuasa dalam DarahNya', pane)  # its reference, as the jump
        self.assertNotIn('bait 1', pane)                         # no lyrics: the display has those

    def test_a_song_entry_warns_when_its_target_has_been_soft_deleted(self):
        self.make(kind=tatib.ServiceEntryKind.SONG, song=self.song, verses=[self.song.verse_set.get(number=n).pk for n in [1, 2, 3]])
        self.song.verse_set.get(number=2).delete()
        html = self.client.get(reverse('web-tatib-service',
                                       args=[self.tatib.pk])).content.decode()
        self.assertIn('entry__deleted-warning', html)
        self.assertIn('This song, songbook, or an included verse was deleted.', html)

    def test_the_add_controls_sit_on_each_item(self):
        entry = self.make(kind=tatib.ServiceEntryKind.TEXT, text='a')
        html = self.client.get(reverse('web-tatib-service',
                                       args=[self.tatib.pk])).content.decode()
        for kind in ('scripture', 'song', 'text', 'media'):
            self.assertIn(f'data-entry-open="{kind}"', html)
        self.assertNotIn('data-entry-open="section_break"', html)   # retired (spec 131)
        self.assertIn(f'data-entry-after="e{entry.pk}"', html)

    # --- clamping a text in the pane (spec 031) -----------------------------

    def test_a_long_text_is_clamped_to_three_lines_with_an_ellipsis(self):
        self.make(kind=tatib.ServiceEntryKind.TEXT, text='satu\ndua\ntiga\nempat\nlima')
        pane = self.pane()
        self.assertIn('satu', pane)
        self.assertIn('dua', pane)
        self.assertIn('tiga…', pane)                          # the kept third line, marked
        self.assertNotIn('empat', pane)
        self.assertNotIn('lima', pane)
        self.assertIn('data-clipped="true"', pane)

    def test_blank_lines_count_toward_the_pane_clamp(self):
        self.make(kind=tatib.ServiceEntryKind.TEXT, text='satu\n\ntiga\nempat')
        pane = self.pane()
        self.assertIn('data-clipped="true"', pane)
        self.assertIn('tiga…', pane)
        self.assertNotIn('empat', pane)

    def test_a_short_text_is_not_clamped(self):
        self.make(kind=tatib.ServiceEntryKind.TEXT, text='satu\ndua\ntiga')
        pane = self.pane()
        self.assertNotIn('tiga…', pane)
        self.assertNotIn('data-clipped', pane)

    def test_a_legacy_text_row_is_clamped_too(self):
        tatib.TataIbadahItem.objects.create(
            tatib=self.tatib, item_type=tatib.TataIbadahItemType.TEXT, order_number=1,
            title='Old', text='satu\ndua\ntiga\nempat')
        pane = self.pane()
        self.assertIn('tiga…', pane)
        self.assertNotIn('empat', pane)
        self.assertIn('data-clipped="true"', pane)

    # --- the entry preview (spec 032) ---------------------------------------

    def test_a_passage_offers_a_preview_with_its_reference_and_full_text(self):
        self.make(kind=tatib.ServiceEntryKind.SCRIPTURE, book_translation=self.matius,
                  chapter=5, verse_start=2, verse_end=3)
        html = self.html()
        self.assertIn('data-preview-open', html)
        self.assertIn('preview__ref', html)
        self.assertIn('Matius 5:2-3', html)
        self.assertIn('ayat 2', html)
        self.assertIn('ayat 3', html)

    def test_a_song_preview_lists_its_short_reference_and_verse_tabs(self):
        self.make(kind=tatib.ServiceEntryKind.SONG, song=self.song, verses=[self.song.verse_set.get(number=n).pk for n in [1, 3]])
        html = self.html()
        self.assertIn('data-preview-open', html)
        self.assertIn('KJ 152 — Ada Kuasa dalam DarahNya', html)
        self.assertIn('preview__tab', html)
        self.assertIn('>1<', html)
        self.assertIn('>3<', html)

    def test_a_song_preview_has_no_tabs_for_a_single_verse(self):
        self.make(kind=tatib.ServiceEntryKind.SONG, song=self.song, verses=[self.song.verse_set.get(number=n).pk for n in [2]])
        html = self.html()
        self.assertIn('data-preview-open', html)
        self.assertNotIn('preview__tab', html)

    def test_a_non_hymn_song_preview_keeps_its_book_name_and_title(self):
        book = songs.Book.objects.create(name='Kidung Eksperimen', short_name='KE')
        song = songs.Song.objects.create(book=book, number=3, title='Nyanyian Baru')
        songs.Verse.objects.create(song=song, number=1, lyric='bait baru')
        self.make(kind=tatib.ServiceEntryKind.SONG, song=song, verses=[song.verse_set.get(number=n).pk for n in [1]])
        self.assertIn('Kidung Eksperimen — Nyanyian Baru', self.html())

    def test_a_title_less_hymn_song_preview_shows_the_short_reference_alone(self):
        song = songs.Song.objects.create(book=self.songbook, number=201, title='')
        songs.Verse.objects.create(song=song, number=1, lyric='bait')
        self.make(kind=tatib.ServiceEntryKind.SONG, song=song, verses=[song.verse_set.get(number=n).pk for n in [1]])
        self.assertIn('KJ 201</p>', self.html())

    # --- the song entry's stage label and verse line (spec 054) --------------

    def test_a_hymn_song_heading_reads_its_short_reference_and_title(self):
        self.make(kind=tatib.ServiceEntryKind.SONG, song=self.song, verses=[self.song.verse_set.get(number=n).pk for n in [1, 2, 3]])
        pane = self.pane()
        self.assertIn('KJ 152 — Ada Kuasa dalam DarahNya', pane)
        self.assertNotIn('Kidung Jemaat 152', pane)

    def test_a_title_less_hymn_song_heading_shows_the_short_reference_alone(self):
        song = songs.Song.objects.create(book=self.songbook, number=201, title='')
        songs.Verse.objects.create(song=song, number=1, lyric='bait')
        self.make(kind=tatib.ServiceEntryKind.SONG, song=song, verses=[song.verse_set.get(number=n).pk for n in [1]])
        pane = self.pane()
        self.assertIn('KJ 201</a>', pane)
        self.assertNotIn('KJ 201 —', pane)

    def test_a_partial_verse_selection_shows_its_numbers(self):
        self.make(kind=tatib.ServiceEntryKind.SONG, song=self.song, verses=[self.song.verse_set.get(number=n).pk for n in [1, 3]])
        pane = self.pane()
        self.assertIn('class="read__sub"', pane)
        self.assertIn('Bait 1, 3', pane)

    def test_a_full_verse_selection_shows_its_numbers(self):
        # Spec 066 amends spec 054: a full selection is stated too.
        self.make(kind=tatib.ServiceEntryKind.SONG, song=self.song, verses=[self.song.verse_set.get(number=n).pk for n in [1, 2, 3]])
        pane = self.pane()
        self.assertIn('class="read__sub"', pane)
        self.assertIn('Bait 1–3', pane)

    def test_a_reference_free_single_verse_song_shows_its_verse(self):
        book = songs.Book.objects.create(name='Lagu lain', is_hymn_book=False)
        song = songs.Song.objects.create(book=book, title='Mars Sekolah GKPS')
        songs.Verse.objects.create(song=song, number=1, lyric='bait')
        self.make(kind=tatib.ServiceEntryKind.SONG, song=song, verses=[song.verse_set.get(number=n).pk for n in [1]])
        self.assertIn('<p class="read__sub">Bait 1</p>', self.pane())

    def test_the_stage_and_sidebar_verse_lines_agree(self):
        song = songs.Song.objects.create(book=self.songbook, number=153, title='Panjang')
        for number in range(1, 11):
            songs.Verse.objects.create(song=song, number=number, lyric=f'bait {number}')
        self.make(kind=tatib.ServiceEntryKind.SONG, song=song, verses=[song.verse_set.get(number=n).pk for n in [1, 2, 3, 5, 6, 8, 9, 10]])
        response = self.client.get(reverse('web-tatib-service', args=[self.tatib.pk]))
        item = next(item for item in response.context['toc_items'] if item.get('entry'))
        self.assertEqual(item['verse_line'], 'Bait 1–3, 5–6, 8–10')
        pane = response.content.decode().split('id="readBody"')[1]
        self.assertIn('<p class="read__sub">Bait 1–3, 5–6, 8–10</p>', pane)

    def test_a_non_hymn_song_with_a_partial_selection_shows_its_numbers(self):
        book = songs.Book.objects.create(name='Kidung Eksperimen', short_name='KE')
        song = songs.Song.objects.create(book=book, number=3, title='Nyanyian Baru')
        for number in (1, 2, 3):
            songs.Verse.objects.create(song=song, number=number, lyric=f'bait {number}')
        self.make(kind=tatib.ServiceEntryKind.SONG, song=song, verses=[song.verse_set.get(number=n).pk for n in [1, 3]])
        pane = self.pane()
        self.assertIn('Bait 1, 3', pane)
        self.assertIn('Kidung Eksperimen 3', pane)      # the heading itself is unchanged

    def test_a_deleted_included_verse_suppresses_the_verse_line(self):
        self.make(kind=tatib.ServiceEntryKind.SONG, song=self.song, verses=[self.song.verse_set.get(number=n).pk for n in [1, 2, 3]])
        songs.Verse.objects.get(song=self.song, number=2).delete()
        pane = self.pane()
        self.assertIn('entry__deleted-warning', pane)
        self.assertNotIn('read__sub', pane)

    def test_a_verse_added_after_preparing_keeps_the_entrys_own_line(self):
        self.make(kind=tatib.ServiceEntryKind.SONG, song=self.song, verses=[self.song.verse_set.get(number=n).pk for n in [1, 2, 3]])
        self.assertIn('<p class="read__sub">Bait 1–3</p>', self.pane())
        songs.Verse.objects.create(song=self.song, number=4, lyric='bait 4')
        self.assertIn('<p class="read__sub">Bait 1–3</p>', self.pane())

    # --- the sidebar's song label (spec 039) --------------------------------

    def test_a_hymn_song_labels_the_sidebar_with_its_short_full_title(self):
        self.make(kind=tatib.ServiceEntryKind.SONG, song=self.song, verses=[self.song.verse_set.get(number=n).pk for n in [1]])
        toc = self.html().split('id="chList"')[1]
        self.assertIn('KJ 152 Ada Kuasa dalam DarahNya', toc)

    def test_sidebar_song_parts_keep_the_full_title_and_escape_markup(self):
        self.song.title = ('Pujian <em>bersama</em> ' + 'panjang ' * 6)[:64]
        self.song.save()
        self.make(kind=tatib.ServiceEntryKind.SONG, song=self.song, verses=[self.song.verse_set.get(number=n).pk for n in [1, 3]])
        response = self.client.get(reverse('web-tatib-service', args=[self.tatib.pk]))
        item = next(item for item in response.context['toc_items'] if item.get('entry'))
        self.assertEqual(item['song_reference'], 'KJ 152')
        self.assertEqual(item['song_title'], self.song.title)
        self.assertEqual(item['verse_line'], 'Bait 1, 3')
        self.assertContains(response, 'Pujian &lt;em&gt;bersama&lt;/em&gt;')
        self.assertNotContains(response, '<em>bersama</em>')

    def test_reference_free_sidebar_song_uses_its_title_without_a_reference(self):
        book = songs.Book.objects.create(name='Lagu lain', is_hymn_book=False)
        song = songs.Song.objects.create(book=book, title='Mars Sekolah GKPS')
        songs.Verse.objects.create(song=song, number=1, lyric='bait')
        self.make(kind=tatib.ServiceEntryKind.SONG, song=song, verses=[song.verse_set.get(number=n).pk for n in [1]])
        response = self.client.get(reverse('web-tatib-service', args=[self.tatib.pk]))
        item = next(item for item in response.context['toc_items'] if item.get('entry'))
        self.assertEqual(item['song_reference'], '')
        self.assertEqual(item['song_title'], 'Mars Sekolah GKPS')
        self.assertEqual(item['verse_line'], 'Bait 1')

    def test_a_non_hymn_song_keeps_its_sidebar_label(self):
        book = songs.Book.objects.create(name='Kidung Eksperimen', short_name='KE')
        song = songs.Song.objects.create(book=book, number=3, title='Nyanyian Baru')
        songs.Verse.objects.create(song=song, number=1, lyric='bait')
        self.make(kind=tatib.ServiceEntryKind.SONG, song=song, verses=[song.verse_set.get(number=n).pk for n in [1]])
        toc = self.html().split('id="chList"')[1]
        self.assertIn('Kidung Eksperimen 3', toc)
        self.assertNotIn('KE 3 Nyanyian Baru', toc)

    def test_a_title_less_hymn_song_shows_the_short_reference_alone(self):
        song = songs.Song.objects.create(book=self.songbook, number=200, title='')
        songs.Verse.objects.create(song=song, number=1, lyric='bait')
        self.make(kind=tatib.ServiceEntryKind.SONG, song=song, verses=[song.verse_set.get(number=n).pk for n in [1]])
        toc = self.html().split('id="chList"')[1]
        self.assertIn('KJ 200</span>', toc)              # no trailing space

    def test_every_ordinary_text_offers_a_preview(self):
        self.make(kind=tatib.ServiceEntryKind.TEXT, text='satu\ndua\ntiga')
        self.assertIn('data-preview-open', self.html())
        self.assertIn('data-screen-breaks="null"', self.html())
        self.make(kind=tatib.ServiceEntryKind.TEXT, order_number=2, text='satu\ndua\ntiga\nempat')
        self.assertIn('data-preview-open', self.html())

    def test_a_section_break_offers_no_preview(self):
        self.make(kind=tatib.ServiceEntryKind.SECTION_BREAK, title='Doa')
        self.assertNotIn('data-preview-open', self.html())

    def test_a_section_break_renders_the_same_divider_as_a_legacy_row(self):
        self.make(kind=tatib.ServiceEntryKind.SECTION_BREAK, title='Persembahan')
        tatib.TataIbadahItem.objects.create(
            tatib=self.tatib, item_type=tatib.TataIbadahItemType.END_OF_SECTION,
            text='Doa syafaat', order_number=2)
        pane = self.pane()
        self.assertEqual(pane.count('class="tatib__eos"'), 2)   # one divider each
        self.assertNotIn('Persembahan', pane)                  # a break carries no label (spec 038)
        self.assertIn('Doa syafaat', pane)                     # the legacy note still shows
        self.assertNotIn('tatib__item--entry', pane)           # a break is not a heading item
        self.assertNotIn('data-entry-edit="', pane)            # a break has nothing to edit (spec 057)
        self.assertIn('data-entry-delete="', pane)             # ...but it keeps its Delete

    # --- the entry controls live in the item (spec 033) ---------------------

    def test_the_entry_controls_live_in_the_item_not_the_add_bar(self):
        entry = self.make(kind=tatib.ServiceEntryKind.TEXT, text='a')
        html = self.html()
        item = html.split(f'data-entry-pk="{entry.pk}"')[1].split('</section>')[0]
        self.assertIn(f'data-entry-edit="{entry.pk}"', item)
        self.assertIn(f'data-entry-delete="{entry.pk}"', item)
        bar = html.split(f'data-entry-after="e{entry.pk}"')[1].split('</div>')[0]
        self.assertNotIn('entry__ctrl', bar)
        self.assertNotIn('data-entry-edit', bar)

    def test_invalid_insertion_form_keeps_its_after_marker(self):
        first = self.make(kind=tatib.ServiceEntryKind.TEXT, text='a')
        response = self.client.post(self.save_new_url(), {
            'kind': tatib.ServiceEntryKind.SONG, 'song': self.song.pk,
            'verses': [], 'after': f'e{first.pk}',
        })
        self.assertEqual(response.status_code, 400)
        self.assertContains(response, f'name="after" value="e{first.pk}"', status_code=400)

    def test_an_entry_is_inserted_after_the_item_whose_control_was_used(self):
        # after, never before: the new entry takes the next place and the rest move down
        first = self.make(kind=tatib.ServiceEntryKind.TEXT, text='a', order_number=1)
        second = self.make(kind=tatib.ServiceEntryKind.TEXT, text='b', order_number=2)
        response = self.client.post(self.save_new_url(),
                                    {'kind': tatib.ServiceEntryKind.TEXT, 'text': 'c', 'after': f'e{first.pk}'})
        self.assertEqual(response.status_code, 200)
        second.refresh_from_db()
        self.assertEqual([(e.order_number, e.text) for e in self.tatib.service_entries.all()],
                         [(1, 'a'), (2, 'c'), (3, 'b')])

    def test_text_entry_is_inserted_after_a_legacy_row_and_shifts_later_rows(self):
        first = tatib.TataIbadahItem.objects.create(
            tatib=self.tatib, item_type=tatib.TataIbadahItemType.TEXT,
            title='Opening', text='Legacy one', order_number=1)
        second = tatib.TataIbadahItem.objects.create(
            tatib=self.tatib, item_type=tatib.TataIbadahItemType.TEXT,
            title='Hymn', text='Legacy two', order_number=2)
        third = tatib.TataIbadahItem.objects.create(
            tatib=self.tatib, item_type=tatib.TataIbadahItemType.TEXT,
            title='Prayer', text='Legacy three', order_number=3)
        existing = self.make(kind=tatib.ServiceEntryKind.TEXT, title='Later entry',
                             text='Entry after the old rows', order_number=4)

        response = self.client.post(self.save_new_url(), {
            'kind': tatib.ServiceEntryKind.TEXT, 'title': 'Inserted', 'text': 'New entry',
            'after': f'l{second.pk}',
        })

        self.assertEqual(response.status_code, 200)
        inserted = tatib.ServiceEntry.objects.get(title='Inserted')
        third.refresh_from_db()
        existing.refresh_from_db()
        self.assertEqual(
            sorted([(item.order_number, item.text) for item in
                    tatib.TataIbadahItem.objects.filter(tatib=self.tatib)] +
                   [(entry.order_number, entry.text) for entry in
                    tatib.ServiceEntry.objects.filter(tatib=self.tatib)]),
            [(1, 'Legacy one'), (2, 'Legacy two'), (3, 'New entry'),
             (4, 'Legacy three'), (5, 'Entry after the old rows')],
        )
        self.assertEqual((first.order_number, inserted.order_number), (1, 3))

    # --- an empty service, and what the sidebar lists -----------------------

    def test_an_empty_service_invites_its_first_item(self):
        html = self.client.get(reverse('web-tatib-service',
                                       args=[self.tatib.pk])).content.decode()
        self.assertIn('This Tata Ibadah is empty', html)
        for label in ('Add Passage', 'Add Song', 'Add Text', 'Add Media'):
            self.assertIn(label, html)
        self.assertNotIn('Add Break', html)          # retired (spec 131)
        self.assertIn('entry__empty-btn', html)

    def test_a_service_built_only_from_entries_is_listed_in_the_sidebar(self):
        # the sidebar used to keep only services with a legacy text item, which would
        # have made a service of entries invisible
        self.make(kind=tatib.ServiceEntryKind.TEXT, title='Salam', text='a')
        response = self.client.get(reverse('web-tatib') + '?mode=template')
        self.assertContains(response, reverse('web-tatib-service', args=[self.tatib.pk]))

    def test_an_empty_service_is_listed_so_it_can_be_filled(self):
        # the owner's call: an empty service has to be reachable, and its page says so
        response = self.client.get(reverse('web-tatib') + '?mode=template')
        self.assertContains(response, reverse('web-tatib-service', args=[self.tatib.pk]))

    def test_the_open_service_is_listed_only_in_the_mode_that_holds_it(self):
        # the panel lists the mode it shows and nothing else (spec 082): no invented row,
        # and therefore no "Currently open" copy anywhere
        dated = tatib.TataIbadah.objects.create(
            name='Dated Order', date=date(2026, 8, 23), is_active=True)

        template_mode = self.client.get(
            reverse('web-tatib-service', args=[dated.pk]) + '?mode=template').content.decode()
        self.assertNotIn('Currently open', template_mode)
        self.assertNotIn(f'data-name="{dated.pk}"', template_mode)

        dated_mode = self.client.get(
            reverse('web-tatib-service', args=[self.tatib.pk]) + '?mode=dated').content.decode()
        self.assertNotIn('Currently open', dated_mode)
        self.assertNotIn(f'data-name="{self.tatib.pk}"', dated_mode)

    def test_the_open_service_keeps_its_own_row_in_its_own_mode(self):
        dated = tatib.TataIbadah.objects.create(
            name='Dated Order', date=date(2026, 8, 23), is_active=True)

        html = self.client.get(
            reverse('web-tatib-service', args=[dated.pk]) + '?mode=dated').content.decode()

        self.assertNotIn('Currently open', html)
        self.assertEqual(html.count(f'data-name="{dated.pk}"'), 1)
        self.assertIn(f'data-name="{dated.pk}" data-sim="{dated.pk}"', html)

    def test_the_open_services_row_keeps_its_edit_control(self):
        dated = tatib.TataIbadah.objects.create(
            name='Dated Order', date=date(2026, 8, 23), is_active=True)

        html = self.client.get(
            reverse('web-tatib-service', args=[dated.pk]) + '?mode=dated').content.decode()

        row = html.split(f'data-name="{dated.pk}"')[1].split('</li>')[0]
        self.assertIn(f'data-editor-open="tatib" data-editor-id="{dated.pk}"', row)

    def test_every_entry_carries_its_own_edit_and_delete(self):
        first = self.make(kind=tatib.ServiceEntryKind.TEXT, title='Salam', text='a')
        second = self.make(kind=tatib.ServiceEntryKind.TEXT, title='Doa', text='b',
                           order_number=2)
        html = self.client.get(reverse('web-tatib-service',
                                       args=[self.tatib.pk])).content.decode()
        for entry in (first, second):
            self.assertIn(f'data-entry-edit="{entry.pk}"', html)
            self.assertIn(f'data-entry-delete="{entry.pk}"', html)

    def test_the_legacy_items_themselves_carry_no_edit_or_delete(self):
        tatib.TataIbadahItem.objects.create(
            tatib=self.tatib, item_type=tatib.TataIbadahItemType.TEXT,
            title='PAMUNGKAHNI', text='a', order_number=1)
        self.make(kind=tatib.ServiceEntryKind.TEXT, title='Salam', text='b')
        html = self.client.get(reverse('web-tatib-service',
                                       args=[self.tatib.pk])).content.decode()
        self.assertEqual(html.count('data-entry-edit="'), 1)      # the entry's, not the item's
        self.assertEqual(html.count('data-entry-open="scripture"'), 3)   # the start bar and both rows

    def test_a_service_with_only_entries_is_not_empty(self):
        self.make(kind=tatib.ServiceEntryKind.TEXT, title='Salam', text='a')
        html = self.client.get(reverse('web-tatib-service',
                                       args=[self.tatib.pk])).content.decode()
        self.assertNotIn('This Tata Ibadah is empty', html)
        self.assertIn('entry__add-btn', html)             # the per-item controls, instead

    def test_the_contents_list_carries_the_entries_too(self):
        entry = self.make(kind=tatib.ServiceEntryKind.SCRIPTURE, book_translation=self.matius,
                          chapter=5, verse_start=2)
        html = self.client.get(reverse('web-tatib-service',
                                       args=[self.tatib.pk])).content.decode()
        toc = html.split('id="chList"')[1]
        self.assertIn('Matius 5:2', toc)
        self.assertIn(f'href="#ti-e{entry.pk}"', toc)            # the row points at its block
        self.assertIn(f'id="ti-e{entry.pk}"', html)

    @override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
    def test_the_pane_and_contents_list_follow_the_shared_order(self):
        legacy = tatib.TataIbadahItem.objects.create(
            tatib=self.tatib, item_type=tatib.TataIbadahItemType.TEXT,
            title='Legacy second', text='Old words', order_number=2)
        entry = self.make(kind=tatib.ServiceEntryKind.TEXT, title='Entry first',
                          text='New words', order_number=1)

        html = self.client.get(reverse('web-tatib-service',
                                       args=[self.tatib.pk])).content.decode()
        pane = html.split('id="readBody"', 1)[1]
        toc = html.split('id="chList"', 1)[1]
        self.assertLess(pane.index('Entry first'), pane.index('Legacy second'))
        self.assertLess(toc.index('Entry first'), toc.index('Legacy second'))
        self.assertIn(f'href="#ti-e{entry.pk}"', toc)
        self.assertIn(f'href="#ti-{legacy.order_number}"', toc)

    def test_the_verses_of_a_song_come_back_all_included(self):
        response = self.client.get(reverse('web-entry-song-verses', kwargs={'pk': self.song.pk}))
        self.assertEqual(response.status_code, 200)
        live = [verse for verse in self.song.verse_set.filter(is_deleted=False).order_by('number')]
        self.assertEqual(response.json()['verses'],
                         [{'id': verse.pk, 'number': verse.number} for verse in live])

    def test_the_verse_count_of_a_chapter(self):
        response = self.client.get(reverse('web-entry-chapter-verses',
                                           kwargs={'pk': self.matius.pk, 'chapter': 5}))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['count'], 5)

    def test_a_new_entry_lands_after_its_add_row_and_the_neighbours_keep_order(self):
        first = self.make(kind=tatib.ServiceEntryKind.TEXT, text='first', order_number=1)
        second = self.make(kind=tatib.ServiceEntryKind.TEXT, text='second', order_number=2)
        response = self.client.post(self.save_new_url(), {
            'kind': tatib.ServiceEntryKind.TEXT, 'text': 'between', 'after': f'e{first.pk}'})
        self.assertEqual(response.status_code, 200)
        ordered = list(self.tatib.service_entries.order_by('order_number')
                       .values_list('pk', 'kind'))
        self.assertEqual(ordered, [
            (first.pk, tatib.ServiceEntryKind.TEXT),
            (response.json()['id'], tatib.ServiceEntryKind.TEXT),
            (second.pk, tatib.ServiceEntryKind.TEXT),
        ])

    def test_a_new_entry_without_a_position_goes_to_the_end(self):
        self.make(kind=tatib.ServiceEntryKind.TEXT, text='only', order_number=1)
        response = self.client.post(self.save_new_url(),
                                    {'kind': tatib.ServiceEntryKind.TEXT, 'text': 'last'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(self.tatib.service_entries.order_by('order_number')
                              .values_list('kind', flat=True)),
                         [tatib.ServiceEntryKind.TEXT, tatib.ServiceEntryKind.TEXT])

    def test_the_sidebar_song_row_shows_its_verses_on_a_second_line(self):
        entry = self.make(kind=tatib.ServiceEntryKind.SONG, song=self.song, verses=[self.song.verse_set.get(number=n).pk for n in [1, 2, 3]])
        row = self._toc_row(entry.pk)
        self.assertTrue(row['song_label'])
        self.assertEqual(row['label_lines'], [f'{self.song.book_number} {self.song.title}'])
        self.assertEqual(row['verse_line'], 'Bait 1–3')

    def test_a_deleted_song_target_shows_no_sidebar_verse_line(self):
        entry = self.make(kind=tatib.ServiceEntryKind.SONG, song=self.song, verses=[self.song.verse_set.get(number=n).pk for n in [1, 2]])
        self.song.delete()
        row = self._toc_row(entry.pk)
        self.assertEqual(row['verse_line'], '')
        self.assertFalse(row['song_label'])

    # --- spec 214: the contents row's kind mark -------------------------------

    def test_every_numbered_row_has_one_mark(self):
        self.make(kind=tatib.ServiceEntryKind.TEXT, title='Prayer', order_number=1)
        self.make(kind=tatib.ServiceEntryKind.SONG, song=self.song,
                  verses=[self.song.verse_set.get(number=n).pk for n in [1, 2]], order_number=2)
        html = self.html()
        rows = len(re.findall(r'<a class="songrow', html))
        marks = len(re.findall(r'<span class="songrow__mark', html))
        self.assertEqual(marks, rows)
        self.assertEqual(rows, 2)

    def test_mark_set_covers_every_kind(self):
        kinds = [
            (tatib.ServiceEntryKind.TEXT, 'text'),
            (tatib.ServiceEntryKind.SCRIPTURE, 'scripture'),
            (tatib.ServiceEntryKind.SONG, 'song'),
            (tatib.ServiceEntryKind.MEDIA, 'media'),
            (tatib.ServiceEntryKind.FILL_IN, 'fill_in'),
            (tatib.ServiceEntryKind.CHOICE, 'choice'),
        ]
        for number, (kind, _) in enumerate(kinds, 1):
            self.make(kind=kind, order_number=number,
                      **({'book_translation': self.matius, 'chapter': 5, 'verse_start': 1,
                          'verse_end': 2} if kind == tatib.ServiceEntryKind.SCRIPTURE else
                         {'song': self.song, 'verses': [1]} if kind == tatib.ServiceEntryKind.SONG else
                         {'fill_kind': tatib.SlotKind.SONG} if kind == tatib.ServiceEntryKind.FILL_IN else {}))
        html = self.html()
        for _, expected in kinds:
            self.assertIn(f'data-mark="{expected}"', html)

    def test_mark_set_is_pairwise_distinct(self):
        self.test_mark_set_covers_every_kind()
        marks = set(re.findall(r'data-mark="([^"]+)"', self.html()))
        self.assertEqual(len(marks), 6)
        self.assertEqual(marks, {'text', 'scripture', 'song', 'media', 'fill_in', 'choice'})

    def test_deleted_target_keeps_its_mark(self):
        entry = self.make(kind=tatib.ServiceEntryKind.SONG, song=self.song,
                          verses=[self.song.verse_set.get(number=n).pk for n in [1]])
        self.song.delete()
        self.assertIn('data-mark="song"', self.html())

    def test_divider_row_has_no_mark(self):
        self.make(kind=tatib.ServiceEntryKind.SECTION_BREAK, order_number=1)
        tatib.TataIbadahItem.objects.create(
            tatib=self.tatib, item_type=tatib.TataIbadahItemType.END_OF_SECTION,
            order_number=2, text='')
        html = self.html()
        for block in re.findall(r'<li class="toc__eos".*?</li>', html):
            self.assertNotIn('songrow__mark', block)

    def test_slot_with_no_kind_draws_no_badge(self):
        self.make(kind=tatib.ServiceEntryKind.FILL_IN, fill_kind=None, order_number=1)
        html = self.html()
        self.assertIn('data-mark="fill_in"', html)
        self.assertNotIn('data-kind-badge', html)

    def test_slot_keeps_the_kind_modifier(self):
        self.make(kind=tatib.ServiceEntryKind.FILL_IN,
                  fill_kind=tatib.SlotKind.SONG, order_number=1)
        self.make(kind=tatib.ServiceEntryKind.CHOICE,
                  fill_kind=tatib.SlotKind.SCRIPTURE, order_number=2)
        html = self.html()
        self.assertIn('data-kind-badge="song"', html)
        self.assertIn('data-kind-badge="scripture"', html)

    def test_marks_are_aria_hidden_and_carry_no_control(self):
        self.make(kind=tatib.ServiceEntryKind.TEXT, title='Prayer', order_number=1)
        html = self.html()
        for block in re.findall(r'<span class="songrow__mark[^"]*".*?</span>', html):
            self.assertIn('aria-hidden="true"', block)
            self.assertNotIn('<button', block)
            self.assertNotIn('<a ', block)

    def test_marks_survive_a_second_render(self):
        self.make(kind=tatib.ServiceEntryKind.TEXT, title='Prayer', order_number=1)
        self.assertIn('data-mark="text"', self.html())
        self.assertIn('data-mark="text"', self.html())


@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class ServiceEntryKindRetirementTests(TestCase):
    """The Break kind is retired (spec 131): no surface offers it, no endpoint writes it,
    and everything it already produced keeps reading, projecting, ordering and deleting.
    """

    def setUp(self):
        self.tatib = tatib.TataIbadah.objects.create(name='Ibadah Minggu IV')
        self.text = tatib.ServiceEntry.objects.create(
            tatib=self.tatib, order_number=1, kind=tatib.ServiceEntryKind.TEXT,
            title='Salam', text='Kasih karunia')
        self.break_entry = tatib.ServiceEntry.objects.create(
            tatib=self.tatib, order_number=2, kind=tatib.ServiceEntryKind.SECTION_BREAK)
        self.closing = tatib.ServiceEntry.objects.create(
            tatib=self.tatib, order_number=3, kind=tatib.ServiceEntryKind.TEXT,
            title='Penutup', text='Amin')
        tatib.TataIbadahItem.objects.create(
            tatib=self.tatib, item_type=tatib.TataIbadahItemType.END_OF_SECTION,
            text='Doa syafaat', order_number=4)
        self.empty = tatib.TataIbadah.objects.create(name='Ibadah kosong')

    def save_new_url(self, service=None):
        return reverse('web-entry-save-new') + f'?tatib={(service or self.tatib).pk}'

    def html(self, service=None):
        return self.client.get(reverse('web-tatib-service',
                                       args=[(service or self.tatib).pk])).content.decode()

    # --- no surface offers one (FR-001) --------------------------------------

    def test_no_page_offers_a_break(self):
        markup = self.html()
        self.assertNotIn('data-entry-open="section_break"', markup)
        self.assertNotIn('Add Break', markup)
        # the four remaining kinds are still offered in every add row
        self.assertEqual(markup.count('data-entry-open="scripture"'), 5)  # start bar + 4 rows
        for kind in ('song', 'text', 'media'):
            self.assertEqual(markup.count(f'data-entry-open="{kind}"'), 5, kind)

    def test_an_empty_service_offers_five_tiles(self):
        # Spec 287 supersedes spec 131's count: the note kind joins the four kinds.
        markup = self.html(self.empty)
        self.assertIn('entry__empty-actions', markup)
        self.assertEqual(markup.count('class="entry__empty-btn"'), 5)
        self.assertNotIn('data-entry-open="section_break"', markup)
        self.assertNotIn('Add Break', markup)

    # --- no endpoint writes one (FR-004, FR-005) -----------------------------

    def test_the_break_kind_cannot_be_created(self):
        before = self.tatib.service_entries.count()
        responses = [
            self.client.post(self.save_new_url(), {'kind': tatib.ServiceEntryKind.SECTION_BREAK}),
            self.client.post(self.save_new_url(),
                             {'kind': tatib.ServiceEntryKind.SECTION_BREAK, 'after': 'start'}),
            self.client.post(self.save_new_url(),
                             {'kind': tatib.ServiceEntryKind.SECTION_BREAK, 'title': 'Doa'}),
        ]
        self.assertEqual([response.status_code for response in responses], [404, 404, 404])
        self.assertEqual(self.tatib.service_entries.count(), before)
        self.assertFalse(self.tatib.service_entries.filter(
            kind=tatib.ServiceEntryKind.SECTION_BREAK).exclude(pk=self.break_entry.pk).exists())
        new_form = self.client.get(
            reverse('web-entry-new') + f'?kind=section_break&tatib={self.tatib.pk}')
        self.assertEqual(new_form.status_code, 404)

    def test_an_existing_break_cannot_be_edited(self):
        form = self.client.get(reverse('web-entry-edit', args=[self.break_entry.pk]))
        self.assertEqual(form.status_code, 404)
        response = self.client.post(reverse('web-entry-save', args=[self.break_entry.pk]),
                                    {'kind': tatib.ServiceEntryKind.SECTION_BREAK,
                                     'title': 'Doa', 'text': 'changed'})
        self.assertEqual(response.status_code, 404)
        self.break_entry.refresh_from_db()
        self.assertEqual(self.break_entry.kind, tatib.ServiceEntryKind.SECTION_BREAK)
        self.assertEqual((self.break_entry.title, self.break_entry.text), ('', ''))

    # --- what it produced survives (FR-006, FR-010) --------------------------

    def test_the_kind_and_its_rows_survive(self):
        self.assertEqual(int(tatib.ServiceEntryKind.SECTION_BREAK), 3)
        self.assertEqual(self.break_entry.get_kind_display(), 'Section Break')
        markup = self.html()
        self.assertEqual(markup.count('class="tatib__eos"'), 2)      # the entry and the legacy row
        self.assertIn(f'data-entry-delete="{self.break_entry.pk}"', markup)
        self.assertIn('Doa syafaat', markup)                          # the legacy note still shows
        toc = self.client.get(reverse('web-tatib-service',
                                      args=[self.tatib.pk])).context['toc_items']
        self.assertTrue(any(item.get('eos') and item.get('pk') == self.break_entry.pk
                            for item in toc))

    def test_the_legacy_row_keeps_both_its_controls(self):
        markup = self.html()
        row = markup.split('data-old-item-pk="')[1].split('</div>')[0]
        self.assertIn('data-old-item-edit', row)
        self.assertIn('data-old-item-delete', row)


class OperatorNoteEntryTests(TestCase):
    """The operator note entry (spec 287): payload shape first (T005)."""

    def setUp(self):
        self.tatib = tatib.TataIbadah.objects.create(name='Ibadah Minggu V')

    def _note(self, order_number, text='Display next after the prayer'):
        return tatib.ServiceEntry.objects.create(
            tatib=self.tatib, order_number=order_number,
            kind=tatib.ServiceEntryKind.NOTE, text=text)

    def _text(self, order_number, title, text):
        return tatib.ServiceEntry.objects.create(
            tatib=self.tatib, order_number=order_number,
            kind=tatib.ServiceEntryKind.TEXT, title=title, text=text)

    def test_note_payload_is_one_blank_screen_with_the_text_as_label(self):
        self._text(1, 'Salam', 'Kasih karunia')
        self._note(2)
        self._text(3, 'Penutup', 'Amin')
        data = reading_views._projector_data(self.tatib)
        screens, entries = data['screens'], data['entries']
        self.assertEqual([entry['type'] for entry in entries],
                         ['text', 'note', 'text'])
        note = entries[1]
        self.assertEqual(note['label'], 'Display next after the prayer')
        self.assertTrue(note['untitled'])
        self.assertEqual(note['title'], 'Display next after the prayer')
        self.assertEqual(note['content'], 'Display next after the prayer')
        self.assertEqual(note['start'], note['end'])
        screen = screens[note['start']]
        self.assertTrue(screen['blank'])
        self.assertEqual((screen['header'], screen['lines']), ('', []))

    def test_note_first_and_last_payload(self):
        first_service = tatib.TataIbadah.objects.create(name='Pertama')
        tatib.ServiceEntry.objects.create(
            tatib=first_service, order_number=1, kind=tatib.ServiceEntryKind.NOTE,
            text='Cue pertama')
        tatib.ServiceEntry.objects.create(
            tatib=first_service, order_number=2, kind=tatib.ServiceEntryKind.TEXT,
            text='Sesudah catatan')
        data = reading_views._projector_data(first_service)
        self.assertEqual((data['entries'][0]['start'], data['entries'][0]['end']), (0, 0))

        last_service = tatib.TataIbadah.objects.create(name='Terakhir')
        tatib.ServiceEntry.objects.create(
            tatib=last_service, order_number=1, kind=tatib.ServiceEntryKind.TEXT,
            text='Sebelum catatan')
        tatib.ServiceEntry.objects.create(
            tatib=last_service, order_number=2, kind=tatib.ServiceEntryKind.NOTE,
            text='Cue terakhir')
        data = reading_views._projector_data(last_service)
        note = data['entries'][-1]
        self.assertEqual(note['end'], len(data['screens']) - 1)

    def test_consecutive_notes_each_contribute_one_blank_screen(self):
        self._note(1, 'Cue satu')
        self._note(2, 'Cue dua')
        data = reading_views._projector_data(self.tatib)
        self.assertEqual([entry['type'] for entry in data['entries']],
                         ['note', 'note'])
        self.assertEqual([screen['blank'] for screen in data['screens']],
                         [True, True])
        self.assertEqual([entry['label'] for entry in data['entries']],
                         ['Cue satu', 'Cue dua'])


    # --- editor lifecycle (spec 287, T007) -----------------------------------

    def new_url(self, kind):
        return reverse('web-entry-new') + f'?kind={kind}&tatib={self.tatib.pk}'

    def save_new_url(self):
        return reverse('web-entry-save-new') + f'?tatib={self.tatib.pk}'

    def html(self, service=None):
        return self.client.get(reverse('web-tatib-service',
                                       args=[(service or self.tatib).pk])).content.decode()

    def test_add_note_between_entries(self):
        first = self._text(1, 'Salam', 'Kasih karunia')
        self._text(2, 'Penutup', 'Amin')
        response = self.client.post(self.save_new_url(), {
            'kind': tatib.ServiceEntryKind.NOTE,
            'text': '  Display next after the prayer  ',
            'after': f'e{first.pk}',
        })
        self.assertEqual(response.status_code, 200, response.content[:400])
        entries = list(self.tatib.service_entries.all())
        self.assertEqual([entry.kind for entry in entries],
                         [tatib.ServiceEntryKind.TEXT,
                          tatib.ServiceEntryKind.NOTE,
                          tatib.ServiceEntryKind.TEXT])
        self.assertEqual(entries[1].text, 'Display next after the prayer')
        self.assertEqual([entry.order_number for entry in entries], [1, 2, 3])

    def test_blank_note_text_is_refused_and_writes_nothing(self):
        response = self.client.post(self.save_new_url(), {
            'kind': tatib.ServiceEntryKind.NOTE, 'text': '   ',
        })
        self.assertEqual(response.status_code, 400)
        self.assertContains(response, 'A note entry needs its text.', status_code=400)
        self.assertFalse(self.tatib.service_entries.exists())

    def test_edit_reorder_and_delete_a_note(self):
        first = self._text(1, 'Salam', 'Kasih karunia')
        note = self._note(2)
        last = self._text(3, 'Penutup', 'Amin')
        response = self.client.post(reverse('web-entry-save', args=[note.pk]), {
            'kind': tatib.ServiceEntryKind.NOTE, 'text': 'Edited cue',
        })
        self.assertEqual(response.status_code, 200, response.content[:400])
        note.refresh_from_db()
        self.assertEqual((note.text, note.order_number), ('Edited cue', 2))

        payload = {'tatib': self.tatib.pk,
                   'entries': [{'entry': entry.pk, 'order_number': number}
                               for number, entry in enumerate([note, last, first], 1)]}
        response = self.client.post(reverse('web-entry-reorder'),
                                    data=json.dumps(payload),
                                    content_type='application/json')
        self.assertEqual(response.status_code, 200, response.content[:400])
        self.assertEqual([entry.pk for entry in self.tatib.service_entries.all()],
                         [note.pk, last.pk, first.pk])

        response = self.client.post(reverse('web-entry-delete', kwargs={'pk': note.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertEqual([entry.order_number
                          for entry in self.tatib.service_entries.all()], [1, 2])

    def test_note_stage_and_toc_rendering(self):
        self._text(1, 'Salam', 'Kasih karunia')
        note = self._note(2)
        response = self.client.get(reverse('web-tatib-service', args=[self.tatib.pk]))
        items = {item['pk']: item for item in response.context['items'] if item.get('pk')}
        self.assertEqual(items[note.pk]['kind'], 'note')
        # Spec 289 supersedes spec 287's heading shape: like an untitled text
        # entry, the note shows its text as body paragraphs, no heading.
        self.assertEqual(items[note.pk]['title'], '')
        self.assertEqual(items[note.pk]['paras'],
                         [{'mark': '', 'voice': '', 'text': 'Display next after the prayer'}])
        toc = {item['pk']: item for item in response.context['toc_items'] if item.get('pk')}
        self.assertEqual(toc[note.pk]['mark'], 'note')
        self.assertEqual(toc[note.pk]['label'], 'Display next after the prayer')
        markup = response.content.decode()
        self.assertIn('data-entry-open="note"', markup)
        self.assertIn('+ Note', markup)

    def test_new_note_form_offers_only_the_text_field(self):
        response = self.client.get(self.new_url('note'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'data-entry-form="note"')
        self.assertContains(response, 'name="text"')
        self.assertNotContains(response, 'name="title"')
        self.assertNotContains(response, 'data-create-screen-mode')

    def test_new_note_form_caps_the_text_at_64_characters(self):
        response = self.client.get(self.new_url('note'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'maxlength="64"')

    def test_note_text_of_64_characters_is_accepted(self):
        text = 'x' * 64
        response = self.client.post(self.save_new_url(), {
            'kind': tatib.ServiceEntryKind.NOTE, 'text': text})
        self.assertEqual(response.status_code, 200, response.content[:400])
        self.assertEqual(self.tatib.service_entries.get().text, text)

    def test_note_text_over_64_characters_is_refused(self):
        response = self.client.post(self.save_new_url(), {
            'kind': tatib.ServiceEntryKind.NOTE, 'text': 'x' * 65})
        self.assertEqual(response.status_code, 400, response.content[:400])
        self.assertContains(response, 'at most 64 characters', status_code=400)
        self.assertFalse(self.tatib.service_entries.exists())

    def test_note_modal_has_no_preview_control(self):
        urls = [self.new_url('note'),
                reverse('web-entry-edit', args=[self._note(1).pk])]
        for url in urls:
            response = self.client.get(url)
            self.assertEqual(response.status_code, 200, url)
            self.assertNotContains(response, 'data-entry-preview', msg_prefix=url)

    def test_note_stage_shows_full_text_and_offers_no_preview(self):
        long = ('Paragraph one.\n\nParagraph two.\n\nParagraph three.\n\n'
                'Paragraph four is the unique tail.')
        self._text(1, 'Salam', 'Kasih karunia')
        note = self._note(2, long)
        markup = self.html()
        start = markup.index(f'data-entry-pk="{note.pk}"')
        end = markup.index('</section>', start)
        item = markup[start:end]
        self.assertIn('Paragraph four is the unique tail', item)
        self.assertNotIn('data-preview-open', item)

    def test_note_stage_64_characters_is_whole_and_has_no_preview(self):
        text = 'x' * 64
        self._text(1, 'Salam', 'Kasih karunia')
        note = self._note(2, text)
        markup = self.html()
        start = markup.index(f'data-entry-pk="{note.pk}"')
        end = markup.index('</section>', start)
        item = markup[start:end]
        self.assertIn(text, item)
        self.assertNotIn('data-preview-open', item)

    def test_a_template_note_is_carried_into_the_generated_service(self):
        template = tatib.TataIbadah.objects.create(name='Template catatan')
        tatib.ServiceEntry.objects.create(
            tatib=template, order_number=1, kind=tatib.ServiceEntryKind.TEXT,
            title='Salam', text='Kasih karunia')
        tatib.ServiceEntry.objects.create(
            tatib=template, order_number=2, kind=tatib.ServiceEntryKind.NOTE,
            text='Display KJ 255 after the prayer')
        tatib.ServiceEntry.objects.create(
            tatib=template, order_number=3, kind=tatib.ServiceEntryKind.TEXT,
            title='Penutup', text='Amin')
        response = self.client.post(
            reverse('web-tatib-generate', args=[template.pk]),
            data=json.dumps({'name': 'Ibadah Hasil', 'date': '2026-12-20', 'slots': []}),
            content_type='application/json')
        self.assertEqual(response.status_code, 201, response.content[:400])
        service = tatib.TataIbadah.objects.get(pk=response.json()['id'])
        rows = list(service.service_entries.order_by('order_number'))
        self.assertEqual([row.kind for row in rows],
                         [tatib.ServiceEntryKind.TEXT,
                          tatib.ServiceEntryKind.NOTE,
                          tatib.ServiceEntryKind.TEXT])
        self.assertEqual(rows[1].text, 'Display KJ 255 after the prayer')
        self.assertEqual(template.service_entries.count(), 3)

    def test_note_stage_item_carries_the_note_modifier_class(self):
        # Spec 289: without the modifier the item never gets the 64px column
        # the absolute kind icon needs, and the icon paints over the heading.
        self._note(1, text='acara khusus')
        markup = self.html()
        self.assertIn('tatib__item--note', markup)

    def test_note_heading_column_rules_exist_in_the_stylesheets(self):
        from pathlib import Path

        root = Path(__file__).resolve().parents[2]
        components = (root / 'static/styles/design/components.css').read_text()
        generate = (root / 'static/styles/design/generate.css').read_text()
        self.assertIn(
            '.tatib__item--scripture, .tatib__item--song, .tatib__item--note'
            ' { padding-left: 64px; }', components)
        self.assertIn(
            '.tatib__item--scripture, .tatib__item--song, .tatib__item--note'
            ' { padding-left: 60px; }', components)
        self.assertIn('.tatib__item--note', generate)
        self.assertIn('padding-left: 64px', generate)

    def test_an_empty_service_offers_five_tiles(self):
        empty = tatib.TataIbadah.objects.create(name='Ibadah kosong')
        markup = self.html(empty)
        self.assertEqual(markup.count('class="entry__empty-btn"'), 5)
        self.assertIn('title="Add Note"', markup)


class ServiceEntryReorderTests(TestCase):
    """The reorder endpoint (spec 006, slice 3).

    It follows the conventions the current item API already uses: one POST of
    `{entry, order_number}` pairs to a `/reorder` URL, answering with the order it left
    behind, rather than a per-row endpoint. Written before the endpoint exists, so the
    red run is a page of NoReverseMatch.
    """

    @classmethod
    def setUpTestData(cls):
        cls.tatib = tatib.TataIbadah.objects.create(name='Ibadah Minggu III')
        cls.other = tatib.TataIbadah.objects.create(name='Ibadah Sore')
        # This fixture is one valid shared sequence: entries can move in their slots,
        # while a legacy row between them keeps its place.
        cls.legacy = tatib.TataIbadahItem.objects.create(
            tatib=cls.tatib, item_type=tatib.TataIbadahItemType.TEXT,
            title='Pujian', text='KJ 120', order_number=2)

    def setUp(self):
        self.first = self.make(1, 'Pembukaan', 'Kasih karunia')
        self.second = self.make(3, 'Penutup', 'Amin')
        self.third = self.make(4, 'Doa', 'Bersyukurlah')
        self.elsewhere = tatib.ServiceEntry.objects.create(
            tatib=self.other, kind=tatib.ServiceEntryKind.TEXT,
            title='Sore', text='Selamat sore', order_number=1)

    def make(self, order, title, text):
        return tatib.ServiceEntry.objects.create(
            tatib=self.tatib, kind=tatib.ServiceEntryKind.TEXT, title=title, text=text,
            order_number=order)

    def url(self):
        return reverse('web-entry-reorder')

    def post(self, entries, service=None):
        payload = {'tatib': (service or self.tatib).pk,
                   'entries': [{'entry': entry.pk, 'order_number': number}
                               for number, entry in enumerate(entries, 1)]}
        return self.client.post(self.url(), data=json.dumps(payload),
                                content_type='application/json')

    def order_now(self, service=None):
        return list((service or self.tatib).service_entries
                    .order_by('order_number').values_list('pk', 'order_number'))

    # --- what a reorder does ------------------------------------------------

    def test_a_reorder_renumbers_the_entries_in_the_posted_order(self):
        response = self.post([self.third, self.first, self.second])
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.order_now(),
                         [(self.third.pk, 1), (self.first.pk, 3), (self.second.pk, 4)])

    def test_the_reorder_answers_with_the_order_it_left(self):
        response = self.post([self.third, self.first, self.second])
        self.assertEqual([row['entry'] for row in response.json()['entries']],
                         [self.third.pk, self.first.pk, self.second.pk])
        self.assertEqual([row['order_number'] for row in response.json()['entries']], [1, 3, 4])

    def test_the_reorder_returns_updated_parent_version_for_service_and_template(self):
        initial_version = self.tatib.version
        changed = self.post([self.third, self.first, self.second])
        self.assertEqual(changed.status_code, 200)
        self.tatib.refresh_from_db()
        self.assertEqual(self.tatib.version, initial_version + 1)
        self.assertEqual(changed.json()['version'], self.tatib.version)

        unchanged = self.post([self.third, self.first, self.second])
        self.assertEqual(unchanged.status_code, 200)
        self.tatib.refresh_from_db()
        self.assertEqual(unchanged.json()['version'], self.tatib.version)

        dated = tatib.TataIbadah.objects.create(name='Dated Service', date=date(2026, 11, 2))
        a = tatib.ServiceEntry.objects.create(
            tatib=dated, kind=tatib.ServiceEntryKind.TEXT, title='A', text='1', order_number=1)
        b = tatib.ServiceEntry.objects.create(
            tatib=dated, kind=tatib.ServiceEntryKind.TEXT, title='B', text='2', order_number=2)
        dated_before = dated.version
        dated_resp = self.post([b, a], service=dated)
        dated.refresh_from_db()
        self.assertEqual(dated.version, dated_before + 1)
        self.assertEqual(dated_resp.json()['version'], dated.version)

    def test_the_numbers_stay_contiguous_from_one(self):
        # a list that names only one entry: it goes first, the rest follow in the order
        # they were in, and nothing is left with a hole or a duplicate
        response = self.post([self.second])
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.order_now(),
                         [(self.second.pk, 1), (self.first.pk, 3), (self.third.pk, 4)])

    def test_a_reorder_leaves_the_legacy_items_alone(self):
        self.post([self.third, self.first, self.second])
        self.legacy.refresh_from_db()
        self.assertEqual(self.legacy.order_number, 2)
        self.assertEqual(self.legacy.text, 'KJ 120')

    def test_reorder_repairs_the_shared_order_after_the_old_api_renumbers_only_old_rows(self):
        old_response = self.client.post('/api/tatib/items/reorder',
                                        data=json.dumps({'items': [
                                            {'item': self.legacy.pk, 'order_number': 1}]}),
                                        content_type='application/json')
        self.assertEqual(old_response.status_code, 200)
        response = self.post([self.third, self.first, self.second])
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.order_now(),
                         [(self.third.pk, 2), (self.first.pk, 3), (self.second.pk, 4)])
        self.legacy.refresh_from_db()
        self.assertEqual(self.legacy.order_number, 1)
        self.assertEqual([row['order_number'] for row in response.json()['entries']], [2, 3, 4])

    # --- what it refuses ----------------------------------------------------

    def test_an_entry_from_another_service_is_refused(self):
        response = self.post([self.first, self.elsewhere])
        self.assertEqual(response.status_code, 400)
        self.assertEqual(self.order_now(),
                         [(self.first.pk, 1), (self.second.pk, 3), (self.third.pk, 4)])

    def test_a_reorder_without_its_service_is_refused(self):
        response = self.client.post(self.url(),
                                    data=json.dumps({'entries': [{'entry': self.first.pk,
                                                                  'order_number': 1}]}),
                                    content_type='application/json')
        self.assertEqual(response.status_code, 400)

    def test_a_service_that_is_not_there_is_refused(self):
        response = self.post([self.first], service=self.tatib)
        self.assertEqual(response.status_code, 200)          # the real one still works
        missing = self.client.post(self.url(),
                                   data=json.dumps({'tatib': 99999, 'entries': []}),
                                   content_type='application/json')
        self.assertEqual(missing.status_code, 400)

    def test_a_reorder_is_post_only(self):
        self.assertEqual(self.client.get(self.url()).status_code, 405)

    @override_settings(SIDEBAR_EDITORS_REQUIRE_LOGIN=True)
    def test_a_reorder_is_refused_when_editors_need_a_login(self):
        self.assertEqual(self.post([self.first, self.second, self.third]).status_code, 403)
        self.assertEqual(self.order_now(),
                         [(self.first.pk, 1), (self.second.pk, 3), (self.third.pk, 4)])


class ServiceReorderPaneTests(TestCase):
    """Where the reorder chrome lives (spec 006, slice 3).

    The order is arranged in the SIDEBAR, where the order is listed: each entry's row carries
    its handle and arrows, and the Save/Discard strip sits below the sections filter, in the
    part of the sidebar that never scrolls. The pane keeps the entries themselves and the
    question before leaving. There is no Reorder button: the first drag starts the mode.
    """

    @classmethod
    def setUpTestData(cls):
        cls.tatib = tatib.TataIbadah.objects.create(name='Ibadah Minggu III')
        cls.empty = tatib.TataIbadah.objects.create(name='Ibadah Sore')

    def setUp(self):
        tatib.ServiceEntry.objects.create(
            tatib=self.tatib, kind=tatib.ServiceEntryKind.TEXT, title='Pembukaan',
            text='Kasih karunia', order_number=1)
        self.second = tatib.ServiceEntry.objects.create(
            tatib=self.tatib, kind=tatib.ServiceEntryKind.TEXT, title='Penutup',
            text='Amin', order_number=2)

    def page(self, service):
        return self.client.get(reverse('web-tatib-service', args=[service.pk]))

    def test_every_entry_carries_its_own_handle(self):
        response = self.page(self.tatib)
        for entry in self.tatib.service_entries.order_by('order_number'):
            self.assertContains(response, 'data-move-grip="%s"' % entry.pk)
        # only the grip: no arrows beside it, and nothing wrapped around it
        self.assertNotContains(response, 'data-move-up')
        self.assertNotContains(response, 'data-move-down')
        self.assertNotContains(response, 'toc__move')
        self.assertNotContains(response, 'toc__arrow')

    def test_a_section_break_carries_a_handle_too(self):
        """A break is an entry like any other: it can be moved in the order."""
        break_ = tatib.ServiceEntry.objects.create(
            tatib=self.tatib, kind=tatib.ServiceEntryKind.SECTION_BREAK, title='Doa',
            order_number=3)
        response = self.page(self.tatib)
        self.assertContains(response, 'data-move-grip="%s"' % break_.pk)
        # and it is not announced as hidden: it now holds a focusable control
        self.assertContains(response, 'aria-label="Reorder this break')

    def test_the_reorder_endpoint_sits_below_the_filter(self):
        response = self.page(self.tatib)
        self.assertContains(response, 'ch__reorder')
        self.assertContains(response, 'data-reorder-group')
        self.assertContains(response, 'data-reorder-endpoint="%s"' % reverse('web-entry-reorder'))
        self.assertContains(response, 'data-reorder-for="%s"' % self.tatib.pk)
        # spec 026: a change is written at once -- no Save and no Discard
        self.assertNotContains(response, 'data-reorder-save')
        self.assertNotContains(response, 'data-reorder-discard')

    def test_there_is_no_reorder_button(self):
        # the mode is entered by dragging: a button would be a second way in
        self.assertNotContains(self.page(self.tatib), 'data-reorder-start')

    def test_there_is_no_question_before_leaving(self):
        # spec 026: nothing is ever unsaved, so there is nothing to ask about
        self.assertNotContains(self.page(self.tatib), 'data-reorder-confirm')

    def test_a_service_with_no_entries_offers_no_reorder_chrome(self):
        response = self.page(self.empty)
        self.assertNotContains(response, 'data-reorder-group')
        self.assertNotContains(response, 'data-reorder-confirm')
        self.assertNotContains(response, 'data-move-grip')


@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class ServiceProjectorTests(TestCase):
    """The new service projector (spec 006, slice 4).

    Written before the page exists: the URL it names does not resolve yet, so the
    first run is a page of NoReverseMatch.
    """

    @classmethod
    def setUpTestData(cls):
        cls.tatib = tatib.TataIbadah.objects.create(name='Ibadah Minggu III',
                                                    date=date(2026, 7, 12))

        b_lang = bible.Language.objects.create(name='Indonesia')
        version = bible.Version.objects.create(lang=b_lang, name='Terjemahan Baru',
                                               abbreviation='TB')
        book = bible.Book.objects.create(name='Mat', testament='new', number_of_chapters=28)
        cls.matius = bible.BookTranslation.objects.create(
            version=version, book=book, translation='Matius')
        bible.Verse.objects.create(book_translation=cls.matius, chapter=5, verse=2, text='ayat 2')
        bible.Verse.objects.create(book_translation=cls.matius, chapter=5, verse=3,
                                   text='ayat 3', title='Berbahagia')

        cls.songbook = songs.Book.objects.create(
            name='Kidung Jemaat', short_name='KJ', is_hymn_book=True)
        cls.song = songs.Song.objects.create(book=cls.songbook, number=152,
                                             title='Ada Kuasa dalam DarahNya')
        for number in (1, 2):
            songs.Verse.objects.create(song=cls.song, number=number, lyric=f'bait {number}')

    def projector_url(self):
        return f'/projector?service={self.tatib.pk}'

    def make(self, order, **fields):
        return tatib.ServiceEntry.objects.create(tatib=self.tatib, order_number=order, **fields)

    def html(self):
        response = self.client.get(self.projector_url())
        self.assertEqual(response.status_code, 200)
        return response.content.decode()

    # --- the page and its path --------------------------------------------

    def test_the_projector_lives_on_a_path_of_its_own(self):
        self.assertEqual(self.projector_url(), f'/projector?service={self.tatib.pk}')

    def test_an_unknown_service_is_a_404(self):
        response = self.client.get(f'/projector?service={99999}')
        self.assertEqual(response.status_code, 404)

    def test_it_is_a_page_of_its_own_with_quiet_projector_controls(self):
        html = self.html()
        self.assertIn('styles/design/tokens.css', html)      # the product's own dark palette
        self.assertIn('styles/design/projector.css', html)   # the display's own stylesheet
        self.assertIn('data-theme="dark"', html)             # pinned: a display is not a page
        self.assertNotIn('rail__menu', html)                 # not the reading shell
        self.assertNotIn('panelBody', html)
        self.assertIn('gkps-service-display', html)          # its own channel
        self.assertIn('id="corner-cue"', html)
        self.assertIn('class="mouse-zones"', html)

    def test_the_shortcuts_sheet_names_audio_and_video_in_groups_of_their_own(self):
        sheet = self.html().split('<div class="sheet" id="key-list">', 1)[1].split('\n  </div>', 1)[0]
        columns = [re.findall(r'<h3>([^<]+)</h3>', column)
                   for column in sheet.split('<div class="stack">')[1:]]
        # spec 187: one Audio and Video group on the left, one Passage group
        # merging the verse and library rows in the middle, Display/Find right.
        self.assertEqual(columns, [['Service', 'Song', 'Image and PDF', 'Audio and Video'],
                                   ['Passage', 'Library Detour'],
                                   ['Display', 'Find']])
        rows = {heading: re.findall(r'class="fn">([^<]+)</span>', body)
                for heading, body in re.findall(r'<h3>([^<]+)</h3>(.*?)</section>', sheet, re.S)}
        self.assertEqual(rows['Audio and Video'], ['Play/Pause'])
        self.assertEqual(rows['Display'][:3], ['Show or Hide Words', 'Show or Hide Corner',
                                               'Keyboard Shortcuts'])
        self.assertIn('Find in Service', rows['Display'])
        self.assertIn('Passage or Song', rows['Display'])
        self.assertNotIn('Audio/Video Play/Pause', sheet)
        self.assertIn('class="k sp glyph" title="Space" aria-label="Space"', sheet)
        self.assertIn('class="space-mark"', sheet)

    # --- what it shows ----------------------------------------------------

    def screens(self, html=None):
        return [part.split('</section>', 1)[0]
                for part in (html or self.html()).split('<section class="screen')[1:]]

    def test_a_passage_is_one_verse_a_screen_headed_by_its_reference_and_title(self):
        self.make(1, kind=tatib.ServiceEntryKind.SCRIPTURE, book_translation=self.matius,
                  chapter=5, verse_start=2, verse_end=3)
        screens = self.screens()
        self.assertEqual(len(screens), 3)                    # both verses, then one built-in blank
        self.assertIn('is-blank', screens[2])
        self.assertIn('Matius 5:2', screens[0])
        self.assertIn('ayat 2', screens[0])
        self.assertNotIn('ayat 3', screens[0])
        self.assertIn('Matius 5:3', screens[1])
        self.assertIn('Berbahagia', screens[1])              # the verse's own title, when it has one
        self.assertIn('ayat 3', screens[1])

    def test_a_scripture_screen_carries_its_verse_and_the_entry_its_bounds(self):
        self.make(1, kind=tatib.ServiceEntryKind.SCRIPTURE, book_translation=self.matius,
                  chapter=5, verse_start=2, verse_end=3)
        response = self.client.get(self.projector_url())
        entry = response.context['projector_entries'][0]
        screens = response.context['projector_screens_data']
        self.assertEqual(entry['verse_start'], 2)
        self.assertEqual(entry['verse_end'], 3)
        self.assertEqual([screen.get('verse') for screen in screens], [2, 3, None])

    def test_projector_metadata_keeps_entry_bait_and_rest_boundaries(self):
        self.make(1, kind=tatib.ServiceEntryKind.SONG, song=self.song, verses=[self.song.verse_set.get(number=n).pk for n in [1, 2]])
        self.make(2, kind=tatib.ServiceEntryKind.SECTION_BREAK, title='Persembahan')
        response = self.client.get(self.projector_url())
        entries = response.context['projector_entries']
        screens = response.context['projector_screens_data']
        self.assertEqual([(entry['start'], entry['end']) for entry in entries], [(0, 3), (4, 4)])
        self.assertEqual([(bait['number'], bait['start'], bait['end'])
                          for bait in entries[0]['baits']], [(1, 0, 1), (2, 2, 3)])
        self.assertTrue(screens[1]['bait_rest'])
        self.assertTrue(screens[3]['bait_rest'])
        self.assertEqual(entries[1]['type'], 'break')

    def test_payload_has_stable_keys_versions_and_comparison_fields(self):
        legacy = tatib.TataIbadahItem.objects.create(
            tatib=self.tatib, item_type=tatib.TataIbadahItemType.TEXT,
            title='Legacy', text='old words', order_number=1)
        modern = self.make(2, kind=tatib.ServiceEntryKind.TEXT,
                           title='Modern', text='new words')
        self.make(3, kind=tatib.ServiceEntryKind.SONG, song=self.song,
                  verses=[self.song.verse_set.get(number=n).pk for n in [1, 2]])
        response = self.client.get(self.projector_url())
        entries = {entry['key']: entry for entry in response.context['projector_entries']}
        screens = response.context['projector_screens_data']
        self.assertIn(f'legacy-{legacy.pk}', entries)
        self.assertIn(f'entry-{modern.pk}', entries)
        self.assertEqual(entries[f'legacy-{legacy.pk}']['version'], legacy.version)
        self.assertEqual(entries[f'entry-{modern.pk}']['version'], modern.version)
        self.assertEqual(entries[f'legacy-{legacy.pk}']['title'], 'Legacy')
        self.assertEqual(entries[f'legacy-{legacy.pk}']['content'], 'old words')
        self.assertEqual(entries[f'entry-{modern.pk}']['title'], 'Modern')
        self.assertEqual(entries[f'entry-{modern.pk}']['content'], 'new words')
        self.assertTrue(all('title' in entry and 'content' in entry for entry in entries.values()))
        self.assertTrue(all(screen.get('entry_key') for screen in screens))
        self.assertEqual([screen.get('verse') for screen in screens
                          if screen.get('bait') == 1][:2],
                         [self.song.verse_set.get(number=1).pk] * 2)

    def test_passage_metadata_has_its_other_translation_without_changing_entry(self):
        sim_version = bible.Version.objects.create(
            lang=self.matius.version.lang, name='Simalungun', abbreviation='SIM')
        sim = bible.BookTranslation.objects.create(
            version=sim_version, book=self.matius.book, translation='Mateus')
        bible.Verse.objects.create(book_translation=sim, chapter=5, verse=2, text='ayat SIM')
        entry = self.make(1, kind=tatib.ServiceEntryKind.SCRIPTURE,
                          book_translation=self.matius, chapter=5, verse_start=2)
        response = self.client.get(self.projector_url())
        variants = response.context['projector_screens_data'][0]['translations']
        self.assertEqual(variants['TB']['line'], 'ayat 2')
        self.assertEqual(variants['SIM']['line'], 'ayat SIM')
        entry.refresh_from_db()
        self.assertEqual(entry.book_translation_id, self.matius.pk)

    def test_library_detours_return_song_and_passage_without_changing_service(self):
        song_url = f'/projector/detour/?service={self.tatib.pk}'
        song = self.client.get(song_url, {'kind': 'song', 'song_id': self.song.pk})
        self.assertEqual(song.status_code, 200)
        self.assertEqual([bait['number'] for bait in song.json()['baits']], [1, 2])
        passage = self.client.get(song_url, {
            'kind': 'passage', 'book_id': self.matius.book_id, 'chapter': 5, 'verse': 2,
        })
        self.assertEqual(passage.status_code, 200)
        self.assertEqual(passage.json()['translations']['TB']['line'], 'ayat 2')
        next_verse = self.client.get(song_url, {
            'kind': 'passage', 'book_id': self.matius.book_id, 'chapter': 5, 'verse': 2,
            'action': 'next', 'level': 'plain',
        })
        self.assertEqual(next_verse.json()['verse'], 3)
        self.assertEqual(tatib.ServiceEntry.objects.filter(tatib=self.tatib).count(), 0)

    def test_library_lookup_finds_a_passage_and_song(self):
        url = f'/projector/lookup/?service={self.tatib.pk}'
        passage = self.client.get(url, {'q': 'Mat 5:2'})
        self.assertEqual(passage.status_code, 200)
        self.assertTrue(any(row['kind'] == 'passage' for row in passage.json()['results']))
        song = self.client.get(url, {'q': 'KJ 152'})
        self.assertEqual(song.status_code, 200)
        self.assertEqual(song.json()['results'][0]['label'], 'KJ 152 Ada Kuasa dalam DarahNya')

    def test_library_lookup_includes_hymn_sub_number_but_not_a_prefix_for_other_songs(self):
        url = f'/projector/lookup/?service={self.tatib.pk}'
        hymn = songs.Song.objects.create(
            book=self.songbook, number=223, sub_number='a', title='Haleluya')
        other_book = songs.Book.objects.create(name='Lagu', short_name='LG', is_hymn_book=False)
        songs.Song.objects.create(book=other_book, number=3, title='Nyanyian Baru')

        hymn_rows = self.client.get(url, {'q': 'KJ 223a'}).json()['results']
        self.assertEqual(hymn_rows[0]['target']['song_id'], hymn.pk)
        self.assertEqual(hymn_rows[0]['label'], 'KJ 223A Haleluya')
        other_rows = self.client.get(url, {'q': 'Nyanyian Baru'}).json()['results']
        self.assertEqual(other_rows[0]['label'], 'Nyanyian Baru')

    def test_library_lookup_only_shows_strong_reference_title_or_number_matches(self):
        url = f'/projector/lookup/?service={self.tatib.pk}'
        self.assertEqual(self.client.get(url, {'q': 'Kuasa'}).json()['results'][0]['kind'], 'song')
        self.assertEqual(self.client.get(url, {'q': 'KJ'}).json()['results'], [])
        self.assertEqual(self.client.get(url, {'q': 'ayat 2'}).json()['results'], [])
        self.assertEqual(self.client.get(url, {'q': 'bait 1'}).json()['results'], [])

    def test_library_lookup_prefers_exact_song_titles_over_prefix_book_and_lyric_hits(self):
        url = f'/projector/lookup/?service={self.tatib.pk}'
        exact = songs.Song.objects.create(book=self.songbook, number=151, title='Haleluya')
        songs.Song.objects.create(book=self.songbook, number=153, title='Haleluya Besar')
        lyric_only = songs.Song.objects.create(book=self.songbook, number=154, title='Pujian Baru')
        songs.Verse.objects.create(song=lyric_only, number=1, lyric='Haleluya bagi Tuhan')
        haleluya_book = songs.Book.objects.create(name='Haleluya', short_name='HAL')
        songs.Song.objects.create(book=haleluya_book, number=1, title='Nyanyian Pagi')

        rows = self.client.get(url, {'q': 'haleluya'}).json()['results']
        self.assertEqual([row['target']['song_id'] for row in rows], [exact.pk])

    def test_library_lookup_keeps_exact_song_number_without_book_prefix(self):
        url = f'/projector/lookup/?service={self.tatib.pk}'
        song = songs.Song.objects.create(book=self.songbook, number=1152, title='Another Song')
        rows = self.client.get(url, {'q': '152'}).json()['results']
        self.assertEqual([row['target']['song_id'] for row in rows], [self.song.pk, song.pk])

    def test_library_lookup_matches_bare_number_substrings_across_books_without_a_cap(self):
        exact_kj = songs.Song.objects.create(book=self.songbook, number=12, title='Exact in KJ')
        other = songs.Book.objects.create(
            name='Nyanyikanlah Kidung Baru', short_name='NKB', is_hymn_book=True)
        exact_other = songs.Song.objects.create(book=other, number=12, title='Exact in NKB')
        prefix_120 = songs.Song.objects.create(book=other, number=120, title='Prefix 120')
        prefix_121 = songs.Song.objects.create(book=other, number=121, title='Prefix 121')
        substring_212 = songs.Song.objects.create(book=other, number=212, title='Substring 212')
        substring_312 = songs.Song.objects.create(book=other, number=312, title='Substring 312')
        extras = [songs.Song.objects.create(book=other, number=1200 + index, title=f'Extra {index}')
                  for index in range(14)]
        inactive = songs.Song.objects.create(
            book=other, number=12000, title='Deleted', is_deleted=True)
        url = f'/projector/lookup/?service={self.tatib.pk}'

        rows = self.client.get(url, {'q': '012'}).json()['results']
        ids = [row['target']['song_id'] for row in rows]
        self.assertEqual(ids, [exact_kj.pk, exact_other.pk, prefix_120.pk,
                               prefix_121.pk, *[row.pk for row in extras],
                               substring_212.pk, substring_312.pk])
        self.assertGreater(len(rows), 12)
        self.assertNotIn(inactive.pk, ids)

    def test_library_lookup_matches_hymn_book_and_number_prefix_without_truncating(self):
        url = f'/projector/lookup/?service={self.tatib.pk}'
        book = songs.Book.objects.create(
            name='Nyanyikanlah Kidung Baru', short_name='NKB', is_hymn_book=True)
        for number in range(200, 220):
            songs.Song.objects.create(book=book, number=number, title=f'Song {number}')
        target = songs.Song.objects.create(
            book=book, number=223, sub_number='a', title='Haleluya')
        songs.Song.objects.create(book=book, number=223, sub_number='b', title='Other variant')

        self.assertEqual(self.client.get(url, {'q': 'NKB'}).json()['results'], [])
        for query in ('NKB 2', 'Nyanyikanlah Kidung Baru 2',
                      'NKB 22', 'Nyanyikanlah Kidung Baru 22',
                      'NKB 223', 'Nyanyikanlah Kidung Baru 223',
                      'NKB 223A', 'Nyanyikanlah Kidung Baru 223A'):
            rows = self.client.get(url, {'q': query}).json()['results']
            self.assertIn(target.pk, [row['target']['song_id'] for row in rows], query)
        exact_variant = self.client.get(url, {'q': 'NKB 223A'}).json()['results']
        self.assertEqual([row['target']['song_id'] for row in exact_variant], [target.pk])

    def test_library_lookup_matches_bible_book_and_chapter_prefix(self):
        url = f'/projector/lookup/?service={self.tatib.pk}'
        for chapter in (2, 20, 22):
            bible.Verse.objects.create(
                book_translation=self.matius, chapter=chapter, verse=1, text='ayat')
        self.assertEqual(self.client.get(url, {'q': 'Mat'}).json()['results'], [])
        for query in ('Mat 2', 'Matius 2'):
            rows = self.client.get(url, {'q': query}).json()['results']
            self.assertEqual([row['label'] for row in rows],
                             ['Matius 2', 'Matius 20', 'Matius 22'])
            self.assertEqual([row['target']['verse'] for row in rows], [1, 1, 1])
        chapter_without_verse_one = self.client.get(url, {'q': 'Mat 5'}).json()['results'][0]
        self.assertEqual(chapter_without_verse_one['label'], 'Matius 5')
        self.assertEqual(chapter_without_verse_one['target']['verse'], 2)
        detour = self.client.get(f'/projector/detour/?service={self.tatib.pk}',
                                 {'kind': 'passage', 'book_id': self.matius.book_id,
                                  'chapter': 5, 'verse': chapter_without_verse_one['target']['verse']})
        self.assertEqual(detour.status_code, 200)
        self.assertEqual(detour.json()['verse'], 2)
        verse = self.client.get(url, {'q': 'Mat 5:2'}).json()['results']
        self.assertEqual(verse[0]['label'], 'Matius 5:2')
        self.assertEqual(verse[0]['target']['verse'], 2)

    def test_a_text_shows_two_lines_at_a_time_under_its_own_header(self):
        self.make(1, kind=tatib.ServiceEntryKind.TEXT, title='Salam',
                  text='satu\ndua\ntiga\nempat\nlima')
        screens = self.screens()
        self.assertEqual(len(screens), 4)                    # two, two, the last alone, then a blank
        self.assertIn('is-blank', screens[3])
        for block in screens[:3]:
            self.assertIn('Salam', block)
        self.assertIn('satu', screens[0])
        self.assertIn('dua', screens[0])
        self.assertNotIn('tiga', screens[0])
        self.assertIn('tiga', screens[1])
        self.assertIn('empat', screens[1])
        self.assertIn('lima', screens[2])

    def test_a_text_uses_saved_custom_boundaries_and_keeps_blank_lines_mandatory(self):
        self.make(1, kind=tatib.ServiceEntryKind.TEXT, title='Salam',
                  text='one\ntwo\nthree\nfour\n\nfive\nsix',
                  screen_breaks=[3])
        screens = self.screens()
        self.assertEqual(len(screens), 4)
        self.assertIn('one', screens[0])
        self.assertIn('three', screens[0])
        self.assertNotIn('four', screens[0])
        self.assertIn('four', screens[1])
        self.assertIn('five', screens[2])
        self.assertIn('six', screens[2])
        self.assertIn('is-blank', screens[3])

    def test_a_single_screen_text_shows_the_whole_body_on_one_screen(self):
        self.make(1, kind=tatib.ServiceEntryKind.TEXT, default_screen_mode='single_screen', title='Doa',
                  text='baris satu\nbaris dua\n\nbaris empat')
        screens = self.screens()
        self.assertEqual(len(screens), 2)                    # the whole body, then a blank
        self.assertIn('is-blank', screens[1])
        self.assertIn('data-fit="single"', screens[0])
        self.assertIn('Doa', screens[0])
        self.assertIn('baris satu', screens[0])
        self.assertIn('baris dua', screens[0])
        self.assertIn('baris empat', screens[0])

    def test_single_screen_custom_breaks_keep_title_and_paragraph_spacing(self):
        self.make(1, kind=tatib.ServiceEntryKind.TEXT, default_screen_mode='single_screen', title='Doa',
                  text='one\ntwo\n\nthree\nfour\n\nfive', screen_breaks=[2, 5])
        screens = self.screens()
        self.assertEqual(len(screens), 4)
        self.assertTrue(all('Doa' in screen and 'data-fit="single"' in screen
                            for screen in screens[:3]))
        self.assertIn('one', screens[0])
        self.assertIn('two', screens[0])
        self.assertNotIn('three', screens[0])
        self.assertIn('three', screens[1])
        self.assertIn('four', screens[1])
        self.assertNotIn('five', screens[1])
        self.assertIn('five', screens[2])
        self.assertIn('is-blank', screens[3])

    def test_single_screen_blank_paragraph_does_not_break_by_itself(self):
        self.make(1, kind=tatib.ServiceEntryKind.TEXT, default_screen_mode='single_screen',
                  text='one\n\ntwo\nthree', screen_breaks=[])
        screens = self.screens()
        self.assertEqual(len(screens), 2)
        self.assertIn('one', screens[0])
        self.assertIn('two', screens[0])

    def test_a_song_shows_its_lyrics_alone_in_pairs(self):
        self.make(1, kind=tatib.ServiceEntryKind.SONG, song=self.song, verses=[self.song.verse_set.get(number=n).pk for n in [1, 2]])
        screens = self.screens()
        self.assertEqual(len(screens), 4)                    # each verse, then its own blank
        self.assertIn('bait 1', screens[0])
        self.assertNotIn('bait 2', screens[0])
        self.assertIn('is-blank', screens[1])
        self.assertIn('bait 2', screens[2])
        self.assertIn('is-blank', screens[3])
        self.assertNotIn('Kidung Jemaat', screens[0])         # the words alone: no citation
        self.assertNotIn('screen__head', screens[0])

    def test_a_voiced_line_carries_its_mark_and_words_apart(self):
        """Spec 180: the overlay hangs a wrapped line under its words, so the mark and the
        words travel beside the full line the projector paints."""
        self.make(1, kind=tatib.ServiceEntryKind.TEXT, title='Salam',
                  text='L. Kasih karunia Tuhan beserta kita semua\nJ. Amin.')
        lines = reading_views._projector_data(self.tatib)['screens'][0]['lines']
        self.assertEqual(lines[0]['text'], 'L. Kasih karunia Tuhan beserta kita semua')
        self.assertEqual(lines[0]['mark'], 'L.')
        self.assertEqual(lines[0]['words'], 'Kasih karunia Tuhan beserta kita semua')
        self.assertEqual(lines[0]['voice'], 'leader')
        self.assertEqual(lines[1]['mark'], 'J.')
        self.assertEqual(lines[1]['words'], 'Amin.')

    def test_a_blank_line_holds_a_line_alone(self):
        self.make(1, kind=tatib.ServiceEntryKind.TEXT, text='satu\ndua\n\ntiga')
        screens = self.screens()
        self.assertEqual(len(screens), 3)
        self.assertIn('dua', screens[0])
        self.assertNotIn('tiga', screens[0])
        self.assertIn('tiga', screens[1])
        self.assertIn('is-blank', screens[2])

    def test_a_song_verse_keeps_its_line_pairs_then_one_blank(self):
        songs.Verse.objects.filter(song=self.song, number=1).update(lyric='satu\ndua\ntiga')
        self.make(1, kind=tatib.ServiceEntryKind.SONG, song=self.song, verses=[self.song.verse_set.get(number=n).pk for n in [1]])
        screens = self.screens()
        self.assertEqual(len(screens), 3)
        self.assertIn('satu', screens[0])
        self.assertIn('dua', screens[0])
        self.assertIn('tiga', screens[1])
        self.assertNotIn('is-blank', screens[1])
        self.assertIn('is-blank', screens[2])

    def test_a_text_then_a_section_break_shows_both_blanks(self):
        self.make(1, kind=tatib.ServiceEntryKind.TEXT, title='Salam', text='satu')
        self.make(2, kind=tatib.ServiceEntryKind.SECTION_BREAK, title='Persembahan')
        screens = self.screens()
        self.assertEqual(len(screens), 3)
        self.assertIn('Salam', screens[0])
        self.assertIn('is-blank', screens[1])
        self.assertIn('is-blank', screens[2])
        self.assertNotIn('Persembahan', screens[2])

    def test_the_built_in_blank_is_not_a_row_in_the_order(self):
        self.make(1, kind=tatib.ServiceEntryKind.TEXT, title='Salam', text='satu')
        html = self.client.get(reverse('web-tatib-service', args=[self.tatib.pk])).content.decode()
        pane = html.split('id="readBody"')[1]
        self.assertEqual(tatib.ServiceEntry.objects.filter(tatib=self.tatib).count(), 1)
        self.assertNotIn('tatib__eos', pane)

    def test_a_section_break_shows_nothing(self):
        self.make(1, kind=tatib.ServiceEntryKind.SECTION_BREAK, title='Persembahan')
        screens = self.screens()
        self.assertEqual(len(screens), 1)
        self.assertIn('is-blank', screens[0])
        self.assertNotIn('Persembahan', screens[0])          # the operator's note stays off screen
        self.assertNotIn('screen__head', screens[0])
        self.assertNotIn('screen__line', screens[0])

    def test_the_legacy_rows_ride_along_before_the_entries(self):
        """A service built before spec 006 still displays: the pane's order is the
        display's order, and its rows take the same shape."""
        tatib.TataIbadahItem.objects.create(
            tatib=self.tatib, order_number=1, item_type=tatib.TataIbadahItemType.TEXT,
            title='Nas', text='Tuhan adalah gembalaku')
        self.make(2, kind=tatib.ServiceEntryKind.TEXT, title='Salam', text='Tuhan beserta kita')
        screens = self.screens()
        self.assertEqual(len(screens), 4)
        self.assertIn('Nas', screens[0])
        self.assertIn('Tuhan adalah gembalaku', screens[0])
        self.assertIn('is-blank', screens[1])
        self.assertIn('Salam', screens[2])
        self.assertIn('is-blank', screens[3])

    def test_projector_follows_the_shared_order_not_the_model_type(self):
        tatib.TataIbadahItem.objects.create(
            tatib=self.tatib, order_number=2, item_type=tatib.TataIbadahItemType.TEXT,
            title='Legacy second', text='Old words')
        self.make(1, kind=tatib.ServiceEntryKind.TEXT, title='Entry first', text='New words')

        screens = self.screens()

        self.assertEqual(len(screens), 4)
        self.assertIn('Entry first', screens[0])
        self.assertIn('is-blank', screens[1])
        self.assertIn('Legacy second', screens[2])
        self.assertIn('is-blank', screens[3])

    def test_a_lyric_change_reaches_a_fresh_projection(self):
        """What Update fetches is resolved at request time: the lyrics are the song's
        own, so an edit reaches every service that uses it."""
        self.make(1, kind=tatib.ServiceEntryKind.SONG, song=self.song, verses=[self.song.verse_set.get(number=n).pk for n in [1]])
        self.assertIn('bait 1', self.html())
        songs.Verse.objects.filter(song=self.song, number=1).update(lyric='bait satu yang baru')
        self.assertIn('bait satu yang baru', self.html())

    def test_the_display_starts_at_its_first_screen_and_off(self):
        html = self.html()
        self.assertIn('data-current-screen="0"', html)
        self.assertIn('data-showing="false"', html)

    # --- the shell's project button ---------------------------------------

    def test_the_reading_page_offers_the_project_button_with_its_icon(self):
        html = self.client.get(reverse('web-tatib-service',
                                       args=[self.tatib.pk])).content.decode()
        self.assertIn('data-project-open', html)
        self.assertIn(f'data-projector-url="/projector?service={self.tatib.pk}"', html)
        self.assertIn('data-project-service="', html)        # which service it would display
        self.assertIn('gkps-service-display', html)          # the same channel
        self.assertIn('data-project-label', html)            # the icon rides beside a label
        self.assertIn('Stop projecting', html)               # the label it takes while displaying
        # it rides with the date, at the top right, above the service's own words
        self.assertLess(html.index('read__head-top'), html.index('data-project-open'))
        self.assertLess(html.index('data-project-open'), html.index('readBody'))

    def test_the_reading_page_shows_only_the_reference_for_a_passage_and_a_song(self):
        """The pane is the running order: the words belong on the display."""
        self.make(1, kind=tatib.ServiceEntryKind.SCRIPTURE, book_translation=self.matius,
                  chapter=5, verse_start=2, verse_end=3)
        self.make(2, kind=tatib.ServiceEntryKind.SONG, song=self.song, verses=[self.song.verse_set.get(number=n).pk for n in [1, 2]])
        html = self.client.get(reverse('web-tatib-service',
                                       args=[self.tatib.pk])).content.decode()
        pane = html.split('id="readBody"')[1]
        self.assertIn('Matius 5:2-3', pane)
        self.assertIn('KJ 152 — Ada Kuasa dalam DarahNya', pane)
        self.assertNotIn('ayat 2', pane)
        self.assertNotIn('bait 1', pane)

    def test_the_project_button_is_only_on_a_service(self):
        for name, args in (('web-index', []), ('web-tatib', []), ('web-search', [])):
            with self.subTest(url=name):
                response = self.client.get(reverse(name, args=args))
                self.assertNotIn('data-project-open', response.content.decode())


@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class RetiredWebRouteTests(TestCase):
    """The addresses this release retires (spec 194), and the archive over them.

    Every retired address is one 302 to its live successor: the three old OBS docks
    to /obs/dock, the four old OBS sources to /obs/blank, /home/ and every /manage/…
    address to /. The three /songs/books* moves predate the slice, keep their 301 and
    are re-pointed at the reading pages. /archive/… answers the successor in one hop,
    computed from the same table, so the next release can delete the retirement and
    keep the site.
    """

    ARCHIVE_CASES = (
        ('/archive', '/'),
        ('/archive/', '/'),
        ('/archive/home/', '/'),
        ('/archive/manage/songs/12/', '/'),
        ('/archive/songs/', '/songs/'),
        ('/archive/songs/books', '/songs/'),
        ('/archive/obs/songs/source', '/obs/blank'),
        ('/archive/obs/songs/dock/', '/obs/dock'),
    )

    @classmethod
    def setUpTestData(cls):
        cls.book = songs.Book.objects.create(
            name='Nyanyikanlah Kidung Baru', short_name='NKB', is_hymn_book=True)
        cls.song = songs.Song.objects.create(book=cls.book, title='Di Waktu Malam')
        songs.Verse.objects.create(song=cls.song, number=1, lyric='Di waktu malam')
        cls.service = tatib.TataIbadah.objects.create(
            name='Ibadah Minggu III', date=date(2026, 8, 23), is_active=True)

    # --- /home/ and /manage/ (FR-001, FR-002) --------------------------------

    def test_home_answers_302_to_the_root(self):
        for url in ('/home', '/home/'):
            with self.subTest(url=url):
                self.assertRedirects(self.client.get(url), '/')
        self.assertRedirects(self.client.get('/home/?from=mail'), '/?from=mail')

    @override_settings(MAINTENANCE_MODE=True)
    def test_home_answers_302_even_while_maintenance_is_on(self):
        """The retirement is not the maintenance notice: /home/ must not serve the
        temporary page again just because MAINTENANCE_MODE is on."""
        response = self.client.get('/home/')
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response['Location'], '/')

    def test_every_manage_address_answers_302_to_the_root(self):
        for url in ('/manage', '/manage/', '/manage/songs/', '/manage/songs/12/'):
            with self.subTest(url=url):
                self.assertRedirects(self.client.get(url), '/')
        self.assertRedirects(self.client.get('/manage/songs/?page=2'), '/?page=2')

    # --- the old OBS addresses (FR-003, FR-004, FR-005) ----------------------

    def test_each_old_dock_answers_302_to_the_one_dock(self):
        for path in ('obs/bible/dock', 'obs/songs/dock', 'obs/tatib/dock'):
            for url in ('/%s' % path, '/%s/' % path):
                with self.subTest(url=url):
                    self.assertRedirects(self.client.get(url), '/obs/dock')

    def test_each_old_source_answers_302_to_the_blank_page(self):
        for path in ('obs/bible/source', 'obs/songs/source',
                     'obs/tatib/source', 'obs/project/source'):
            for url in ('/%s' % path, '/%s/' % path):
                with self.subTest(url=url):
                    self.assertRedirects(self.client.get(url), '/obs/blank')

    def test_the_old_settings_page_answers_302_to_the_root(self):
        for url in ('/obs/project/settings', '/obs/project/settings/'):
            with self.subTest(url=url):
                self.assertRedirects(self.client.get(url), '/')

    def test_no_old_obs_address_renders_a_page(self):
        """SC-001: seven of seven old addresses answer 302 with no body at all."""
        addresses = [
            '/%s%s' % (path, edge)
            for path in ('obs/bible/dock', 'obs/songs/dock', 'obs/tatib/dock',
                         'obs/bible/source', 'obs/songs/source',
                         'obs/tatib/source', 'obs/project/settings')
            for edge in ('', '/')
        ]
        for url in addresses:
            response = self.client.get(url)
            with self.subTest(url=url):
                self.assertEqual(response.status_code, 302)
                self.assertEqual(response.content, b'')

    # --- the page the old sources land on (FR-006) ---------------------------

    def test_the_blank_page_is_transparent_and_uncached(self):
        response = self.client.get('/obs/blank')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Cache-Control'], 'no-store')
        html = response.content.decode()
        self.assertIn('html, body { margin: 0; padding: 0; background: transparent; }', html)

    def test_the_blank_page_paints_only_the_note(self):
        html = self.client.get('/obs/blank').content.decode()
        for marker in ('<script', '<img', '<link'):
            with self.subTest(marker=marker):
                self.assertNotIn(marker, html)
        body = html.split('<body>', 1)[1]
        text = ' '.join(re.sub(r'<[^>]+>', ' ', body).split())
        self.assertEqual(text, 'Old OBS source Switch to /obs/source/overlay')

    # --- what stays live (FR-007, FR-011) ------------------------------------

    def test_the_reading_addresses_keep_their_answers(self):
        addresses = ('/songs/', '/songs/%d/' % self.song.pk,
                     '/tatib/', '/tatib/%d/' % self.service.pk)
        for url in addresses:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_the_legacy_song_lists_redirect_to_the_reading_pages(self):
        cases = (
            ('/songs/books', '/songs/'),
            ('/songs/books/%d' % self.book.pk, '/songs/book/%d/' % self.book.pk),
            ('/songs/songs/%d' % self.song.pk, '/songs/%d/' % self.song.pk),
        )
        for url, destination in cases:
            with self.subTest(url=url):
                self.assertRedirects(self.client.get(url), destination, status_code=301)

    # --- the archive (FR-008, FR-009, SC-004, SC-005) ------------------------

    def test_the_archive_answers_the_successor_in_one_hop(self):
        for url, destination in self.ARCHIVE_CASES:
            with self.subTest(url=url):
                self.assertRedirects(self.client.get(url), destination)

    def test_the_archive_keeps_an_unknown_address_as_it_is(self):
        response = self.client.get('/archive/nowhere/')
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response['Location'], '/nowhere/')

    def test_the_archive_never_names_another_host(self):
        """A browser reads /\\evil.example and //evil.example as //evil.example."""
        response = self.client.get('/archive/%5Cevil.example')
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response['Location'], '/')
        response = self.client.get('/archive//evil.example')
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response['Location'], '/evil.example')

    def test_the_archive_keeps_the_query_string(self):
        self.assertRedirects(self.client.get('/archive/home/?from=mail'), '/?from=mail')

    def test_no_retired_or_archived_address_answers_301(self):
        addresses = []
        for old, _ in retirement.RETIRED:
            addresses += ['/%s' % old, '/%s/' % old]
        for old, _ in retirement.RETIRED_PREFIXES:
            addresses += ['/%s' % old, '/%s/' % old, '/%s/songs/12/' % old]
        addresses += [url for url, _ in self.ARCHIVE_CASES]
        for url in addresses:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 302)

    def test_every_retired_location_resolves_to_a_200(self):
        addresses = ['/%s' % old for old, _ in retirement.RETIRED]
        addresses += [url for url, _ in self.ARCHIVE_CASES]
        for url in addresses:
            location = self.client.get(url)['Location']
            with self.subTest(url=url, location=location):
                self.assertEqual(self.client.get(location).status_code, 200)
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class LegacyTatibItemEditorTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.service = tatib.TataIbadah.objects.create(name='Ibadah Minggu III')
        cls.first = tatib.TataIbadahItem.objects.create(
            tatib=cls.service, item_type=tatib.TataIbadahItemType.TEXT,
            title='Pembukaan', text='KJ 120', order_number=1)
        cls.break_item = tatib.TataIbadahItem.objects.create(
            tatib=cls.service, item_type=tatib.TataIbadahItemType.END_OF_SECTION,
            title='', text='Catatan operator', order_number=2)
        cls.last = tatib.TataIbadahItem.objects.create(
            tatib=cls.service, item_type=tatib.TataIbadahItemType.TEXT,
            title='Penutup', text='Doa', order_number=3)

    def test_old_rows_render_edit_and_delete_controls(self):
        html = self.client.get(reverse('web-tatib-service', args=[self.service.pk])).content.decode()
        for item in (self.first, self.break_item, self.last):
            self.assertIn(f'data-old-item-edit="{item.pk}"', html)
            self.assertIn(f'data-old-item-delete="{item.pk}"', html)

    def test_old_row_add_controls_carry_a_stable_insertion_marker(self):
        html = self.client.get(reverse('web-tatib-service', args=[self.service.pk])).content.decode()
        for item in (self.first, self.break_item, self.last):
            self.assertIn(f'data-entry-after="l{item.pk}"', html)

    def test_text_item_form_prefills_its_title_and_text(self):
        response = self.client.get(reverse('web-old-item-edit', args=[self.first.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'data-old-item-form="text"')
        self.assertContains(response, 'value="Pembukaan"')
        self.assertContains(response, 'KJ 120')

    def test_text_item_update_changes_only_its_title_and_text(self):
        response = self.client.post(reverse('web-old-item-save', args=[self.first.pk]), {
            'title': 'Nyanyian Pembukaan', 'text': 'KJ 152',
            'item_type': tatib.TataIbadahItemType.END_OF_SECTION,
        })
        self.assertEqual(response.status_code, 200)
        self.first.refresh_from_db()
        self.break_item.refresh_from_db()
        self.assertEqual((self.first.item_type, self.first.title, self.first.text),
                         (tatib.TataIbadahItemType.TEXT, 'Nyanyian Pembukaan', 'KJ 152'))
        self.assertEqual(self.break_item.text, 'Catatan operator')

    def test_text_item_rejects_blank_text_without_saving(self):
        response = self.client.post(reverse('web-old-item-save', args=[self.first.pk]), {
            'title': 'Pembukaan', 'text': '   ',
        })
        self.assertEqual(response.status_code, 400)
        self.assertContains(response, 'aria-invalid="true"', status_code=400)
        self.first.refresh_from_db()
        self.assertEqual(self.first.text, 'KJ 120')

    def test_end_of_section_form_edits_its_note(self):
        form = self.client.get(reverse('web-old-item-edit', args=[self.break_item.pk]))
        self.assertContains(form, 'data-old-item-form="end_of_section"')
        self.assertNotContains(form, 'name="title"')
        response = self.client.post(reverse('web-old-item-save', args=[self.break_item.pk]), {
            'text': 'A moment of silence',
        })
        self.assertEqual(response.status_code, 200)
        self.break_item.refresh_from_db()
        self.assertEqual(self.break_item.text, 'A moment of silence')

    def test_delete_removes_the_old_row_and_keeps_the_remaining_order(self):
        entry = tatib.ServiceEntry.objects.create(
            tatib=self.service, kind=tatib.ServiceEntryKind.TEXT,
            title='Later', text='Entry', order_number=4)
        response = self.client.post(reverse('web-old-item-delete', args=[self.break_item.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertFalse(tatib.TataIbadahItem.objects.filter(pk=self.break_item.pk).exists())
        self.assertEqual(list(self.service.tataibadahitem_set.order_by('order_number')
                              .values_list('pk', flat=True)), [self.first.pk, self.last.pk])
        self.last.refresh_from_db()
        entry.refresh_from_db()
        self.assertEqual((self.first.order_number, self.last.order_number, entry.order_number),
                         (1, 2, 3))

    def test_old_item_create_restores_the_original_order(self):
        # A delete compacts the order; the undo recreate puts the row back at its number.
        response = self.client.post(reverse('web-old-item-delete', args=[self.break_item.pk]))
        self.assertEqual(response.status_code, 200)
        self.last.refresh_from_db()
        self.assertEqual(self.last.order_number, 2)
        entry = tatib.ServiceEntry.objects.create(
            tatib=self.service, kind=tatib.ServiceEntryKind.TEXT,
            title='Later', text='Entry', order_number=3)
        self.service.refresh_from_db()
        response = self.client.post(
            reverse('web-old-item-save-new') + f'?tatib={self.service.pk}',
            {'kind': 'end_of_section', 'text': 'Catatan operator', 'order_number': '2',
             'expected_parent_version': str(self.service.version)})
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data.get('kind'), 'old-item')
        created = tatib.TataIbadahItem.objects.get(pk=data['id'])
        self.assertEqual((created.item_type, created.text, created.order_number),
                         (tatib.TataIbadahItemType.END_OF_SECTION, 'Catatan operator', 2))
        self.assertEqual(created.tatib_id, self.service.pk)
        self.last.refresh_from_db()
        entry.refresh_from_db()
        self.assertEqual((self.last.order_number, entry.order_number), (3, 4))
        self.assertEqual(self.service.service_entries.count(), 1)

    def test_old_item_create_keeps_kind(self):
        self.service.refresh_from_db()
        response = self.client.post(
            reverse('web-old-item-save-new') + f'?tatib={self.service.pk}',
            {'kind': 'text', 'title': 'Nyanyian', 'text': 'KJ 152', 'order_number': '4',
             'expected_parent_version': str(self.service.version)})
        self.assertEqual(response.status_code, 200)
        created = tatib.TataIbadahItem.objects.get(pk=response.json()['id'])
        self.assertEqual((created.item_type, created.title, created.text, created.order_number),
                         (tatib.TataIbadahItemType.TEXT, 'Nyanyian', 'KJ 152', 4))
        self.assertEqual(created.version, 1)

    def test_old_item_create_guards(self):
        url = reverse('web-old-item-save-new') + f'?tatib={self.service.pk}'
        self.assertEqual(self.client.get(url).status_code, 405)
        self.service.refresh_from_db()
        conflict = self.client.post(url, {
            'kind': 'text', 'title': 'X', 'text': 'Y', 'order_number': '4',
            'expected_parent_version': str(self.service.version + 1),
        })
        self.assertEqual(conflict.status_code, 409)
        self.assertFalse(tatib.TataIbadahItem.objects.filter(text='Y').exists())

    @override_settings(SIDEBAR_EDITORS_REQUIRE_LOGIN=True)
    def test_old_item_create_respects_the_editor_login_mitigation(self):
        self.service.refresh_from_db()
        response = self.client.post(
            reverse('web-old-item-save-new') + f'?tatib={self.service.pk}',
            {'kind': 'end_of_section', 'text': 'Nope', 'order_number': '4',
             'expected_parent_version': str(self.service.version)})
        self.assertEqual(response.status_code, 403)
        self.assertEqual(tatib.TataIbadahItem.objects.count(), 3)

    def test_old_item_create_logs_a_create_activity_entry(self):
        from multimedia.app_settings.models import ActivityAction, ActivityLog
        self.service.refresh_from_db()
        response = self.client.post(
            reverse('web-old-item-save-new') + f'?tatib={self.service.pk}',
            {'kind': 'end_of_section', 'text': 'Presbiter', 'order_number': '4',
             'expected_parent_version': str(self.service.version)})
        self.assertEqual(response.status_code, 200)
        created = tatib.TataIbadahItem.objects.get(pk=response.json()['id'])
        row = ActivityLog.objects.filter(action=ActivityAction.CREATE).latest('pk')
        self.assertEqual((row.object_id, row.object_type),
                         (created.pk, 'service_entry'))

    def test_old_row_writes_are_post_only(self):
        self.assertEqual(self.client.get(reverse('web-old-item-save', args=[self.first.pk])).status_code,
                         405)
        self.assertEqual(self.client.get(reverse('web-old-item-delete', args=[self.first.pk])).status_code,
                         405)

    @override_settings(SIDEBAR_EDITORS_REQUIRE_LOGIN=True)
    def test_old_row_writes_respect_the_editor_login_mitigation(self):
        save = self.client.post(reverse('web-old-item-save', args=[self.first.pk]),
                                {'title': 'Changed', 'text': 'Changed'})
        delete = self.client.post(reverse('web-old-item-delete', args=[self.first.pk]))
        self.assertEqual((save.status_code, delete.status_code), (403, 403))
        self.first.refresh_from_db()
        self.assertEqual((self.first.title, self.first.text), ('Pembukaan', 'KJ 120'))

    def test_old_row_writes_reject_a_missing_csrf_token(self):
        client = Client(enforce_csrf_checks=True)
        page = client.get(reverse('web-tatib-service', args=[self.service.pk]))
        self.assertEqual(page.status_code, 200)
        response = client.post(reverse('web-old-item-delete', args=[self.first.pk]))
        self.assertEqual(response.status_code, 403)


class FormatVersesTests(TestCase):
    """Spec 057 / 210: a song's verse numbers as runs -- any two in a row collapse."""

    def fmt(self, numbers):
        from multimedia.web.reading.formatting import format_verses
        return format_verses(numbers)

    def test_mixed_runs_collapse_into_ranges(self):
        self.assertEqual(self.fmt([1, 2, 3, 5, 6, 8, 9, 10]), '1–3, 5–6, 8–10')

    def test_a_run_of_three_or_more_is_a_range(self):
        self.assertEqual(self.fmt([1, 2, 3]), '1–3')

    def test_a_pair_collapses_too(self):
        self.assertEqual(self.fmt([5, 6]), '5–6')

    def test_a_pair_beside_a_pair_reads_as_two_ranges(self):
        self.assertEqual(self.fmt([1, 2, 4, 5]), '1–2, 4–5')

    def test_a_single_number(self):
        self.assertEqual(self.fmt([4]), '4')

    def test_no_numbers_gives_an_empty_string(self):
        self.assertEqual(self.fmt([]), '')

    def test_a_gap_keeps_the_numbers_separate(self):
        self.assertEqual(self.fmt([1, 2, 4]), '1–2, 4')

    def test_unsorted_and_duplicate_input_is_normalised(self):
        self.assertEqual(self.fmt([10, 3, 1, 2, 2, 9, 8]), '1–3, 8–10')


class ProjectorGotoPayloadTests(TestCase):
    """The projector's Go To payloads (spec 136): one index, one chapter, one song.

    The index is the panel's search data and carries no paintable text; the chapter and
    song payloads are what the projector paints after a selection.
    """

    @classmethod
    def setUpTestData(cls):
        lang = bible.Language.objects.create(name='Perancis')
        tb = bible.Version.objects.create(lang=lang, name='Terjemahan Baru', abbreviation='TB')
        sim = bible.Version.objects.create(lang=lang, name='Simalungun', abbreviation='SIM')
        cls.mat = bible.Book.objects.create(name='Mat', testament='new', number_of_chapters=2)
        cls.mat_tb = bible.BookTranslation.objects.create(
            version=tb, book=cls.mat, translation='Matius')
        cls.mat_sim = bible.BookTranslation.objects.create(
            version=sim, book=cls.mat, translation='Mateus Simalungun')
        for verse in (1, 2, 3):
            bible.Verse.objects.create(book_translation=cls.mat_tb, chapter=1,
                                       verse=verse, text=f'TB baris {verse}')
        for verse in (1, 2):
            bible.Verse.objects.create(book_translation=cls.mat_sim, chapter=1,
                                       verse=verse, text=f'SIM baris {verse}')
        # Chapter 2 exists in TB only: the payload must omit the edition that lacks it.
        bible.Verse.objects.create(book_translation=cls.mat_tb, chapter=2, verse=1,
                                   text='TB pasal dua')
        cls.songbook = songs.Book.objects.create(
            name='Kidung Jemaat', short_name='KJ', is_hymn_book=True)
        cls.song = songs.Song.objects.create(book=cls.songbook, number=152, title='Ada Kuasa')
        songs.Verse.objects.create(song=cls.song, number=1,
                                   lyric='Baris satu\n\nBaris dua dan tiga')
        cls.empty_song = songs.Song.objects.create(book=cls.songbook, number=153,
                                                   title='Tanpa Bait')

    def _keys(self, value):
        if isinstance(value, dict):
            for key, item in value.items():
                yield key
                yield from self._keys(item)
        elif isinstance(value, list):
            for item in value:
                yield from self._keys(item)

    def test_the_index_carries_no_verse_text_or_lyric(self):
        response = self.client.get('/projector/goto/index/')
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload['schema'], 1)
        self.assertNotIn('text', set(self._keys(payload)))
        self.assertNotIn('lyric', set(self._keys(payload)))

    def test_the_index_lists_every_book_edition_and_active_song(self):
        payload = self.client.get('/projector/goto/index/').json()
        book = next(row for row in payload['books'] if row['id'] == self.mat.pk)
        editions = {edition['v']: edition for edition in book['editions']}
        self.assertEqual(editions['TB']['verses'], [[1, 3], [2, 1]])
        self.assertEqual(editions['SIM']['verses'], [[1, 2]])
        self.assertIn(self.song.pk, [row[0] for row in payload['songs']])
        self.assertIn(self.songbook.pk, [row['id'] for row in payload['songbooks']])

    def test_the_index_stays_under_one_hundred_and_thirty_kilobytes(self):
        response = self.client.get('/projector/goto/index/')
        self.assertLessEqual(len(response.content), 130 * 1024)

    def test_a_chapter_carries_both_editions_verses(self):
        response = self.client.get(f'/projector/goto/chapter/{self.mat.pk}/1/')
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload['chapter'], 1)
        self.assertEqual(payload['label'], 'Matius 1')
        self.assertEqual([row['n'] for row in payload['editions']['TB']['verses']], [1, 2, 3])
        self.assertEqual(payload['editions']['SIM']['verses'][0]['text'], 'SIM baris 1')

    def test_a_chapter_omits_an_edition_that_lacks_it(self):
        payload = self.client.get(f'/projector/goto/chapter/{self.mat.pk}/2/').json()
        self.assertIn('TB', payload['editions'])
        self.assertNotIn('SIM', payload['editions'])

    def test_an_unknown_chapter_is_not_found(self):
        self.assertEqual(
            self.client.get(f'/projector/goto/chapter/{self.mat.pk}/9/').status_code, 404)
        self.assertEqual(self.client.get('/projector/goto/chapter/99999/1/').status_code, 404)

    def test_a_song_carries_its_screens_and_baits(self):
        payload = self.client.get(f'/projector/goto/song/{self.song.pk}/').json()
        self.assertEqual(payload['label'], 'KJ 152 Ada Kuasa')
        self.assertEqual(len(payload['baits']), 1)
        bait = payload['baits'][0]
        self.assertEqual((bait['number'], bait['start'], bait['end']), (1, 0, 2))
        self.assertEqual([screen['split'] for screen in payload['screens'][:2]], [1, 2])
        self.assertTrue(payload['screens'][-1]['bait_rest'])

    def test_a_song_without_live_verses_carries_no_screens(self):
        payload = self.client.get(f'/projector/goto/song/{self.empty_song.pk}/').json()
        self.assertEqual(payload['screens'], [])
        self.assertEqual(payload['baits'], [])

    def test_an_unknown_song_is_not_found(self):
        self.assertEqual(self.client.get('/projector/goto/song/99999/').status_code, 404)

    def test_the_offline_routes_are_gone(self):
        for path in ('/service-worker.js', '/offline/manifest/',
                     f'/offline/chunk/bible/{self.mat_tb.pk}/', '/offline/projector-shell/'):
            self.assertEqual(self.client.get(path).status_code, 404, path)



@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class SlotKindBadgeTests(TestCase):
    """A slot's kind badge, where the browser suite cannot reach (spec 213).

    A fill-in or a choice always carries a kind in this app's own data, so the state that
    matters here is the one no fixture produces: a stored slot whose kind is unreadable. It
    draws the mark it always drew and no badge — never an empty disc, which would read as a
    fifth kind.
    """

    def setUp(self):
        self.template = tatib.TataIbadah.objects.create(name='Kinds')

    def page(self):
        return self.client.get(reverse('web-tatib-service', args=[self.template.pk])).content.decode()

    def test_a_slot_with_no_kind_draws_no_badge(self):
        tatib.ServiceEntry.objects.create(
            tatib=self.template, kind=tatib.ServiceEntryKind.FILL_IN, order_number=1,
            fill_kind=None, title='Tanpa jenis')
        html = self.page()
        self.assertIn('class="slot__mark"', html, 'the mark went with the badge')
        self.assertNotIn('class="slot__badge"', html)

    def test_every_readable_kind_carries_its_own_badge(self):
        for order, fill_kind in enumerate((tatib.SlotKind.TEXT, tatib.SlotKind.SCRIPTURE,
                                           tatib.SlotKind.SONG, tatib.SlotKind.MEDIA), start=1):
            tatib.ServiceEntry.objects.create(
                tatib=self.template, kind=tatib.ServiceEntryKind.FILL_IN, order_number=order,
                fill_kind=fill_kind, title=f'Slot {order}')
        html = self.page()
        # spec 214 draws the badge on the slot mark and again on the table-of-contents
        # mark, so four readable slots carry eight badges; the per-kind checks
        # above are the stage's contract, the count rules out an empty disc.
        stage = html.split('<article class="read"', 1)[1].split('</article>', 1)[0]
        for name in ('text', 'scripture', 'song', 'media'):
            self.assertIn(f'data-kind-badge="{name}"', stage, f'{name} has no badge')
        self.assertEqual(stage.count('class="slot__badge"'), 8)

    def test_a_dated_service_never_carries_one(self):
        dated = tatib.TataIbadah.objects.create(name='Ibadah', date=date(2026, 11, 1))
        tatib.ServiceEntry.objects.create(
            tatib=dated, kind=tatib.ServiceEntryKind.TEXT, order_number=1,
            title='Votum', text='Pertolongan kita')
        html = self.client.get(reverse('web-tatib-service', args=[dated.pk])).content.decode()
        self.assertNotIn('class="slot__badge"', html)


class FreshnessEndpointTests(TestCase):
    """Spec 258 FR-001, FR-002, FR-011: read-only version and fingerprint endpoints."""

    @classmethod
    def setUpTestData(cls):
        cls.book = songs.Book.objects.create(name='Kidung Harian', short_name='KH')
        cls.song = songs.Song.objects.create(book=cls.book, number=1, title='Satu')
        cls.verse = songs.Verse.objects.create(song=cls.song, number=1, lyric='Bait satu')
        cls.service = tatib.TataIbadah.objects.create(name='Ibadah', date=date(2026, 11, 1))
        cls.template = tatib.TataIbadah.objects.create(name='Template')
        tatib.ServiceEntry.objects.create(
            tatib=cls.service, kind=tatib.ServiceEntryKind.SONG, order_number=1,
            song=cls.song, verses=[cls.verse.pk])

    def test_page_version_returns_the_tracked_version(self):
        response = self.client.get(reverse('web-freshness-page'),
                                   {'kind': 'service', 'id': self.service.pk})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {'version': self.service.version})

    def test_song_page_version(self):
        response = self.client.get(reverse('web-freshness-page'),
                                   {'kind': 'song', 'id': self.song.pk})
        self.assertEqual(response.json(), {'version': self.song.version})

    def test_list_fingerprints_are_stable_and_scoped(self):
        for url, query in (
            (reverse('web-freshness-songbooks'), {}),
            (reverse('web-freshness-songs'), {'book': self.book.pk}),
            (reverse('web-freshness-services'), {'mode': 'service'}),
        ):
            with self.subTest(url=url):
                first = self.client.get(url, query)
                self.assertEqual(first.status_code, 200)
                self.assertRegex(first.json()['fingerprint'], r'^[0-9a-f]{64}$')
                self.assertEqual(self.client.get(url, query).json(), first.json())

    def test_template_mode_is_isolated_from_dated_services(self):
        url = reverse('web-freshness-services')
        before = self.client.get(url, {'mode': 'service'}).json()['fingerprint']
        tatib.ServiceEntry.objects.create(
            tatib=self.template, kind=tatib.ServiceEntryKind.TEXT, order_number=1,
            title='Slot', text='Teks')
        self.assertEqual(self.client.get(url, {'mode': 'service'}).json()['fingerprint'], before)
        self.assertNotEqual(
            self.client.get(url, {'mode': 'template'}).json()['fingerprint'], before)

    def test_unknown_page_target_is_not_found(self):
        response = self.client.get(reverse('web-freshness-page'),
                                   {'kind': 'song', 'id': 999999})
        self.assertEqual(response.status_code, 404)

    def test_template_page_version(self):
        response = self.client.get(reverse('web-freshness-page'),
                                   {'kind': 'template', 'id': self.template.pk})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {'version': self.template.version})
        self.assertEqual(response.get('Cache-Control'), 'no-store')

    def test_page_kind_mismatches_and_non_numeric_ids_are_not_found(self):
        cases = (
            {'kind': 'service', 'id': self.template.pk},
            {'kind': 'template', 'id': self.service.pk},
            {'kind': 'service', 'id': 'abc'},
            {'kind': 'template', 'id': ''},
            {'kind': 'service', 'id': '9' * 30},
        )
        for query in cases:
            with self.subTest(query=query):
                response = self.client.get(reverse('web-freshness-page'), query)
                self.assertEqual(response.status_code, 404)
                self.assertEqual(response.get('Cache-Control'), 'no-store')
        overflow_songs = self.client.get(reverse('web-freshness-songs'), {'book': '9' * 30})
        self.assertEqual(overflow_songs.status_code, 404)
        self.assertEqual(overflow_songs.get('Cache-Control'), 'no-store')

    def test_all_freshness_endpoints_emit_no_store(self):
        cases = (
            (reverse('web-freshness-page'), {'kind': 'service', 'id': self.service.pk}, 200),
            (reverse('web-freshness-page'), {'kind': 'template', 'id': self.template.pk}, 200),
            (reverse('web-freshness-page'), {'kind': 'song', 'id': self.song.pk}, 200),
            (reverse('web-freshness-page'), {'kind': 'song', 'id': 999999}, 404),
            (reverse('web-freshness-songbooks'), {}, 200),
            (reverse('web-freshness-songs'), {'book': self.book.pk}, 200),
            (reverse('web-freshness-songs'), {'book': 999999}, 404),
            (reverse('web-freshness-services'), {'mode': 'service'}, 200),
            (reverse('web-freshness-services'), {'mode': 'template'}, 200),
        )
        for url, query, expected_status in cases:
            with self.subTest(url=url, query=query):
                response = self.client.get(url, query)
                self.assertEqual(response.status_code, expected_status)
                self.assertEqual(response.get('Cache-Control'), 'no-store')


class EntityVersionFieldTests(TestCase):
    """Spec 254 FR-001, FR-002, FR-014: every tracked row carries a version."""

    @classmethod
    def setUpTestData(cls):
        cls.book = songs.Book.objects.create(name='Kidung Harian', short_name='KH')
        cls.song = songs.Song.objects.create(book=cls.book, number=1, title='Satu')
        cls.verse = songs.Verse.objects.create(song=cls.song, number=1, lyric='Bait satu')
        cls.service = tatib.TataIbadah.objects.create(name='Ibadah', date=date(2026, 11, 1))
        cls.item = tatib.TataIbadahItem.objects.create(
            tatib=cls.service, item_type=tatib.TataIbadahItemType.TEXT,
            title='Pembukaan', text='Doa', order_number=1)
        cls.entry = tatib.ServiceEntry.objects.create(
            tatib=cls.service, kind=tatib.ServiceEntryKind.TEXT, order_number=2,
            title='Votum', text='Pertolongan kita')

    def test_all_six_tracked_models_start_at_version_one(self):
        for row in (self.book, self.song, self.verse, self.service, self.item, self.entry):
            with self.subTest(row=type(row).__name__):
                row.refresh_from_db()
                self.assertEqual(row.version, 1)

    def test_identical_save_leaves_the_version_alone(self):
        self.song.title = 'Satu'
        self.song.save()
        self.song.refresh_from_db()
        self.assertEqual(self.song.version, 1)


class EntityVersionGuardTests(TestCase):
    """Spec 254 FR-003, FR-013, SC-001: a stale write is refused without a write."""

    @classmethod
    def setUpTestData(cls):
        cls.book = songs.Book.objects.create(name='Kidung Harian', short_name='KH')

    def _save(self, version):
        return self.client.post(reverse('web-editor-save', kwargs={
            'kind': 'songbook', 'pk': self.book.pk}),
            {'name': 'Kidung Baru', 'expected_version': version})

    def test_stale_write_returns_409_and_changes_nothing(self):
        first = self._save(1)
        self.assertEqual(first.status_code, 200, first.content[:300])
        self.book.refresh_from_db()
        self.assertEqual(self.book.version, 2)
        stale = self._save(1)
        self.assertEqual(stale.status_code, 409)
        self.book.refresh_from_db()
        self.assertEqual(self.book.name, 'Kidung Baru')
        self.assertEqual(self.book.version, 2)

    def test_conflict_body_carries_the_current_version(self):
        self._save(1)
        stale = self._save(1)
        self.assertEqual(json.loads(stale.content)['current_version'], 2)
        self.assertEqual(json.loads(stale.content)['error'], 'conflict')


class ServiceVersionPropagationTests(TestCase):
    """Spec 254 FR-005–FR-007, SC-003: child and song writes move the service version."""

    @classmethod
    def setUpTestData(cls):
        cls.book = songs.Book.objects.create(name='Kidung Harian', short_name='KH')
        cls.song = songs.Song.objects.create(book=cls.book, number=1, title='Satu')
        cls.first = songs.Verse.objects.create(song=cls.song, number=1, lyric='Bait satu')
        cls.second = songs.Verse.objects.create(song=cls.song, number=2, lyric='Bait dua')
        cls.service = tatib.TataIbadah.objects.create(name='Ibadah', date=date(2026, 11, 1))
        cls.entry = tatib.ServiceEntry.objects.create(
            tatib=cls.service, kind=tatib.ServiceEntryKind.SONG, order_number=1,
            song=cls.song, verses=[cls.first.pk, cls.second.pk])

    def test_entry_edit_bumps_the_service_version(self):
        response = self.client.post(reverse('web-entry-save', args=[self.entry.pk]), {
            'kind': tatib.ServiceEntryKind.SONG, 'song': self.song.pk,
            'verses': [str(self.first.pk)], 'title': 'Diubah',
            'expected_version': self.entry.version,
            'expected_parent_version': self.service.version})
        self.assertEqual(response.status_code, 200, response.content[:300])
        self.service.refresh_from_db()
        self.assertEqual(self.service.version, 2)

    def test_verse_reorder_bumps_every_referencing_service(self):
        response = self.client.post(reverse('web-verse-reorder'), data=json.dumps({
            'song': self.song.pk, 'ordered_ids': [self.second.pk, self.first.pk],
            'expected_version': self.song.version,
            'expected_verse_versions': {str(self.first.pk): self.first.version,
                                        str(self.second.pk): self.second.version}}),
            content_type='application/json')
        self.assertEqual(response.status_code, 200, response.content[:300])
        self.service.refresh_from_db()
        self.assertEqual(self.service.version, 2)


class DeleteReferenceGuardTests(TestCase):
    """Spec 254 FR-008–FR-011, SC-004, SC-005: a referenced target stays live."""

    @classmethod
    def setUpTestData(cls):
        cls.book = songs.Book.objects.create(name='Kidung Harian', short_name='KH')
        cls.song = songs.Song.objects.create(book=cls.book, number=1, title='Satu')
        cls.verse = songs.Verse.objects.create(song=cls.song, number=1, lyric='Bait satu')
        cls.service = tatib.TataIbadah.objects.create(name='Ibadah', date=date(2026, 11, 1))
        cls.template = tatib.TataIbadah.objects.create(name='Template')
        for order, service in enumerate((cls.service, cls.service, cls.template), 1):
            tatib.ServiceEntry.objects.create(
                tatib=service, kind=tatib.ServiceEntryKind.SONG, order_number=order,
                song=cls.song, verses=[cls.verse.pk])

    def test_referenced_song_and_songbook_delete_are_refused(self):
        for kind, pk in (('song', self.song.pk), ('songbook', self.book.pk)):
            with self.subTest(kind=kind):
                response = self.client.post(reverse('web-editor-delete', args=[kind, pk]),
                                            {'expected_version': 1})
                self.assertEqual(response.status_code, 400)
        self.song.refresh_from_db()
        self.book.refresh_from_db()
        self.assertFalse(self.song.is_deleted)
        self.assertFalse(self.book.is_deleted)

    def test_the_notice_counts_distinct_services_including_templates(self):
        response = self.client.get(reverse('web-editor-delete-confirm',
                                           args=['song', self.song.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Used in <b>2</b> Tata Ibadah — delete unavailable')
