from rest_framework.test import APITestCase

from multimedia.app_settings.models import ActivityLog
from multimedia.songs import models


class SongApiSoftDeleteTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.active_book = models.Book.objects.create(name='Active Book', short_name='AB')
        cls.deleted_book = models.Book.objects.create(name='Deleted Book', short_name='DB')
        cls.active_song = models.Song.objects.create(
            book=cls.active_book, number=1, title='Active Song')
        cls.deleted_song = models.Song.objects.create(
            book=cls.active_book, number=2, title='Deleted Song')
        cls.song_in_deleted_book = models.Song.objects.create(
            book=cls.deleted_book, number=1, title='Song in Deleted Book')
        cls.active_verse = models.Verse.objects.create(
            song=cls.active_song, number=1, lyric='Active verse')
        cls.deleted_verse = models.Verse.objects.create(
            song=cls.active_song, number=2, lyric='Deleted verse')
        cls.verse_in_deleted_song = models.Verse.objects.create(
            song=cls.deleted_song, number=1, lyric='Verse in deleted song')
        cls.deleted_book.delete()
        cls.deleted_song.delete()
        cls.deleted_verse.delete()

    def test_current_song_endpoints_list_only_active_rows_and_active_parents(self):
        books = self.client.get('/api/songs/books').data
        songs = self.client.get('/api/songs/songs').data
        verses = self.client.get('/api/songs/verses').data

        self.assertEqual([row['id'] for row in books], [self.active_book.pk])
        self.assertEqual([row['id'] for row in songs], [self.active_song.pk])
        self.assertEqual([row['id'] for row in verses], [self.active_verse.pk])
        self.assertEqual(set(books[0]), {'id', 'name', 'short_name', 'is_hymn_book', 'version'})
        self.assertNotIn('lang', books[0])
        self.assertEqual(set(songs[0]), {
            'id', 'number', 'sub_number', 'title', 'is_untitled', 'key', 'modified', 'book'})
        self.assertEqual(set(verses[0]), {'id', 'song', 'number', 'lyric', 'version'})

    def test_verse_create_rejects_deleted_song(self):
        response = self.client.post('/api/songs/verses', {
            'song': self.deleted_song.pk, 'number': 3, 'lyric': 'Cannot attach'}, format='json')
        self.assertEqual(response.status_code, 400)

    def test_verse_update_rejects_deleted_song(self):
        response = self.client.patch(f'/api/songs/verses/{self.active_verse.pk}', {
            'song': self.deleted_song.pk}, format='json')
        self.assertEqual(response.status_code, 400)

    def test_direct_deleted_song_and_book_routes_return_not_found(self):
        self.assertEqual(self.client.get(f'/api/songs/songs/{self.deleted_song.pk}').status_code, 404)
        self.assertEqual(self.client.get(f'/api/songs/books/{self.deleted_book.pk}').status_code, 404)


