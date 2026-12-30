"""Browser acceptance for the Media Library row's Share online and upload cancel (spec 321).

Share online answers at once with an indefinite ring in the share slot and turns
into the determinate ring when the companion reports the transfer active; the
cancel control answers the press at once and the row shows Share online again as
soon as the companion acknowledges the cancel, without waiting for the next poll;
a progress poll moves the ring in place.

The companion is a Playwright route mock; the share's ``begin`` request is routed
to a small test view (``ROOT_URLCONF`` below) that can hold its answer, so the
pending ring can be observed while the request is open.
"""
from datetime import timedelta
import json
import threading
import time
import unittest

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.http import JsonResponse
from django.test import override_settings, tag
from django.urls import path, reverse
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt

from multimedia.tatib.models import MediaIdentity, MediaShare

try:
    from playwright.sync_api import expect
    from tests.e2e.browser import sync_playwright
    HAS_PLAYWRIGHT = True
except ImportError:
    HAS_PLAYWRIGHT = False


BEGINS = {'count': 0, 'seen': threading.Event(), 'hold': None, 'error': None}

SHA_A = 'a' * 64
SHA_B = 'b' * 64


def _reset_begins():
    BEGINS['count'] = 0
    BEGINS['seen'] = threading.Event()
    BEGINS['hold'] = None
    BEGINS['error'] = None


@csrf_exempt
def _hold_begin(request, sha):
    """The share-begin answer: held until the test releases it, or refused."""
    BEGINS['count'] += 1
    BEGINS['seen'].set()
    hold = BEGINS.get('hold')
    if hold is not None:
        hold.wait(20)
    if BEGINS.get('error'):
        return JsonResponse({'error': BEGINS['error']}, status=503)
    return JsonResponse({'url': 'https://r2.test/upload/' + sha, 'sha256': sha, 'size': 2048,
                         'complete_url': 'http://127.0.0.1/media-library/cloud/' + sha + '/complete/',
                         'completion_token': 'test-token'})


from multimedia.urls import urlpatterns as _app_urlpatterns  # noqa: E402

urlpatterns = [path('__hold_begin__/<str:sha>/', _hold_begin)] + list(_app_urlpatterns)


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage',
                   ROOT_URLCONF='tests.e2e.test_media_library_share_progress')
