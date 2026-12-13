"""Link downloads (spec 284): parse, choice, streaming cap, import, and refusals."""

import hashlib
import io
import threading
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.test import TestCase

from multimedia.local_link_downloads import (
    InvalidLink,
    LinkCancelled,
    LinkDownloadError,
    choose_format,
    download_youtube_streams,
    google_download_url,
    classify_link,
    drive_download_url,
    fetch_link_file,
    parse_link,
    plain_filename,
    stream_to_file,
    validate_public_https,
)
from multimedia.local_media import LocalLibrary

PDF = b'%PDF-1.7\n1 0 obj\n<<>>\nendobj\n%%EOF\n'
PUBLIC = lambda host: ['93.184.216.34']  # noqa: E731 - test resolver


class FakeResponse:
    def __init__(self, body, headers=None, url='https://cdn.example.org/file'):
        self._stream = io.BytesIO(body)
        self.headers = headers or {}
        self._url = url

    def read(self, size=-1):
        return self._stream.read(size)

    def geturl(self):
        return self._url

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


class FakeOpener:
    """Maps URL -> bytes (or a zero-arg body factory); records every opened URL."""

    def __init__(self, bodies):
        self.bodies = bodies
        self.opened = []

    def open(self, request, timeout=None):
        url = request.full_url if hasattr(request, 'full_url') else str(request)
        self.opened.append(url)
        body = self.bodies[url]
        if callable(body):
            body = body()
        return FakeResponse(body, url=url)


def youtube_info(formats, **overrides):
    info = {'title': 'Pujian Penyembahan', 'duration': 240, 'formats': formats}
    info.update(overrides)
    return info


def fmt(format_id, ext, height=None, fps=None, vcodec='avc1.640028', acodec='none',
        filesize=None, tbr=None, abr=None):
    row = {'format_id': str(format_id), 'ext': ext, 'url': f'https://rr.example/{format_id}',
           'vcodec': vcodec, 'acodec': acodec, 'height': height, 'fps': fps,
           'filesize': filesize, 'tbr': tbr, 'abr': abr}
    return row


class LinkValidationTests(TestCase):
    def test_only_public_https_without_credentials_passes(self):
        validate_public_https('https://example.org/file.mp4', resolver=PUBLIC)
        validate_public_https('https://93.184.216.34/file.mp4', resolver=PUBLIC)

    def test_non_https_credentialed_and_malformed_urls_are_refused(self):
        for url in ('http://example.org/f.mp4', 'ftp://example.org/f',
                    'https://user:pass@example.org/f', 'https://user@example.org/f',
                    'example.org/f.mp4', 'https:///f.mp4', ''):
            with self.subTest(url=url), self.assertRaises(InvalidLink):
                validate_public_https(url, resolver=PUBLIC)

    def test_private_loopback_and_reserved_destinations_are_refused(self):
        for ip in ('10.0.0.5', '192.168.1.10', '127.0.0.1', '169.254.169.254', '::1', '0.0.0.0'):
            with self.subTest(ip=ip), self.assertRaises(InvalidLink):
                validate_public_https('https://internal.example/f', resolver=lambda host, ip=ip: [ip])
        with self.assertRaises(InvalidLink):
            validate_public_https('https://localhost/f', resolver=PUBLIC)

    def test_drive_file_and_folder_links_classify_differently(self):
        self.assertEqual(classify_link('https://drive.google.com/file/d/AbC-123_x/view')['service'], 'google-drive')
        self.assertEqual(drive_download_url('https://drive.google.com/file/d/AbC-123_x/view?usp=sharing'),
                         'https://drive.google.com/uc?export=download&id=AbC-123_x')
        self.assertEqual(drive_download_url('https://drive.google.com/open?id=AbC-123_x'),
                         'https://drive.google.com/uc?export=download&id=AbC-123_x')
        with self.assertRaisesRegex(InvalidLink, 'folder'):
            drive_download_url('https://drive.google.com/drive/folders/AbC-123_x')

    def test_native_docs_copy_links_export_to_a_library_format(self):
        cases = [
            ('https://docs.google.com/presentation/d/AbC-123_x/edit?usp=drive_link', 'pptx'),
            ('https://docs.google.com/document/d/AbC-123_x/edit', 'pdf'),
            ('https://docs.google.com/spreadsheets/d/AbC-123_x/view', 'pdf'),
        ]
        for url, fmt in cases:
            with self.subTest(url=url):
                classified = classify_link(url)
                self.assertEqual(classified['service'], 'google-drive')
                self.assertTrue(google_download_url(url, classified).endswith(f'/export?format={fmt}'))

    def test_plain_filename_strips_paths_controls_and_bounds_length(self):
        self.assertEqual(plain_filename('C:\\evil\\..\\song.mp3'), 'song.mp3')
        self.assertEqual(plain_filename('a/b\x01c.mp4'), 'bc.mp4')
        self.assertEqual(plain_filename(''), 'download')
        long_name = plain_filename('x' * 300 + '.mp4')
        self.assertEqual(len(long_name), 255)
        self.assertTrue(long_name.endswith('.mp4'))


