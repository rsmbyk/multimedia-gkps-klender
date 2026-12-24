"""Owner lyric-only hymn verse editing on the reading page (spec 303)."""
import unittest

from django.contrib.auth import get_user_model
from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import override_settings, tag
from django.urls import reverse

from multimedia.songs import models as songs

try:
    from playwright.sync_api import expect
    from tests.e2e.browser import sync_playwright

    HAS_PLAYWRIGHT = True
except ImportError:  # pragma: no cover - depends on environment
    HAS_PLAYWRIGHT = False


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class HymnVerseOwnerEditE2ETests(StaticLiveServerTestCase):
    def setUp(self):
        super().setUp()
        self.owner = get_user_model().objects.create_superuser(
            username='hymn-owner-e2e',
            email='hymn-owner-e2e@example.com',
            password='hymn-owner-password',
        )
        book = songs.Book.objects.create(
            name='Kidung Jemaat', short_name='KJ', is_hymn_book=True)
        self.song = songs.Song.objects.create(
            book=book, number=4, title='Hymn Empat')
        self.verse1 = songs.Verse.objects.create(
            song=self.song, number=1, lyric='Bait hymn satu')
        self.verse2 = songs.Verse.objects.create(
            song=self.song, number=2, lyric='Bait hymn dua')

        self._playwright = sync_playwright().start()
        try:
            self.browser = self._playwright.chromium.launch()
        except Exception as error:  # pragma: no cover - depends on environment
            self._playwright.stop()
            self._playwright = None
            raise unittest.SkipTest(f'playwright browser unavailable: {error}')

    def tearDown(self):
        if getattr(self, '_playwright', None) is not None:
            self.browser.close()
            self._playwright.stop()
            self._playwright = None
        super().tearDown()

    def _page(self, mobile=False):
        if mobile:
            context = self.browser.new_context(
                viewport={'width': 390, 'height': 844},
                is_mobile=True, has_touch=True)
        else:
            context = self.browser.new_context(
                viewport={'width': 1280, 'height': 840})
        page = context.new_page()
        page.set_default_timeout(5000)
        return page

    def _sign_in_owner(self, page):
        page.goto(f'{self.live_server_url}/settings/')
        page.wait_for_load_state('networkidle')
        page.locator('#signinModeToggle').click()
        page.fill('#signinUsername', 'hymn-owner-e2e')
        page.fill('#signinPassword', 'hymn-owner-password')
        page.locator('#signinSubmit').click()
        page.wait_for_url('**/settings/general/')

    def _sign_out_owner(self, page):
        page.goto(f'{self.live_server_url}/settings/general/')
        page.wait_for_load_state('networkidle')
        page.locator('#sidebarSignout').click()
        page.wait_for_url('**/settings/')

    def _open_song(self, page):
        page.goto(self.live_server_url + reverse('web-song', args=[self.song.pk]))
        page.wait_for_load_state('networkidle')
        page.wait_for_selector('.v')

    def test_owner_edits_hymn_verse_lyric_on_reading_page(self):
        page = self._page()
        self._open_song(page)
        expect(page.locator('[data-verse-edit]')).to_have_count(0)

        self._sign_in_owner(page)
        self._open_song(page)
        expect(page.locator('[data-verse-edit]')).to_have_count(2)
        expect(page.locator('.v__grip')).to_have_count(0)
        expect(page.locator('[data-add-verse]')).to_have_count(0)

        row = page.locator('.v[data-verse-number="1"]')
        row.hover()
        pencil = page.locator('[data-verse-edit="%s"]' % self.verse1.pk)
        expect(pencil).to_be_visible()
        pencil.click()
        expect(page.locator('#editorModal[open]')).to_be_visible()
        expect(page.locator('#editorModal')).to_contain_text('Edit verse 1')
        expect(page.locator('#editorModal [data-verse-delete]')).to_have_count(0)

        page.locator('#editorModal textarea').fill('Bait satu yang diperbaiki')
        page.locator('#editorModal .editor__save').click()
        page.wait_for_function("!document.getElementById('editorModal').open")
        page.wait_for_load_state('networkidle')
        expect(page.locator('.v[data-verse-number="1"]')).to_contain_text(
            'Bait satu yang diperbaiki')
        # No refresh_from_db here: ORM reads are not allowed on the browser
        # driver's thread; the reloaded page above is the persistence proof
        # (the domain lane asserts the stored row directly).

        self._sign_out_owner(page)
        self._open_song(page)
        expect(page.locator('[data-verse-edit]')).to_have_count(0)
        page.close()

    def test_mobile_tap_opens_only_for_owner(self):
        page = self._page(mobile=True)
        self._open_song(page)
        page.locator('.v[data-verse-number="2"]').tap()
        expect(page.locator('#editorModal[open]')).to_have_count(0)

        self._sign_in_owner(page)
        self._open_song(page)
        page.locator('.v[data-verse-number="2"]').tap()
        expect(page.locator('#editorModal[open]')).to_be_visible()
        expect(page.locator('#editorModal')).to_contain_text('Edit verse 2')
        expect(page.locator('#editorModal [data-verse-delete]')).to_have_count(0)
        page.close()
