"""Browser acceptance for the local Media Library shell and media entry picker."""
from datetime import date, datetime, timezone
import hashlib
import io
import json
import os
import shutil
import tempfile
import threading
import time
import unittest
import zipfile
from types import SimpleNamespace
from unittest.mock import patch

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.http import HttpResponse
from django.test import override_settings, tag
from django.urls import path, reverse
from django.views.decorators.csrf import csrf_exempt

from multimedia.tatib.models import TataIbadah, MediaIdentity, MediaShare, ServiceEntry, ServiceEntryKind

try:
    from playwright.sync_api import expect
    from tests.e2e.browser import sync_playwright
    HAS_PLAYWRIGHT = True
except ImportError:
    HAS_PLAYWRIGHT = False


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class MediaLibraryE2ETests(StaticLiveServerTestCase):
    def setUp(self):
        super().setUp()
        self.service = TataIbadah.objects.create(name='Ibadah Minggu', date=date(2026, 10, 18), is_active=True)
        if self._testMethodName in ('test_service_entry_distinguishes_disconnected_and_missing',
                                    'test_service_media_status_dialog_has_ordered_availability',
                                    'test_titled_media_entry_heading_aligns_with_file_icon',
                                    'test_media_entry_has_roomy_spacing_and_wraps_on_narrow_screen',
                                    'test_edit_media_replaces_the_file_from_the_library_and_keeps_the_old',
                                    'test_edit_media_replaces_the_file_by_upload_and_keeps_the_old',
                                    'test_edit_media_replaces_a_missing_current_file',
                                    'test_edit_media_failed_replacement_leaves_the_entry_unchanged'):
            filename = ('Invoice-AATTCSTN-0002-with-a-long-filename-for-narrow-screens.pdf'
                        if self._testMethodName == 'test_media_entry_has_roomy_spacing_and_wraps_on_narrow_screen'
                        else 'service.pdf')
            media = MediaIdentity.objects.create(sha256='b' * 64, byte_count=2048,
                                                 family='pdf', display_filename=filename)
            ServiceEntry.objects.create(tatib=self.service, order_number=1,
                                        kind=ServiceEntryKind.MEDIA, media=media,
                                        media_filename=filename,
                                        title='Tingting' if self._testMethodName == 'test_titled_media_entry_heading_aligns_with_file_icon' else '')
            if self._testMethodName == 'test_media_entry_has_roomy_spacing_and_wraps_on_narrow_screen':
                ServiceEntry.objects.create(tatib=self.service, order_number=2,
                                            kind=ServiceEntryKind.TEXT, text='Opening words')
                ServiceEntry.objects.create(tatib=self.service, order_number=3,
                                            kind=ServiceEntryKind.SECTION_BREAK)
        if self._testMethodName == 'test_share_online_registers_a_file_the_server_has_never_seen':
            # Before Playwright starts its loop (ORM calls are sync-only after it):
            # the whole point is that Django has never seen this fingerprint.
            self.assertFalse(MediaIdentity.objects.filter(pk='9' * 64).exists())
        if self._testMethodName in ('test_share_online_from_fresh_library_page_sends_csrf_token',):
            self.share_media = MediaIdentity.objects.create(
                sha256='a' * 64, byte_count=2048, family='pdf', display_filename='notes.pdf')
        if self._testMethodName in ('test_a_library_refresh_never_moves_a_row',
                                    'test_clicking_share_online_never_moves_a_library_row',
                                    'test_the_library_list_is_drawn_once_per_refresh',
                                    'test_a_known_reference_never_shows_the_placeholder',
                                    'test_a_failed_references_request_draws_the_placeholder_once',
                                    'test_the_status_poll_leaves_the_list_where_it_is',
                                    'test_the_first_refresh_writes_its_references_with_the_token'):
            # spec 148: one file used by two past services — a tall row, removable, not protected
            self.referenced_media = MediaIdentity.objects.create(
                sha256='c' * 64, byte_count=4096, family='pdf', display_filename='notes.pdf')
            for service_date, name in ((date(2026, 10, 18), 'Ibadah Minggu'),
                                       (date(2026, 10, 11), 'Ibadah Pemuda')):
                service = TataIbadah.objects.create(name=name, date=service_date, is_active=True)
                ServiceEntry.objects.create(tatib=service, order_number=1,
                                            kind=ServiceEntryKind.MEDIA,
                                            media=self.referenced_media,
                                            media_filename='notes.pdf', title='')
        self.playwright = sync_playwright().start()
        try:
            self.browser = self.playwright.chromium.launch()
        except Exception as error:
            self.playwright.stop()
            raise unittest.SkipTest(f'playwright browser unavailable: {error}')

    def tearDown(self):
        self.browser.close()
        self.playwright.stop()
        super().tearDown()

    def page(self, path):
        page = self.browser.new_page(viewport={'width': 1440, 'height': 900})
        page.route('http://127.0.0.1:63174/**', lambda route: route.abort())
        page.goto(self.live_server_url + path)
        return page

    def connected_page(self, path):
        page = self.browser.new_page(viewport={'width': 1440, 'height': 900})
        sample = {'sha256': 'a' * 64, 'name': 'notes.pdf', 'family': 'pdf', 'size': 2048,
                  'uploaded_at': '2026-10-17T12:00:00+00:00', 'unused_since': None, 'delete_at': None}
        def companion(route):
            url = route.request.url
            headers = {'Access-Control-Allow-Origin': self.live_server_url}
            if route.request.method == 'OPTIONS':
                route.fulfill(status=204, headers=headers)
                return
            if url.endswith('/status'):
                payload = {'connection': 'connected',
                           'file_count': 1, 'total_size': 2048, 'retention': '30', 'write_token': 'test-token'}
            elif url.endswith('/transfers'):
                payload = {'transfers': [], 'retrying': []}
            elif url.endswith('/files'):
                payload = {'files': [sample]}
            elif url.endswith('/references'):
                payload = {'files': [sample]}
            elif url.endswith('/import') or url.endswith('/inspect'):
                payload = {**sample, 'reused': True}
            else:
                payload = {'error': 'Not found'}
            route.fulfill(status=200, content_type='application/json', body=json.dumps(payload),
                          headers=headers)
        page.route('http://127.0.0.1:63174/**', companion)
        page.goto(self.live_server_url + path)
        return page

    def empty_connected_page(self, path):
        page = self.browser.new_page(viewport={'width': 1440, 'height': 900})
        def companion(route):
            if route.request.url.endswith('/status'):
                payload = {'connection': 'connected', 'file_count': 0, 'total_size': 0,
                           'retention': '30', 'write_token': 'test-token'}
            elif route.request.url.endswith('/files') or route.request.url.endswith('/references'):
                payload = {'files': []}
            else:
                payload = {'error': 'Not found'}
            route.fulfill(status=200, content_type='application/json', body=json.dumps(payload),
                          headers={'Access-Control-Allow-Origin': self.live_server_url})
        page.route('http://127.0.0.1:63174/**', companion)
        page.goto(self.live_server_url + path)
        return page

    def connection_drops_after_settings_save_page(self, path):
        page = self.browser.new_page(viewport={'width': 1440, 'height': 900})
        status_requests = {'drop_after_settings': False}
        def companion(route):
            url = route.request.url
            if url.endswith('/status'):
                if status_requests['drop_after_settings']:
                    route.abort()
                    return
                payload = {'connection': 'connected', 'file_count': 0, 'total_size': 0,
                           'retention': '30', 'write_token': 'test-token'}
            elif url.endswith('/files') or url.endswith('/references'):
                payload = {'files': []}
            elif url.endswith('/settings'):
                status_requests['drop_after_settings'] = True
                payload = {'retention': '30'}
            else:
                payload = {'error': 'Not found'}
            route.fulfill(status=200, content_type='application/json', body=json.dumps(payload),
                          headers={'Access-Control-Allow-Origin': self.live_server_url})
        page.route('http://127.0.0.1:63174/**', companion)
        page._media_status_state = status_requests
        page.goto(self.live_server_url + path)
        return page

    TRANSFER_NAMES = (
        'images (1).jpeg',
        'side-view-silhouette-african-elephant-walking-across-green-ground-against-light-blue-sky'
        '-stately-wild-bull-marching-proudly-481645534.webp',
        'random.jpg',
        'Sujud & Terima Kasih - JCC Worship [Official Music Video] - Ibadah Raya JCC Jakarta.webm',
        'Slide Warta Jemaat GKPS Klender Tgl 25 Oktober 2026.pptx',
        'images.jpeg',
        'Invoice-AATTCSTN-0002.pdf',
        'Receipt-2773-9204.png',
        'Invoice-AATTCSTN-0002.pdf',
    )

    def transfers_page(self, width=1440):
        """The library with the Transfers dialog open on nine finished uploads, two of them long."""
        jobs = [{'id': index, 'direction': 'upload', 'sha256': f'{index:064d}', 'name': name,
                 'size': 2048, 'bytes_done': 2048, 'status': 'completed', 'automatic': 0,
                 'started_at': '2026-10-28T09:00:00+00:00',
                 'ended_at': '2026-10-28T09:01:00+00:00'}
                for index, name in enumerate(self.TRANSFER_NAMES, start=1)]
        page = self.browser.new_page(viewport={'width': width, 'height': 900})
        def companion(route):
            url = route.request.url
            if url.endswith('/status'):
                payload = {'connection': 'connected', 'file_count': 0, 'total_size': 0,
                           'retention': '30', 'write_token': 'test-token'}
            elif url.endswith('/transfers'):
                payload = {'transfers': jobs, 'retrying': []}
            elif url.endswith('/files') or url.endswith('/references'):
                payload = {'files': []}
            else:
                payload = {'error': 'Not found'}
            route.fulfill(status=200, content_type='application/json', body=json.dumps(payload),
                          headers={'Access-Control-Allow-Origin': self.live_server_url})
        page.route('http://127.0.0.1:63174/**', companion)
        page.goto(self.live_server_url + reverse('web-media-library'))
        page.locator('#mediaTransfersButton').click()
        expect(page.locator('#mediaTransfersList .media-transfers__row')).to_have_count(len(jobs))
        # the dialog's own 190ms scale-in would be measured mid-flight: 32px of column reads 31.38
        page.evaluate("""() => Promise.all(document.querySelector('#mediaTransfersDialog')
            .getAnimations().map(animation => animation.finished))""")
        return page

    def link_download_page(self, active=False):
        """The library against a mock companion with stateful link-download endpoints (spec 284)."""
        sample = {'sha256': 'a' * 64, 'name': 'notes.pdf', 'family': 'pdf', 'size': 2048,
                  'uploaded_at': '2026-12-13T12:00:00+00:00', 'unused_since': None, 'delete_at': None}
        state = {'started': False, 'cancelled': False}
        page = self.browser.new_page(viewport={'width': 1440, 'height': 900})

        def companion(route):
            url = route.request.url
            if url.endswith('/status'):
                payload = {'connection': 'connected', 'file_count': 1 if state['started'] else 0,
                           'total_size': 2048 if state['started'] else 0,
                           'retention': '30', 'write_token': 'test-token'}
            elif url.endswith('/link-downloads/parse'):
                posted = route.request.post_data_json or {}
                if 'big' in (posted.get('url') or ''):
                    payload = {'service': 'Google Drive', 'name': 'big.mp4',
                               'declared_type': 'video/mp4', 'size': 300_000_000,
                               'estimated': False, 'fits': False, 'supported': True, 'detail': {}}
                elif 'webpage' in (posted.get('url') or ''):
                    payload = {'service': 'Direct link', 'name': 'webpage.html',
                               'declared_type': 'text/html', 'size': 2048,
                               'estimated': False, 'fits': True, 'supported': False, 'detail': {}}
                else:
                    payload = {'service': 'Google Drive', 'name': 'notes.pdf',
                               'declared_type': 'application/pdf', 'size': 2048,
                               'estimated': False, 'fits': True, 'supported': True, 'detail': {}}
            elif url.endswith('/link-downloads'):
                state['started'] = True
                payload = {'job_id': 1}
            elif url.endswith('/transfers/1') and route.request.method == 'DELETE':
                state['cancelled'] = True
                payload = {'cancelled': True}
            elif url.endswith('/transfers'):
                status = 'cancelled' if state['cancelled'] else ('active' if active else 'completed')
                jobs = [{'id': 1, 'direction': 'download', 'sha256': sample['sha256'],
                         'name': 'notes.pdf', 'size': 2048,
                         'bytes_done': 1024 if active or state['cancelled'] else 2048,
                         'status': status, 'automatic': 0,
                         'started_at': '2026-12-13T12:00:00+00:00',
                         'ended_at': '2026-12-13T12:00:05+00:00', 'error': None,
                         'source_url': 'https://drive.google.com/file/d/AbC-123_x/view',
                         'service': 'Google Drive'}] if state['started'] else []
                payload = {'transfers': jobs, 'retrying': []}
            elif url.endswith('/files') or url.endswith('/references'):
                payload = {'files': [sample] if state['started'] and not active else []}
            else:
                payload = {'error': 'Not found'}
            route.fulfill(status=200, content_type='application/json', body=json.dumps(payload),
                          headers={'Access-Control-Allow-Origin': self.live_server_url})
        page.route('http://127.0.0.1:63174/**', companion)
        page.goto(self.live_server_url + reverse('web-media-library'))
        return page

    def test_add_from_link_parses_begins_and_lists_the_downloaded_file(self):
        page = self.link_download_page()
        expect(page.locator('#mediaLinkButton')).to_be_enabled()
        page.locator('#mediaLinkButton').click()
        expect(page.locator('#mediaLinkDialog')).to_be_visible()
        page.locator('#mediaLinkUrl').fill('https://drive.google.com/file/d/AbC-123_x/view')
        url_box = page.locator('#mediaLinkUrl').bounding_box()
        parse_box = page.locator('#mediaLinkParse').bounding_box()
        self.assertLess(abs(url_box['y'] - parse_box['y']), 8, 'Get info is not on the URL row')
        self.assertGreater(parse_box['x'], url_box['x'])
        page.locator('#mediaLinkParse').click()
        expect(page.locator('#mediaLinkPreview')).to_be_visible()
        self.assertTrue(page.locator('#mediaLinkPreview').evaluate("el => el.classList.contains('is-shown')"))
        expect(page.locator('#mediaLinkService')).to_have_text('Google Drive')
        expect(page.locator('#mediaLinkName')).to_have_text('notes.pdf')
        expect(page.locator('#mediaLinkSize')).to_have_text('2 KB')
        expect(page.locator('#mediaLinkBegin')).to_be_enabled()
        page.locator('#mediaLinkBegin').click()
        expect(page.locator('#mediaLinkDialog')).not_to_be_visible()
        expect(page.locator('#mediaTransfersDialog')).to_be_visible()
        row = page.locator('#mediaTransfersList .media-transfers__row').first
        expect(row).to_contain_text('Google Drive')
        expect(row).to_contain_text('drive.google.com/file/d/AbC-123_x/view')
        expect(row).to_contain_text('Completed')
        expect(row.locator('.media-transfers__mark svg').first).to_have_attribute('fill', '#34A853')
        source = row.locator('.media-transfers__source-button')
        source.click()
        expect(source).to_contain_text('Copied')
        expect(source).to_be_disabled()
        page.keyboard.press('Escape')
        expect(page.locator('#mediaTransfersDialog')).not_to_be_visible()
        expect(page.locator('#mediaFileList')).to_contain_text('notes.pdf')

    def test_link_download_can_be_stopped_from_the_transfers_dialog(self):
        page = self.link_download_page(active=True)
        page.locator('#mediaLinkButton').click()
        page.locator('#mediaLinkUrl').fill('https://drive.google.com/file/d/AbC-123_x/view')
        page.locator('#mediaLinkParse').click()
        page.locator('#mediaLinkBegin').click()
        expect(page.locator('#mediaTransfersDialog')).to_be_visible()
        row = page.locator('#mediaTransfersList .media-transfers__row').first
        stop = row.locator('.media-transfers__stop')
        expect(stop).to_be_visible()
        stop.click()
        expect(row).to_contain_text('Cancelled')
        expect(stop).to_be_hidden()

    def test_add_from_link_known_oversize_disables_begin_with_the_reason(self):
        page = self.link_download_page()
        page.locator('#mediaLinkButton').click()
        page.locator('#mediaLinkUrl').fill('https://drive.google.com/file/d/big-file/view')
        page.locator('#mediaLinkParse').click()
        expect(page.locator('#mediaLinkPreview')).to_be_visible()
        expect(page.locator('#mediaLinkBegin')).to_be_disabled()
        expect(page.locator('#mediaLinkError')).to_contain_text('200 MB')

    def test_add_from_link_unsupported_declared_type_disables_begin_with_the_reason(self):
        page = self.link_download_page()
        page.locator('#mediaLinkButton').click()
        page.locator('#mediaLinkUrl').fill('https://example.org/webpage')
        page.locator('#mediaLinkParse').click()
        expect(page.locator('#mediaLinkPreview')).to_be_visible()
        expect(page.locator('#mediaLinkType')).to_have_text('text/html')
        expect(page.locator('#mediaLinkBegin')).to_be_disabled()
        expect(page.locator('#mediaLinkError')).to_contain_text('not supported')

    def test_add_from_link_is_disabled_while_the_companion_is_unavailable(self):
        page = self.page(reverse('web-media-library'))
        expect(page.locator('#mediaLinkButton')).to_be_disabled()

    def test_disconnected_library_hides_local_inventory_details(self):
        page = self.page(reverse('web-media-library'))
        page.locator('#mediaStatusButton').click()
        expect(page.locator('#mediaConnection')).to_have_text('Unavailable')
        expect(page.locator('#mediaConnection')).to_have_attribute('data-state', 'unavailable')
        expect(page.locator('#mediaConnection .media-library__connection-icon--unavailable')).to_be_visible()
        expect(page.locator('#mediaConnection .media-library__connection-icon--unavailable')).to_have_attribute('aria-hidden', 'true')
        expect(page.locator('#mediaConnection .media-library__connection-icon--connected')).not_to_be_visible()
        expect(page.locator('#mediaStatusPopup')).not_to_contain_text('Folder')
        expect(page.locator('#mediaCount')).not_to_be_visible()
        expect(page.locator('#mediaTotalSize')).not_to_be_visible()
        expect(page.locator('#mediaEmpty')).to_contain_text('unavailable')

    def test_media_create_picker_defaults_to_upload_and_save_stays_disabled(self):
        page = self.page(reverse('web-tatib-service', args=[self.service.pk]))
        page.locator('[data-entry-open="media"]').first.dispatch_event('click')
        expect(page.locator('form[data-media-create]')).to_be_visible()
        hint = page.locator('.media-entry__drop [data-media-prompt] p')
        self.assertEqual(hint.inner_text().splitlines(), [
            'Supported files: images, audio, video, PDF, and PPT/PPTX',
            'Maximum 200 MB per file',
        ])
        self.assertEqual(hint.locator('strong').nth(1).inner_text(), 'Maximum 200 MB')
        expect(page.locator('[data-media-tab-button="upload"]')).to_have_attribute('aria-selected', 'true')
        expect(page.locator('form[data-media-create] .editor__save')).to_be_disabled()
        page.locator('[data-media-tab-button="library"]').click()
        expect(page.locator('form[data-media-create] .editor__save')).to_be_disabled()
        expect(page.locator('[data-media-library-list]')).to_contain_text('unavailable')

    def open_media_form(self, page):
        page.locator('[data-entry-open="media"]').first.dispatch_event('click')
        expect(page.locator('form[data-media-create]')).to_be_visible()

    def dismiss_the_picker(self, page):
        """Send what a browser sends at the file input when the person closes the picker
        without choosing — or re-picks the file already chosen: `cancel`, bubbling, not
        cancelable (MDN, `HTMLInputElement: cancel event`).

        The wait is past the 165ms the dialog takes to finish closing when the input's
        event dismisses it, so a case that passes here cannot be passing mid-motion."""
        page.locator('input[data-media-file]').dispatch_event(
            'cancel', {'bubbles': True, 'cancelable': False})
        page.wait_for_timeout(400)

    def local_media_file(self, name='swatch.png'):
        """A real file on disk — the page measures its size and sends it to the companion,
        which this module stubs, so only the name and the non-empty size matter."""
        folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, folder, True)
        path = os.path.join(folder, name)
        with open(path, 'wb') as handle:
            handle.write(b'\x89PNG\r\n\x1a\n' + b'\x00' * 64)
        return path

    def test_dismissing_the_file_picker_leaves_the_new_media_dialog_open(self):
        page = self.connected_page(reverse('web-tatib-service', args=[self.service.pk]))
        self.open_media_form(page)
        page.locator('form[data-media-create] [name="title"]').fill('Closing hymn')
        self.dismiss_the_picker(page)
        dialog = page.locator('#editorModal')
        self.assertTrue(dialog.evaluate('modal => modal.open'))
        expect(page.locator('form[data-media-create]')).to_be_visible()
        self.assertEqual(page.locator('form[data-media-create] [name="title"]').input_value(),
                         'Closing hymn')
        expect(page.locator('form[data-media-create] [data-media-prompt]')).to_be_visible()
        expect(page.locator('form[data-media-create] .editor__save')).to_be_disabled()

    def test_a_dismissed_picker_keeps_the_chosen_file(self):
        page = self.connected_page(reverse('web-tatib-service', args=[self.service.pk]))
        self.open_media_form(page)
        page.set_input_files('input[data-media-file]', self.local_media_file())
        expect(page.locator('[data-media-selected-name]')).to_have_text('swatch.png')
        expect(page.locator('form[data-media-create] .editor__save')).to_be_enabled()
        self.dismiss_the_picker(page)
        self.assertTrue(page.locator('#editorModal').evaluate('modal => modal.open'))
        expect(page.locator('[data-media-selected-name]')).to_have_text('swatch.png')
        expect(page.locator('form[data-media-create] .editor__save')).to_be_enabled()

    def test_a_picker_dismissal_keeps_the_library_selection(self):
        page = self.connected_page(reverse('web-tatib-service', args=[self.service.pk]))
        self.open_media_form(page)
        page.locator('[data-media-tab-button="library"]').click()
        selected = page.locator('[data-media-hash]').first
        selected.click()
        expect(selected).to_have_attribute('aria-selected', 'true')
        self.dismiss_the_picker(page)
        self.assertTrue(page.locator('#editorModal').evaluate('modal => modal.open'))
        self.assertEqual(page.locator('.media-entry__tabs').get_attribute('data-media-tab'), 'library')
        expect(page.locator('[data-media-hash]').first).to_have_attribute('aria-selected', 'true')
        expect(page.locator('[data-media-hash]').first).to_be_visible()

    def test_escape_still_closes_the_new_media_dialog(self):
        page = self.connected_page(reverse('web-tatib-service', args=[self.service.pk]))
        self.open_media_form(page)
        page.locator('#editorModal').press('Escape')
        page.wait_for_timeout(400)
        self.assertFalse(page.locator('#editorModal').evaluate('modal => modal.open'))

    def test_empty_library_keeps_tall_create_modal_and_quiet_empty_state(self):
        page = self.empty_connected_page(reverse('web-tatib-service', args=[self.service.pk]))
        page.locator('[data-entry-open="media"]').first.dispatch_event('click')
        expect(page.locator('form[data-media-create]')).to_be_visible()
        dialog = page.locator('#editorModal')
        dialog.evaluate('async el => { await Promise.all(el.getAnimations().map(animation => animation.finished)); }')
        upload_box = dialog.bounding_box()
        upload_cancel_box = dialog.locator('.editor__cancel').bounding_box()
        upload_footer_gap = upload_box['y'] + upload_box['height'] - (
            upload_cancel_box['y'] + upload_cancel_box['height'])
        self.assertLessEqual(upload_footer_gap, 24)
        page.locator('[data-media-tab-button="library"]').click()
        empty_state = page.locator('[data-media-library-list] .media-entry__empty')
        expect(empty_state).to_contain_text('No media in this library yet')
        expect(empty_state).to_contain_text(
            'Upload a file to add it to this computer’s Media Library.')
        expect(empty_state).to_have_attribute('role', 'status')
        expect(page.locator('form[data-media-create] .editor__save')).to_be_disabled()
        library_box = dialog.bounding_box()
        library_cancel_box = dialog.locator('.editor__cancel').bounding_box()
        library_footer_gap = library_box['y'] + library_box['height'] - (
            library_cancel_box['y'] + library_cancel_box['height'])
        self.assertLessEqual(library_footer_gap, 24)
        self.assertAlmostEqual(upload_box['height'], 760, delta=1)
        self.assertAlmostEqual(library_box['height'], upload_box['height'], delta=1)
        expect(dialog.locator('[name="title"]')).to_be_visible()
        expect(dialog.locator('.editor__cancel')).to_be_visible()

        page.set_viewport_size({'width': 390, 'height': 440})
        small_box = dialog.bounding_box()
        self.assertGreaterEqual(small_box['x'], 0)
        self.assertLessEqual(small_box['x'] + small_box['width'], 390)
        self.assertGreaterEqual(small_box['y'], 0)
        self.assertLessEqual(small_box['y'] + small_box['height'], 440)
        expect(dialog.locator('[name="title"]')).to_be_visible()
        expect(dialog.locator('.editor__cancel')).to_be_visible()
        library_panel = page.locator('[data-media-panel="library"]')
        # At 390x440 the panel should overflow (or sit flush in this env's font metrics).
        self.assertGreaterEqual(library_panel.evaluate('el => el.scrollHeight'),
                                library_panel.evaluate('el => el.clientHeight'))

    def test_supported_files_text_size_and_inactive_tab_hover_match_app_switches(self):
        page = self.page(reverse('web-tatib-service', args=[self.service.pk]))
        page.locator('[data-entry-open="media"]').first.dispatch_event('click')
        supported = page.locator('.media-entry__drop [data-media-prompt] p')
        label = supported.locator('strong').first
        self.assertEqual(supported.evaluate('el => getComputedStyle(el).fontSize'), '12px')
        self.assertEqual(label.evaluate('el => getComputedStyle(el).fontSize'), '12px')

        upload = page.locator('[data-media-tab-button="upload"]')
        library = page.locator('[data-media-tab-button="library"]')
        initial_background = library.evaluate('el => getComputedStyle(el).backgroundColor')
        active_background = upload.evaluate('el => getComputedStyle(el).backgroundColor')
        initial_color = library.evaluate('el => getComputedStyle(el).color')
        library.hover()
        page.wait_for_timeout(250)
        self.assertNotEqual(library.evaluate('el => getComputedStyle(el).backgroundColor'), initial_background)
        self.assertNotEqual(library.evaluate('el => getComputedStyle(el).color'), initial_color)
        self.assertEqual(upload.evaluate('el => getComputedStyle(el).backgroundColor'), active_background)

    def test_media_source_tabs_slide_thumb_in_both_directions(self):
        page = self.page(reverse('web-tatib-service', args=[self.service.pk]))
        page.locator('[data-entry-open="media"]').first.dispatch_event('click')
        upload = page.locator('[data-media-tab-button="upload"]')
        library = page.locator('[data-media-tab-button="library"]')
        tabs = page.locator('.media-entry__tabs')
        thumb = page.locator('.media-entry__tab-thumb')
        expect(thumb).to_have_count(1)
        expect(thumb).to_have_attribute('aria-hidden', 'true')
        self.assertEqual(upload.get_attribute('aria-selected'), 'true')
        start_x = thumb.bounding_box()['x'] - tabs.bounding_box()['x']

        thumb.evaluate('el => { el.style.transitionDuration = "3s"; }')
        library.click()
        expect(library).to_have_attribute('aria-selected', 'true')
        expect(page.locator('[data-media-panel="library"]')).to_be_visible()
        page.wait_for_function(
            'el => el.getAnimations().some(animation => animation.playState === "running")',
            arg=thumb.element_handle())
        thumb.evaluate('el => el.getAnimations().forEach(animation => animation.finish())')
        library_x = thumb.bounding_box()['x'] - tabs.bounding_box()['x']
        self.assertGreater(library_x, start_x)

        upload.focus()
        upload.press('Enter')
        expect(upload).to_have_attribute('aria-selected', 'true')
        expect(page.locator('[data-media-panel="upload"]')).to_be_visible()
        page.wait_for_function(
            'el => el.getAnimations().some(animation => animation.playState === "running")',
            arg=thumb.element_handle())
        thumb.evaluate('el => el.getAnimations().forEach(animation => animation.finish())')
        self.assertAlmostEqual(thumb.bounding_box()['x'] - tabs.bounding_box()['x'], start_x, delta=2)

    def test_media_source_thumb_respects_reduced_motion(self):
        page = self.page(reverse('web-tatib-service', args=[self.service.pk]))
        page.emulate_media(reduced_motion='reduce')
        page.locator('[data-entry-open="media"]').first.dispatch_event('click')
        thumb = page.locator('.media-entry__tab-thumb')
        expect(thumb).to_have_count(1)
        self.assertEqual(thumb.evaluate('el => getComputedStyle(el).transitionProperty'), 'none')
        page.locator('[data-media-tab-button="library"]').click()
        expect(page.locator('[data-media-tab-button="library"]')).to_have_attribute('aria-selected', 'true')
        self.assertEqual(thumb.evaluate('el => el.getAnimations().length'), 0)

    def test_media_library_current_marker_clears_when_another_main_menu_is_clicked(self):
        library_path = reverse('web-media-library')
        page = self.page(library_path)
        media_link = page.locator('.rail__btn[data-tip="Media Library"]')
        expect(media_link).to_have_attribute('aria-current', 'page')

        page.locator('.rail__btn[data-panel="alkitab"]').click()
        expect(page.locator('.rail__btn[data-panel="alkitab"]')).to_have_attribute('aria-expanded', 'true')
        expect(media_link).not_to_have_attribute('aria-current', 'page')

        page.goto(self.live_server_url + library_path)
        expect(media_link).to_have_attribute('aria-current', 'page')
        page.locator('.rail__btn[data-panel="kidung"]').click()
        expect(page.locator('.rail__btn[data-panel="kidung"]')).to_have_attribute('aria-expanded', 'true')
        expect(media_link).not_to_have_attribute('aria-current', 'page')

        page.goto(self.live_server_url + library_path)
        expect(media_link).to_have_attribute('aria-current', 'page')
        page.locator('.rail__btn[data-panel="tatib"]').click()
        expect(page.locator('.rail__btn[data-panel="tatib"]')).to_have_attribute('aria-expanded', 'true')
        expect(media_link).not_to_have_attribute('aria-current', 'page')

    def test_media_library_current_marker_tracks_browser_history(self):
        library_path = reverse('web-media-library')
        page = self.page(library_path)
        media_link = page.locator('.rail__btn[data-tip="Media Library"]')
        expect(media_link).to_have_attribute('aria-current', 'page')
        page.locator('.rail__btn[data-panel="tatib"]').click()
        service_link = page.locator('#panelBody a.book').filter(has_text=self.service.name)
        service_link.click()
        service_path = reverse('web-tatib-service', args=[self.service.pk])
        page.wait_for_function('path => location.pathname === path', arg=service_path)
        expect(media_link).not_to_have_attribute('aria-current', 'page')

        page.go_back()
        page.wait_for_function('path => location.pathname === path', arg=library_path)
        expect(media_link).to_have_attribute('aria-current', 'page')
        page.go_forward()
        page.wait_for_function('path => location.pathname === path', arg=service_path)
        expect(media_link).not_to_have_attribute('aria-current', 'page')

    def test_library_selection_survives_tab_switch_but_save_follows_visible_tab(self):
        page = self.connected_page(reverse('web-tatib-service', args=[self.service.pk]))
        page.locator('[data-entry-open="media"]').first.dispatch_event('click')
        page.locator('[data-media-tab-button="library"]').click()
        page.locator('[data-media-hash="' + 'a' * 64 + '"]').click()
        expect(page.locator('form[data-media-create] .editor__save')).to_be_enabled()
        page.locator('[data-media-tab-button="upload"]').click()
        expect(page.locator('form[data-media-create] .editor__save')).to_be_disabled()
        page.locator('[data-media-tab-button="library"]').click()
        expect(page.locator('[data-media-hash="' + 'a' * 64 + '"]')).to_have_attribute('aria-selected', 'true')
        expect(page.locator('form[data-media-create] .editor__save')).to_be_enabled()

    def test_connected_library_shows_file_and_status_details(self):
        page = self.connected_page(reverse('web-media-library'))
        # Target the real rendered row (server skeleton rows are data-skeleton placeholders).
        expect(page.locator('.media-library__file:not([data-skeleton]) .media-library__filename')).to_have_text('notes.pdf')
        page.locator('#mediaStatusButton').click()
        expect(page.locator('#mediaConnection')).to_have_text('Connected')
        expect(page.locator('#mediaConnection')).to_have_attribute('data-state', 'connected')
        expect(page.locator('#mediaConnection .media-library__connection-icon--connected')).to_be_visible()
        expect(page.locator('#mediaConnection .media-library__connection-icon--connected')).to_have_attribute('aria-hidden', 'true')
        expect(page.locator('#mediaConnection .media-library__connection-icon--unavailable')).not_to_be_visible()
        expect(page.locator('#mediaConnection')).to_have_css('gap', '7px')
        expect(page.locator('#mediaConnection .media-library__connection-icon--connected')).to_have_css('width', '17px')
        expect(page.locator('#mediaStatusPopup')).not_to_contain_text('Folder')
        expect(page.locator('#mediaCount')).to_have_text('1')
        expect(page.locator('#mediaTotalSize')).to_have_text('2 KB')

    def test_share_online_from_fresh_library_page_sends_csrf_token(self):
        page = self.browser.new_page(viewport={'width': 1440, 'height': 900})
        self.assertEqual(page.context.cookies(), [])
        sample = {'sha256': 'a' * 64, 'name': 'notes.pdf', 'family': 'pdf', 'size': 2048,
                  'uploaded_at': '2026-10-17T12:00:00+00:00', 'unused_since': None, 'delete_at': None}

        def companion(route):
            url = route.request.url
            if url.endswith('/status'):
                payload = {'connection': 'connected', 'file_count': 1, 'total_size': 2048,
                           'retention': '30', 'write_token': 'test-token'}
            elif url.endswith('/files') or url.endswith('/references'):
                payload = {'files': [sample]}
            else:
                payload = {'error': 'Not found'}
            route.fulfill(status=200, content_type='application/json', body=json.dumps(payload),
                          headers={'Access-Control-Allow-Origin': self.live_server_url})

        page.route('http://127.0.0.1:63174/**', companion)
        page.goto(self.live_server_url + reverse('web-media-library'))
        self.assertTrue(any(cookie['name'] == 'csrftoken'
                            for cookie in page.context.cookies()))
        share_url = self.live_server_url + reverse(
            'web-media-share', args=[self.share_media.pk, 'begin'])
        captured = {}
        alerts = []
        page.on('dialog', lambda dialog: (alerts.append(dialog.message), dialog.dismiss()))
        share = page.locator('.media-library__cloud-button[title="Share online"]')
        expect(share).to_be_visible()
        page.locator('.media-library__file').first.hover()
        page.wait_for_timeout(400)

        with patch('multimedia.web.reading.views.media_handoff.begin_share',
                   return_value=(None, SimpleNamespace(
                       expires_at=datetime(2026, 10, 25, tzinfo=timezone.utc)))) as begin_share:
            with page.expect_response(share_url) as response_info:
                share.click()
            captured.update(response_info.value.request.all_headers())

        self.assertEqual(response_info.value.status, 200)
        self.assertTrue(captured.get('x-csrftoken'))
        self.assertEqual(alerts, [])
        begin_share.assert_called_once()

    def test_share_online_registers_a_file_the_server_has_never_seen(self):
        # spec 285: the companion lists the file, Django has no identity for it —
        # Share sends the file's metadata to begin and no alert is raised.
        page = self.browser.new_page(viewport={'width': 1440, 'height': 900})
        sha = '9' * 64
        sample = {'sha256': sha, 'name': 'local-only.pdf', 'family': 'pdf', 'size': 2048,
                  'uploaded_at': '2026-10-17T12:00:00+00:00', 'unused_since': None, 'delete_at': None}

        def companion(route):
            url = route.request.url
            if url.endswith('/status'):
                payload = {'connection': 'connected', 'file_count': 1, 'total_size': 2048,
                           'retention': '30', 'write_token': 'test-token'}
            elif url.endswith('/files') or url.endswith('/references'):
                payload = {'files': [sample]}
            else:
                payload = {'error': 'Not found'}
            route.fulfill(status=200, content_type='application/json', body=json.dumps(payload),
                          headers={'Access-Control-Allow-Origin': self.live_server_url})

        page.route('http://127.0.0.1:63174/**', companion)
        page.goto(self.live_server_url + reverse('web-media-library'))
        alerts = []
        page.on('dialog', lambda dialog: (alerts.append(dialog.message), dialog.dismiss()))
        share = page.locator('.media-library__cloud-button[title="Share online"]')
        expect(share).to_be_visible()
        page.locator('.media-library__file').first.hover()
        page.wait_for_timeout(400)
        share_url = self.live_server_url + reverse('web-media-share', args=[sha, 'begin'])

        with patch('multimedia.web.reading.views.media_handoff.begin_share',
                   return_value=(None, SimpleNamespace(
                       expires_at=datetime(2026, 10, 25, tzinfo=timezone.utc)))) as begin_share:
            with page.expect_response(share_url) as response_info:
                share.click()
            sent = json.loads(response_info.value.request.post_data or '{}')

        self.assertEqual(response_info.value.status, 200)
        self.assertEqual(sent, {'sha256': sha, 'size': 2048, 'family': 'pdf', 'name': 'local-only.pdf'})
        self.assertEqual(alerts, [])
        begin_share.assert_called_once()
        # The identity the server loaded/registered for begin-share (DB persistence
        # itself is the unit case's proof; ORM calls are sync-only inside Playwright).
        media = begin_share.call_args.args[0]
        self.assertEqual((media.pk, media.byte_count, media.family, media.display_filename),
                         (sha, 2048, 'pdf', 'local-only.pdf'))

    def test_share_online_alert_names_the_status_when_the_server_answers_html(self):
        # spec 285 FR-005: a refusal below the view (here stubbed as Django's HTML
        # 404 page) alerts the HTTP status, not a JSON parse error.
        page = self.browser.new_page(viewport={'width': 1440, 'height': 900})
        sample = {'sha256': 'a' * 64, 'name': 'notes.pdf', 'family': 'pdf', 'size': 2048,
                  'uploaded_at': '2026-10-17T12:00:00+00:00', 'unused_since': None, 'delete_at': None}

        def companion(route):
            url = route.request.url
            if url.endswith('/status'):
                payload = {'connection': 'connected', 'file_count': 1, 'total_size': 2048,
                           'retention': '30', 'write_token': 'test-token'}
            elif url.endswith('/files') or url.endswith('/references'):
                payload = {'files': [sample]}
            else:
                payload = {'error': 'Not found'}
            route.fulfill(status=200, content_type='application/json', body=json.dumps(payload),
                          headers={'Access-Control-Allow-Origin': self.live_server_url})

        page.route('http://127.0.0.1:63174/**', companion)
        page.route('**/media-library/cloud/*/begin/', lambda route: route.fulfill(
            status=404, content_type='text/html',
            body='<!DOCTYPE html>\n<html lang="en"><body><h1>Not Found</h1></body></html>'))
        page.goto(self.live_server_url + reverse('web-media-library'))
        alerts = []
        page.on('dialog', lambda dialog: (alerts.append(dialog.message), dialog.dismiss()))
        share = page.locator('.media-library__cloud-button[title="Share online"]')
        expect(share).to_be_visible()
        page.locator('.media-library__file').first.hover()
        page.wait_for_timeout(400)
        share.click()
        for _ in range(50):
            if alerts:
                break
            page.wait_for_timeout(100)
        self.assertEqual(alerts, ['Transfer unavailable (HTTP 404)'])

    def test_service_media_status_dialog_has_ordered_availability(self):
        page = self.page(reverse('web-tatib-service', args=[self.service.pk]))
        expect(page.locator('#serviceMediaButton')).to_be_visible()
        page.locator('#serviceMediaButton').click()
        dialog = page.locator('#serviceMediaDialog')
        expect(dialog).to_be_visible()
        expect(dialog.locator('.service-media__row')).to_have_count(1)
        expect(dialog.locator('.service-media__main strong')).to_have_text('service.pdf')
        expect(dialog.locator('[data-online-state]')).to_have_attribute('aria-label', 'Unavailable online')
        expect(dialog.locator('[data-local-state]')).to_have_attribute('aria-label', 'Local library unavailable')
        page.keyboard.press('Escape')
        expect(dialog).not_to_be_visible()

    def test_sidebar_transfer_session_shows_active_then_finished(self):
        page = self.browser.new_page(viewport={'width': 1440, 'height': 900})
        job = {'id': 1, 'direction': 'upload', 'sha256': 'a' * 64,
               'name': 'service.pdf', 'size': 100, 'bytes_done': 25,
               'status': 'active', 'automatic': 0,
               'started_at': '2026-10-18T09:00:00+00:00', 'ended_at': None}
        state = {'job': job}
        def companion(route):
            url = route.request.url
            if url.endswith('/status'):
                payload = {'connection': 'connected', 'file_count': 0, 'total_size': 0,
                           'retention': '30', 'write_token': 'test-token'}
            elif url.endswith('/transfers'):
                payload = {'transfers': [state['job']], 'retrying': []}
            else:
                payload = {'files': []}
            route.fulfill(status=200, content_type='application/json', body=json.dumps(payload),
                          headers={'Access-Control-Allow-Origin': self.live_server_url})
        page.route('http://127.0.0.1:63174/**', companion)
        page.goto(self.live_server_url + reverse('web-media-library'))
        rail = page.locator('#mediaTransferRail')
        expect(rail).to_be_visible()
        expect(page.locator('#mediaTransferRailDot')).to_have_attribute('data-state', 'active')
        rail.click()
        expect(page.locator('#mediaTransfersList')).to_contain_text('25%')
        page.keyboard.press('Escape')
        expect(page.locator('#mediaTransfersDialog')).not_to_be_visible()
        state['job'] = dict(job, status='completed', bytes_done=100,
                            ended_at='2026-10-18T09:01:00+00:00')
        expect(page.locator('#mediaTransferRailDot')).to_have_attribute('data-state', 'completed')
        rail.click()
        expect(page.locator('#mediaTransfersList')).to_contain_text('Completed')
        page.keyboard.press('Escape')
        expect(rail).not_to_be_visible()

    def transfer_job(self, job_id, name, status='completed', ended_at='2026-10-28T09:00:00+00:00'):
        return {'id': job_id, 'direction': 'upload', 'sha256': f'{job_id:064d}',
                'name': name, 'size': 1000, 'bytes_done': 1000, 'status': status,
                'automatic': 0, 'started_at': '2026-10-28T08:59:00+00:00',
                'ended_at': ended_at if status == 'completed' else None}

    def finished_jobs(self, jobs, finished):
        """The same jobs, with the ones that were active now completed just now."""
        return [dict(job, status='completed', bytes_done=job['size'],
                     ended_at=finished if job['status'] == 'active' else job['ended_at'])
                for job in jobs]

    def transfer_list_page(self, jobs):
        page = self.browser.new_page(viewport={'width': 1440, 'height': 900})
        state = {'jobs': list(jobs)}

        def companion(route):
            url = route.request.url
            if url.endswith('/status'):
                payload = {'connection': 'connected', 'file_count': 0, 'total_size': 0,
                           'retention': '30', 'write_token': 'test-token'}
            elif url.endswith('/transfers'):
                payload = {'transfers': state['jobs'], 'retrying': []}
            elif url.endswith('/files') or url.endswith('/references'):
                payload = {'files': []}
            else:
                payload = {'error': 'Not found'}
            route.fulfill(status=200, content_type='application/json', body=json.dumps(payload),
                          headers={'Access-Control-Allow-Origin': self.live_server_url})

        page.route('http://127.0.0.1:63174/**', companion)
        page._transfer_state = state
        page.goto(self.live_server_url + reverse('web-media-library'))
        return page

    SEAM_PROBE = """() => {
      const list = document.querySelector('#mediaTransfersList');
      const rows = [...list.querySelectorAll('.media-transfers__row')];
      const divider = list.querySelector('.media-transfers__divider');
      if (!divider) return { dividers: 0, rows: rows.length };
      const before = divider.previousElementSibling;
      const border = parseFloat(getComputedStyle(before).borderBottomWidth);
      const dividerBox = divider.getBoundingClientRect();
      const beforeBox = before.getBoundingClientRect();
      let near = parseFloat(getComputedStyle(divider).borderTopWidth) > 0 ? 1 : 0;
      rows.forEach(row => {
        const width = parseFloat(getComputedStyle(row).borderBottomWidth);
        const gap = dividerBox.top - row.getBoundingClientRect().bottom;
        if (width > 0 && gap >= -1 && gap <= 20) near += 1;
      });
      return {
        dividers: list.querySelectorAll('.media-transfers__divider').length,
        rows: rows.length,
        border,
        dividerBorder: parseFloat(getComputedStyle(divider).borderTopWidth),
        near,
        above: Math.round((dividerBox.top - (beforeBox.bottom - border)) * 10) / 10,
        below: Math.round((rows[rows.indexOf(before) + 1].getBoundingClientRect().top - dividerBox.bottom) * 10) / 10,
      };
    }"""

    def test_the_session_seam_draws_one_line(self):
        jobs = [self.transfer_job(1, 'images (1).jpeg', status='active'),
                self.transfer_job(2, 'elephant.webp', status='active')]
        jobs += [self.transfer_job(index, f'service-{index}.pdf') for index in range(3, 10)]
        page = self.transfer_list_page(jobs)
        rail = page.locator('#mediaTransferRail')
        expect(rail).to_be_visible()
        rail.click()
        expect(page.locator('#mediaTransfersList')).to_contain_text('100%')

        page._transfer_state['jobs'] = self.finished_jobs(jobs, datetime.now(timezone.utc).isoformat())
        expect(page.locator('#mediaTransfersList')).to_contain_text('Completed')
        expect(page.locator('#mediaTransfersList .media-transfers__row')).to_have_count(9)

        seam = page.evaluate(self.SEAM_PROBE)
        self.assertEqual(seam['dividers'], 1)
        self.assertEqual(seam['rows'], 9)
        self.assertEqual(seam['border'], 0, 'the row above the seam keeps its own border')
        self.assertEqual(seam['dividerBorder'], 2)
        self.assertEqual(seam['near'], 1, 'two boundaries are drawn at the seam')

        page.keyboard.press('Escape')
        page.locator('#mediaTransfersButton').click()
        expect(page.locator('#mediaTransfersDialog')).to_be_visible()
        self.assertEqual(page.locator('#mediaTransfersList .media-transfers__divider').count(), 0,
                         'a dialog opened from the media library draws no session seam')
        page.keyboard.press('Escape')

    def test_the_seam_keeps_equal_space_either_side(self):
        jobs = [self.transfer_job(1, 'images (1).jpeg', status='active')]
        jobs += [self.transfer_job(index, f'service-{index}.pdf') for index in range(2, 10)]
        page = self.transfer_list_page(jobs)
        page.locator('#mediaTransferRail').click()
        page._transfer_state['jobs'] = self.finished_jobs(jobs, datetime.now(timezone.utc).isoformat())
        expect(page.locator('#mediaTransfersList .media-transfers__divider')).to_have_count(1)

        seam = page.evaluate(self.SEAM_PROBE)
        self.assertEqual(seam['above'], 9, 'the seam sits 9px under the row above')
        self.assertEqual(seam['below'], 9, 'and 9px above the row below')
        page.close()

    def test_a_long_transfer_list_scrolls_inside_the_dialog(self):
        jobs = [self.transfer_job(index, f'worship-{index}.pdf') for index in range(1, 16)]
        page = self.transfer_list_page(jobs)
        page.locator('#mediaTransfersButton').click()
        dialog = page.locator('#mediaTransfersDialog')
        expect(dialog).to_be_visible()
        expect(page.locator('#mediaTransfersList .media-transfers__row')).to_have_count(15)
        page.wait_for_timeout(400)   # the dialog scales in over 190ms; measure it at rest

        measured = page.evaluate("""() => {
          const dialog = document.querySelector('#mediaTransfersDialog');
          const list = document.querySelector('#mediaTransfersList');
          const style = getComputedStyle(dialog);
          const box = dialog.getBoundingClientRect();
          const listBox = list.getBoundingClientRect();
          const title = dialog.querySelector('h2').getBoundingClientRect().top;
          const border = parseFloat(style.borderBottomWidth);
          /* Spec 152: the list's box reaches the dialog's inner border, and the 22px the last row keeps
             above the border at the end of the scroll is the list's own bottom padding. */
          const innerBottom = box.bottom - border;
          list.scrollTop = list.scrollHeight;
          const rows = [...list.querySelectorAll('.media-transfers__row')];
          const last = rows[rows.length - 1].getBoundingClientRect();
          const result = {
            scrolls: list.scrollHeight > list.clientHeight + 1,
            dialogScrolls: dialog.scrollHeight > dialog.clientHeight + 1,
            past: Math.round((listBox.bottom - innerBottom) * 10) / 10,
            endGap: Math.round((innerBottom - last.bottom) * 10) / 10,
            inside: last.bottom <= innerBottom + 0.5,
            titleHeld: dialog.querySelector('h2').getBoundingClientRect().top === title,
            scrolled: list.scrollTop,
          };
          list.scrollTop = 0;
          return result;
        }""")
        self.assertTrue(measured['scrolls'], 'the list itself scrolls')
        self.assertFalse(measured['dialogScrolls'], 'the dialog does not scroll its title away')
        self.assertLessEqual(measured['past'], 0.5, 'the list paints past the dialog border')
        self.assertTrue(measured['inside'], 'a row paints outside the dialog')
        self.assertAlmostEqual(measured['endGap'], 22, delta=0.5,
                               msg='the last row ends 22px above the dialog border')
        self.assertTrue(measured['titleHeld'], 'the title moved while the list scrolled')
        self.assertGreater(measured['scrolled'], 0)
        page.close()

    def test_a_short_transfer_list_keeps_its_natural_height(self):
        jobs = [self.transfer_job(index, f'notes-{index}.pdf') for index in range(1, 3)]
        page = self.transfer_list_page(jobs)
        page.locator('#mediaTransfersButton').click()
        expect(page.locator('#mediaTransfersList .media-transfers__row')).to_have_count(2)

        measured = page.evaluate("""() => {
          const dialog = document.querySelector('#mediaTransfersDialog');
          const list = document.querySelector('#mediaTransfersList');
          const rows = [...list.querySelectorAll('.media-transfers__row')];
          return {
            dividers: list.querySelectorAll('.media-transfers__divider').length,
            clientHeight: list.clientHeight,
            scrollHeight: list.scrollHeight,
            height: Math.round(dialog.getBoundingClientRect().height),
            borders: rows.map(row => getComputedStyle(row).borderBottomWidth),
            heights: rows.map(row => Math.round(row.getBoundingClientRect().height)),
          };
        }""")
        self.assertEqual(measured['dividers'], 0, 'two completed transfers carry no seam')
        self.assertEqual(measured['clientHeight'], measured['scrollHeight'], 'a two-row list scrolls')
        self.assertLess(measured['height'], 700, 'the dialog took its max height for two rows')
        self.assertEqual(measured['borders'], ['1px', '0px'],
                         'spec 266 P5: a separator sits only between rows, so the last row carries no trailing rule')
        self.assertEqual(measured['heights'][0] - 1, measured['heights'][1],
                         'the two rows differ only by the dropped trailing rule')
        page.close()

    # Spec 152 — the bar meets the dialog's right and bottom edges; nothing else moves.

    def test_the_transfer_list_reaches_the_dialog_edges(self):
        jobs = [self.transfer_job(index, f'worship-{index}.pdf') for index in range(1, 16)]
        page = self.transfer_list_page(jobs)
        page.locator('#mediaTransfersButton').click()
        expect(page.locator('#mediaTransfersList .media-transfers__row')).to_have_count(15)
        page.wait_for_timeout(400)   # the dialog scales in over 190ms; measure it at rest

        measured = page.evaluate("""() => {
          const dialog = document.querySelector('#mediaTransfersDialog');
          const list = document.querySelector('#mediaTransfersList');
          const style = getComputedStyle(dialog);
          const d = dialog.getBoundingClientRect(), l = list.getBoundingClientRect();
          const round = v => Math.round(v * 10) / 10;
          return {
            right: round(d.right - l.right - parseFloat(style.borderRightWidth)),
            bottom: round(d.bottom - l.bottom - parseFloat(style.borderBottomWidth)),
            left: round(l.left - d.left - parseFloat(style.borderLeftWidth)),
            overflow: style.overflow,
            scrolls: list.scrollHeight > list.clientHeight + 1,
          };
        }""")
        self.assertAlmostEqual(measured['right'], 0, delta=0.6,
                               msg='the bar does not reach the dialog\'s right border')
        self.assertAlmostEqual(measured['bottom'], 0, delta=0.6,
                               msg='the bar\'s lane stops short of the dialog\'s bottom border')
        self.assertAlmostEqual(measured['left'], 0, delta=0.6,
                               msg='the list no longer spans the dialog\'s inner width')
        self.assertEqual(measured['overflow'], 'clip', 'the dialog does not clip to its rounded border')
        self.assertTrue(measured['scrolls'], 'the list is no longer the scroll container')
        page.close()

    def test_the_transfer_content_keeps_its_insets(self):
        jobs = [self.transfer_job(index, f'worship-{index}.pdf') for index in range(1, 16)]
        page = self.transfer_list_page(jobs)
        page.locator('#mediaTransfersButton').click()
        expect(page.locator('#mediaTransfersList .media-transfers__row')).to_have_count(15)
        page.wait_for_timeout(400)

        measured = page.evaluate("""() => {
          const dialog = document.querySelector('#mediaTransfersDialog');
          const list = document.querySelector('#mediaTransfersList');
          const row = list.querySelector('.media-transfers__row');
          const d = dialog.getBoundingClientRect(), r = row.getBoundingClientRect();
          const bar = list.offsetWidth - list.clientWidth;
          return {left: Math.round((r.left - d.left) * 10) / 10,
                  right: Math.round((d.right - r.right) * 10) / 10, bar,
                  separator: getComputedStyle(row).borderBottomWidth};
        }""")
        self.assertAlmostEqual(measured['left'], 22, delta=0.6, msg='the row text moved off its 22px inset (spec 266 P4: the dialog carries no ring, so the inset is the padding alone)')
        # Spec 270: right padding is today's 22px + 2px and the lane is 3px (was 5px), so the
        # row's inset from the dialog edge is today's overflowing 27px, lane included.
        self.assertEqual(measured['bar'], 3, 'the lane is not the flat 3px one (spec 270)')
        self.assertAlmostEqual(measured['right'], 27, delta=0.6,
                               msg='the row content does not keep clear of the bar')
        self.assertEqual(measured['separator'], '1px', 'the row separator is not the same line')
        page.close()

    def test_a_short_transfer_list_reserves_its_lane_inside_its_padding(self):
        # Spec 270: the stable gutter always reserves the flat 4px lane, taken from the
        # list's 22px right padding — so the lane is "reserved" in the gutter measure
        # while every row keeps its spec-152 inset, short list or long.
        jobs = [self.transfer_job(index, f'notes-{index}.pdf') for index in range(1, 3)]
        page = self.transfer_list_page(jobs)
        page.locator('#mediaTransfersButton').click()
        expect(page.locator('#mediaTransfersList .media-transfers__row')).to_have_count(2)
        page.wait_for_timeout(400)

        measured = page.evaluate("""() => {
          const dialog = document.querySelector('#mediaTransfersDialog');
          const list = document.querySelector('#mediaTransfersList');
          const row = list.querySelector('.media-transfers__row');
          const d = dialog.getBoundingClientRect(), r = row.getBoundingClientRect();
          return {bar: list.offsetWidth - list.clientWidth,
                  right: Math.round((d.right - r.right) * 10) / 10,
                  height: Math.round(d.getBoundingClientRect ? d.height : 0)};
        }""")
        self.assertEqual(measured['bar'], 3, 'a short list does not reserve its 3px lane (spec 270)')
        self.assertAlmostEqual(measured['right'], 27, delta=0.6,
                               msg='a short list moved its rows inward (spec 270: 24px padding + 3px lane)')
        page.close()

    def test_the_dialog_frame_and_scroll_end_do_not_move(self):
        jobs = [self.transfer_job(index, f'worship-{index}.pdf') for index in range(1, 16)]
        page = self.transfer_list_page(jobs)
        page.locator('#mediaTransfersButton').click()
        expect(page.locator('#mediaTransfersList .media-transfers__row')).to_have_count(15)
        page.wait_for_timeout(400)

        measured = page.evaluate("""() => {
          const dialog = document.querySelector('#mediaTransfersDialog');
          const list = document.querySelector('#mediaTransfersList');
          const title = dialog.querySelector('h2');
          const group = list.querySelector('.media-transfers__group');
          const d = dialog.getBoundingClientRect(), t = title.getBoundingClientRect();
          const l = list.getBoundingClientRect();
          list.scrollTop = list.scrollHeight;
          const rows = [...list.querySelectorAll('.media-transfers__row')];
          const last = rows[rows.length - 1].getBoundingClientRect();
          const result = {
            titleLeft: Math.round((t.left - d.left) * 10) / 10,
            titleToList: Math.round((l.top - t.bottom) * 10) / 10,
            groupLeft: group ? Math.round((group.getBoundingClientRect().left - d.left) * 10) / 10 : null,
            endGap: Math.round((d.bottom - last.bottom) * 10) / 10,
            scrolled: list.scrollTop,
          };
          list.scrollTop = 0;
          return result;
        }""")
        self.assertAlmostEqual(measured['titleLeft'], 22, delta=0.6, msg='the title moved')
        self.assertAlmostEqual(measured['titleToList'], 14, delta=0.6, msg='the list moved off the title')
        self.assertAlmostEqual(measured['groupLeft'], 22, delta=0.6, msg='the age heading moved')
        self.assertGreater(measured['scrolled'], 0, 'the list did not scroll')
        self.assertAlmostEqual(measured['endGap'], 22, delta=1,
                               msg='the last row no longer keeps the dialog\'s 22px padding above its edge')
        page.close()

    def test_connection_icon_tracks_status_refresh(self):
        page = self.connection_drops_after_settings_save_page(reverse('web-media-library'))
        page.locator('#mediaSettingsButton').click()
        page.locator('#mediaSaveSettings').click()
        expect(page.locator('#mediaSettingsDialog')).not_to_be_visible()
        page.locator('#mediaStatusButton').click()
        expect(page.locator('#mediaConnection')).to_have_text('Unavailable')
        expect(page.locator('#mediaConnection')).to_have_attribute('data-state', 'unavailable')
        expect(page.locator('#mediaConnection .media-library__connection-icon--unavailable')).to_be_visible()
        expect(page.locator('#mediaConnection .media-library__connection-icon--connected')).not_to_be_visible()
        page._media_status_state['drop_after_settings'] = False
        page.reload()
        page.locator('#mediaStatusButton').click()
        expect(page.locator('#mediaConnection')).to_have_text('Connected')
        expect(page.locator('#mediaConnection')).to_have_attribute('data-state', 'connected')
        expect(page.locator('#mediaConnection .media-library__connection-icon--connected')).to_be_visible()
        expect(page.locator('#mediaConnection .media-library__connection-icon--unavailable')).not_to_be_visible()

    def test_library_filter_sort_and_dialogs(self):
        page = self.connected_page(reverse('web-media-library'))
        # Target the real rendered row (server skeleton rows are data-skeleton placeholders).
        expect(page.locator('.media-library__file:not([data-skeleton]) .media-library__filename')).to_have_text('notes.pdf')
        self.assertEqual(page.locator('#railMediaLibrary svg path').count(), 3)
        expect(page.locator('#mediaSortButton svg')).to_be_visible()
        page.locator('[data-media-type="image"]').click()
        expect(page.locator('#mediaResultCount')).to_have_text('0 of 1 files shown')
        page.locator('[data-media-type="pdf"]').click()
        expect(page.locator('#mediaResultCount')).to_have_text('1 of 1 files shown')
        page.locator('#mediaSortButton').click()
        page.locator('[data-media-sort="size-asc"]').click()
        expect(page.locator('#mediaSortButton')).to_have_text('File size · smallest')
        expect(page.locator('#mediaSortButton svg')).to_be_visible()
        expect(page.locator('#mediaSortButton')).to_have_attribute('aria-label', 'Sort files: File size · smallest')
        page.locator('#mediaSettingsButton').click()
        expect(page.locator('#mediaSettingsDialog')).to_be_visible()
        page.locator('#mediaSettingsDialog [data-media-close]').click()
        expect(page.locator('#mediaSettingsDialog')).not_to_be_visible()
        page.locator('.media-library__file').first.hover()
        page.wait_for_timeout(400)
        page.locator('.media-library__remove').click()
        expect(page.locator('#mediaRemoveDialog')).to_be_visible()
        page.locator('#mediaRemoveDialog [data-media-close]').click()
        expect(page.locator('#mediaRemoveDialog')).not_to_be_visible()

    def test_selected_library_file_creates_media_entry(self):
        page = self.connected_page(reverse('web-tatib-service', args=[self.service.pk]))
        page.locator('[data-entry-open="media"]').first.dispatch_event('click')
        page.locator('[data-media-tab-button="library"]').click()
        page.locator('[data-media-hash="' + 'a' * 64 + '"]').click()
        page.locator('form[data-media-create] .editor__save').click()
        expect(page.locator('.tatib__item--media')).to_be_visible()
        expect(page.locator('.tatib__item--media')).to_have_attribute('data-media-hash', 'a' * 64)
        expect(page.locator('.tatib__item--media')).to_contain_text('notes.pdf')

    def test_duplicate_upload_uses_library_filename(self):
        page = self.connected_page(reverse('web-tatib-service', args=[self.service.pk]))
        page.locator('[data-entry-open="media"]').first.dispatch_event('click')
        page.locator('[data-media-file]').set_input_files({
            'name': 'renamed.png', 'mimeType': 'application/pdf',
            'buffer': b'%PDF-1.7\n1 0 obj\n<<>>\nendobj\n%%EOF\n',
        })
        expect(page.locator('[data-media-existing]')).to_be_visible()
        expect(page.locator('[data-media-library-name]')).to_have_text('Library filename: notes.pdf')
        page.locator('form[data-media-create] .editor__save').click()
        expect(page.locator('.tatib__item--media')).to_contain_text('notes.pdf')

    def sample_companion(self, page, files):
        """A connected companion whose reported size is the bytes the browser actually sent."""
        header = {'Access-Control-Allow-Origin': self.live_server_url}
        def companion(route):
            url = route.request.url
            body = route.request.post_data_buffer or b''
            if url.endswith('/status'):
                payload = {'connection': 'connected', 'file_count': len(files),
                           'total_size': sum(f['size'] for f in files),
                           'retention': '30', 'write_token': 'test-token'}
            elif url.endswith('/inspect'):
                uploaded = {'sha256': 'c' * 64, 'name': 'images (1).jpeg', 'family': 'image',
                            'size': len(body), 'reused': False}
                payload = dict(uploaded, uploaded_at='2026-10-28T12:00:00+00:00',
                               unused_since=None, delete_at=None)
            else:
                payload = {'files': files}
            route.fulfill(status=200, content_type='application/json', body=json.dumps(payload),
                          headers=header)
        page.route('http://127.0.0.1:63174/**', companion)
        return page

    def choose_bytes(self, page, count):
        page.locator('[data-media-file]').set_input_files({
            'name': 'images (1).jpeg', 'mimeType': 'image/jpeg', 'buffer': b'\xff' * count})

    def test_media_size_reads_in_the_smallest_unit_that_shows_a_number(self):
        page = self.sample_companion(
            self.browser.new_page(viewport={'width': 1440, 'height': 900}),
            [{'sha256': 'c' * 64, 'name': 'images (1).jpeg', 'family': 'image', 'size': 12345,
              'uploaded_at': '2026-10-28T12:00:00+00:00', 'unused_since': None, 'delete_at': None}])
        page.goto(self.live_server_url + reverse('web-tatib-service', args=[self.service.pk]))
        page.locator('[data-entry-open="media"]').first.dispatch_event('click')
        meta = page.locator('[data-media-selected-meta]')
        self.choose_bytes(page, 12345)
        expect(meta).to_have_text('Image · 12.3 KB')
        self.choose_bytes(page, 512)
        expect(meta).to_have_text('Image · 512 B')
        self.choose_bytes(page, 1000000)
        expect(meta).to_have_text('Image · 1 MB')
        self.choose_bytes(page, 999999)
        expect(meta).to_have_text('Image · 1 MB')
        # The cap and the gigabyte boundary cannot be uploaded as a body; the shipped function is asked
        # directly, so the whole unit chain is still asserted rather than assumed.
        self.assertEqual(page.evaluate('window.gkpsFormatSize(200000000)'), '200 MB')
        self.assertEqual(page.evaluate('window.gkpsFormatSize(1000000000)'), '1 GB')
        self.assertEqual(page.evaluate('window.gkpsFormatSize(0)'), '0 B')
        page.locator('[data-media-tab-button="library"]').click()
        expect(page.locator('[data-media-hash] small').first).to_have_text('Image · 12.3 KB')

    def test_media_library_row_and_total_use_the_chosen_label(self):
        files = [
            {'sha256': 'a' * 64, 'name': 'images (1).jpeg', 'family': 'image', 'size': 12345,
             'uploaded_at': '2026-10-28T12:00:00+00:00', 'unused_since': None, 'delete_at': None},
            {'sha256': 'b' * 64, 'name': 'edge.jpeg', 'family': 'image', 'size': 999999,
             'uploaded_at': '2026-10-27T12:00:00+00:00', 'unused_since': None, 'delete_at': None},
        ]
        page = self.sample_companion(
            self.browser.new_page(viewport={'width': 1440, 'height': 900}), files)
        page.goto(self.live_server_url + reverse('web-media-library'))
        rows = page.locator('.media-library__meta')
        expect(rows.nth(0)).to_have_text('Image · 28 Oktober 2026 · 12.3 KB')
        expect(rows.nth(1)).to_have_text('Image · 27 Oktober 2026 · 1 MB')
        page.locator('#mediaStatusButton').click()
        expect(page.locator('#mediaTotalSize')).to_have_text('1 MB')

    def test_service_entry_distinguishes_disconnected_and_missing(self):
        page = self.page(reverse('web-tatib-service', args=[self.service.pk]))
        row = page.locator('.tatib__item--media')
        expect(row).to_contain_text('Local library unavailable')
        self.assertEqual(row.locator('.read__sec').evaluate('el => getComputedStyle(el).marginTop'), '0px')
        self.assertFalse('is-missing' in row.get_attribute('class'))
        page.route('http://127.0.0.1:63174/**', lambda route: route.fulfill(
            status=200, content_type='application/json', body='{"files":[]}',
            headers={'Access-Control-Allow-Origin': self.live_server_url}))
        page.reload()
        page.wait_for_function("document.querySelector('.tatib__item--media').classList.contains('is-missing')")
        expect(row).not_to_contain_text('Local library unavailable')

    def test_titled_media_entry_heading_aligns_with_file_icon(self):
        page = self.page(reverse('web-tatib-service', args=[self.service.pk]))
        row = page.locator('.tatib__item--media')
        expect(row.locator('.read__sec')).to_have_text('Tingting')
        self.assertEqual(row.locator('.read__sec').evaluate('el => getComputedStyle(el).marginTop'), '0px')
        self.assertEqual(row.locator('.read__sub').evaluate('el => getComputedStyle(el).marginTop'), '0px')

    def test_the_toolbar_reads_as_one_family(self):
        """The icon squares sit beside the Sort button in one header. They used to paint
        --canvas on a --canvas host -- a fill that showed nothing while the Sort button was
        an outline -- and both wore the browser Arial at 400. One header, one family now.
        """
        page = self.browser.new_page(viewport={'width': 1440, 'height': 900})
        page.goto(self.live_server_url + '/media-library/')
        page.wait_for_timeout(900)
        faces = page.evaluate("""() => {
          const one = (sel) => { const el = document.querySelector(sel); if (!el) return null;
            const c = getComputedStyle(el);
            return {bg: c.backgroundColor, color: c.color, weight: c.fontWeight,
                    font: c.fontFamily.split(',')[0].replace(/"/g, '')}; };
          return {icon: one('.media-library__icon-btn'),
                  sort: one('.media-library__sort > button'),
                  chip: one('.media-library__chips button')};
        }""")
        page.close()
        for name in ('icon', 'sort', 'chip'):
            self.assertIsNotNone(faces[name], f'no {name} button on the toolbar')
            self.assertEqual(faces[name]['bg'], 'rgba(0, 0, 0, 0)',
                             f'{name} is not an outline: {faces[name]}')
            self.assertEqual(faces[name]['weight'], '600',
                             f'{name} is off the family weight: {faces[name]}')
            self.assertNotIn('Arial', faces[name]['font'],
                             f'{name} still wears the browser face: {faces[name]}')

        # the pills keep their own shape: a 999px radius is what says "toggle", not "action"
        page_radius = self.browser.new_page(viewport={'width': 1440, 'height': 900})
        page_radius.goto(self.live_server_url + '/media-library/')
        page_radius.wait_for_timeout(900)
        pill = page_radius.evaluate("""() => {
          const b = document.querySelector('.media-library__chips button');
          const c = getComputedStyle(b); const r = b.getBoundingClientRect();
          return {radius: c.borderTopLeftRadius, h: Math.round(r.height)};
        }""")
        page_radius.close()
        self.assertEqual(pill['radius'], '999px', f'the pill lost its shape: {pill}')
        self.assertEqual(pill['h'], 30, f'the pill grew past its shipped height: {pill}')

    def test_media_entry_has_roomy_spacing_and_wraps_on_narrow_screen(self):
        desktop_page = self.page(reverse('web-tatib-service', args=[self.service.pk]))
        desktop_row = desktop_page.locator('.tatib__item--media')
        desktop_icon = desktop_row.locator('.entry__media-icon')
        self.assertEqual(desktop_row.evaluate('el => getComputedStyle(el).minHeight'), '80px')
        self.assertEqual(desktop_row.evaluate('el => getComputedStyle(el).paddingTop'), '16px')
        self.assertEqual(desktop_row.evaluate('el => getComputedStyle(el).paddingBottom'), '16px')
        self.assertEqual(desktop_row.evaluate('el => getComputedStyle(el).paddingLeft'), '64px')
        # spec 140: the right padding is the controls' reserved column, not the
        # spec 117 resting inset
        desktop_acts = desktop_row.locator('.entry__acts').bounding_box()['width']
        self.assertGreaterEqual(
            desktop_row.evaluate('el => parseFloat(getComputedStyle(el).paddingRight)'),
            desktop_acts + 4)
        desktop_box, desktop_icon_box = desktop_row.bounding_box(), desktop_icon.bounding_box()
        self.assertAlmostEqual(desktop_box['y'] + desktop_box['height'] / 2,
                               desktop_icon_box['y'] + desktop_icon_box['height'] / 2, delta=1)

        page = self.browser.new_page(viewport={'width': 390, 'height': 800})
        page.route('http://127.0.0.1:63174/**', lambda route: route.abort())
        page.goto(self.live_server_url + reverse('web-tatib-service', args=[self.service.pk]))
        row = page.locator('.tatib__item--media')
        icon = row.locator('.entry__media-icon')
        self.assertEqual(row.evaluate('el => getComputedStyle(el).minHeight'), '80px')
        self.assertEqual(row.evaluate('el => getComputedStyle(el).paddingTop'), '16px')
        self.assertEqual(row.evaluate('el => getComputedStyle(el).paddingBottom'), '16px')
        self.assertEqual(row.evaluate('el => getComputedStyle(el).paddingLeft'), '60px')
        # Spec 296 (US5): on phone (<=720px) entry acts are hidden (no floating
        # controls cluster); the row uses its own 12px right padding instead of
        # reserving the controls column (see components.css @media max-width 720px).
        expect(row.locator('.entry__acts')).to_be_hidden()
        self.assertEqual(
            row.evaluate('el => parseFloat(getComputedStyle(el).paddingRight)'), 12)
        heading = row.locator('.read__sec')
        expect(heading).to_contain_text('Invoice-AATTCSTN-0002-with-a-long-filename-for-narrow-screens.pdf')
        self.assertGreater(heading.bounding_box()['height'], 24)
        row_box, icon_box = row.bounding_box(), icon.bounding_box()
        self.assertAlmostEqual(row_box['y'] + row_box['height'] / 2,
                               icon_box['y'] + icon_box['height'] / 2, delta=1)
        text_row = page.locator('.tatib__item--acts:not(.tatib__item--media)')
        break_row = page.locator('.tatib__eos')
        self.assertEqual(text_row.evaluate('el => getComputedStyle(el).minHeight'), '56px')
        self.assertEqual(text_row.evaluate('el => getComputedStyle(el).paddingTop'), '8px')
        self.assertEqual(break_row.evaluate('el => getComputedStyle(el).minHeight'), '56px')
        self.assertEqual(break_row.evaluate('el => getComputedStyle(el).paddingTop'), '8px')
        # Spec 296 (US5): on phone (<=720px) an explicit 48px ＋ seam row sits
        # between entries (plus 2px margins = 52px), replacing the hover seam.
        self.assertAlmostEqual(text_row.bounding_box()['y'] - row_box['y'] - row_box['height'],
                               52, delta=2)
        self.assertLessEqual(page.evaluate('document.documentElement.scrollWidth'),
                             page.evaluate('document.documentElement.clientWidth'))
        self.assertGreater(row.bounding_box()['height'], 80)

    def test_create_dialog_fits_small_screen_and_reduced_motion(self):
        page = self.page(reverse('web-tatib-service', args=[self.service.pk]))
        page.set_viewport_size({'width': 390, 'height': 700})
        page.emulate_media(reduced_motion='reduce')
        page.locator('[data-entry-open="media"]').first.dispatch_event('click')
        dialog = page.locator('#editorModal')
        box = dialog.bounding_box()
        self.assertGreaterEqual(box['x'], 0)
        self.assertLessEqual(box['x'] + box['width'], 390)
        self.assertGreaterEqual(page.locator('[data-media-drop]').bounding_box()['height'], 220)
        self.assertEqual(dialog.evaluate('el => getComputedStyle(el).animationName'), 'none')

    def _replacement_page(self, files, inspect_payload=None, abort_inspect=False):
        """A service page whose companion answers with the given library files.

        The page intercepts the companion's JSON API, so the test controls what the
        picker sees and what /inspect and /import return without a real library.
        """
        page = self.browser.new_page(viewport={'width': 1440, 'height': 900})

        def companion(route):
            url = route.request.url
            if url.endswith('/status'):
                payload = {'connection': 'connected', 'file_count': len(files),
                           'total_size': sum(item['size'] for item in files),
                           'retention': '30', 'write_token': 'test-token'}
            elif url.endswith('/files') or url.endswith('/references'):
                payload = {'files': files}
            elif url.endswith('/inspect') or url.endswith('/import'):
                if abort_inspect:
                    route.abort()
                    return
                payload = inspect_payload or files[0]
            else:
                payload = {'error': 'Not found'}
            route.fulfill(status=200, content_type='application/json',
                          body=json.dumps(payload),
                          headers={'Access-Control-Allow-Origin': self.live_server_url})

        page.route('http://127.0.0.1:63174/**', companion)
        page.goto(self.live_server_url + reverse('web-tatib-service', args=[self.service.pk]))
        return page

    def _library_file(self, sha, name, size=2048, when='2026-10-17T12:00:00+00:00'):
        return {'sha256': sha, 'name': name, 'family': 'pdf', 'size': size,
                'uploaded_at': when, 'unused_since': None, 'delete_at': None}

    def test_edit_media_replaces_the_file_from_the_library_and_keeps_the_old(self):
        current = self._library_file('b' * 64, 'service.pdf')
        replacement = self._library_file('a' * 64, 'notes.pdf', when='2026-10-18T12:00:00+00:00')
        page = self._replacement_page([current, replacement])
        page.locator('[data-entry-edit]').first.dispatch_event('click')
        form = page.locator('form[data-entry-form="media"]')
        expect(form).to_be_visible()
        expect(form.locator('[data-media-edit-availability]')).to_have_text(
            'Available on this computer')
        page.locator('[data-media-tab-button="library"]').click()
        page.locator(f'[data-media-hash="{replacement["sha256"]}"]').click()
        expect(form.locator('.editor__save')).to_be_enabled()
        form.locator('.editor__save').click()
        page.wait_for_function("() => !document.querySelector('#editorModal').open")

        expect(page.locator('.tatib__item--media').first).to_contain_text(replacement['name'])

    def test_edit_media_replaces_the_file_by_upload_and_keeps_the_old(self):
        current = self._library_file('b' * 64, 'service.pdf')
        uploaded = self._library_file('c' * 64, 'uploaded.pdf', when='2026-10-19T12:00:00+00:00')
        page = self._replacement_page([current, uploaded], inspect_payload=uploaded)
        page.locator('[data-entry-edit]').first.dispatch_event('click')
        form = page.locator('form[data-entry-form="media"]')
        expect(form).to_be_visible()
        form.locator('input[data-media-file]').set_input_files(self.local_media_file('uploaded.pdf'))
        expect(form.locator('[data-media-selected-name]')).to_have_text('uploaded.pdf')
        expect(form.locator('.editor__save')).to_be_enabled()
        form.locator('.editor__save').click()
        page.wait_for_function("() => !document.querySelector('#editorModal').open")

        expect(page.locator('.tatib__item--media').first).to_contain_text(uploaded['name'])

    def test_edit_media_replaces_a_missing_current_file(self):
        replacement = self._library_file('a' * 64, 'notes.pdf', when='2026-10-18T12:00:00+00:00')
        page = self._replacement_page([replacement], inspect_payload=replacement)
        page.locator('[data-entry-edit]').first.dispatch_event('click')
        form = page.locator('form[data-entry-form="media"]')
        expect(form).to_be_visible()
        expect(form.locator('[data-media-edit-availability]')).to_have_text(
            'File missing on this computer')
        expect(form.locator('.editor__save')).to_be_disabled()
        page.locator('[data-media-tab-button="library"]').click()
        page.locator(f'[data-media-hash="{replacement["sha256"]}"]').click()
        expect(form.locator('.editor__save')).to_be_enabled()
        form.locator('.editor__save').click()
        page.wait_for_function("() => !document.querySelector('#editorModal').open")

        expect(page.locator('.tatib__item--media').first).to_contain_text(replacement['name'])

    def test_edit_media_failed_replacement_leaves_the_entry_unchanged(self):
        current = self._library_file('b' * 64, 'service.pdf')
        page = self._replacement_page([current], abort_inspect=True)
        page.locator('[data-entry-edit]').first.dispatch_event('click')
        form = page.locator('form[data-entry-form="media"]')
        expect(form).to_be_visible()
        form.locator('input[data-media-file]').set_input_files(self.local_media_file('broken.pdf'))
        page.wait_for_selector('#mediaErrorDialog[open]')
        expect(page.locator('#mediaErrorDialog')).to_be_visible()
        expect(page.locator('.tatib__item--media').first).to_contain_text(current['name'])
        self.assertTrue(page.locator('#editorModal').evaluate('modal => modal.open'))

    def test_every_transfer_row_shares_one_icon_column(self):
        page = self.transfers_page()
        marks = page.evaluate("""() => [...document.querySelectorAll(
            '#mediaTransfersList .media-transfers__mark')]
            .map(mark => Math.round(mark.getBoundingClientRect().width * 100) / 100)""")
        self.assertEqual(set(marks), {32.0}, 'the mark column is not one 32px column')
        edges = page.evaluate("""() => {
            const rows = [...document.querySelectorAll('#mediaTransfersList .media-transfers__row')];
            const lefts = selector => rows.map(row => row.querySelector(selector).getBoundingClientRect().left);
            return {glyph: lefts('.media-transfers__mark svg'),
                    name: lefts('.media-transfers__main strong'),
                    label: lefts('.media-transfers__main span')};
        }""")
        for key, values in edges.items():
            spread = max(values) - min(values)
            self.assertLessEqual(
                spread, 0.5,
                f'{key} left edges differ by {spread:.1f}px: {sorted(round(v, 1) for v in values)}')

    def test_a_long_transfer_name_still_ellipsizes_at_the_pinned_column(self):
        page = self.transfers_page()
        rows = page.evaluate("""() => [...document.querySelectorAll('#mediaTransfersList .media-transfers__row')]
            .map(row => {
                const name = row.querySelector('strong');
                return {name: name.textContent, scroll: name.scrollWidth, client: name.clientWidth,
                        height: row.getBoundingClientRect().height};
            })""")
        long_rows = [row for row in rows if row['scroll'] > row['client']]
        self.assertEqual(len(long_rows), 2, 'the two long names no longer truncate')
        for row in long_rows:
            # the list's 534px − 8px of row padding − 32px of mark − the 12px gap;
            # small font/gutter rounding in this env can shift by a few px.
            self.assertAlmostEqual(row['client'], 482, delta=4, msg=row['name'])
            self.assertEqual(round(row['height']), 72, row['name'])

    def test_the_icon_column_holds_in_a_narrow_dialog(self):
        page = self.transfers_page(width=420)
        dialog = page.locator('#mediaTransfersDialog').bounding_box()
        self.assertEqual(round(dialog['width']), 382,
                         'a 420px window renders the dialog at 382px')
        rows = page.evaluate("""() => {
            const dialog = document.querySelector('#mediaTransfersDialog').getBoundingClientRect();
            return [...document.querySelectorAll('#mediaTransfersList .media-transfers__row')].map(row => {
                const name = row.querySelector('strong');
                const mark = row.querySelector('.media-transfers__mark').getBoundingClientRect();
                return {scroll: name.scrollWidth, client: name.clientWidth,
                        mark: Math.round(mark.width * 100) / 100,
                        glyph: row.querySelector('.media-transfers__mark svg').getBoundingClientRect().left,
                        name_left: name.getBoundingClientRect().left,
                        overflow: row.getBoundingClientRect().right - dialog.right};
            });
        }""")
        self.assertEqual({row['mark'] for row in rows}, {32.0}, 'the mark column collapsed')
        self.assertLessEqual(max(row['glyph'] for row in rows) - min(row['glyph'] for row in rows), 0.5)
        self.assertLessEqual(max(row['name_left'] for row in rows) - min(row['name_left'] for row in rows),
                             0.5)
        self.assertLessEqual(max(row['overflow'] for row in rows), 0, 'a row is wider than the dialog')
        truncating = [row for row in rows if row['scroll'] > row['client']]
        self.assertEqual(len(truncating), 3, 'the narrow dialog no longer truncates three names')
        for row in truncating:
            # Narrow dialog reserves ~284px; allow small env rounding.
            self.assertAlmostEqual(row['client'], 284, delta=4,
                                   msg='the text column is not what the layout reserves')


    # ---- spec 148: the file list holds still while it refreshes ----

    SAMPLER = """(function () {
      if (window.__sampling) return;
      window.__sampling = true;
      window.__samples = [];
      window.__draws = 0;      // frames whose list differed from the one before: a draw that showed
      window.__sig = null;     // the signature of the last list drawn
      function sample() {
        var list = document.getElementById('mediaFileList');
        if (list) {
          // Ignore server-rendered skeleton rows: they are the loading state,
          // not a JS-drawn file list, and carry skeleton bars (not the real
          // "Service uses unavailable" placeholder this sampler measures).
          var rows = [].slice.call(list.querySelectorAll('.media-library__file:not([data-skeleton])'));
          var tops = rows.map(function (row) {
            return Math.round(row.getBoundingClientRect().top * 100) / 100;
          });
          var listHeight = Math.round(list.getBoundingClientRect().height * 100) / 100;
          var signature = rows.length + '|' + tops.join(',') + '|' + listHeight;
          if (window.__sig === null) { window.__sig = signature; }
          else if (signature !== window.__sig) { window.__sig = signature; window.__draws += 1; }
          window.__samples.push({
            rows: rows.length,
            tops: tops,
            placeholder: rows.reduce(function (n, row) { return n + row.querySelectorAll('.media-library__unused').length; }, 0),
            listHeight: listHeight
          });
        }
        requestAnimationFrame(sample);
      }
      requestAnimationFrame(sample);
    })();"""

    def _sampled_library(self, media, references=None, extra_row=False, capture=None):
        """A connected library page that records every frame of its file list."""
        inventory = [{'sha256': media.pk, 'name': media.display_filename,
                      'family': media.family, 'size': media.byte_count,
                      'uploaded_at': '2026-10-28T09:00:00+00:00',
                      'unused_since': None, 'delete_at': None}]
        if extra_row:
            inventory.append({'sha256': 'd' * 64, 'name': 'poster.png', 'family': 'image',
                              'size': 1024, 'uploaded_at': '2026-10-27T09:00:00+00:00',
                              'unused_since': None, 'delete_at': None})

        def companion(route):
            url = route.request.url
            if url.endswith('/status'):
                payload = {'connection': 'connected', 'file_count': len(inventory),
                           'total_size': media.byte_count, 'retention': '30',
                           'write_token': 'test-token'}
            elif url.endswith('/settings'):
                payload = {'retention': '30'}
            elif url.endswith('/files'):
                payload = {'files': inventory}
            elif url.endswith('/references'):
                if route.request.headers.get('x-gkps-media-token') != 'test-token':
                    return route.fulfill(status=403, content_type='application/json',
                                         body=json.dumps({'error': 'Not authorized.'}),
                                         headers={'Access-Control-Allow-Origin': self.live_server_url})
                payload = {'files': inventory}
            else:
                payload = {'error': 'Not found'}
            route.fulfill(status=200, content_type='application/json', body=json.dumps(payload),
                          headers={'Access-Control-Allow-Origin': self.live_server_url})

        page = self.browser.new_page(viewport={'width': 1440, 'height': 900})
        page.route('http://127.0.0.1:63174/**', companion)
        if capture is not None:
            def record(request):
                if request.method == 'POST' and request.url.endswith('/references'):
                    capture.append({'token': request.headers.get('x-gkps-media-token', '')})
            page.on('request', record)
        if references is not None:
            page.route('**/media-library/references/', references)
        page.add_init_script(self.SAMPLER)
        page.goto(self.live_server_url + reverse('web-media-library'))
        expect(page.locator('.media-library__filename').first).to_have_text('notes.pdf')
        page.wait_for_timeout(300)
        return page

    def _reset_sampler(self, page):
        page.evaluate('() => { window.__samples = []; window.__draws = 0; window.__sig = null; }')

    def _assert_no_row_moved(self, page, label):
        frames = page.evaluate('() => window.__samples')
        self.assertTrue(frames, 'the sampler recorded no frame while ' + label)
        settled = frames[-1]
        self.assertGreater(settled['rows'], 0, 'the list never drew a row while ' + label)
        spread = [0.0] * settled['rows']
        for frame in frames:
            if frame['rows'] != settled['rows']:
                continue
            for index, top in enumerate(frame['tops']):
                spread[index] = max(spread[index], abs(top - settled['tops'][index]))
        self.assertEqual(spread, [0.0] * settled['rows'],
                         'rows moved while ' + label + ': ' + repr(spread))

    @staticmethod
    def _cancel_remove(page):
        # resting row buttons take no pointer events until the row is hovered (spec 282)
        page.locator('.media-library__file').first.hover()
        page.wait_for_timeout(400)
        page.locator('.media-library__remove').first.click()
        expect(page.locator('#mediaRemoveDialog')).to_be_visible()
        page.keyboard.press('Escape')
        expect(page.locator('#mediaRemoveDialog')).not_to_be_visible()

    @staticmethod
    def _save_settings(page):
        page.locator('#mediaSettingsButton').click()
        page.locator('#mediaSaveSettings').click()
        expect(page.locator('#mediaSettingsDialog')).not_to_be_visible()

    def test_a_library_refresh_never_moves_a_row(self):
        page = self._sampled_library(self.referenced_media, extra_row=True)
        for label, trigger in (('a cancelled remove', self._cancel_remove),
                               ('a saved setting', self._save_settings)):
            self._reset_sampler(page)
            trigger(page)
            page.wait_for_timeout(500)
            self._assert_no_row_moved(page, label)
        page.close()

    def test_clicking_share_online_never_moves_a_library_row(self):
        page = self._sampled_library(self.referenced_media, extra_row=True)
        share = page.locator('.media-library__cloud-button[title="Share online"]').first
        expect(share).to_be_visible()
        page.locator('.media-library__file').first.hover()
        page.wait_for_timeout(400)
        self._reset_sampler(page)
        with patch('multimedia.web.reading.views.media_handoff.begin_share',
                   return_value=(None, SimpleNamespace(
                       expires_at=datetime(2026, 10, 28, tzinfo=timezone.utc)))):
            share.click()
            page.wait_for_timeout(600)
        self._assert_no_row_moved(page, 'Share online')
        page.close()

    def test_the_library_list_is_drawn_once_per_refresh(self):
        page = self._sampled_library(self.referenced_media, extra_row=True)
        self._reset_sampler(page)
        self._cancel_remove(page)
        page.wait_for_timeout(500)
        # a cancelled remove changes nothing about the library, so a correct page draws the same
        # picture twice: what this catches is the extra pass that draws a different one
        self.assertLessEqual(page.evaluate('() => window.__draws'), 1,
                             'one refresh drew the file list more than once')

        page.evaluate('() => { window.__samples = []; window.__sig = null; }')
        page.reload()
        page.wait_for_timeout(800)
        frames = [frame for frame in page.evaluate('() => window.__samples') if frame['rows']]
        self.assertTrue(frames, 'the first load never drew a row')
        self.assertEqual(frames[0]['listHeight'], frames[-1]['listHeight'],
                         'the first load drew a short list and then grew it')
        self.assertEqual(max(f['listHeight'] for f in frames), frames[-1]['listHeight'],
                         'the list grew after it first appeared')
        page.close()

    def test_a_known_reference_never_shows_the_placeholder(self):
        media = self.referenced_media

        def held(route):
            time.sleep(0.2)
            route.continue_()

        page = self._sampled_library(media, references=held)
        frames = page.evaluate('() => window.__samples')
        self.assertTrue(frames)
        placeholders = [frame['placeholder'] for frame in frames if frame['rows']]
        self.assertEqual(placeholders, [0] * len(placeholders),
                         'a file with known references showed "Service uses unavailable"')
        page.close()

    def test_a_failed_references_request_draws_the_placeholder_once(self):
        def broken(route):
            route.fulfill(status=500, body='{}', content_type='application/json')

        page = self._sampled_library(self.referenced_media, references=broken,
                                     extra_row=True)
        expect(page.locator('.media-library__unused').first).to_contain_text(
            'Service uses unavailable')
        self._reset_sampler(page)
        self._save_settings(page)
        page.wait_for_timeout(500)
        # the degraded state is one picture either way, so this counts visible draws: the guarded
        # failure is a page that redraws it repeatedly or moves a row, not the pass count itself
        self.assertLessEqual(page.evaluate('() => window.__draws'), 1,
                             'a failed references read redrew the file list')
        expect(page.locator('.media-library__unused').first).to_contain_text(
            'Service uses unavailable')
        self._assert_no_row_moved(page, 'a failed references read')
        page.close()

    def test_the_first_refresh_writes_its_references_with_the_token(self):
        captured = []
        page = self._sampled_library(self.referenced_media, capture=captured)
        self.assertTrue(captured, 'the page never wrote its references')
        self.assertEqual(captured[0]['token'], 'test-token',
                         'the first references write carried %r' % captured[0]['token'])
        frames = [frame for frame in page.evaluate('() => window.__samples') if frame['rows']]
        self.assertTrue(frames, 'the list never drew a row')
        placeholders = [frame['placeholder'] for frame in frames]
        self.assertEqual(placeholders, [0] * len(placeholders),
                         'the first draw showed "Service uses unavailable" for a file with references')
        page.close()

    def test_the_status_poll_leaves_the_list_where_it_is(self):
        page = self._sampled_library(self.referenced_media, extra_row=True)
        self._reset_sampler(page)
        page.wait_for_timeout(2500)  # one 2s poll
        self._assert_no_row_moved(page, 'a status poll')
        page.close()