class HymnApiWriteRefusalTests(APITestCase):
    """Spec 303: the songs API refuses every hymn-corpus write for every
    caller (the reading page is the only hymn lyric path); ordinary
    writes keep today's behaviour and activity rows."""

    @classmethod
    def setUpTestData(cls):
        cls.hymn_book = models.Book.objects.create(
            name='Hymn API Book', short_name='HA', is_hymn_book=True)
        cls.hymn_song = models.Song.objects.create(
            book=cls.hymn_book, number=1, title='Hymn API Song')
        cls.hymn_verse = models.Verse.objects.create(
            song=cls.hymn_song, number=1, lyric='hymn lyric')
        cls.book = models.Book.objects.create(
            name='Ordinary API Book', short_name='OA', is_hymn_book=False)
        cls.song = models.Song.objects.create(
            book=cls.book, title='Ordinary API Song')
        cls.verse = models.Verse.objects.create(
            song=cls.song, number=1, lyric='ordinary lyric')

    def test_hymn_verse_create_refused(self):
        logs = ActivityLog.objects.count()
        resp = self.client.post('/api/songs/verses', {
            'song': self.hymn_song.pk, 'number': 9, 'lyric': 'sneaky'}, format='json')
        self.assertEqual(resp.status_code, 403)
        self.assertFalse(models.Verse.objects.filter(lyric='sneaky').exists())
        self.assertEqual(ActivityLog.objects.count(), logs)

    def test_hymn_verse_update_refused_for_lyric_number_and_song(self):
        logs = ActivityLog.objects.count()
        for payload in ({'lyric': 'changed'}, {'number': 7}, {'song': self.song.pk}):
            resp = self.client.patch(
                f'/api/songs/verses/{self.hymn_verse.pk}', payload, format='json')
            self.assertEqual(resp.status_code, 403, payload)
        self.hymn_verse.refresh_from_db()
        self.assertEqual(
            (self.hymn_verse.lyric, self.hymn_verse.number, self.hymn_verse.song_id),
            ('hymn lyric', 1, self.hymn_song.pk))
        self.assertEqual(ActivityLog.objects.count(), logs)

    def test_hymn_verse_delete_refused(self):
        resp = self.client.delete(f'/api/songs/verses/{self.hymn_verse.pk}')
        self.assertEqual(resp.status_code, 403)
        self.hymn_verse.refresh_from_db()
        self.assertFalse(self.hymn_verse.is_deleted)

    def test_hymn_song_writes_refused(self):
        logs = ActivityLog.objects.count()
        url = f'/api/songs/songs/{self.hymn_song.pk}'
        self.assertEqual(self.client.patch(
            url, {'title': 'Renamed'}, format='json').status_code, 403)
        self.assertEqual(self.client.patch(
            url, {'book_id': self.book.pk}, format='json').status_code, 403)
        self.assertEqual(self.client.delete(url).status_code, 403)
        self.assertEqual(self.client.post('/api/songs/songs', {
            'book_id': self.hymn_book.pk, 'title': 'Sneaky Song'}, format='json').status_code, 403)
        self.hymn_song.refresh_from_db()
        self.assertEqual((self.hymn_song.title, self.hymn_song.book_id, self.hymn_song.is_deleted),
                         ('Hymn API Song', self.hymn_book.pk, False))
        self.assertEqual(ActivityLog.objects.count(), logs)

    def test_hymn_book_writes_refused(self):
        logs = ActivityLog.objects.count()
        url = f'/api/songs/books/{self.hymn_book.pk}'
        self.assertEqual(self.client.patch(
            url, {'name': 'Renamed Book'}, format='json').status_code, 403)
        self.assertEqual(self.client.patch(
            url, {'is_hymn_book': False}, format='json').status_code, 403)
        self.assertEqual(self.client.delete(url).status_code, 403)
        self.assertEqual(self.client.post('/api/songs/books', {
            'name': 'Sneaky Hymn Book', 'short_name': 'SH',
            'is_hymn_book': True}, format='json').status_code, 403)
        self.hymn_book.refresh_from_db()
        self.assertEqual((self.hymn_book.name, self.hymn_book.is_hymn_book,
                          self.hymn_book.is_deleted),
                         ('Hymn API Book', True, False))
        self.assertEqual(ActivityLog.objects.count(), logs)

    def test_ordinary_writes_still_work(self):
        created = self.client.post('/api/songs/verses', {
            'song': self.song.pk, 'number': 5, 'lyric': 'new ordinary'}, format='json')
        self.assertEqual(created.status_code, 201)
        verse_id = created.json()['id']
        patched = self.client.patch(
            f'/api/songs/verses/{verse_id}', {'lyric': 'new ordinary v2'}, format='json')
        self.assertEqual(patched.status_code, 200)
        self.assertEqual(self.client.delete(
            f'/api/songs/verses/{verse_id}').status_code, 204)
        song = self.client.post('/api/songs/songs', {
            'book_id': self.book.pk, 'title': 'Another Ordinary'}, format='json')
        self.assertEqual(song.status_code, 201)
        self.assertEqual(self.client.patch(
            f"/api/songs/songs/{song.json()['id']}",
            {'title': 'Another Ordinary v2'}, format='json').status_code, 200)
        book = self.client.post('/api/songs/books', {
            'name': 'Another Ordinary Book', 'short_name': 'AB'}, format='json')
        self.assertEqual(book.status_code, 201)
        self.assertEqual(self.client.patch(
            f"/api/songs/books/{book.json()['id']}",
            {'name': 'Another Ordinary Book v2'}, format='json').status_code, 200)
