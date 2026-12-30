"""Browser acceptance for the media entry save (spec 320).

The Save button's own label carries the save's progress from the press, a chosen
file shows ``Checking…`` while it is inspected, and the save cannot be cancelled
or its file replaced while it runs. With the companion unreachable the dialog
names a missing online-sharing configuration before a file is chosen.

Companion calls (``http://127.0.0.1:63174/v1``) are rewritten in the page to a
small companion served by this test module (``ROOT_URLCONF`` below): the browser
sends its bytes to a real same-origin endpoint, so the XHR's upload progress is
the browser's own, and each slow phase (``/v1/inspect``, ``/v1/import``, the
register or complete request) is held by a ``threading.Event`` the test releases.
"""
from datetime import date
import hashlib
import io
import json
import os
import re
import threading
import time
import unittest
import zipfile
from unittest.mock import patch

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.http import HttpResponse, JsonResponse
from django.test import override_settings, tag
from django.urls import path, reverse
from django.views.decorators.csrf import csrf_exempt

from multimedia.tatib import models as tatib
from multimedia.tatib.models import (
    MediaIdentity, MediaShare, ServiceEntry, ServiceEntryKind, TataIbadah,
)

try:
    from playwright.sync_api import expect
    from tests.e2e.browser import sync_playwright
    HAS_PLAYWRIGHT = True
except ImportError:
    HAS_PLAYWRIGHT = False


COMPANION = {}
_SLOW_PUT_STATE = {'enabled': False, 'started': threading.Event(),
                   'done': threading.Event(), 'bodies': {}}


def _reset_companion():
    COMPANION.clear()
    COMPANION.update({
        'files': [],
        'inspect_hold': None,
        'import_hold': None,
        'import_error': None,
        'inspect_seen': threading.Event(),
        'import_seen': threading.Event(),
        'imports': [],
    })


def _family(name):
    lower = (name or '').lower()
    if lower.endswith('.pdf'):
        return 'pdf'
    if lower.endswith(('.jpg', '.jpeg', '.png', '.gif', '.webp', '.bmp')):
        return 'image'
    if lower.endswith(('.mp3', '.wav', '.ogg', '.oga', '.flac', '.m4a')):
        return 'audio'
    if lower.endswith(('.mp4', '.webm', '.mov', '.avi')):
        return 'video'
    if lower.endswith(('.ppt', '.pptx')):
        return 'slides'
    return 'pdf'


def _record(name, payload):
    return {'sha256': hashlib.sha256(payload).hexdigest(), 'name': name,
            'family': _family(name), 'size': len(payload),
            'uploaded_at': '2026-12-29T12:00:00+00:00', 'unused_since': None,
            'delete_at': None}


@csrf_exempt
def _companion(request, rest):
    """The test's companion: a real endpoint the browser's bytes are sent to."""
    if request.method == 'OPTIONS':
        return HttpResponse(status=204)
    if rest == 'status':
        return JsonResponse({'connection': 'connected', 'file_count': len(COMPANION['files']),
                             'total_size': 0, 'retention': '30', 'write_token': 'test-token'})
    if rest in ('files', 'references'):
        return JsonResponse({'files': COMPANION['files']})
    if rest == 'settings':
        return JsonResponse({'retention': '30'})
    if rest == 'inspect':
        COMPANION['inspect_seen'].set()
        hold = COMPANION.get('inspect_hold')
        if hold is not None:
            hold.wait(20)
        name = request.headers.get('X-GKPS-Filename', 'file.pdf')
        return JsonResponse({**_record(name, request.body), 'reused': False, 'library': False})
    if rest == 'import':
        COMPANION['import_seen'].set()
        hold = COMPANION.get('import_hold')
        if hold is not None:
            hold.wait(30)
        error = COMPANION.get('import_error')
        if error:
            return JsonResponse({'error': error}, status=500)
        name = request.headers.get('X-GKPS-Filename', 'file.pdf')
        record = _record(name, request.body)
        COMPANION['imports'].append({'name': name, 'size': len(request.body),
                                     'sha256': record['sha256']})
        if not any(f['sha256'] == record['sha256'] for f in COMPANION['files']):
            COMPANION['files'].append(record)
        return JsonResponse({**record, 'reused': False, 'library': False})
    if rest == 'transfers' and request.method == 'GET':
        return JsonResponse({'transfers': [], 'retrying': []})
    return JsonResponse({'error': 'Not found'}, status=404)


@csrf_exempt
def _slow_put(request, key):
    _SLOW_PUT_STATE['started'].set()
    _SLOW_PUT_STATE['bodies'][key.rsplit('/', 1)[-1]] = request.body
    if _SLOW_PUT_STATE['enabled']:
        time.sleep(10)
    _SLOW_PUT_STATE['done'].set()
    return HttpResponse(status=200)


from multimedia.urls import urlpatterns as _app_urlpatterns  # noqa: E402

urlpatterns = [
    path('__companion__/v1/<path:rest>', _companion),
    path('__slow_put__/<path:key>/', _slow_put),
] + list(_app_urlpatterns)