# Slow PUT endpoint for the cancel tests: sleeping in a Playwright route
# handler blocks the sync API thread, so the delay lives in the Django
# server thread instead (this module doubles as the test ROOT_URLCONF).
_SLOW_PUT_STATE = {'enabled': False, 'started': threading.Event(),
                   'done': threading.Event(), 'bodies': {}}


@csrf_exempt
def _slow_put(request, key):
    _SLOW_PUT_STATE['started'].set()
    _SLOW_PUT_STATE['bodies'][key.rsplit('/', 1)[-1]] = request.body
    if _SLOW_PUT_STATE['enabled']:
        time.sleep(10)
    _SLOW_PUT_STATE['done'].set()
    return HttpResponse(status=200)


from multimedia.urls import urlpatterns as _app_urlpatterns  # noqa: E402

urlpatterns = [path('__slow_put__/<path:key>/', _slow_put)] + list(_app_urlpatterns)


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage',
                   ROOT_URLCONF='tests.e2e.test_media_library')
@tag('e2e')
class MediaEntryWithoutCompanionTests(StaticLiveServerTestCase):
    """Spec 273: the Upload tab works when the companion cannot be reached.

    The companion host is aborted at the browser network layer; the R2 host
    the browser PUTs to is faked by a Playwright route, and the server-side
    boto3 client is faked in-process so the real begin/complete endpoints run.
    """

    JPEG = b'\xff\xd8\xff\xe0' + b'\x00' * 200 + b'\xff\xd9'
    PDF = b'%PDF-1.7\n1 0 obj\n<<>>\nendobj\n%%EOF\n'

    def setUp(self):
        super().setUp()
        self.service = TataIbadah.objects.create(
            name='Ibadah Minggu', date=date(2026, 10, 18), is_active=True)
        _SLOW_PUT_STATE['started'] = threading.Event()
        _SLOW_PUT_STATE['done'] = threading.Event()
        _SLOW_PUT_STATE['enabled'] = False
        _SLOW_PUT_STATE['bodies'] = {}
        self.put_bodies = _SLOW_PUT_STATE['bodies']
        bodies = self.put_bodies
        server_url = self.live_server_url

        class FakeR2:
            def generate_presigned_url(self, operation, Params, ExpiresIn=0):
                if _SLOW_PUT_STATE['enabled']:
                    return server_url + '/__slow_put__/' + Params['Key'] + '/'
                return 'https://r2.test/' + Params['Key']

            def head_object(self, Bucket, Key):
                return {'ContentLength': len(bodies[Key.rsplit('/', 1)[-1]])}

        self.env_patch = patch.dict(os.environ, {
            'GKPS_R2_ACCOUNT_ID': 'testacct', 'GKPS_R2_BUCKET': 'test-bucket',
            'GKPS_R2_ACCESS_KEY_ID': 'testkey', 'GKPS_R2_SECRET_ACCESS_KEY': 'testsecret',
            'GKPS_R2_PREFIX': 'temporary-media/test'})
        self.env_patch.start()
        self.client_patch = patch('multimedia.media_handoff.client', lambda: FakeR2())
        self.client_patch.start()
        if self._testMethodName == 'test_replace_entry_file_by_upload_when_companion_unreachable':
            old = MediaIdentity.objects.create(sha256='b' * 64, byte_count=2048, family='pdf',
                                               display_filename='service.pdf')
            self.old_entry = ServiceEntry.objects.create(
                tatib=self.service, order_number=1, kind=ServiceEntryKind.MEDIA, media=old,
                media_filename='service.pdf', title='Opening')
        self.playwright = sync_playwright().start()
        try:
            self.browser = self.playwright.chromium.launch()
        except Exception as error:
            self.playwright.stop()
            raise unittest.SkipTest(f'playwright browser unavailable: {error}')

    def tearDown(self):
        self.browser.close()
        self.playwright.stop()
        self.client_patch.stop()
        self.env_patch.stop()
        super().tearDown()

    def offline_page(self, path, fail_put=False):
        page = self.browser.new_page(viewport={'width': 1440, 'height': 900})
        page.route('http://127.0.0.1:63174/**', lambda route: route.abort())

        def r2(route):
            cors = {'Access-Control-Allow-Origin': '*',
                    'Access-Control-Allow-Methods': 'PUT, OPTIONS',
                    'Access-Control-Allow-Headers': 'content-type'}
            if fail_put:
                route.abort()
                return
            if route.request.method == 'OPTIONS':
                route.fulfill(status=204, headers=cors)
                return
            key = route.request.url.rsplit('/', 1)[-1]
            self.put_bodies[key] = route.request.post_data_buffer or b''
            route.fulfill(status=200, headers=cors)

        page.route('https://r2.test/**', r2)
        page.goto(self.live_server_url + path)
        return page

    def open_create(self, page):
        page.locator('[data-entry-open="media"]').first.dispatch_event('click')
        form = page.locator('form[data-media-create]')
        expect(form).to_be_visible()
        return form

    def choose(self, page, name, buffer, mime='application/octet-stream'):
        page.locator('[data-media-file]').set_input_files(
            {'name': name, 'mimeType': mime, 'buffer': buffer})

    def service_url(self):
        return reverse('web-tatib-service', args=[self.service.pk])

    def db(self, fn):
        """Run an ORM query on a plain thread: Playwright's sync bridge marks
        this thread async-capable, where Django refuses synchronous ORM use."""
        outcome = {}

        def run():
            from django.db import connection
            try:
                outcome['value'] = fn()
            except BaseException as exc:
                outcome['error'] = exc
            finally:
                connection.close()

        worker = threading.Thread(target=run)
        worker.start()
        worker.join()
        if 'error' in outcome:
            raise outcome['error']
        return outcome['value']

    def wait_put_started(self, page):
        # Poll through Playwright (not threading.Event.wait): the sync API
        # only runs route handlers while this thread pumps events.
        deadline = time.time() + 10
        while not _SLOW_PUT_STATE['started'].is_set() and time.time() < deadline:
            page.wait_for_timeout(100)
        self.assertTrue(_SLOW_PUT_STATE['started'].is_set())

    def wait_put_done(self, page):
        deadline = time.time() + 15
        while not _SLOW_PUT_STATE['done'].is_set() and time.time() < deadline:
            page.wait_for_timeout(100)
        self.assertTrue(_SLOW_PUT_STATE['done'].is_set())

    def media_entry_count(self):
        return self.db(lambda: ServiceEntry.objects.filter(
            tatib=self.service, kind=ServiceEntryKind.MEDIA).count())

    def test_create_entry_by_upload_when_companion_unreachable(self):
        page = self.offline_page(self.service_url())
        form = self.open_create(page)
        self.choose(page, 'choir.jpg', self.JPEG, 'image/jpeg')
        expect(form.locator('[data-media-selected-name]')).to_have_text('choir.jpg')
        expect(form.locator('[data-media-selected-meta]')).to_contain_text('Image')
        expect(form.locator('[data-media-note]')).to_contain_text('shared online for seven days')
        expect(form.locator('.editor__save')).to_be_enabled()
        form.locator('.editor__save').click()
        page.wait_for_function("() => !document.querySelector('#editorModal').open")

        expect(page.locator('.tatib__item--media').first).to_contain_text('choir.jpg')
        sha = hashlib.sha256(self.JPEG).hexdigest()
        entry = self.db(lambda: ServiceEntry.objects.get(
            tatib=self.service, kind=ServiceEntryKind.MEDIA))
        self.assertEqual(entry.media_id, sha)
        self.assertEqual(self.put_bodies.get(sha), self.JPEG)
        share = self.db(lambda: MediaShare.objects.get(pk=sha))
        self.assertEqual(share.status, 'available')

    def test_families_detected_from_content_without_companion(self):
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_DEFLATED) as archive:
            archive.writestr('[Content_Types].xml',
                             '<Types><Override PartName="/ppt/presentation.xml" '
                             'ContentType="application/vnd.openxmlformats-officedocument.'
                             'presentationml.presentation.main+xml"/></Types>')
            archive.writestr('ppt/presentation.xml',
                             '<p:presentation xmlns:p="urn:x"></p:presentation>')
        cases = [
            ('notes.jpg', self.PDF, 'PDF'),
            ('deck.pptx', buffer.getvalue(), 'PowerPoint'),
            ('photo.png', self.JPEG, 'Image'),
        ]
        for name, data, family in cases:
            with self.subTest(name=name):
                page = self.offline_page(self.service_url())
                form = self.open_create(page)
                self.choose(page, name, data)
                expect(form.locator('[data-media-selected-meta]')).to_contain_text(family)
                page.close()

    def test_unsupported_and_empty_files_refused_when_companion_unreachable(self):
        page = self.offline_page(self.service_url())
        form = self.open_create(page)
        self.choose(page, 'notes.png', b'definitely not an image')
        page.wait_for_selector('#mediaErrorDialog[open]')
        expect(page.locator('#mediaErrorTitle')).to_have_text('File not supported')
        page.locator('#mediaErrorClose').click()
        self.choose(page, 'blank.png', b'')
        page.wait_for_selector('#mediaErrorDialog[open]')
        expect(page.locator('#mediaErrorTitle')).to_have_text('File not supported')
        self.assertEqual(self.media_entry_count(), 0)
        self.assertEqual(self.db(lambda: MediaIdentity.objects.count()), 0)

    def test_unconfigured_online_sharing_refuses_save_and_keeps_file(self):
        page = self.offline_page(self.service_url())
        form = self.open_create(page)
        self.choose(page, 'choir.jpg', self.JPEG, 'image/jpeg')
        expect(form.locator('.editor__save')).to_be_enabled()
        with patch.dict(os.environ, {'GKPS_R2_BUCKET': ''}):
            form.locator('.editor__save').click()
            page.wait_for_selector('#mediaErrorDialog[open]')
            expect(page.locator('#mediaErrorTitle')).to_have_text('Online sharing is not configured')
        self.assertTrue(page.locator('#editorModal').evaluate('modal => modal.open'))
        expect(form.locator('[data-media-selected-name]')).to_have_text('choir.jpg')
        self.assertEqual(self.media_entry_count(), 0)

    def test_failed_transfer_creates_no_entry(self):
        page = self.offline_page(self.service_url(), fail_put=True)
        form = self.open_create(page)
        self.choose(page, 'choir.jpg', self.JPEG, 'image/jpeg')
        expect(form.locator('.editor__save')).to_be_enabled()
        form.locator('.editor__save').click()
        page.wait_for_selector('#mediaErrorDialog[open]')
        self.assertTrue(page.locator('#editorModal').evaluate('modal => modal.open'))
        expect(form.locator('[data-media-selected-name]')).to_have_text('choir.jpg')
        self.assertEqual(self.media_entry_count(), 0)

    def test_replace_entry_file_by_upload_when_companion_unreachable(self):
        entry = self.old_entry
        page = self.offline_page(self.service_url())
        page.locator('[data-entry-edit]').first.dispatch_event('click')
        form = page.locator('form[data-entry-form="media"]')
        expect(form).to_be_visible()
        expect(form.locator('[data-media-edit-availability]')).to_have_text(
            'Local library unavailable')
        self.choose(page, 'new.jpg', self.JPEG, 'image/jpeg')
        expect(form.locator('[data-media-selected-name]')).to_have_text('new.jpg')
        expect(form.locator('.editor__save')).to_be_enabled()
        form.locator('.editor__save').click()
        page.wait_for_function("() => !document.querySelector('#editorModal').open")

        entry = self.db(lambda: ServiceEntry.objects.get(pk=entry.pk))
        self.assertEqual(entry.media_id, hashlib.sha256(self.JPEG).hexdigest())
        self.assertEqual(entry.title, 'Opening')
        self.assertTrue(self.db(lambda: MediaIdentity.objects.filter(pk='b' * 64).exists()))
        expect(page.locator('.tatib__item--media').first).to_contain_text('Opening')

    def test_library_tab_stays_unavailable_without_companion(self):
        page = self.offline_page(self.service_url())
        form = self.open_create(page)
        page.locator('[data-media-tab-button="library"]').click()
        expect(form.locator('[data-media-library-list]')).to_contain_text('Local library unavailable')
        expect(form.locator('[data-media-library-list]')).to_contain_text('Upload a file instead')
        self.assertEqual(form.locator('[data-media-hash]').count(), 0)

    def test_a_save_in_flight_cannot_be_cancelled_and_still_saves(self):
        """Spec 320: a media entry save is not cancellable — Cancel is disabled, a click,
        Escape and the backdrop do nothing, no confirmation opens, and the save runs to
        its end (the entry is created)."""
        page = self.offline_page(self.service_url())
        _SLOW_PUT_STATE['enabled'] = True
        form = self.open_create(page)
        self.choose(page, 'choir.jpg', self.JPEG, 'image/jpeg')
        expect(form.locator('.editor__save')).to_be_enabled()
        form.locator('.editor__save').click()
        self.wait_put_started(page)  # PUT in flight (slow endpoint holds it 10s)
        cancel = form.locator('[data-editor-close]')
        expect(cancel).to_be_disabled()
        cancel.dispatch_event('click')
        page.keyboard.press('Escape')
        page.mouse.click(5, 5)
        page.wait_for_timeout(200)
        self.assertEqual(page.locator('#mediaCancelUploadDialog[open]').count(), 0)
        self.assertTrue(page.locator('#editorModal').evaluate('modal => modal.open'))
        page.wait_for_function("() => !document.querySelector('#editorModal').open")
        self.wait_put_done(page)  # the held PUT has run its course by now
        self.assertEqual(page.locator('#mediaErrorDialog[open]').count(), 0)
        self.assertEqual(self.media_entry_count(), 1)
        sha = hashlib.sha256(self.JPEG).hexdigest()
        self.assertEqual(self.put_bodies.get(sha), self.JPEG)

    def test_closing_during_the_offline_check_closes_and_abandons_it(self):
        """Spec 320: while a file is identified in the page (companion unreachable), closing
        the dialog closes it at once — as before spec 320 — and abandons the check: no entry,
        no error."""
        page = self.offline_page(self.service_url())
        page.evaluate("""() => {
            const original = window.gkpsMediaIdentify.identify.bind(window.gkpsMediaIdentify);
            window.gkpsMediaIdentify.identify = (file, cancelled) => new Promise((resolve, reject) => {
                window.__gkpsReleaseIdentify = () => original(file, cancelled).then(resolve, reject);
            });
        }""")
        form = self.open_create(page)
        self.choose(page, 'choir.jpg', self.JPEG, 'image/jpeg')
        page.wait_for_function('() => typeof window.__gkpsReleaseIdentify === "function"')
        expect(form.locator('[data-media-checking]')).to_be_visible()
        form.locator('[data-editor-close]').click()
        page.wait_for_function("() => !document.querySelector('#editorModal').open")
        page.evaluate('void window.__gkpsReleaseIdentify()')
        page.wait_for_timeout(300)
        self.assertEqual(self.media_entry_count(), 0)
        self.assertEqual(page.locator('#mediaErrorDialog[open]').count(), 0)