class LinkParseTests(TestCase):
    def test_direct_parse_returns_declared_values(self):
        headers = lambda url: {'filename': 'sermon.mp4', 'content_type': 'video/mp4', 'size': 1234}  # noqa: E731
        parsed = parse_link('https://cdn.example.org/x', fetch_headers=headers, resolver=PUBLIC)
        self.assertEqual(parsed['service'], 'Direct link')
        self.assertEqual(parsed['name'], 'sermon.mp4')
        self.assertEqual(parsed['declared_type'], 'video/mp4')
        self.assertEqual(parsed['size'], 1234)
        self.assertFalse(parsed['estimated'])
        self.assertTrue(parsed['fits'])

    def test_declared_supported_verdict_matches_the_library_families(self):
        cases = [('application/pdf', True), ('video/mp4', True), ('image/png', True),
                 ('audio/mpeg', True),
                 ('application/vnd.openxmlformats-officedocument.presentationml.presentation', True),
                 ('text/html', False), ('application/zip', False), ('image/svg+xml', False),
                 ('application/octet-stream', None), ('', None)]
        for declared, expected in cases:
            with self.subTest(declared=declared):
                headers = lambda url, d=declared: {'filename': 'f.bin', 'content_type': d, 'size': 10}  # noqa: E731
                parsed = parse_link('https://cdn.example.org/x', fetch_headers=headers, resolver=PUBLIC)
                self.assertEqual(parsed['supported'], expected)

    def test_known_oversize_declared_size_does_not_fit(self):
        headers = lambda url: {'filename': 'big.mp4', 'content_type': 'video/mp4', 'size': 200_000_001}  # noqa: E731
        parsed = parse_link('https://cdn.example.org/x', fetch_headers=headers, resolver=PUBLIC)
        self.assertFalse(parsed['fits'])

    def test_drive_html_response_is_refused_as_a_sharing_problem(self):
        # A non-public Drive file redirects the download to Google sign-in HTML; the
        # modal must name the sharing fix, not a bare "text/html" declared type.
        for headers in (
            {'filename': '', 'content_type': 'text/html', 'size': None,
             'final_url': 'https://accounts.google.com/ServiceLogin?service=wise'},
            {'filename': '', 'content_type': 'text/html', 'size': None},
        ):
            with self.subTest(headers=headers), self.assertRaisesRegex(InvalidLink, 'anyone with the link'):
                parse_link('https://drive.google.com/file/d/AbC-123_x/view',
                           fetch_headers=lambda url, h=headers: h, resolver=PUBLIC)

    def test_native_slides_parse_uses_the_export_url(self):
        seen = {}

        def headers(url):
            seen['url'] = url
            return {'filename': 'Deck.pptx', 'content_type':
                    'application/vnd.openxmlformats-officedocument.presentationml.presentation',
                    'size': 4096}

        parsed = parse_link('https://docs.google.com/presentation/d/AbC-123_x/edit?usp=drive_link',
                            fetch_headers=headers, resolver=PUBLIC)
        self.assertEqual(parsed['service'], 'Google Drive')
        self.assertEqual(parsed['name'], 'Deck.pptx')
        self.assertTrue(seen['url'].endswith('/export?format=pptx'))

    def test_drive_folder_link_is_refused_at_parse(self):
        with self.assertRaisesRegex(InvalidLink, 'folder'):
            parse_link('https://drive.google.com/drive/folders/AbC-123_x',
                       fetch_headers=lambda url: {}, resolver=PUBLIC)

    def test_youtube_parse_previews_title_and_chosen_format_without_stream_urls(self):
        info = youtube_info([
            fmt(18, 'mp4', 360, 30, acodec='mp4a.40.2', filesize=12_000_000),
            fmt(137, 'mp4', 1080, 30, filesize=84_000_000),
            fmt(140, 'm4a', vcodec='none', acodec='mp4a.40.2', filesize=9_000_000, abr=128),
        ])
        parsed = parse_link('https://www.youtube.com/watch?v=abc123',
                            extract_info=lambda url: info, resolver=PUBLIC)
        self.assertEqual(parsed['service'], 'YouTube')
        self.assertEqual(parsed['name'], 'Pujian Penyembahan.mp4')
        self.assertEqual(parsed['size'], 93_000_000)
        self.assertTrue(parsed['estimated'])
        self.assertEqual(parsed['detail']['quality'], '1080p mp4')
        self.assertNotIn('googlevideo', str(parsed))
        self.assertNotIn('rr.example', str(parsed))


