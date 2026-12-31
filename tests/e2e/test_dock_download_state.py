"""Spec 323 US1/US2 — the download-state mark on every media entry and the automatic
download of every media entry's file.

The companion's HTTP answers are fixtures (page.route on the loopback companion origin)
and the cloud manifest/permission endpoints are fixtures too; the dock page, the
projector island and the service freshness endpoint are the live server's own.
"""

import json
import time
import unittest
from datetime import date, timedelta

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import override_settings, tag

from multimedia.tatib import models as tatib

try:
    from tests.e2e.browser import sync_playwright

    HAS_PLAYWRIGHT = True
except ImportError:  # pragma: no cover - depends on environment
    HAS_PLAYWRIGHT = False

CORS = {
    'Access-Control-Allow-Origin': '*',
    'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
    'Access-Control-Allow-Headers': 'Content-Type, X-GKPS-Media-Token',
}


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class DockDownloadStateE2ETests(StaticLiveServerTestCase):
    def setUp(self):
        super().setUp()
        self.service = tatib.TataIbadah.objects.create(
            name='Ibadah Pagi', date=date.today() + timedelta(days=3), is_active=True)
        self.identities = {}
        for key, family, filename, order in (
                ('a', 'image', 'foto.png', 2), ('b', 'video', 'video.mp4', 3),
                ('c', 'pdf', 'liturgi.pdf', 4)):
            ident = tatib.MediaIdentity.objects.create(
                sha256=key * 64, byte_count=1000, family=family, display_filename=filename)
            self.identities[key] = ident
            tatib.ServiceEntry.objects.create(
                tatib=self.service, order_number=order, kind=tatib.ServiceEntryKind.MEDIA,
                media=ident, media_filename=filename)
        tatib.ServiceEntry.objects.create(
            tatib=self.service, order_number=1, kind=tatib.ServiceEntryKind.TEXT,
            title='Salam', text='Baris Salam pagi')
        self.companion = {
            'down': False, 'files_ok': True, 'hits': 0, 'posts': [], 'syncs': [],
            'files': [], 'transfers': [], 'retrying': [], 'next_id': 1, 'auto_add': True,
        }
        self.manifest = []
        self._playwright = sync_playwright().start()
        try:
            self.browser = self._playwright.chromium.launch()
        except Exception as error:  # pragma: no cover
            self._playwright.stop()
            raise unittest.SkipTest(f'playwright browser unavailable: {error}')

    def tearDown(self):
        self.browser.close()
        self._playwright.stop()
        super().tearDown()

    # ---------- fixtures and routes -------------------------------------------

    def _mf(self, key):
        ident = self.identities[key]
        return {'sha256': ident.sha256, 'name': ident.display_filename,
                'family': ident.family, 'size': ident.byte_count,
                'expires_at': '2027-01-10T00:00:00+00:00', 'eligible_until': '2027-01-03'}

    def _tr(self, job, key, status='active', size=1000, done=0, error=''):
        return {'id': job, 'sha256': self.identities[key].sha256, 'direction': 'download',
                'name': '', 'size': size, 'bytes_done': done, 'status': status,
                'automatic': 1, 'error': error, 'started_at': '2026-12-31T00:00:00+00:00',
                'source_url': None}

    def _companion_route(self, route):
        req = route.request
        url = req.url

        def ok(payload, status=200):
            return route.fulfill(status=status, content_type='application/json',
                                 headers=CORS, body=json.dumps(payload))
        if req.method == 'OPTIONS':
            return route.fulfill(status=204, headers=CORS)
        if self.companion['down']:
            return ok({'error': 'down'}, 503)
        if url.endswith('/v1/status'):
            return ok({'write_token': 'test-token'})
        if url.endswith('/v1/files'):
            self.companion['hits'] += 1
            if not self.companion['files_ok']:
                return ok({'error': 'unavailable'}, 503)
            return ok({'files': self.companion['files']})
        if url.endswith('/v1/transfers'):
            self.companion['hits'] += 1
            if req.method == 'POST':
                body = json.loads(req.post_data or '{}')
                self.companion['posts'].append(body)
                job = self.companion['next_id']
                self.companion['next_id'] += 1
                if (body.get('direction') == 'download' and body.get('automatic')
                        and self.companion.get('auto_add', True)):
                    self.companion['transfers'].append({
                        'id': job, 'sha256': body.get('sha256'), 'direction': 'download',
                        'name': body.get('name', ''), 'size': int(body.get('size') or 0),
                        'bytes_done': 0, 'status': 'active', 'automatic': 1,
                        'started_at': '2026-12-31T00:00:00+00:00', 'source_url': None})
                return ok({'job_id': job})
            return ok({'transfers': self.companion['transfers'],
                       'retrying': self.companion['retrying']})
        if url.endswith('/v1/auto-downloads/sync'):
            self.companion['syncs'].append(json.loads(req.post_data or '{}'))
            return ok({'synced': True})
        return ok({'error': 'not found'}, 404)

    def _manifest_route(self, route):
        return route.fulfill(status=200, content_type='application/json',
                             body=json.dumps({'files': self.manifest}))

    def _permission_route(self, route):
        sha = route.request.url.split('/cloud/')[1].split('/')[0]
        return route.fulfill(status=200, content_type='application/json', body=json.dumps({
            'url': 'https://acct.r2.cloudflarestorage.com/bucket/x',
            'sha256': sha, 'name': 'f', 'size': 1000, 'family': 'image',
            'expires_at': '2027-01-10T00:00:00+00:00'}))

    def _context(self, **kwargs):
        context = self.browser.new_context(viewport={'width': 1440, 'height': 900}, **kwargs)
        context.route('http://127.0.0.1:63174/**', self._companion_route)
        context.route('**/media-library/cloud/manifest/', self._manifest_route)
        context.route('**/media-library/cloud/*/download/', self._permission_route)
        return context

    def _dock(self, context):
        page = context.new_page()
        page.goto(self.live_server_url + '/obs/dock', wait_until='domcontentloaded')
        page.wait_for_selector('.servicerow', state='attached')
        return page

    def _open_service(self, page, name='Ibadah Pagi'):
        page.locator(f'.servicerow[data-name="{name}"]').first.click()
        page.wait_for_selector('.entryrow')

    def _mark(self, page, index):
        return page.locator(f'.entryli[data-index="{index}"] .entryrow .entrydl')

    def _wait_mark(self, page, index, state, timeout=8000):
        page.wait_for_function(
            """([index, state]) => {
                 const m = document.querySelector(
                   '.entryli[data-index="' + index + '"] .entryrow .entrydl');
                 return !!(m && m.dataset.state === state);
               }""", arg=[index, state], timeout=timeout)

    def _wait_until(self, page, predicate, timeout=8.0):
        deadline = time.time() + timeout
        while time.time() < deadline:
            if predicate():
                return True
            page.wait_for_timeout(150)
        return predicate()

    def _fresh_marks(self, context):
        dock = self._dock(context)
        self._open_service(dock)
        return dock

    # ---------- US1: a media entry tells whether its file is available ---------

    def test_states_at_rest_mark_available_online_missing(self):
        self.companion['files'] = [{'sha256': self.identities['a'].sha256}]
        self.companion['auto_add'] = False   # an online file stays online until the companion acts
        self.manifest = [self._mf('b')]
        context = self._context()
        dock = self._fresh_marks(context)
        self._wait_mark(dock, 1, 'available')
        self._wait_mark(dock, 2, 'online')
        self._wait_mark(dock, 3, 'missing')
        self.assertIn('Available on this computer', self._mark(dock, 1).get_attribute('title'))
        self.assertIn('Available online', self._mark(dock, 2).get_attribute('title'))
        self.assertIn('Not available', self._mark(dock, 3).get_attribute('title'))
        context.close()

    def test_unknown_when_companion_unreachable(self):
        self.companion['down'] = True
        context = self._context()
        dock = self._fresh_marks(context)
        self._wait_mark(dock, 1, 'unknown')
        self.assertEqual(self._mark(dock, 1).get_attribute('title'), 'Local library unavailable')
        self._wait_mark(dock, 3, 'unknown')
        context.close()

    def test_two_entries_same_sha_show_same_state(self):
        tatib.ServiceEntry.objects.create(
            tatib=self.service, order_number=5, kind=tatib.ServiceEntryKind.MEDIA,
            media=self.identities['a'], media_filename='foto.png')
        self.companion['files'] = [{'sha256': self.identities['a'].sha256}]
        context = self._context()
        dock = self._fresh_marks(context)
        self._wait_mark(dock, 1, 'available')
        self._wait_mark(dock, 4, 'available')
        self.assertEqual(self._mark(dock, 1).get_attribute('title'),
                         self._mark(dock, 4).get_attribute('title'))
        context.close()

    def test_only_media_entries_carry_the_mark(self):
        tatib.ServiceEntry.objects.create(
            tatib=self.service, order_number=6, kind=tatib.ServiceEntryKind.SECTION_BREAK,
            title='EOS')
        context = self._context()
        dock = self._fresh_marks(context)
        self._wait_mark(dock, 1, 'missing')
        self.assertEqual(dock.locator('.entryrow .entrydl').count(), 3)
        self.assertEqual(dock.locator('.entryli[data-index="0"] .entrydl').count(), 0)
        self.assertEqual(dock.locator('.entryli[data-index="4"] .entrydl').count(), 0)
        context.close()

    def test_slow_companion_never_shows_missing(self):
        self.companion['files_ok'] = False
        self.manifest = [self._mf('b')]
        context = self._context()
        dock = self._fresh_marks(context)
        self._wait_mark(dock, 1, 'unknown')
        self.assertNotEqual(self._mark(dock, 1).get_attribute('data-state'), 'missing')
        self.companion['files_ok'] = True
        self._wait_mark(dock, 1, 'missing', timeout=9000)
        context.close()

    # ---------- US2: auto-download and progress -------------------------------

    def test_auto_download_asked_for_every_media_entry(self):
        self.manifest = [self._mf('a'), self._mf('b'), self._mf('c')]
        context = self._context()
        dock = self._fresh_marks(context)
        wanted = {self.identities[k].sha256 for k in ('a', 'b', 'c')}
        self.assertTrue(self._wait_until(
            dock, lambda: {p.get('sha256') for p in self.companion['posts']} >= wanted),
            'not every media entry was asked to download: %r' % self.companion['posts'])
        self.assertTrue(all(p.get('automatic') is True and p.get('direction') == 'download'
                            for p in self.companion['posts']))
        self.assertEqual(len(self.companion['posts']), 3)
        self.assertTrue(self.companion['syncs'], 'the manifest hashes were never synced')
        self.assertEqual({h for h in self.companion['syncs'][-1]['hashes']}, wanted)
        self._wait_mark(dock, 1, 'downloading')
        self._wait_mark(dock, 2, 'downloading')
        self._wait_mark(dock, 3, 'downloading')
        context.close()

    def test_progress_moves_in_place_on_the_same_row(self):
        self.manifest = []
        self.companion['transfers'] = [self._tr(1, 'b', size=1000, done=0)]
        context = self._context()
        dock = self._fresh_marks(context)
        self._wait_mark(dock, 2, 'downloading')
        self.assertEqual(self._mark(dock, 2).get_attribute('data-progress'), '0%')
        self.assertEqual(self._mark(dock, 2).get_attribute('title'), 'Downloading 0%')
        dock.evaluate("""() => {
          document.querySelector('.entryli[data-index="2"] .entryrow').dataset.probe = 'stay';
        }""")
        self.companion['transfers'][0]['bytes_done'] = 250
        dock.wait_for_function("""() => {
          const m = document.querySelector('.entryli[data-index="2"] .entryrow .entrydl');
          return m && m.getAttribute('title') === 'Downloading 25%';
        }""", timeout=9000)
        self.assertEqual(self._mark(dock, 2).get_attribute('data-progress'), '25%')
        probe = dock.evaluate("""() => document.querySelector(
          '.entryli[data-index="2"] .entryrow').dataset.probe""")
        self.assertEqual(probe, 'stay', 'the row was rebuilt when the progress moved')
        # size 0 — the indeterminate downloading state.
        self.companion['transfers'][0]['size'] = 0
        self.companion['transfers'][0]['bytes_done'] = 0
        dock.wait_for_function("""() => {
          const m = document.querySelector('.entryli[data-index="2"] .entryrow .entrydl');
          return m && m.dataset.progress === 'indeterminate';
        }""", timeout=9000)
        self.assertIn('is-indeterminate', self._mark(dock, 2).get_attribute('class'))
        self.assertEqual(self._mark(dock, 2).get_attribute('title'), 'Downloading')
        context.close()

    def test_completion_turns_the_mark_available(self):
        self.manifest = []
        self.companion['transfers'] = [self._tr(1, 'b', size=1000, done=500)]
        context = self._context()
        dock = self._fresh_marks(context)
        self._wait_mark(dock, 2, 'downloading')
        self.companion['transfers'][0].update({'status': 'completed', 'bytes_done': 1000})
        self.companion['files'] = [{'sha256': self.identities['b'].sha256}]
        self._wait_mark(dock, 2, 'available', timeout=9000)
        self.assertIn('Available on this computer', self._mark(dock, 2).get_attribute('title'))
        context.close()

    def test_retrying_failed_and_online_gone_states(self):
        # retrying: an automatic download pending its next attempt.
        self.manifest = []
        self.companion['retrying'] = [{'sha256': self.identities['b'].sha256,
                                       'next_attempt': '2026-12-31T00:00:30+00:00'}]
        context = self._context()
        dock = self._fresh_marks(context)
        self._wait_mark(dock, 2, 'downloading')
        self.assertEqual(self._mark(dock, 2).get_attribute('title'), 'Downloading (retrying)')
        context.close()
        # failed with no retry pending.
        self.companion = {'down': False, 'files_ok': True, 'hits': 0, 'posts': [],
                          'syncs': [], 'files': [], 'retrying': [], 'next_id': 9,
                          'auto_add': True,
                          'transfers': [self._tr(5, 'c', status='failed', error='HTTP 404')]}
        self.manifest = []
        context = self._context()
        dock = self._fresh_marks(context)
        self._wait_mark(dock, 3, 'failed')
        self.assertIn('Download failed: HTTP 404', self._mark(dock, 3).get_attribute('title'))
        context.close()
        # online gone, not local: not available.
        self.companion = {'down': False, 'files_ok': True, 'hits': 0, 'posts': [],
                          'syncs': [], 'files': [], 'transfers': [], 'retrying': [],
                          'next_id': 20, 'auto_add': True}
        context = self._context()
        dock = self._fresh_marks(context)
        self._wait_mark(dock, 1, 'missing')
        context.close()

    def test_live_entry_follows_the_same_transfer(self):
        self.manifest = []
        self.companion['transfers'] = [self._tr(1, 'b', size=1000, done=0)]
        context = self._context()
        dock = self._fresh_marks(context)
        self._wait_mark(dock, 2, 'downloading')
        # Make the media entry live: expand its block and click its screen row.
        dock.locator('.entryli[data-index="2"] .entryrow').click()
        dock.wait_for_function("""() => {
          const inner = document.querySelector('.entryli[data-index="2"] .entryinner');
          return inner && inner.classList.contains('is-open');
        }""")
        dock.locator('.entryli[data-index="2"] .screenerow').first.click()
        dock.wait_for_function(
            "() => { const s = JSON.parse(localStorage.getItem('gkps-display') || 'null');"
            " return s && s.service === %d; }" % self.service.pk)
        self._wait_mark(dock, 2, 'downloading')
        self.companion['transfers'][0].update({'status': 'completed', 'bytes_done': 1000})
        self.companion['files'] = [{'sha256': self.identities['b'].sha256}]
        self._wait_mark(dock, 2, 'available', timeout=9000)
        context.close()

    def test_replaced_file_reevaluates_the_mark(self):
        self.companion['files'] = [{'sha256': self.identities['a'].sha256}]
        context = self._context()
        dock = self._fresh_marks(context)
        self._wait_mark(dock, 1, 'available')
        fresh = tatib.MediaIdentity.objects.create(
            sha256='d' * 64, byte_count=1000, family='image', display_filename='foto2.png')
        entry = tatib.ServiceEntry.objects.get(tatib=self.service,
                                               order_number=2)
        entry.media = fresh
        entry.save()
        dock.evaluate("""() => { const c = new BroadcastChannel('gkps-service-display');
            c.postMessage({type: 'update'}); c.close(); }""")
        self._wait_mark(dock, 1, 'missing', timeout=9000)
        context.close()

    def test_cancelled_transfer_returns_to_online(self):
        self.manifest = [self._mf('b')]
        self.companion['auto_add'] = False
        self.companion['transfers'] = [self._tr(3, 'b', status='cancelled', done=100)]
        context = self._context()
        dock = self._fresh_marks(context)
        self._wait_mark(dock, 2, 'online')
        context.close()

    def test_hidden_page_stops_the_marks_poll(self):
        self.manifest = []
        self.companion['transfers'] = [self._tr(1, 'b', size=1000, done=0)]
        context = self._context()
        dock = self._fresh_marks(context)
        self._wait_mark(dock, 2, 'downloading')
        dock.evaluate("() => Object.defineProperty(document, 'hidden', "
                      "{value: true, configurable: true})")
        dock.wait_for_timeout(300)
        before = self.companion['hits']
        dock.wait_for_timeout(2600)
        self.assertEqual(self.companion['hits'], before,
                         'the companion was polled while the page was hidden')
        dock.evaluate("() => delete document.hidden")
        self.assertTrue(self._wait_until(
            dock, lambda: self.companion['hits'] > before, timeout=6.0),
            'the poll did not resume when the page became visible')
        context.close()

    def test_no_media_entries_no_auto_download(self):
        other = tatib.TataIbadah.objects.create(
            name='Ibadah Sore', date=date.today() + timedelta(days=4), is_active=True)
        tatib.ServiceEntry.objects.create(
            tatib=other, order_number=1, kind=tatib.ServiceEntryKind.TEXT,
            title='Salam', text='Baris sore')
        self.manifest = [self._mf('a')]
        context = self._context()
        dock = self._dock(context)
        self._open_service(dock, 'Ibadah Sore')
        self.assertEqual(dock.locator('.entrydl').count(), 0)
        dock.wait_for_timeout(600)
        before = self.companion['hits']
        dock.wait_for_timeout(2400)
        self.assertEqual(self.companion['posts'], [])
        self.assertEqual(self.companion['syncs'], [])
        self.assertEqual(self.companion['hits'], before, 'marks polled with no media entries')
        context.close()

    def test_mark_without_local_or_online_asks_no_download(self):
        context = self._context()
        dock = self._fresh_marks(context)
        self._wait_mark(dock, 1, 'missing')
        self._wait_mark(dock, 3, 'missing')
        dock.wait_for_timeout(800)
        self.assertEqual(self.companion['posts'], [])
        context.close()
