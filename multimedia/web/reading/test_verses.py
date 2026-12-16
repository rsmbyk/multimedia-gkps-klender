"""Song verse verbs (spec 189): add/edit/delete/reorder + ID references."""
import json
import time

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse

from multimedia.app_settings import totp as settings_totp
from multimedia.app_settings.models import ActivityLog
from multimedia.songs import models as songs
from multimedia.tatib import models as tatib

# RFC 6238 test secret for the /settings/ owner-session sign-in (spec 303).
SETTINGS_TOTP_SECRET = 'GEZDGNBVGY3TQOJQGEZDGNBVGY3TQOJQ'


class VerseVerbTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.book = songs.Book.objects.create(name='Lagu', short_name='LG', is_hymn_book=False)
        cls.song = songs.Song.objects.create(book=cls.book, title='Berdayakan')
        for number in (1, 2, 3):
            songs.Verse.objects.create(song=cls.song, number=number, lyric=f'stanza {number}')

    def _json(self, url, payload):
        return self.client.post(
            url,
            data=json.dumps(payload),
            content_type='application/json',
            HTTP_X_REQUESTED_WITH='fetch')

    def _live_numbers(self):
        return list(self.song.verse_set.filter(is_deleted=False).order_by('number').values_list('number', flat=True))

    def test_add_verse_appends_last(self):
        response = self._json(reverse('web-verse-new'), {'song': self.song.pk, 'lyric': 'new line'})
        self.assertTrue(response.status_code in (200, 302))
        self.assertEqual(self._live_numbers(), [1, 2, 3, 4])

    def test_edit_verse_keeps_number(self):
        verse = self.song.verse_set.filter(is_deleted=False).order_by('number')[1]
        response = self._json(reverse('web-verse-save', args=[verse.pk]), {'lyric': 'edited'})
        verse.refresh_from_db()
        self.assertEqual(verse.lyric, 'edited')
        self.assertEqual(verse.number, 2)

    def test_reorder_writes_order(self):
        live = list(self.song.verse_set.filter(is_deleted=False).order_by('number'))
        ordered = [live[2].pk, live[0].pk, live[1].pk]
        before_version = self.song.version
        response = self._json(reverse('web-verse-reorder'), {'song': self.song.pk, 'ordered_ids': ordered})
        self.assertEqual(response.status_code, 200)
        self.song.refresh_from_db()
        self.assertEqual(self.song.version, before_version + 1)
        self.assertEqual(response.json()['version'], self.song.version)
        self.assertEqual(list(self.song.verse_set.filter(is_deleted=False).order_by('number').values_list('pk', flat=True)), ordered)
        self.assertEqual(self._live_numbers(), [1, 2, 3])

    def test_entry_keeps_lyric_after_reorder(self):
        service = tatib.TataIbadah.objects.create(name='Svc', date='2026-11-09')
        first = self.song.verse_set.filter(is_deleted=False).order_by('number')[0]
        entry = tatib.ServiceEntry.objects.create(
            tatib=service, kind=tatib.ServiceEntryKind.SONG, order_number=1,
            song=self.song, verses=[first.pk])
        live = list(self.song.verse_set.filter(is_deleted=False).order_by('number'))
        ordered = [live[1].pk, live[2].pk, first.pk]
        self._json(reverse('web-verse-reorder'), {'song': self.song.pk, 'ordered_ids': ordered})
        title, body = entry.resolve()
        self.assertIn('stanza 1', body)
        self.assertEqual(entry.verse_numbers(), [3])

    def test_delete_soft_and_renumbers(self):
        verse = self.song.verse_set.filter(is_deleted=False).order_by('number')[1]
        response = self.client.post(reverse('web-verse-delete', args=[verse.pk]),
                                    HTTP_X_REQUESTED_WITH='fetch')
        self.assertEqual(self._live_numbers(), [1, 2])
        self.assertEqual(self.song.verse_set.filter(pk=verse.pk).first().is_deleted, True)

    def test_hymn_song_refuses(self):
        hymn_book = songs.Book.objects.create(name='HKBP', short_name='HK', is_hymn_book=True)
        hymn_song = songs.Song.objects.create(book=hymn_book, number=1, title='Hymn')
        songs.Verse.objects.create(song=hymn_song, number=1, lyric='hymn')
        response = self._json(reverse('web-verse-new'), {'song': hymn_song.pk, 'lyric': 'no'})
        self.assertEqual(response.status_code, 403)
        self.assertEqual(list(hymn_song.verse_set.filter(is_deleted=False).values_list('lyric', flat=True)), ['hymn'])

    def test_reorder_mismatch_refused(self):
        live = list(self.song.verse_set.filter(is_deleted=False).order_by('number'))
        response = self._json(reverse('web-verse-reorder'),
                              {'song': self.song.pk, 'ordered_ids': [live[0].pk]})
        self.assertEqual(response.status_code, 400)
        self.assertEqual(self._live_numbers(), [1, 2, 3])