# The page-side shim: companion calls go to this test's companion (same origin),
# and a fetch whose URL contains a held key waits for the test to release it.
PAGE_SHIM = """
(() => {
  const FROM = 'http://127.0.0.1:63174/v1';
  const TO = '__TO__';
  window.__gkpsGates = {};
  window.__gkpsHold = (key) => {
    const gate = {resolve: null, promise: null};
    gate.promise = new Promise((resolve) => { gate.resolve = resolve; });
    window.__gkpsGates[key] = gate;
  };
  window.__gkpsRelease = (key) => {
    const gate = window.__gkpsGates[key];
    if (gate) { delete window.__gkpsGates[key]; gate.resolve(); }
  };
  const nativeFetch = window.fetch.bind(window);
  window.fetch = function (input, init) {
    let url = typeof input === 'string' ? input : ((input && input.url) || '');
    if (url.indexOf(FROM) === 0) {
      url = TO + url.slice(FROM.length);
      input = typeof input === 'string' ? url : new Request(url, input);
    }
    const keys = Object.keys(window.__gkpsGates);
    for (let i = 0; i < keys.length; i += 1) {
      if (url.indexOf(keys[i]) !== -1) {
        const gate = window.__gkpsGates[keys[i]];
        return gate.promise.then(() => nativeFetch(input, init));
      }
    }
    return nativeFetch(input, init);
  };
  const nativeOpen = XMLHttpRequest.prototype.open;
  XMLHttpRequest.prototype.open = function (method, url) {
    if (typeof url === 'string' && url.indexOf(FROM) === 0) {
      url = TO + url.slice(FROM.length);
    }
    return nativeOpen.apply(this, arguments.length > 2
      ? [method, url].concat(Array.prototype.slice.call(arguments, 2))
      : [method, url]);
  };
  const uploadDesc = Object.getOwnPropertyDescriptor(XMLHttpRequest.prototype, 'upload');
  if (uploadDesc && uploadDesc.get) {
    Object.defineProperty(XMLHttpRequest.prototype, 'upload', {
      configurable: true,
      get: function () {
        const target = uploadDesc.get.call(this);
        if (!window.__gkpsNoLength || target.__gkpsPatched) return target;
        target.__gkpsPatched = true;
        Object.defineProperty(target, 'onprogress', {
          configurable: true,
          get: function () { return null; },
          set: function (fn) {
            target.addEventListener('progress', function () {
              fn.call(target, {lengthComputable: false, loaded: 0, total: 0});
            });
          }
        });
        return target;
      }
    });
  }
})();
"""


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage',
                   ROOT_URLCONF='tests.e2e.test_media_entry_save_progress')