class YoutubeChoiceTests(TestCase):
    def test_best_quality_under_cap_wins_over_larger_lower_quality(self):
        info = youtube_info([
            fmt(18, 'mp4', 360, 30, acodec='mp4a.40.2', filesize=12_000_000),
            fmt(22, 'mp4', 720, 60, acodec='mp4a.40.2', filesize=190_000_000),
            fmt(137, 'mp4', 1080, 30, filesize=84_000_000),
            fmt(140, 'm4a', vcodec='none', acodec='mp4a.40.2', filesize=9_000_000),
        ])
        choice = choose_format(info)
        self.assertEqual(choice['kind'], 'merged')
        self.assertEqual(choice['height'], 1080)
        self.assertEqual(choice['size'], 93_000_000)

    def test_combination_estimating_over_cap_is_not_chosen(self):
        info = youtube_info([
            fmt(137, 'mp4', 1080, 30, filesize=260_000_000),
            fmt(136, 'mp4', 720, 30, filesize=150_000_000),
            fmt(140, 'm4a', vcodec='none', acodec='mp4a.40.2', filesize=9_000_000),
        ])
        choice = choose_format(info)
        self.assertEqual(choice['height'], 720)
        self.assertLessEqual(choice['size'], 200_000_000)

    def test_missing_sizes_fall_back_to_bitrate_times_duration(self):
        info = youtube_info([fmt(18, 'mp4', 360, 30, acodec='mp4a.40.2', tbr=400)], duration=240)
        choice = choose_format(info)
        self.assertEqual(choice['size'], int(400 * 1000 * 240 / 8))

    def test_codec_compatibility_breaks_same_resolution_ties(self):
        info = youtube_info(
            [fmt(248, 'webm', 1080, 30, vcodec='vp9', filesize=50_000_000),
             fmt(137, 'mp4', 1080, 30, vcodec='avc1.640028', filesize=50_000_000),
             fmt(251, 'webm', vcodec='none', acodec='opus', filesize=8_000_000),
             fmt(140, 'm4a', vcodec='none', acodec='mp4a.40.2', filesize=9_000_000)],
        )
        choice = choose_format(info)
        self.assertEqual(choice['ext'], 'mp4')

    def test_no_combination_under_cap_is_refused(self):
        info = youtube_info([fmt(137, 'mp4', 1080, 30, filesize=500_000_000)])
        with self.assertRaisesRegex(InvalidLink, '200 MB'):
            choose_format(info)