@override_settings(APP_SETTINGS_TOTP_SECRET=SETTINGS_TOTP_SECRET)
class HymnOwnerVerseEditTests(TestCase):
    """Spec 303: a valid /settings/ owner session may edit a hymn verse's
    lyric only; add/delete/reorder stay refused for everyone, and without
    the owner session the hymn lock is exactly as before."""

    @classmethod
    def setUpTestData(cls):
        cls.hymn_book = songs.Book.objects.create(
            name='HKBP Owner', short_name='HO', is_hymn_book=True)
        cls.hymn_song = songs.Song.objects.create(
            book=cls.hymn_book, number=1, title='Owner Hymn')
        for number in (1, 2, 3):
            songs.Verse.objects.create(
                song=cls.hymn_song, number=number, lyric=f'hymn stanza {number}')
        cls.ordinary_book = songs.Book.objects.create(
            name='Lagu Owner', short_name='LO', is_hymn_book=False)
        cls.ordinary_song = songs.Song.objects.create(
            book=cls.ordinary_book, title='Owner Ordinary')
        cls.user = get_user_model().objects.create_user(
            username='ordinary-owner-test', password='pw')

    def _json(self, url, payload):
        return self.client.post(
            url,
            data=json.dumps(payload),
            content_type='application/json',
            HTTP_X_REQUESTED_WITH='fetch')

    def _sign_in_owner(self):
        code = settings_totp.totp_code(SETTINGS_TOTP_SECRET, at_time=time.time())
        resp = self.client.post('/settings/', {'mode': 'totp', 'code': code})
        self.assertEqual(resp.status_code, 302)

    def _expire_owner_session(self):
        session = self.client.session
        payload = dict(session['app_settings_owner'])
        payload['last_activity_at'] = int(time.time()) - (24 * 60 * 60 + 5)
        session['app_settings_owner'] = payload
        session.save()

    def _verse(self, number=2):
        return self.hymn_song.verse_set.filter(is_deleted=False, number=number).first()

    def _live_numbers(self):
        return list(self.hymn_song.verse_set.filter(
            is_deleted=False).order_by('number').values_list('number', flat=True))

    def test_owner_session_edits_hymn_lyric_keeping_number_and_order(self):
        self._sign_in_owner()
        verse = self._verse()
        logs_before = ActivityLog.objects.count()
        response = self._json(
            reverse('web-verse-save', args=[verse.pk]), {'lyric': 'corrected words'})
        self.assertEqual(response.status_code, 200)
        verse.refresh_from_db()
        self.assertEqual(verse.lyric, 'corrected words')
        self.assertEqual(verse.number, 2)
        self.assertEqual(self._live_numbers(), [1, 2, 3])
        self.assertEqual(ActivityLog.objects.count(), logs_before + 1)
        log = ActivityLog.objects.order_by('-id').first()
        self.assertEqual(log.object_type, 'song_verse')
        self.assertEqual(log.action, 'edit')

    def test_owner_hymn_save_ignores_number_and_song_payload(self):
        self._sign_in_owner()
        verse = self._verse()
        response = self._json(reverse('web-verse-save', args=[verse.pk]), {
            'lyric': 'words only', 'number': 99, 'song': self.ordinary_song.pk})
        self.assertEqual(response.status_code, 200)
        verse.refresh_from_db()
        self.assertEqual((verse.lyric, verse.number, verse.song_id),
                         ('words only', 2, self.hymn_song.pk))

    def test_owner_hymn_blank_lyric_refused_and_unchanged_is_noop(self):
        self._sign_in_owner()
        verse = self._verse()
        logs_before = ActivityLog.objects.count()
        blank = self._json(
            reverse('web-verse-save', args=[verse.pk]), {'lyric': '   '})
        self.assertEqual(blank.status_code, 400)
        unchanged = self._json(
            reverse('web-verse-save', args=[verse.pk]), {'lyric': verse.lyric})
        self.assertEqual(unchanged.status_code, 200)
        verse.refresh_from_db()
        self.assertEqual(verse.lyric, 'hymn stanza 2')
        self.assertEqual(ActivityLog.objects.count(), logs_before)

    def test_hymn_save_refused_without_owner_session(self):
        verse = self._verse()
        logs_before = ActivityLog.objects.count()
        anon = self._json(
            reverse('web-verse-save', args=[verse.pk]), {'lyric': 'hijacked'})
        self.assertEqual(anon.status_code, 403)
        self.client.force_login(self.user)
        logged_in = self._json(
            reverse('web-verse-save', args=[verse.pk]), {'lyric': 'hijacked'})
        self.assertEqual(logged_in.status_code, 403)
        verse.refresh_from_db()
        self.assertEqual(verse.lyric, 'hymn stanza 2')
        self.assertEqual(ActivityLog.objects.count(), logs_before)

    def test_hymn_save_refused_after_owner_session_expires(self):
        self._sign_in_owner()
        self._expire_owner_session()
        verse = self._verse()
        response = self._json(
            reverse('web-verse-save', args=[verse.pk]), {'lyric': 'too late'})
        self.assertEqual(response.status_code, 403)
        verse.refresh_from_db()
        self.assertEqual(verse.lyric, 'hymn stanza 2')

    def test_owner_still_refused_hymn_add_delete_reorder(self):
        self._sign_in_owner()
        logs_before = ActivityLog.objects.count()
        add = self._json(reverse('web-verse-new'), {
            'song': self.hymn_song.pk, 'lyric': 'new hymn verse'})
        self.assertEqual(add.status_code, 403)
        verse = self._verse()
        delete = self.client.post(reverse('web-verse-delete', args=[verse.pk]),
                                  HTTP_X_REQUESTED_WITH='fetch')
        self.assertEqual(delete.status_code, 403)
        live = list(self.hymn_song.verse_set.filter(
            is_deleted=False).order_by('number'))
        reorder = self._json(reverse('web-verse-reorder'), {
            'song': self.hymn_song.pk,
            'ordered_ids': [v.pk for v in reversed(live)]})
        self.assertEqual(reorder.status_code, 403)
        self.assertEqual(self._live_numbers(), [1, 2, 3])
        self.assertEqual(
            list(self.hymn_song.verse_set.filter(
                is_deleted=False).order_by('number').values_list('lyric', flat=True)),
            ['hymn stanza 1', 'hymn stanza 2', 'hymn stanza 3'])
        self.assertEqual(ActivityLog.objects.count(), logs_before)


class MigrationIdTests(TestCase):
    def test_entry_stores_ids_not_numbers(self):
        verse = self.song = songs.Verse.objects.filter(is_deleted=False).order_by('number')[0] if False else None
        # Sanity: resolve() and picker both go through ids.
        book = songs.Book.objects.create(name='B2', short_name='B2')
        song = songs.Song.objects.create(book=book, title='T')
        v1 = songs.Verse.objects.create(song=song, number=1, lyric='one')
        v2 = songs.Verse.objects.create(song=song, number=2, lyric='two')
        service = tatib.TataIbadah.objects.create(name='S2', date='2026-11-09')
        entry = tatib.ServiceEntry.objects.create(
            tatib=service, kind=tatib.ServiceEntryKind.SONG, order_number=1,
            song=song, verses=[v2.pk, v1.pk])
        self.assertEqual(entry.verse_numbers(), [1, 2])
        _, body = entry.resolve()
        self.assertEqual(body, 'one\n\ntwo')