class MediaEntrySaveProgressE2ETests(StaticLiveServerTestCase):
    JPEG = b'\xff\xd8\xff\xe0' + b'\x00' * 200 + b'\xff\xd9'
    PDF = b'%PDF-1.7\n1 0 obj\n<<>>\nendobj\n%%EOF\n'

    OFFLINE_TESTS = (
        'test_online_path_button_reads_saving_uploading_percent_saving',
        'test_unconfigured_dialog_names_the_missing_configuration_before_a_file_is_chosen',
        'test_unconfigured_save_attempt_is_refused_without_upload_or_entry',
        'test_configured_fallback_still_uploads_online_when_unreachable',
    )
    UNCONFIGURED_TESTS = (
        'test_unconfigured_dialog_names_the_missing_configuration_before_a_file_is_chosen',
        'test_unconfigured_save_attempt_is_refused_without_upload_or_entry',
    )

    def setUp(self):
        super().setUp()
        self.service = TataIbadah.objects.create(
            name='Ibadah Minggu', date=date(2026, 10, 18), is_active=True)
        _reset_companion()
        _SLOW_PUT_STATE.update({'enabled': False, 'started': threading.Event(),
                                'done': threading.Event(), 'bodies': {}})
        self.put_bodies = _SLOW_PUT_STATE['bodies']
        self.offline = self._testMethodName in self.OFFLINE_TESTS
        self.env_patch = None
        self.client_patch = None
        if self._testMethodName in self.UNCONFIGURED_TESTS:
            clean = {key: value for key, value in os.environ.items()
                     if not key.startswith('GKPS_R2_')}
            self.env_patch = patch.dict(os.environ, clean, clear=True)
            self.env_patch.start()
        elif self.offline:
            self.env_patch = patch.dict(os.environ, {
                'GKPS_R2_ACCOUNT_ID': 'testacct', 'GKPS_R2_BUCKET': 'test-bucket',
                'GKPS_R2_ACCESS_KEY_ID': 'testkey', 'GKPS_R2_SECRET_ACCESS_KEY': 'testsecret',
                'GKPS_R2_PREFIX': 'temporary-media/test'})
            self.env_patch.start()
            server_url = self.live_server_url
            bodies = self.put_bodies

            class FakeR2:
                def generate_presigned_url(self, operation, Params, ExpiresIn=0):
                    if _SLOW_PUT_STATE['enabled']:
                        return server_url + '/__slow_put__/' + Params['Key'] + '/'
                    return 'https://r2.test/' + Params['Key']

                def head_object(self, Bucket, Key):
                    return {'ContentLength': len(bodies[Key.rsplit('/', 1)[-1]])}

            self.client_patch = patch('multimedia.media_handoff.client', lambda: FakeR2())
            self.client_patch.start()
        if self._testMethodName in (
                'test_edit_save_shows_button_progress_and_check_state',
                'test_settled_fillin_saved_unchanged_is_not_relabelled'):
            old = MediaIdentity.objects.create(sha256='b' * 64, byte_count=2048, family='pdf',
                                               display_filename='service.pdf')
            self.old_entry = ServiceEntry.objects.create(
                tatib=self.service, order_number=1, kind=ServiceEntryKind.MEDIA, media=old,
                media_filename='service.pdf', title='Opening')
            COMPANION['files'].append({
                'sha256': 'b' * 64, 'name': 'service.pdf', 'family': 'pdf', 'size': 2048,
                'uploaded_at': '2026-12-20T12:00:00+00:00', 'unused_since': None,
                'delete_at': None})
        if self._testMethodName in ('test_chosen_file_cannot_be_replaced_while_saving',
                                   'test_file_controls_return_after_a_failed_save'):
            COMPANION['files'].append({
                'sha256': 'a' * 64, 'name': 'notes.pdf', 'family': 'pdf', 'size': 2048,
                'uploaded_at': '2026-12-20T12:00:00+00:00', 'unused_since': None,
                'delete_at': None})
        self.playwright = sync_playwright().start()
        try:
            self.browser = self.playwright.chromium.launch()
        except Exception as error:
            self.playwright.stop()
            if self.env_patch:
                self.env_patch.stop()
            if self.client_patch:
                self.client_patch.stop()
            raise unittest.SkipTest(f'playwright browser unavailable: {error}')

    def tearDown(self):
        for hold in ('inspect_hold', 'import_hold'):
            event = COMPANION.get(hold)
            if event is not None:
                event.set()
        self.browser.close()
        self.playwright.stop()
        if self.client_patch:
            self.client_patch.stop()
        if self.env_patch:
            self.env_patch.stop()
        super().tearDown()

    # ---- helpers -------------------------------------------------------

    def service_url(self):
        return reverse('web-tatib-service', args=[self.service.pk])

    def companion_page(self):
        page = self.browser.new_page(viewport={'width': 1440, 'height': 900})
        page.add_init_script(PAGE_SHIM.replace('__TO__', self.live_server_url + '/__companion__/v1'))
        page.goto(self.live_server_url + self.service_url())
        return page

    def offline_page(self, fail_put=False):
        page = self.browser.new_page(viewport={'width': 1440, 'height': 900})
        # offline: the companion URL is left as it is, so the route below aborts it
        page.add_init_script(PAGE_SHIM.replace('__TO__', 'http://127.0.0.1:63174/v1'))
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
        page.goto(self.live_server_url + self.service_url())
        return page

    def open_create(self, page):
        page.locator('[data-entry-open="media"]').first.dispatch_event('click')
        form = page.locator('form[data-media-create]')
        expect(form).to_be_visible()
        return form

    def choose(self, page, name, buffer, mime='application/octet-stream'):
        page.locator('[data-media-file]').set_input_files(
            {'name': name, 'mimeType': mime, 'buffer': buffer})

    def watch_save_label(self, page, form):
        """Record every label the Save button takes, across the page navigation."""
        labels = []
        page.expose_function('gkpsRecordLabel', lambda text: labels.append(text))
        page.evaluate("""() => {
            const btn = document.querySelector('#editorModal .editor__save');
            window.gkpsRecordLabel(btn.textContent.trim());
            new MutationObserver(() => window.gkpsRecordLabel(btn.textContent.trim()))
                .observe(btn, {childList: true, characterData: true, subtree: true});
        }""")
        return labels

    def wait_for_import_seen(self, page):
        deadline = time.time() + 15
        while not COMPANION['import_seen'].is_set() and time.time() < deadline:
            page.wait_for_timeout(50)
        self.assertTrue(COMPANION['import_seen'].is_set(), 'the import request never arrived')

    def wait_for_inspect_seen(self, page):
        deadline = time.time() + 15
        while not COMPANION['inspect_seen'].is_set() and time.time() < deadline:
            page.wait_for_timeout(50)
        self.assertTrue(COMPANION['inspect_seen'].is_set(), 'the inspect request never arrived')

    def db(self, fn):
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

    def media_entry_count(self):
        return self.db(lambda: ServiceEntry.objects.filter(
            tatib=self.service, kind=ServiceEntryKind.MEDIA).count())

    def wait_modal_closed(self, page):
        page.wait_for_function("() => !document.querySelector('#editorModal').open")

    # ---- the checking state (FR-017) -----------------------------------

    def test_checking_state_shows_the_chosen_file_until_the_check_answers(self):
        page = self.companion_page()
        form = self.open_create(page)
        hold = threading.Event()
        COMPANION['inspect_hold'] = hold
        self.choose(page, 'khotbah.pdf', self.PDF)
        self.wait_for_inspect_seen(page)
        checking = form.locator('[data-media-checking]')
        expect(checking).to_be_visible()
        expect(form.locator('[data-media-checking-name]')).to_have_text('khotbah.pdf')
        expect(form.locator('[data-media-checking-label]')).to_contain_text('Checking')
        expect(form.locator('[data-media-prompt]')).to_be_hidden()
        expect(form.locator('[data-media-selected]')).to_be_hidden()
        expect(form.locator('.editor__save')).to_be_disabled()
        hold.set()
        expect(form.locator('[data-media-selected-name]')).to_have_text('khotbah.pdf')
        expect(checking).to_be_hidden()
        expect(form.locator('.editor__save')).to_be_enabled()

    def test_second_file_during_a_check_replaces_the_first(self):
        page = self.companion_page()
        form = self.open_create(page)
        hold = threading.Event()
        COMPANION['inspect_hold'] = hold
        self.choose(page, 'first.pdf', self.PDF)
        expect(form.locator('[data-media-checking-name]')).to_have_text('first.pdf')
        self.choose(page, 'second.pdf', self.PDF)
        expect(form.locator('[data-media-checking-name]')).to_have_text('second.pdf')
        hold.set()
        expect(form.locator('[data-media-selected-name]')).to_have_text('second.pdf')
        expect(form.locator('[data-media-checking]')).to_be_hidden()
        expect(form.locator('.editor__save')).to_be_enabled()

    # ---- the Save button's own label (FR-001, FR-002) ------------------

    def test_save_button_label_changes_on_the_press_and_never_reads_save_again(self):
        page = self.companion_page()
        form = self.open_create(page)
        self.choose(page, 'khotbah.pdf', self.PDF)
        expect(form.locator('[data-media-selected-name]')).to_have_text('khotbah.pdf')
        expect(form.locator('.editor__save')).to_be_enabled()
        labels = self.watch_save_label(page, form)
        page.evaluate("window.__gkpsHold('/editor/media/register/')")
        hold = threading.Event()
        COMPANION['import_hold'] = hold
        form.locator('.editor__save').click()
        first = page.evaluate(
            "document.querySelector('#editorModal .editor__save').textContent.trim()")
        self.assertNotEqual(first, 'Save', 'the Save button still reads Save after the press')
        self.assertRegex(first, r'^(Saving…|Uploading… \d+%)$')
        self.wait_for_import_seen(page)
        hold.set()
        expect(form.locator('.editor__save')).to_have_text('Saving…')
        page.evaluate("window.__gkpsRelease('/editor/media/register/')")
        self.wait_modal_closed(page)
        page.wait_for_timeout(300)
        self.assertTrue(labels, 'no label reached the recorder')
        self.assertEqual(labels[0], 'Save', labels)
        working = [label for label in labels[1:] if label != 'Save']
        self.assertTrue(working, f'no working label was ever shown: {labels}')
        cut = len(labels) - 1
        while cut > 0 and labels[cut] == 'Save':
            cut -= 1
        self.assertNotIn('Save', labels[1:cut + 1],
                         f'Save came back while the save was still running: {labels}')

    def test_button_reads_uploading_percent_on_the_import_then_saving_while_registering(self):
        page = self.companion_page()
        form = self.open_create(page)
        self.choose(page, 'khotbah.pdf', self.PDF)
        expect(form.locator('[data-media-selected-name]')).to_have_text('khotbah.pdf')
        expect(form.locator('.editor__save')).to_be_enabled()
        page.evaluate("window.__gkpsHold('/editor/media/register/')")
        hold = threading.Event()
        COMPANION['import_hold'] = hold
        form.locator('.editor__save').click()
        self.wait_for_import_seen(page)
        expect(form.locator('.editor__save')).to_have_text(re.compile(r'^Uploading… \d+%$'))
        hold.set()
        expect(form.locator('.editor__save')).to_have_text('Saving…')
        page.evaluate("window.__gkpsRelease('/editor/media/register/')")
        self.wait_modal_closed(page)
        self.assertEqual(self.media_entry_count(), 1)
        self.assertEqual(COMPANION['imports'][0]['name'], 'khotbah.pdf')

    def test_button_reads_saving_when_the_length_is_not_computable(self):
        page = self.companion_page()
        form = self.open_create(page)
        self.choose(page, 'khotbah.pdf', self.PDF)
        expect(form.locator('[data-media-selected-name]')).to_have_text('khotbah.pdf')
        page.evaluate("window.__gkpsNoLength = true")
        page.evaluate("window.__gkpsHold('/editor/media/register/')")
        hold = threading.Event()
        COMPANION['import_hold'] = hold
        form.locator('.editor__save').click()
        self.wait_for_import_seen(page)
        expect(form.locator('.editor__save')).to_have_text('Saving…')
        hold.set()
        expect(form.locator('.editor__save')).to_have_text('Saving…')
        page.evaluate("window.__gkpsRelease('/editor/media/register/')")
        self.wait_modal_closed(page)
        self.assertEqual(self.media_entry_count(), 1)

    def test_online_path_button_reads_saving_uploading_percent_saving(self):
        page = self.offline_page()
        form = self.open_create(page)
        self.choose(page, 'choir.jpg', self.JPEG, 'image/jpeg')
        expect(form.locator('[data-media-selected-name]')).to_have_text('choir.jpg')
        expect(form.locator('.editor__save')).to_be_enabled()
        page.evaluate("window.__gkpsHold('/editor/media/register/')")
        _SLOW_PUT_STATE['enabled'] = True
        form.locator('.editor__save').click()
        expect(form.locator('.editor__save')).to_have_text('Saving…')
        page.evaluate("window.__gkpsRelease('/editor/media/register/')")
        deadline = time.time() + 10
        while not _SLOW_PUT_STATE['started'].is_set() and time.time() < deadline:
            page.wait_for_timeout(50)
        self.assertTrue(_SLOW_PUT_STATE['started'].is_set(), 'the slow PUT never started')
        expect(form.locator('.editor__save')).to_have_text(re.compile(r'^Uploading… \d+%$'))
        page.evaluate("window.__gkpsHold('/complete/')")
        deadline = time.time() + 15
        while not _SLOW_PUT_STATE['done'].is_set() and time.time() < deadline:
            page.wait_for_timeout(50)
        self.assertTrue(_SLOW_PUT_STATE['done'].is_set(), 'the slow PUT never finished')
        expect(form.locator('.editor__save')).to_have_text('Saving…')
        page.evaluate("window.__gkpsRelease('/complete/')")
        self.wait_modal_closed(page)
        self.assertEqual(self.media_entry_count(), 1)

    def test_no_progress_overlay_bar_or_spinner_is_added(self):
        page = self.companion_page()
        form = self.open_create(page)
        self.choose(page, 'khotbah.pdf', self.PDF)
        expect(form.locator('[data-media-selected-name]')).to_have_text('khotbah.pdf')
        expect(form.locator('.editor__save')).to_be_enabled()
        hold = threading.Event()
        COMPANION['import_hold'] = hold
        form.locator('.editor__save').click()
        self.wait_for_import_seen(page)
        expect(form.locator('.editor__save')).to_have_text(re.compile(r'^Uploading… \d+%$'))
        found = page.evaluate("""() => {
            const modal = document.querySelector('#editorModal');
            return {
                bars: modal.querySelectorAll('.editor__progress, progress, [role="progressbar"]').length,
                spinners: modal.querySelectorAll('.editor__loading-spinner, .editor-spinner').length,
                blocks: modal.querySelectorAll('.media-entry__saving, .editor__saving').length,
                inert: modal.querySelectorAll('[inert]').length
            };
        }""")
        self.assertEqual(found, {'bars': 0, 'spinners': 0, 'blocks': 0, 'inert': 0}, found)
        page.evaluate("window.__gkpsHold('/editor/media/register/')")
        hold.set()
        expect(form.locator('.editor__save')).to_have_text('Saving…')
        page.evaluate("window.__gkpsRelease('/editor/media/register/')")
        self.wait_modal_closed(page)

    # ---- the non-cancellable save (FR-003) -----------------------------

    def test_cancel_button_is_disabled_while_saving(self):
        page = self.companion_page()
        form = self.open_create(page)
        self.choose(page, 'khotbah.pdf', self.PDF)
        expect(form.locator('[data-media-selected-name]')).to_have_text('khotbah.pdf')
        expect(form.locator('.editor__cancel')).to_be_enabled()
        hold = threading.Event()
        COMPANION['import_hold'] = hold
        form.locator('.editor__save').click()
        self.wait_for_import_seen(page)
        expect(form.locator('.editor__cancel')).to_be_disabled()
        expect(form.locator('.editor__save')).to_be_disabled()
        hold.set()
        self.wait_modal_closed(page)

    def test_cancel_escape_and_backdrop_do_nothing_while_saving(self):
        page = self.companion_page()
        form = self.open_create(page)
        self.choose(page, 'khotbah.pdf', self.PDF)
        expect(form.locator('[data-media-selected-name]')).to_have_text('khotbah.pdf')
        hold = threading.Event()
        COMPANION['import_hold'] = hold
        form.locator('.editor__save').click()
        self.wait_for_import_seen(page)
        expect(form.locator('.editor__save')).to_have_text(re.compile(r'^Uploading… \d+%$'))
        # a Cancel click (dispatched at the element) starts nothing
        form.locator('.editor__cancel').dispatch_event('click')
        page.wait_for_timeout(120)
        self.assertEqual(page.locator('#mediaCancelUploadDialog[open]').count(), 0)
        self.assertTrue(page.locator('#editorModal').evaluate('modal => modal.open'))
        # a click on the modal's backdrop does nothing
        page.mouse.click(5, 5)
        page.wait_for_timeout(120)
        self.assertEqual(page.locator('#mediaCancelUploadDialog[open]').count(), 0)
        self.assertTrue(page.locator('#editorModal').evaluate('modal => modal.open'))
        # Escape does nothing
        page.keyboard.press('Escape')
        page.wait_for_timeout(120)
        self.assertEqual(page.locator('#mediaCancelUploadDialog[open]').count(), 0)
        self.assertTrue(page.locator('#editorModal').evaluate('modal => modal.open'))
        expect(form.locator('.editor__save')).to_have_text(re.compile(r'^Uploading… \d+%$'))
        hold.set()
        self.wait_modal_closed(page)
        self.assertEqual(self.media_entry_count(), 1)

    # ---- failure and success ends (FR-004) -----------------------------

    def test_failed_save_restores_the_save_button_and_names_the_cause(self):
        page = self.companion_page()
        form = self.open_create(page)
        self.choose(page, 'khotbah.pdf', self.PDF)
        expect(form.locator('[data-media-selected-name]')).to_have_text('khotbah.pdf')
        expect(form.locator('.editor__save')).to_be_enabled()
        COMPANION['import_error'] = 'The local library could not save the file.'
        form.locator('.editor__save').click()
        page.wait_for_selector('#mediaErrorDialog[open]')
        expect(page.locator('#mediaErrorTitle')).to_have_text('Could not save media')
        expect(page.locator('#mediaErrorMessage')).to_contain_text(
            'The local library could not save the file.')
        expect(form.locator('.editor__save')).to_have_text('Save')
        expect(form.locator('.editor__save')).to_be_enabled()
        expect(form.locator('[data-media-selected-name]')).to_have_text('khotbah.pdf')
        self.assertTrue(page.locator('#editorModal').evaluate('modal => modal.open'))
        self.assertEqual(self.media_entry_count(), 0)

    def test_successful_save_closes_the_modal(self):
        page = self.companion_page()
        form = self.open_create(page)
        self.choose(page, 'khotbah.pdf', self.PDF)
        expect(form.locator('[data-media-selected-name]')).to_have_text('khotbah.pdf')
        expect(form.locator('.editor__save')).to_be_enabled()
        form.locator('.editor__save').click()
        self.wait_modal_closed(page)
        expect(page.locator('.tatib__item--media').first).to_contain_text('khotbah.pdf')
        entry = self.db(lambda: ServiceEntry.objects.get(
            tatib=self.service, kind=ServiceEntryKind.MEDIA))
        self.assertEqual(entry.media_id, hashlib.sha256(self.PDF).hexdigest())
        self.assertEqual(COMPANION['imports'][0]['sha256'], hashlib.sha256(self.PDF).hexdigest())

    # ---- edit save (FR-005) --------------------------------------------

    def test_edit_save_shows_button_progress_and_check_state(self):
        page = self.companion_page()
        page.locator('[data-entry-edit]').first.dispatch_event('click')
        form = page.locator('form[data-entry-form="media"]')
        expect(form).to_be_visible()
        expect(form.locator('.editor__save')).to_be_enabled()
        hold = threading.Event()
        COMPANION['inspect_hold'] = hold
        self.choose(page, 'khotbah.pdf', self.PDF)
        expect(form.locator('[data-media-checking-name]')).to_have_text('khotbah.pdf')
        hold.set()
        expect(form.locator('[data-media-selected-name]')).to_have_text('khotbah.pdf')
        expect(form.locator('.editor__save')).to_be_enabled()
        import_hold = threading.Event()
        COMPANION['import_hold'] = import_hold
        COMPANION['import_seen'].clear()
        form.locator('.editor__save').click()
        self.wait_for_import_seen(page)
        expect(form.locator('.editor__save')).to_have_text(re.compile(r'^Uploading… \d+%$'))
        import_hold.set()
        self.wait_modal_closed(page)
        entry = self.db(lambda: ServiceEntry.objects.get(pk=self.old_entry.pk))
        self.assertEqual(entry.media_id, hashlib.sha256(self.PDF).hexdigest())
        self.assertEqual(entry.title, 'Opening')

    def test_settled_fillin_saved_unchanged_is_not_relabelled(self):
        """A settled fill-in reopened and saved unchanged moves no bytes: no working label."""
        template = tatib.TataIbadah.objects.create(name='Skeleton', is_active=True)
        slot = tatib.ServiceEntry.objects.create(
            tatib=template, kind=tatib.ServiceEntryKind.FILL_IN,
            fill_kind=tatib.SlotKind.MEDIA, title='Tayangan', order_number=1)
        media = tatib.MediaIdentity.objects.create(
            sha256='e' * 64, byte_count=2048, family='image', display_filename='banner.png')
        sample = {'sha256': media.sha256, 'name': 'banner.png', 'family': 'image', 'size': 2048,
                  'uploaded_at': '2026-12-01T00:00:00+00:00'}
        page = self.browser.new_page(viewport={'width': 1440, 'height': 900})
        page.route('http://127.0.0.1:63174/**', lambda route: route.fulfill(
            status=200, content_type='application/json',
            body=json.dumps({'files': [sample]} if route.request.url.endswith('/files')
                            else {'error': 'Not found'}),
            headers={'Access-Control-Allow-Origin': self.live_server_url}))
        url = self.live_server_url + reverse('web-tatib-service', args=[template.pk])
        page.goto(url)
        page.wait_for_timeout(400)
        record = {'v': 2, 'step': 1, 'name': '', 'date': '', 'savedAt': 0,
                  'settled': {str(slot.pk): {'label': 'banner.png · Image', 'data': {
                      'kind': [str(int(tatib.ServiceEntryKind.MEDIA))], 'title': ['Tayangan'],
                      'media': [media.sha256], 'media_filename': ['banner.png']}}}}
        page.evaluate("""([key, record]) => {
            record.savedAt = Date.now();
            localStorage.setItem(key, JSON.stringify(record));
        }""", ['gkps:generate:' + str(template.pk), record])
        page.click('[data-generate-open]')
        expect(page.locator('#generateModal')).to_be_visible()
        page.click('[data-slot-row="%d"] [data-slot-action]' % slot.pk)
        form = page.locator('#editorContent form')
        expect(form).to_be_visible()
        expect(page.locator('#editorContent .editor__save')).to_be_enabled()
        labels = self.watch_save_label(page, form)
        page.click('#editorContent .editor__save')
        expect(page.locator('#editorModal')).to_be_hidden()
        page.wait_for_timeout(300)
        self.assertEqual([label for label in labels if label != 'Save'], [],
                         f'the no-byte save relabelled the button: {labels}')


    # ---- the file cannot be replaced while saving (FR-018) -------------

    def test_chosen_file_cannot_be_replaced_while_saving(self):
        page = self.companion_page()
        form = self.open_create(page)
        self.choose(page, 'khotbah.pdf', self.PDF)
        expect(form.locator('[data-media-selected-name]')).to_have_text('khotbah.pdf')
        expect(form.locator('.editor__save')).to_be_enabled()
        hold = threading.Event()
        COMPANION['import_hold'] = hold
        form.locator('.editor__save').click()
        self.wait_for_import_seen(page)
        expect(form.locator('.editor__save')).to_have_text(re.compile(r'^Uploading… \d+%$'))
        for index in range(form.locator('[data-media-choose]').count()):
            expect(form.locator('[data-media-choose]').nth(index)).to_be_disabled()
        expect(page.locator('[data-media-file]')).to_be_disabled()
        form.locator('[data-media-tab-button="library"]').click()
        rows = form.locator('[data-media-library-list] [data-media-hash]')
        expect(rows).to_have_count(1)
        expect(rows.first).to_be_disabled()
        # a forced click on the disabled row replaces nothing
        rows.first.dispatch_event('click')
        page.wait_for_timeout(120)
        self.assertEqual(rows.first.get_attribute('aria-selected'), 'false')
        # a dropped file is ignored
        page.evaluate("""() => {
            const drop = document.querySelector('#editorModal [data-media-drop]');
            const transfer = new DataTransfer();
            transfer.items.add(new File(['%PDF-1.7 dropped'], 'dropped.pdf', {type: 'application/pdf'}));
            drop.dispatchEvent(new DragEvent('drop', {bubbles: true, cancelable: true, dataTransfer: transfer}));
        }""")
        page.wait_for_timeout(120)
        self.assertTrue(page.locator('#editorModal [data-media-checking]').evaluate('el => el.hidden'))
        form.locator('[data-media-tab-button="upload"]').click()
        expect(form.locator('[data-media-selected-name]')).to_have_text('khotbah.pdf')
        expect(form.locator('.editor__save')).to_have_text(re.compile(r'^Uploading… \d+%$'))
        hold.set()
        self.wait_modal_closed(page)
        entry = self.db(lambda: ServiceEntry.objects.get(
            tatib=self.service, kind=ServiceEntryKind.MEDIA))
        self.assertEqual(entry.media_id, hashlib.sha256(self.PDF).hexdigest())

    def test_file_controls_return_after_a_failed_save(self):
        page = self.companion_page()
        form = self.open_create(page)
        self.choose(page, 'khotbah.pdf', self.PDF)
        expect(form.locator('[data-media-selected-name]')).to_have_text('khotbah.pdf')
        hold = threading.Event()
        COMPANION['import_hold'] = hold
        COMPANION['import_error'] = 'The local library could not save the file.'
        form.locator('.editor__save').click()
        self.wait_for_import_seen(page)
        expect(form.locator('[data-media-choose]').last).to_be_disabled()
        hold.set()
        page.wait_for_selector('#mediaErrorDialog[open]')
        page.locator('#mediaErrorClose').click()
        expect(form.locator('[data-media-choose]').last).to_be_enabled()
        expect(page.locator('[data-media-file]')).to_be_enabled()
        expect(form.locator('.editor__cancel')).to_be_enabled()
        form.locator('[data-media-tab-button="library"]').click()
        rows = form.locator('[data-media-library-list] [data-media-hash]')
        expect(rows).to_have_count(1)
        expect(rows.first).to_be_enabled()

    # ---- companion unreachable: the configuration is named (FR-013) ----

    def test_unconfigured_dialog_names_the_missing_configuration_before_a_file_is_chosen(self):
        page = self.offline_page()
        form = self.open_create(page)
        expect(form.locator('[data-media-note]')).to_contain_text('not configured')
        expect(form.locator('[data-media-note]')).not_to_contain_text('seven days')
        form.locator('[data-media-tab-button="library"]').click()
        expect(form.locator('[data-media-library-list]')).to_contain_text('not configured')
        expect(form.locator('[data-media-library-list]')).not_to_contain_text('seven days')

    def test_unconfigured_save_attempt_is_refused_without_upload_or_entry(self):
        page = self.offline_page()
        requests = []
        page.on('request', lambda request: requests.append(request.url))
        form = self.open_create(page)
        expect(form.locator('[data-media-note]')).to_contain_text('not configured')
        self.choose(page, 'choir.jpg', self.JPEG, 'image/jpeg')
        expect(form.locator('[data-media-selected-name]')).to_have_text('choir.jpg')
        expect(form.locator('[data-media-note]')).to_contain_text('not configured')
        expect(form.locator('[data-media-note]')).not_to_contain_text('seven days')
        expect(form.locator('.editor__save')).to_be_enabled()
        form.locator('.editor__save').click()
        page.wait_for_selector('#mediaErrorDialog[open]')
        expect(page.locator('#mediaErrorTitle')).to_have_text('Online sharing is not configured')
        # the config read (FR-013) is the only cloud request; no begin/complete/download is made
        self.assertEqual([url for url in requests if '/media-library/cloud/' in url and not url.endswith('/cloud/config/')], [])
        self.assertEqual(self.media_entry_count(), 0)
        self.assertEqual(self.db(lambda: MediaIdentity.objects.count()), 0)

    def test_configured_fallback_still_uploads_online_when_unreachable(self):
        page = self.offline_page()
        form = self.open_create(page)
        self.choose(page, 'choir.jpg', self.JPEG, 'image/jpeg')
        expect(form.locator('[data-media-selected-name]')).to_have_text('choir.jpg')
        expect(form.locator('[data-media-note]')).to_contain_text('shared online for seven days')
        expect(form.locator('.editor__save')).to_be_enabled()
        form.locator('.editor__save').click()
        self.wait_modal_closed(page)
        expect(page.locator('.tatib__item--media').first).to_contain_text('choir.jpg')
        sha = hashlib.sha256(self.JPEG).hexdigest()
        entry = self.db(lambda: ServiceEntry.objects.get(
            tatib=self.service, kind=ServiceEntryKind.MEDIA))
        self.assertEqual(entry.media_id, sha)
        self.assertEqual(self.put_bodies.get(sha), self.JPEG)
        self.assertEqual(self.db(lambda: MediaShare.objects.get(pk=sha).status), 'available')

    # ---- companion reachable: the local path is unchanged (FR-015) ----

    def test_reachable_local_path_is_unchanged(self):
        page = self.companion_page()
        requests = []
        page.on('request', lambda request: requests.append(request.url))
        form = self.open_create(page)
        self.choose(page, 'khotbah.pdf', self.PDF)
        expect(form.locator('[data-media-selected-name]')).to_have_text('khotbah.pdf')
        expect(form.locator('[data-media-note]')).to_contain_text('copied to this computer')
        expect(form.locator('.editor__save')).to_be_enabled()
        form.locator('.editor__save').click()
        self.wait_modal_closed(page)
        sha = hashlib.sha256(self.PDF).hexdigest()
        entry = self.db(lambda: ServiceEntry.objects.get(
            tatib=self.service, kind=ServiceEntryKind.MEDIA))
        self.assertEqual(entry.media_id, sha)
        self.assertEqual(COMPANION['imports'], [{'name': 'khotbah.pdf', 'size': len(self.PDF),
                                                 'sha256': sha}])
        self.assertEqual([url for url in requests if '/media-library/cloud/' in url], [])
        self.assertEqual(self.media_entry_count(), 1)

    def test_closing_the_dialog_during_the_check_asks_for_confirmation(self):
        """Spec 320: the companion-path check is still cancellable — closing asks first,
        Keep returns, and confirming abandons the check without an entry."""
        page = self.companion_page()
        form = self.open_create(page)
        hold = threading.Event()
        COMPANION['inspect_hold'] = hold
        self.choose(page, 'khotbah.pdf', self.PDF)
        self.wait_for_inspect_seen(page)
        expect(form.locator('[data-media-checking]')).to_be_visible()
        form.locator('.editor__cancel').click()
        page.wait_for_selector('#mediaCancelUploadDialog[open]')
        self.assertTrue(page.locator('#editorModal').evaluate('modal => modal.open'))
        page.locator('#mediaCancelUploadKeep').click()
        self.assertEqual(page.locator('#mediaCancelUploadDialog[open]').count(), 0)
        self.assertTrue(page.locator('#editorModal').evaluate('modal => modal.open'))
        page.keyboard.press('Escape')
        page.wait_for_selector('#mediaCancelUploadDialog[open]')
        page.locator('#mediaCancelUploadYes').click()
        self.wait_modal_closed(page)
        hold.set()
        page.wait_for_timeout(300)
        self.assertEqual(page.locator('#mediaErrorDialog[open]').count(), 0)
        self.assertEqual(self.media_entry_count(), 0)