class LibraryShareProgressE2ETests(StaticLiveServerTestCase):

    def setUp(self):
        super().setUp()
        _reset_begins()
        self.playwright = sync_playwright().start()
        try:
            self.browser = self.playwright.chromium.launch()
        except Exception as error:
            self.playwright.stop()
            raise unittest.SkipTest(f'playwright browser unavailable: {error}')

    def tearDown(self):
        hold = BEGINS.get('hold')
        if hold is not None:
            hold.set()
        self.browser.close()
        self.playwright.stop()
        super().tearDown()

    # ---- the harness ---------------------------------------------------

    def library_page(self, files=None, transfers=None,
                     delete_status=200, hold_begin=False, begin_error=None,
                     delete_result=True):
        """The Media Library against a mock companion; ``begin`` may be held."""
        state = {
            'files': files if files is not None else [self.file_record(SHA_A, 'notes.pdf')],
            'transfers': transfers if transfers is not None else [],
            'deletes': [],
            'delete_status': delete_status,
            'delete_result': delete_result,
            'requests': [],
        }
        server_url = self.live_server_url
        if hold_begin:
            BEGINS['hold'] = threading.Event()
        BEGINS['error'] = begin_error
        page = self.browser.new_page(viewport={'width': 1440, 'height': 900})
        page._state = state

        def companion(route):
            url = route.request.url
            method = route.request.method
            headers = {'Access-Control-Allow-Origin': server_url,
                       'Access-Control-Allow-Methods': 'GET, POST, PUT, DELETE, OPTIONS',
                       'Access-Control-Allow-Headers': 'content-type, x-gkps-media-token'}
            state['requests'].append(method + ' ' + url)
            if method == 'OPTIONS':
                route.fulfill(status=204, headers=headers)
                return
            if url.endswith('/status'):
                payload = {'connection': 'connected', 'file_count': len(state['files']),
                           'total_size': sum(f['size'] for f in state['files']),
                           'retention': '30', 'write_token': 'test-token'}
            elif '/transfers/' in url and method == 'DELETE':
                job_id = int(url.rsplit('/', 1)[-1])
                state['deletes'].append(job_id)
                if state['delete_status'] != 200:
                    route.fulfill(status=state['delete_status'],
                                  content_type='application/json',
                                  body=json.dumps({'error': 'The local library is unavailable.'}),
                                  headers=headers)
                    return
                for job in state['transfers']:
                    if job['id'] == job_id and job['status'] == 'active':
                        job['status'] = 'cancelled' if state['delete_result'] else 'completed'
                        job['ended_at'] = '2026-12-29T12:00:05+00:00'
                payload = {'cancelled': state['delete_result']}
            elif url.endswith('/transfers') and method == 'POST':
                payload = {'job_id': 1}
            elif url.endswith('/transfers'):
                payload = {'transfers': state['transfers'], 'retrying': []}
            elif url.endswith('/files') or url.endswith('/references'):
                payload = {'files': state['files']}
            elif url.endswith('/settings'):
                payload = {'retention': '30'}
            else:
                payload = {'error': 'Not found'}
            route.fulfill(status=200, content_type='application/json',
                          body=json.dumps(payload), headers=headers)

        page.route('http://127.0.0.1:63174/**', companion)
        if hold_begin or begin_error:
            page.route('**/media-library/cloud/*/begin/', lambda route: route.continue_(
                url=server_url + '/__hold_begin__/' + route.request.url.rsplit('/', 2)[-2] + '/'))
        page.goto(server_url + reverse('web-media-library'))
        return page

    def file_record(self, sha, name, size=2048):
        return {'sha256': sha, 'name': name, 'family': 'pdf', 'size': size,
                'uploaded_at': '2026-12-20T12:00:00+00:00', 'unused_since': None,
                'delete_at': None}

    def upload_job(self, job_id, sha, name, bytes_done=0, size=2048, status='active'):
        return {'id': job_id, 'direction': 'upload', 'sha256': sha, 'name': name,
                'size': size, 'bytes_done': bytes_done, 'status': status, 'automatic': 0,
                'started_at': '2026-12-29T12:00:00+00:00', 'ended_at': None, 'error': None}

    def row(self, page, sha):
        return page.locator('.media-library__file[data-sha="%s"]' % sha)

    def cloud_button(self, page, sha):
        return self.row(page, sha).locator('.media-library__cloud-button')

    def ring(self, page, sha):
        return self.row(page, sha).locator('.media-handoff__ring')

    def watch_after_click(self, page, sha):
        """Record the cloud control as it is at the end of the click's own dispatch."""
        page.evaluate("""(sha) => {
            window.__gkpsAfterClick = null;
            document.addEventListener('click', () => {
                const row = document.querySelector('.media-library__file[data-sha="' + sha + '"]');
                const button = row && row.querySelector('.media-library__cloud-button');
                if (button) window.__gkpsAfterClick = {
                    disabled: button.disabled, className: button.className, title: button.title};
            }, {capture: false, once: true});
        }""", sha)

    # ---- US2: Share online answers at once -------------------------------

    def test_share_online_shows_the_pending_ring_before_the_network_answers(self):
        page = self.library_page(hold_begin=True)
        expect(self.row(page, SHA_A)).to_be_visible()
        self.row(page, SHA_A).hover()
        self.cloud_button(page, SHA_A).click()
        pending = page.locator('.media-handoff__ring--pending')
        expect(pending).to_have_count(1)
        expect(pending).to_be_disabled()
        deadline = time.time() + 10
        while not BEGINS['seen'].is_set() and time.time() < deadline:
            page.wait_for_timeout(50)
        self.assertTrue(BEGINS['seen'].is_set(), 'the share-begin request never arrived')
        # the response is still held: the ring is the indefinite one
        expect(page.locator('.media-handoff__ring--pending')).to_have_count(1)
        BEGINS['hold'].set()

    def test_pending_ring_ignores_a_second_click_and_keeps_the_slot(self):
        page = self.library_page(
            files=[self.file_record(SHA_A, 'notes.pdf'), self.file_record(SHA_B, 'slides.pdf')],
            transfers=[self.upload_job(2, SHA_B, 'slides.pdf', bytes_done=512)], hold_begin=True)
        expect(self.row(page, SHA_A)).to_be_visible()
        expect(self.ring(page, SHA_B)).to_have_count(1, timeout=8000)
        ring_box = self.ring(page, SHA_B).bounding_box()
        row_before = self.row(page, SHA_A).bounding_box()
        self.row(page, SHA_A).hover()
        self.cloud_button(page, SHA_A).click()
        pending = page.locator('.media-handoff__ring--pending')
        expect(pending).to_have_count(1)
        after = pending.bounding_box()
        # the indefinite ring is the same box as the determinate ring it becomes
        self.assertAlmostEqual(after['width'], ring_box['width'], places=0)
        self.assertAlmostEqual(after['height'], ring_box['height'], places=0)
        row_after = self.row(page, SHA_A).bounding_box()
        self.assertAlmostEqual(row_after['height'], row_before['height'], places=0)
        pending.dispatch_event('click')
        page.wait_for_timeout(200)
        self.assertEqual(BEGINS['count'], 1, 'a second click started another share')
        expect(page.locator('.media-handoff__ring--pending')).to_have_count(1)
        BEGINS['hold'].set()

    def test_pending_ring_becomes_the_determinate_ring_when_the_transfer_is_active(self):
        page = self.library_page(hold_begin=True)
        expect(self.row(page, SHA_A)).to_be_visible()
        self.row(page, SHA_A).hover()
        self.cloud_button(page, SHA_A).click()
        expect(page.locator('.media-handoff__ring--pending')).to_have_count(1)
        page._state['transfers'] = [self.upload_job(1, SHA_A, 'notes.pdf', bytes_done=1024)]
        BEGINS['hold'].set()
        ring = self.row(page, SHA_A).locator(
            '.media-handoff__ring:not(.media-handoff__ring--pending)')
        expect(ring).to_have_count(1, timeout=8000)
        progress = page.evaluate("""() => {
            const ring = document.querySelector('.media-library__file[data-sha="%s"] .media-handoff__ring');
            return ring ? getComputedStyle(ring).getPropertyValue('--progress').trim() : null;
        }""" % SHA_A)
        self.assertEqual(progress, '50%')
        self.assertEqual(ring.get_attribute('title'), 'Cancel upload')

    def test_share_refusal_returns_the_button_and_names_the_cause(self):
        messages = []
        page = self.library_page(begin_error='Online sharing is not configured.')
        page.on('dialog', lambda dialog: (messages.append(dialog.message), dialog.dismiss()))
        expect(self.row(page, SHA_A)).to_be_visible()
        self.row(page, SHA_A).hover()
        self.cloud_button(page, SHA_A).click()
        deadline = time.time() + 10
        while not messages and time.time() < deadline:
            page.wait_for_timeout(50)
        self.assertEqual(messages, ['Online sharing is not configured.'])
        button = self.cloud_button(page, SHA_A)
        expect(button).to_be_enabled()
        self.assertNotIn('media-handoff__ring', button.get_attribute('class') or '')
        self.assertEqual(button.get_attribute('title'), 'Share online')

    # ---- US3: cancel answers at once and stops the upload ----------------

    def test_cancel_disables_at_once_and_the_row_returns_to_share_without_a_poll(self):
        page = self.library_page(transfers=[self.upload_job(1, SHA_A, 'notes.pdf', bytes_done=512)])
        expect(self.ring(page, SHA_A)).to_have_count(1, timeout=8000)
        self.row(page, SHA_A).hover()
        self.watch_after_click(page, SHA_A)
        self.ring(page, SHA_A).click()
        after = page.evaluate('window.__gkpsAfterClick')
        self.assertTrue(after and after['disabled'],
                        f'the cancel control did not disable on the press: {after}')
        started = time.time()
        expect(self.cloud_button(page, SHA_A)).to_have_attribute('title', 'Share online', timeout=1200)
        self.assertLess(time.time() - started, 1.2)
        self.assertEqual(page._state['deletes'], [1])

    def test_cancel_failure_restores_the_control_and_names_the_failure(self):
        messages = []
        page = self.library_page(transfers=[self.upload_job(1, SHA_A, 'notes.pdf', bytes_done=512)],
                                 delete_status=503)
        page.on('dialog', lambda dialog: (messages.append(dialog.message), dialog.dismiss()))
        expect(self.ring(page, SHA_A)).to_have_count(1, timeout=8000)
        self.row(page, SHA_A).hover()
        self.ring(page, SHA_A).click()
        deadline = time.time() + 10
        while not messages and time.time() < deadline:
            page.wait_for_timeout(50)
        self.assertEqual(messages, ['The local library is unavailable.'])
        restored = self.ring(page, SHA_A)
        expect(restored).to_be_enabled()
        self.assertNotIn('--cancelling', restored.get_attribute('class') or '')
        self.assertEqual(restored.get_attribute('title'), 'Cancel upload')

    def test_progress_poll_updates_the_ring_in_place(self):
        page = self.library_page(transfers=[self.upload_job(1, SHA_A, 'notes.pdf', bytes_done=512)])
        expect(self.ring(page, SHA_A)).to_have_count(1, timeout=8000)
        page.evaluate("""() => {
            window.__gkpsRing = document.querySelector('.media-library__file[data-sha="%s"] .media-handoff__ring');
        }""" % SHA_A)
        page._state['transfers'][0]['bytes_done'] = 1536
        page.wait_for_function("""() => {
            const ring = document.querySelector('.media-library__file[data-sha="%s"] .media-handoff__ring');
            return ring && getComputedStyle(ring).getPropertyValue('--progress').trim() === '75%%';
        }""" % SHA_A, timeout=8000)
        same = page.evaluate(
            "() => window.__gkpsRing === document.querySelector('.media-library__file[data-sha=\"%s\"] .media-handoff__ring')" % SHA_A)
        self.assertTrue(same, 'the progress poll rebuilt the ring element')

    def test_cancel_after_an_upload_finished_changes_nothing(self):
        page = self.library_page(transfers=[self.upload_job(1, SHA_A, 'notes.pdf', bytes_done=512)],
                                 delete_result=False)
        expect(self.ring(page, SHA_A)).to_have_count(1, timeout=8000)
        messages = []
        page.on('dialog', lambda dialog: (messages.append(dialog.message), dialog.dismiss()))
        self.row(page, SHA_A).hover()
        self.ring(page, SHA_A).click()
        deadline = time.time() + 5
        while not page._state['deletes'] and time.time() < deadline:
            page.wait_for_timeout(50)
        self.assertEqual(page._state['deletes'], [1])
        expect(self.cloud_button(page, SHA_A)).to_have_attribute('title', 'Share online', timeout=8000)
        self.assertEqual(messages, [])

    # ---- US5: the rest of the surface keeps its behaviour ----------------

    def test_idle_poll_rebuilds_no_row(self):
        page = self.library_page()
        expect(self.row(page, SHA_A)).to_be_visible()
        page.evaluate("""() => {
            window.__gkpsRow = document.querySelector('.media-library__file[data-sha="%s"]');
        }""" % SHA_A)
        page.wait_for_timeout(2600)
        self.assertTrue(page.evaluate(
            "() => window.__gkpsRow === document.querySelector('.media-library__file[data-sha=\"%s\"]')" % SHA_A),
            'an idle poll rebuilt the row')

    def test_stop_in_transfers_dialog_cancels_the_upload_as_the_row_does(self):
        page = self.library_page(transfers=[self.upload_job(1, SHA_A, 'notes.pdf', bytes_done=512)])
        expect(page.locator('#mediaTransfersButton')).to_be_visible(timeout=8000)
        page.locator('#mediaTransfersButton').click()
        stop = page.locator('#mediaTransfersList .media-transfers__stop')
        expect(stop).to_have_count(1, timeout=8000)
        stop.click()
        deadline = time.time() + 5
        while not page._state['deletes'] and time.time() < deadline:
            page.wait_for_timeout(50)
        self.assertEqual(page._state['deletes'], [1])
        expect(page.locator('#mediaTransfersList .media-transfers__stop')).to_have_count(0, timeout=8000)

    def test_online_available_row_keeps_its_glyph_and_days(self):
        media = MediaIdentity.objects.create(sha256=SHA_A, byte_count=2048, family='pdf',
                                             display_filename='notes.pdf')
        MediaShare.objects.create(media=media, object_key='temporary-media/' + SHA_A,
                                  status='available', uploaded_at=timezone.now(),
                                  expires_at=timezone.now() + timedelta(days=3))
        page = self.library_page()
        expect(self.row(page, SHA_A).locator('.media-library__cloud-available')).to_have_count(
            1, timeout=8000)
        expect(self.row(page, SHA_A).locator('.media-library__cloud')).to_contain_text('days')
        expect(self.row(page, SHA_A).locator('.media-handoff__ring')).to_have_count(0)

    def test_two_rows_upload_independently(self):
        page = self.library_page(
            files=[self.file_record(SHA_A, 'notes.pdf'), self.file_record(SHA_B, 'slides.pdf')],
            transfers=[self.upload_job(1, SHA_A, 'notes.pdf', bytes_done=256),
                       self.upload_job(2, SHA_B, 'slides.pdf', bytes_done=512)])
        expect(self.ring(page, SHA_A)).to_have_count(1, timeout=8000)
        expect(self.ring(page, SHA_B)).to_have_count(1, timeout=8000)
        self.row(page, SHA_A).hover()
        self.ring(page, SHA_A).click()
        expect(self.cloud_button(page, SHA_A)).to_have_attribute('title', 'Share online', timeout=1200)
        expect(self.ring(page, SHA_B)).to_have_count(1)
        self.assertEqual(page._state['deletes'], [1])

    def test_share_click_on_a_row_that_leaves_still_shows_the_transfer(self):
        errors = []
        page = self.library_page()
        page.on('pageerror', lambda error: errors.append(str(error)))
        expect(self.row(page, SHA_A)).to_be_visible()
        self.row(page, SHA_A).hover()
        self.cloud_button(page, SHA_A).click()
        page._state['files'] = []
        page._state['transfers'] = [self.upload_job(1, SHA_A, 'notes.pdf', bytes_done=256)]
        page.wait_for_timeout(2600)
        self.assertEqual(errors, [])
        expect(page.locator('#mediaTransfersButton')).to_be_visible(timeout=8000)
        page.locator('#mediaTransfersButton').click()
        expect(page.locator('#mediaTransfersList .media-transfers__row')).to_have_count(1, timeout=8000)
        expect(page.locator('#mediaTransfersList')).to_contain_text('notes.pdf')
