from uuid import uuid4

from django.contrib.auth import get_user_model
from django.db import IntegrityError, connection, transaction
from django.db.migrations.executor import MigrationExecutor
from django.test import TestCase, TransactionTestCase

from multimedia.api.songs.serializers import BookSerializer
from multimedia.bookmarks.models import SongBookmark, SongBookmarkItem
from multimedia.songs import models
from multimedia.songs.search import search_songs
from multimedia.tatib.models import ServiceEntry, ServiceEntryKind, TataIbadah


class SearchSongsTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.nkb = models.Book.objects.create(
            name='Nyanyikanlah Kidung Baru', short_name='NKB', is_hymn_book=True)
        cls.other = models.Book.objects.create(
            name='Kidung Jemaat', short_name='KJ', is_hymn_book=True)
        cls.pagi = models.Song.objects.create(book=cls.nkb, number=12, title='Di Waktu Pagi', key='c')
        cls.malam = models.Song.objects.create(book=cls.nkb, number=13, title='Di Waktu Malam', key='d')
        cls.kj = models.Song.objects.create(book=cls.other, number=12, title='Haleluya', key='g')

    def test_empty_query_returns_no_songs(self):
        self.assertFalse(search_songs('').exists())
        self.assertFalse(search_songs('   ').exists())
        self.assertFalse(search_songs(None).exists())

    def test_matches_title_case_insensitively(self):
        results = search_songs('waktu pagi')
        self.assertIn(self.pagi, results)
        self.assertNotIn(self.malam, results)

    def test_matches_book_number(self):
        results = search_songs('NKB 12')
        self.assertEqual(list(results), [self.pagi])

    def test_matches_hymn_book_short_name(self):
        results = search_songs('NKB')
        self.assertCountEqual(list(results), [self.pagi, self.malam])

    def test_search_skips_soft_deleted_songs_and_songbooks(self):
        self.malam.delete()
        self.nkb.delete()
        self.assertNotIn(self.malam, search_songs('waktu malam'))
        self.assertNotIn(self.pagi, search_songs('waktu pagi'))


class BookContractTests(TestCase):
    def test_songbook_has_no_language_field(self):
        self.assertNotIn('lang', {field.name for field in models.Book._meta.get_fields()})

    def test_songbook_names_are_globally_unique(self):
        models.Book.objects.create(name='One name')
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                models.Book.objects.create(name='One name')

    def test_book_serializer_excludes_created_at_metadata(self):
        self.assertIn('created_at', BookSerializer.Meta.exclude)
        book = models.Book.objects.create(name='API Exclusion Book')
        data = BookSerializer(book).data
        self.assertNotIn('created_at', data)


class BookCreatedAtMigrationTests(TransactionTestCase):
    migrate_from = ('songs', '0017_book_version_song_version_verse_version')
    migrate_to = ('songs', '0018_book_created_at')

    def _restore_leaf_migrations(self):
        executor = MigrationExecutor(connection)
        executor.migrate(executor.loader.graph.leaf_nodes())

    def test_book_created_at_migration_keeps_existing_null_and_timestamps_new_books(self):
        self.addCleanup(self._restore_leaf_migrations)
        executor = MigrationExecutor(connection)
        executor.migrate([self.migrate_from])
        old_apps = executor.loader.project_state([self.migrate_from]).apps
        OldBook = old_apps.get_model('songs', 'Book')
        pre_existing = OldBook.objects.create(
            name=f'Seeded Book {uuid4().hex[:6]}',
            short_name='SBK',
            is_hymn_book=True,
        )

        executor = MigrationExecutor(connection)
        executor.migrate([self.migrate_to])
        new_apps = executor.loader.project_state([self.migrate_to]).apps
        NewBook = new_apps.get_model('songs', 'Book')
        self.assertIsNone(NewBook.objects.get(pk=pre_existing.pk).created_at)

        fresh = models.Book.objects.create(
            name=f'New Book {uuid4().hex[:6]}',
            short_name='NBK',
            is_hymn_book=True,
        )
        self.assertIsNotNone(fresh.created_at)


class SoftDeleteTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.book = models.Book.objects.create(name='Ende-Enden', short_name='EE')
        cls.song = models.Song.objects.create(book=cls.book, number=1, title='Ende')
        cls.verse = models.Verse.objects.create(song=cls.song, number=1, lyric='Lirik')

    def test_delete_marks_songbook_song_and_verse_without_removing_rows(self):
        for record in (self.verse, self.song, self.book):
            with self.subTest(record=type(record).__name__):
                record.delete()
                record.refresh_from_db()
                self.assertTrue(record.is_deleted)
                self.assertIsNotNone(record.deleted_at)
                self.assertIsNone(record.deleted_by_id)
        self.assertEqual(models.Book.objects.filter(pk=self.book.pk).count(), 1)
        self.assertEqual(models.Song.objects.filter(pk=self.song.pk).count(), 1)
        self.assertEqual(models.Verse.objects.filter(pk=self.verse.pk).count(), 1)

    def test_soft_delete_with_actor_keeps_children_bookmarks_and_service_references(self):
        User = get_user_model()
        actor = User.objects.create(username='soft-delete-actor', is_staff=True, is_superuser=True)
        book = models.Book.objects.create(name='Referenced songbook')
        song = models.Song.objects.create(book=book, title='Referenced song')
        models.Verse.objects.create(song=song, number=1, lyric='A verse')
        service = TataIbadah.objects.create(name='Referenced service')
        ServiceEntry.objects.create(
            tatib=service, kind=ServiceEntryKind.SONG, order_number=1,
            song=song, verses=[1])
        bookmark = SongBookmark.objects.create(name='Saved song')
        item = SongBookmarkItem.objects.create(
            bookmark=bookmark, song=song, verse='1', order_number=1)

        book.soft_delete(deleted_by=actor)
        book.refresh_from_db()
        self.assertTrue(book.is_deleted)
        self.assertEqual(book.deleted_by_id, actor.pk)
        self.assertIsNotNone(book.deleted_at)
        self.assertTrue(models.Song.objects.filter(pk=song.pk).exists())
        self.assertTrue(SongBookmarkItem.objects.filter(pk=item.pk).exists())
        self.assertTrue(ServiceEntry.objects.filter(song=song).exists())

        song.soft_delete(deleted_by=actor)
        song.refresh_from_db()
        self.assertTrue(song.is_deleted)
        self.assertEqual(song.deleted_by_id, actor.pk)
        self.assertIsNotNone(song.deleted_at)
        self.assertTrue(ServiceEntry.objects.filter(song=song).exists())