class LinkDownloadTests(TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.work = Path(self.temp.name)

    def test_stream_to_file_counts_bytes_and_reports_progress(self):
        dest = self.work / 'out.bin'
        opener = FakeOpener({'https://cdn.example.org/f': PDF})
        seen = []
        written = stream_to_file('https://cdn.example.org/f', dest, opener=opener,
                                 resolver=PUBLIC, progress=seen.append)
        self.assertEqual(written, len(PDF))
        self.assertEqual(dest.read_bytes(), PDF)
        self.assertEqual(seen[-1], len(PDF))

    def test_stream_aborts_past_the_cap_and_reports_the_limit(self):
        dest = self.work / 'out.bin'
        opener = FakeOpener({'https://cdn.example.org/f': b'x' * 4096})
        with patch('multimedia.local_link_downloads.MAX_BYTES', 1024):
            with self.assertRaisesRegex(LinkDownloadError, '200 MB'):
                stream_to_file('https://cdn.example.org/f', dest, opener=opener, resolver=PUBLIC)
        self.assertGreater(dest.stat().st_size, 0)  # partial temp exists; the caller deletes it

    def test_fetch_direct_returns_staged_file_and_declared_name(self):
        opener = FakeOpener({'https://drive.google.com/uc?export=download&id=AbC-123_x': PDF})
        headers = lambda url: {'filename': 'notes.pdf', 'content_type': 'application/pdf', 'size': len(PDF)}  # noqa: E731
        path, name, service = fetch_link_file(
            'https://drive.google.com/file/d/AbC-123_x/view', self.work,
            opener=opener, fetch_headers=headers, resolver=PUBLIC)
        self.addCleanup(path.unlink, missing_ok=True)
        self.assertEqual((name, service), ('notes.pdf', 'Google Drive'))
        self.assertEqual(path.read_bytes(), PDF)

    def test_fetch_youtube_downloads_through_the_youtube_downloader(self):
        video = b'\x00\x00\x00\x18ftypisom' + b'v' * 64
        audio = b'\x00\x00\x00\x18ftypisom' + b'a' * 32
        info = youtube_info([
            fmt(137, 'mp4', 1080, 30, filesize=len(video)),
            fmt(140, 'm4a', vcodec='none', acodec='mp4a.40.2', filesize=len(audio)),
        ])
        seen = {}

        def fake_youtube_download(url, choice, work_dir, cancel_event=None, progress=None):
            seen['choice'] = choice
            dest = Path(work_dir) / '.link-fake'
            dest.write_bytes(video + audio)
            if progress:
                progress(len(video) + len(audio))
            return dest

        path, name, service = fetch_link_file(
            'https://www.youtube.com/watch?v=abc123', self.work,
            extract_info=lambda url: info, youtube_download=fake_youtube_download, resolver=PUBLIC)
        self.addCleanup(path.unlink, missing_ok=True)
        self.assertEqual(service, 'YouTube')
        self.assertEqual(name, 'Pujian Penyembahan.mp4')
        self.assertEqual(path.read_bytes(), video + audio)
        self.assertEqual(seen['choice']['kind'], 'merged')


class FakeProcess:
    def __init__(self, create, polls=(0,), output='ERROR: [youtube] Private video\n'):
        self._polls = list(polls)
        self._output = output
        self.returncode = None
        self.terminated = False
        self.killed = False
        create()

    def poll(self):
        rc = self._polls.pop(0) if self._polls else 0
        if rc is not None:
            self.returncode = rc
        return rc

    def terminate(self):
        self.terminated = True
        self.returncode = -15
        self._polls = [-15]

    def kill(self):
        self.killed = True
        self.returncode = -9
        self._polls = [-9]

    def communicate(self):
        return (self._output, None)


class YoutubeStreamDownloadTests(TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.work = Path(self.temp.name)
        self.choice = {'kind': 'merged', 'ext': 'mp4', 'size': 100,
                       'formats': [{'format_id': '137'}, {'format_id': '140'}]}

    def factory(self, body, polls=(0,), filename='download.mp4'):
        seen = {}

        def make(args):
            seen['args'] = args
            outdir = Path(args[args.index('-o') + 1]).parent
            return FakeProcess(lambda: (outdir / filename).write_bytes(body), polls=polls)
        return make, seen

    def test_downloads_merged_file_and_reports_progress(self):
        make, seen = self.factory(b'v' * 100)
        progress = []
        dest = download_youtube_streams(
            'https://www.youtube.com/watch?v=x', self.choice, self.work,
            popen_factory=make, progress=progress.append)
        self.addCleanup(dest.unlink, missing_ok=True)
        self.assertEqual(dest.read_bytes(), b'v' * 100)
        self.assertIn('137+140', seen['args'])
        # A watch URL copied from a Mix/radio queue carries &list=…; without this the
        # download walks the whole playlist after finishing the requested video.
        self.assertIn('--no-playlist', seen['args'])
        self.assertIn(100, progress)
        self.assertEqual(list(self.work.glob('.link-yt-*')), [])

    def test_exceeding_the_cap_kills_the_download_and_cleans_up(self):
        make, _seen = self.factory(b'x' * 4096, polls=(None, 0), filename='download.f137.mp4.part')
        with patch('multimedia.local_link_downloads.MAX_BYTES', 1024):
            with self.assertRaisesRegex(LinkDownloadError, '200 MB'):
                download_youtube_streams('https://www.youtube.com/watch?v=x', self.choice,
                                         self.work, popen_factory=make)
        self.assertEqual(list(self.work.glob('.link-yt-*')), [])
        self.assertEqual(list(self.work.glob('.link-*')), [])

    def test_forbidden_mid_download_retries_in_the_same_temp_dir(self):
        calls = []

        def factory(args):
            calls.append(args)
            outdir = Path(args[args.index('-o') + 1]).parent
            if len(calls) == 1:
                return FakeProcess(
                    lambda: (outdir / 'download.f399.mp4.part').write_bytes(b'x' * 50),
                    polls=(1,), output='ERROR: unable to download video data: HTTP Error 403: Forbidden\n')
            return FakeProcess(lambda: (outdir / 'download.mp4').write_bytes(b'x' * 100), polls=(0,))

        dest = download_youtube_streams(
            'https://www.youtube.com/watch?v=x', self.choice, self.work, popen_factory=factory)
        self.addCleanup(dest.unlink, missing_ok=True)
        self.assertEqual(len(calls), 2)
        self.assertEqual(dest.stat().st_size, 100)
        self.assertEqual(list(self.work.glob('.link-yt-*')), [])

    def test_merge_output_coexisting_with_parts_is_not_double_counted(self):
        def make(args):
            outdir = Path(args[args.index('-o') + 1]).parent
            def create():
                (outdir / 'download.f137.mp4').write_bytes(b'x' * 900)
                (outdir / 'download.temp.mp4').write_bytes(b'x' * 900)
                (outdir / 'download.mp4').write_bytes(b'x' * 900)
            return FakeProcess(create, polls=(None, 0))
        with patch('multimedia.local_link_downloads.MAX_BYTES', 1024):
            dest = download_youtube_streams(
                'https://www.youtube.com/watch?v=x', self.choice, self.work, popen_factory=make)
        self.addCleanup(dest.unlink, missing_ok=True)
        self.assertEqual(dest.stat().st_size, 900)

    def test_cancellation_terminates_the_download(self):
        make, _seen = self.factory(b'x' * 10, polls=(None, 0), filename='download.f137.mp4.part')
        event = threading.Event()
        event.set()
        with self.assertRaises(LinkCancelled):
            download_youtube_streams('https://www.youtube.com/watch?v=x', self.choice,
                                     self.work, cancel_event=event, popen_factory=make)
        self.assertEqual(list(self.work.glob('.link-yt-*')), [])


class LinkJobTests(TestCase):
    """Transfer-manager integration: rows, completion into the library, refusals (spec 284)."""

    def setUp(self):
        from multimedia.local_transfers import TransferManager
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.library = LocalLibrary(Path(self.temp.name))
        self.manager = TransferManager.__new__(TransferManager)
        self.manager.library = self.library
        self.manager.lock = threading.RLock()
        self.manager.cancel_events = {}
        self.manager.app_origins = ()

    def wait_for_status(self, job_id, timeout=10):
        import time
        deadline = time.time() + timeout
        while time.time() < deadline:
            with self.library._db() as db:
                row = db.execute('SELECT * FROM transfers WHERE id=?', (job_id,)).fetchone()
            if row is not None and row['status'] != 'active':
                return row
            time.sleep(0.02)
        self.fail(f'job {job_id} still active after {timeout}s')

    def test_link_job_downloads_imports_and_fills_the_row(self):
        sha = hashlib.sha256(PDF).hexdigest()

        def fake_fetch(url, work_dir, cancel_event=None, progress=None, on_plan=None, **kw):
            staged = Path(work_dir) / '.link-test'
            staged.write_bytes(PDF)
            if on_plan:
                on_plan({'filename': 'notes.pdf', 'size': len(PDF)})
            if progress:
                progress(len(PDF))
            return staged, 'notes.pdf', 'Google Drive'

        with patch('multimedia.local_transfers.fetch_link_file', side_effect=fake_fetch):
            job_id = self.manager.start_link_download('https://drive.google.com/file/d/AbC-123_x/view')
            row = self.wait_for_status(job_id)
        self.assertEqual(row['status'], 'completed')
        self.assertEqual(row['sha256'], sha)
        self.assertEqual(row['name'], 'notes.pdf')
        self.assertEqual(row['size'], len(PDF))
        self.assertEqual(row['service'], 'Google Drive')
        self.assertEqual([f['sha256'] for f in self.library.list_files()], [sha])
        self.assertFalse(list(self.library.root.glob('.link-*')))

    def test_link_job_over_cap_fails_and_imports_nothing(self):
        def fake_fetch(url, work_dir, **kw):
            raise LinkDownloadError('Download exceeded the 200 MB limit.')

        with patch('multimedia.local_transfers.fetch_link_file', side_effect=fake_fetch):
            job_id = self.manager.start_link_download('https://cdn.example.org/big.mp4')
            row = self.wait_for_status(job_id)
        self.assertEqual(row['status'], 'failed')
        self.assertIn('200 MB', row['error'])
        self.assertEqual(self.library.list_files(), [])

    def test_link_job_unsupported_signature_fails_and_imports_nothing(self):
        html = b'<html><body>Sign in to continue</body></html>'

        def fake_fetch(url, work_dir, **kw):
            staged = Path(work_dir) / '.link-test'
            staged.write_bytes(html)
            return staged, 'video.mp4', 'Direct link'

        with patch('multimedia.local_transfers.fetch_link_file', side_effect=fake_fetch):
            job_id = self.manager.start_link_download('https://cdn.example.org/watch')
            row = self.wait_for_status(job_id)
        self.assertEqual(row['status'], 'failed')
        self.assertEqual(self.library.list_files(), [])

    def test_second_begin_of_an_active_link_returns_the_same_job(self):
        with self.library._db() as db:
            db.execute('INSERT INTO transfers (direction, sha256, name, size, bytes_done, status, automatic, started_at, source_url, service) '
                       'VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
                       ('download', '', 'Download', 0, 0, 'active', 0, '2026-12-13T00:00:00+00:00',
                        'https://cdn.example.org/f.pdf', 'Direct link'))
            existing = db.execute('SELECT id FROM transfers').fetchone()['id']
        with patch('multimedia.local_transfers.fetch_link_file') as fetch:
            job_id = self.manager.start_link_download('https://cdn.example.org/f.pdf')
        self.assertEqual(job_id, existing)
        fetch.assert_not_called()

    def test_link_job_can_be_cancelled_while_running(self):
        def fake_fetch(url, work_dir, cancel_event=None, **kw):
            while not cancel_event.wait(0.02):
                pass
            raise LinkCancelled()

        with patch('multimedia.local_transfers.fetch_link_file', side_effect=fake_fetch):
            job_id = self.manager.start_link_download('https://cdn.example.org/slow.mp4')
            self.assertTrue(self.manager.cancel(job_id))
            row = self.wait_for_status(job_id)
        self.assertEqual(row['status'], 'cancelled')
        self.assertEqual(self.library.list_files(), [])

    def test_folder_link_is_refused_before_a_job_starts(self):
        with self.assertRaisesRegex(InvalidLink, 'folder'):
            self.manager.start_link_download('https://drive.google.com/drive/folders/AbC-123_x')


class LinkEndpointTests(TestCase):
    """The HTTP surface: origin + write-token gate, parse and start routing (spec 284)."""

    def test_parse_and_start_require_token_and_route(self):
        import json as json_module
        import urllib.request
        from http.server import ThreadingHTTPServer
        from types import SimpleNamespace

        from multimedia.local_media import MediaHandler

        started = []

        class Handler(MediaHandler):
            library = SimpleNamespace(allowed_origins=lambda: frozenset({'https://example.org'}))
            token = 'tok'
            transfers = SimpleNamespace(
                start_link_download=lambda url: started.append(url) or 7)

        server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        base = f'http://127.0.0.1:{server.server_port}'

        def post(path, token_marker=True):
            headers = {'Host': '127.0.0.1:63174', 'Origin': 'https://example.org',
                       'Content-Type': 'application/json'}
            if token_marker:
                headers['X-GKPS-Media-Token'] = 'tok'
            request = urllib.request.Request(
                base + path, data=b'{"url": "https://cdn.example.org/f.pdf"}',
                method='POST', headers=headers)
            return urllib.request.urlopen(request)

        preview = {'service': 'Direct link', 'name': 'f.pdf', 'declared_type': 'application/pdf',
                   'size': 5, 'estimated': False, 'fits': True, 'detail': {}}
        with patch('multimedia.local_media.parse_link', return_value=preview):
            with self.assertRaises(urllib.error.HTTPError) as refused:
                post('/v1/link-downloads/parse', token_marker=False)
            self.assertEqual(refused.exception.code, 403)
            with post('/v1/link-downloads/parse') as response:
                self.assertEqual(json_module.loads(response.read()), preview)
        with post('/v1/link-downloads') as response:
            self.assertEqual(json_module.loads(response.read()), {'job_id': 7})
        self.assertEqual(started, ['https://cdn.example.org/f.pdf'])


if __name__ == '__main__':
    unittest.main()
