import json

from django.test import TestCase
from django.urls import reverse

from multimedia.bible import models as bible
from multimedia.songs import models as songs
from multimedia.tatib import models as tatib


class EntryPreviewEndpointTests(TestCase):
    """The modal preview builds the fragment from the form's current values."""

    @classmethod
    def setUpTestData(cls):
        cls.tatib = tatib.TataIbadah.objects.create(name='Ibadah Minggu III')
        language = bible.Language.objects.create(name='Indonesia')
        version = bible.Version.objects.create(lang=language, name='Terjemahan Baru',
                                              abbreviation='TB')
        book = bible.Book.objects.create(name='Mat', testament='new', number_of_chapters=28)
        cls.matius = bible.BookTranslation.objects.create(
            version=version, book=book, translation='Matius')
        for number in range(1, 6):
            bible.Verse.objects.create(book_translation=cls.matius, chapter=5, verse=number,
                                       text=f'ayat {number}')
        cls.songbook = songs.Book.objects.create(
            name='Kidung Jemaat', short_name='KJ', is_hymn_book=True)
        cls.song = songs.Song.objects.create(book=cls.songbook, number=152,
                                            title='Ada Kuasa dalam DarahNya')
        for number in (1, 2, 3):
            songs.Verse.objects.create(song=cls.song, number=number, lyric=f'bait {number}')

    def preview(self, payload):
        return self.client.post(reverse('web-entry-preview'), data=json.dumps(payload),
                               content_type='application/json')

    def text_entry(self, **fields):
        fields.setdefault('kind', tatib.ServiceEntryKind.TEXT)
        fields.setdefault('order_number', 1)
        return tatib.ServiceEntry.objects.create(tatib=self.tatib, **fields)

    def test_text_preview_keeps_the_saved_split_and_is_read_only(self):
        entry = self.text_entry(title='Prayer', text='one\ntwo\nthree\nfour',
                                screen_breaks=[1, 3])
        response = self.preview({
            'kind': 'text', 'entry': entry.pk, 'title': 'Prayer',
            'text': 'one\ntwo\nthree\nfour', 'default_screen_mode': 'multi_line'})
        self.assertEqual(response.status_code, 200, response.content)
        html = response.content.decode()
        self.assertIn('data-can-edit="false"', html)
        self.assertIn('data-screen-breaks="[1, 3]"', html)
        self.assertIn('data-default-screen-mode="multi_line"', html)
        self.assertIn('Add break', html)

    def test_text_preview_resets_the_split_when_the_line_shape_changes(self):
        entry = self.text_entry(title='Prayer', text='one\ntwo\nthree\nfour',
                                screen_breaks=[1, 3])
        response = self.preview({
            'kind': 'text', 'entry': entry.pk, 'title': 'Prayer',
            'text': 'one\n\ntwo\nthree\nfour', 'default_screen_mode': 'multi_line'})
        self.assertEqual(response.status_code, 200, response.content)
        html = response.content.decode()
        self.assertIn('data-screen-breaks="null"', html)
        self.assertIn('Text lines changed, so the custom breaks were reset.', html)

    def test_new_text_preview_uses_the_selected_mode_and_no_saved_breaks(self):
        response = self.preview({
            'kind': 'text', 'entry': '', 'title': '', 'text': 'one\ntwo',
            'default_screen_mode': 'single_screen'})
        self.assertEqual(response.status_code, 200, response.content)
        html = response.content.decode()
        self.assertIn('data-default-screen-mode="single_screen"', html)
        self.assertIn('data-screen-breaks="null"', html)
        self.assertNotIn('Text lines changed', html)

    def test_text_preview_ignores_a_missing_entry(self):
        response = self.preview({
            'kind': 'text', 'entry': '999999', 'title': '', 'text': 'one\ntwo',
            'default_screen_mode': 'multi_line'})
        self.assertEqual(response.status_code, 200, response.content)
        html = response.content.decode()
        self.assertIn('data-screen-breaks="null"', html)

    def test_scripture_preview_renders_the_range_and_is_read_only(self):
        response = self.preview({
            'kind': 'scripture', 'entry': '', 'book_translation': self.matius.pk,
            'chapter': 5, 'verse_start': 2, 'verse_end': 3, 'title': ''})
        self.assertEqual(response.status_code, 200, response.content)
        html = response.content.decode()
        self.assertIn('Matius 5:2-3', html)
        self.assertIn('ayat 2', html)
        self.assertIn('ayat 3', html)
        self.assertNotIn('ayat 4', html)
        self.assertNotIn('data-can-edit', html)

    def test_scripture_preview_needs_a_book_chapter_and_start_verse(self):
        response = self.preview({
            'kind': 'scripture', 'entry': '', 'book_translation': self.matius.pk,
            'chapter': 5, 'verse_start': '', 'verse_end': 3, 'title': ''})
        self.assertEqual(response.status_code, 400)

    def test_song_preview_renders_the_selected_verses_under_tabs(self):
        first = self.song.verse_set.get(number=1)
        third = self.song.verse_set.get(number=3)
        response = self.preview({
            'kind': 'song', 'entry': '', 'song': self.song.pk,
            'verses': [str(first.pk), str(third.pk)], 'title': ''})
        self.assertEqual(response.status_code, 200, response.content)
        html = response.content.decode()
        self.assertIn('KJ 152 — Ada Kuasa dalam DarahNya', html)
        self.assertIn('bait 1', html)
        self.assertIn('bait 3', html)
        self.assertNotIn('bait 2', html)
        self.assertIn('>1</button>', html)
        self.assertIn('>3</button>', html)
        self.assertNotIn('data-can-edit', html)

    def test_song_preview_needs_a_song_and_at_least_one_verse(self):
        response = self.preview({'kind': 'song', 'entry': '', 'song': '', 'verses': [],
                                'title': ''})
        self.assertEqual(response.status_code, 400)

    def test_note_preview_renders_the_cue_line(self):
        response = self.preview({
            'kind': 'note', 'entry': '',
            'text': 'Display KJ 255 after the prayer'})
        self.assertEqual(response.status_code, 200, response.content)
        html = response.content.decode()
        self.assertIn('Display KJ 255 after the prayer', html)

    def test_note_preview_needs_its_text(self):
        response = self.preview({'kind': 'note', 'entry': '', 'text': '   '})
        self.assertEqual(response.status_code, 400)
        self.assertIn('A note needs its text.', response.content.decode())

    def test_unknown_kind_is_rejected(self):
        response = self.preview({'kind': 'section_break', 'entry': ''})
        self.assertEqual(response.status_code, 400)