"""Spec 276 — the OBS media source: follow, hold, memory, video, fit, live updates.

One browser context is the OBS computer: the dock drives, the media source
renders, exactly as in production. Companion bytes are faked at the network
layer (the loopback route pattern of the projector suites); the R2 handoff
is faked at the Django/companion HTTP shapes the dock reconcile consumes.
"""
import hashlib
import struct
import unittest
import zlib
from datetime import date
from pathlib import Path

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import override_settings, tag

from multimedia.bible import models as bible
from multimedia.songs import models as songs
from multimedia.tatib import models as tatib

try:
    from tests.e2e.browser import sync_playwright
    HAS_PLAYWRIGHT = True
except ImportError:  # pragma: no cover
    HAS_PLAYWRIGHT = False

ROOT = Path(__file__).resolve().parents[2]
DEMO_WEBM = (ROOT / 'specs/116-video-media-display/demo.webm').read_bytes()


def _png(width=12, height=6):
    def chunk(kind, content):
        return (struct.pack('!I', len(content)) + kind + content
                + struct.pack('!I', zlib.crc32(kind + content) & 0xffffffff))
    rows = b''.join(b'\0' + bytes((33, 93, 65, 255)) * width for _ in range(height))
    return (b'\x89PNG\r\n\x1a\n'
            + chunk(b'IHDR', struct.pack('!2I5B', width, height, 8, 6, 0, 0, 0))
            + chunk(b'IDAT', zlib.compress(rows)) + chunk(b'IEND', b''))


def _pdf():
    """The spec 117 three-page PDF (portrait, landscape, portrait)."""
    objects = [
        b'<< /Type /Catalog /Pages 2 0 R >>',
        b'<< /Type /Pages /Count 3 /Kids [3 0 R 4 0 R 5 0 R] >>',
        b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 300 400] /Contents 6 0 R >>',
        b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 500 300] /Contents 6 0 R >>',
        b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 300 400] /Contents 6 0 R >>',
        b'<< /Length 0 >>\nstream\n\nendstream',
    ]
    data = bytearray(b'%PDF-1.4\n')
    offsets = [0]
    for number, body in enumerate(objects, 1):
        offsets.append(len(data))
        data.extend(f'{number} 0 obj\n'.encode() + body + b'\nendobj\n')
    start = len(data)
    data.extend(f'xref\n0 {len(offsets)}\n0000000000 65535 f \n'.encode())
    for offset in offsets[1:]:
        data.extend(f'{offset:010d} 00000 n \n'.encode())
    data.extend(f'trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{start}\n%%EOF\n'.encode())
    return bytes(data)


def _long_pdf(pages=12):
    """A many-page portrait PDF so the page strip overflows a narrow dock."""
    objects = [b'<< /Type /Catalog /Pages 2 0 R >>']
    kids = b' '.join(f'{n} 0 R'.encode() for n in range(3, 3 + pages))
    objects.append(b'<< /Type /Pages /Count ' + str(pages).encode() + b' /Kids [' + kids + b'] >>')
    content_at = 3 + pages
    for n in range(3, 3 + pages):
        objects.append(b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 300 400] /Contents '
                       + str(content_at).encode() + b' 0 R >>')
    objects.append(b'<< /Length 0 >>\nstream\n\nendstream')
    data = bytearray(b'%PDF-1.4\n')
    offsets = [0]
    for number, body in enumerate(objects, 1):
        offsets.append(len(data))
        data.extend(f'{number} 0 obj\n'.encode() + body + b'\nendobj\n')
    start = len(data)
    data.extend(f'xref\n0 {len(offsets)}\n0000000000 65535 f \n'.encode())
    for offset in offsets[1:]:
        data.extend(f'{offset:010d} 00000 n \n'.encode())
    data.extend(f'trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{start}\n%%EOF\n'.encode())
    return bytes(data)


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class ObsMediaSourceE2ETests(StaticLiveServerTestCase):
    # entry indexes in the dock list, in service order
    TEXT, IMAGE, VIDEO, PDF, PORTRAIT, SLIDES, CLOSING = range(7)
    LONGPDF = 7
    # Appended after LONGPDF so the indexes above keep their meaning.
    SONG = 8
    PASSAGE = 9

    def setUp(self):
        super().setUp()
        self.service = tatib.TataIbadah.objects.create(
            name='Media Source Service', date=date(2026, 12, 20), is_active=True)
        tatib.ServiceEntry.objects.create(
            tatib=self.service, kind=tatib.ServiceEntryKind.TEXT, order_number=1,
            title='Opening', text='Welcome')
        self.pdf_bytes = _pdf()
        self.pdf_sha = hashlib.sha256(self.pdf_bytes).hexdigest()
        self.long_pdf_bytes = _long_pdf()
        self.long_pdf_sha = hashlib.sha256(self.long_pdf_bytes).hexdigest()
        self.files = {
            'a' * 64: _png(24, 6),
            'b' * 64: DEMO_WEBM,
            self.pdf_sha: self.pdf_bytes,
            'd' * 64: _png(300, 400),
            'e' * 64: self.pdf_bytes,
            self.long_pdf_sha: self.long_pdf_bytes,
        }
        specs = [
            (2, 'a' * 64, 'image', 'church.png', 'Church image'),
            (3, 'b' * 64, 'video', 'demo.webm', 'Worship clip'),
            (4, self.pdf_sha, 'pdf', 'order.pdf', 'Order PDF'),
            (5, 'd' * 64, 'image', 'portrait.png', 'Portrait image'),
            (6, 'e' * 64, 'slides', 'deck.pptx', 'Slide deck'),
            (8, self.long_pdf_sha, 'pdf', 'long.pdf', 'Long PDF'),
        ]
        for order, sha, family, filename, title in specs:
            media = tatib.MediaIdentity.objects.create(
                sha256=sha, byte_count=len(self.files[sha]), family=family,
                display_filename=filename)
            tatib.ServiceEntry.objects.create(
                tatib=self.service, kind=tatib.ServiceEntryKind.MEDIA,
                order_number=order, media=media, media_filename=filename, title=title)
        tatib.ServiceEntry.objects.create(
            tatib=self.service, kind=tatib.ServiceEntryKind.TEXT, order_number=7,
            title='Closing', text='Amen')
        # A song and a passage at the tail, so the transport-reset test can
        # visit every entry kind's rest row (bait strip / edition chip).
        song_book = songs.Book.objects.create(
            name='Kidung Baru', short_name='KB', is_hymn_book=True)
        rest_song = songs.Song.objects.create(
            book=song_book, number=99, title='Rest Song')
        verse_one = songs.Verse.objects.create(
            song=rest_song, number=1, lyric='First verse line')
        verse_two = songs.Verse.objects.create(
            song=rest_song, number=2, lyric='Second verse line')
        tatib.ServiceEntry.objects.create(
            tatib=self.service, kind=tatib.ServiceEntryKind.SONG, order_number=9,
            title='Pujian', song=rest_song, verses=[verse_one.pk, verse_two.pk])
        language = bible.Language.objects.create(name='Indonesia')
        version = bible.Version.objects.create(
            lang=language, name='Terjemahan Baru', abbreviation='TB')
        book = bible.Book.objects.create(
            name='Mat', testament='new', number_of_chapters=28)
        translation = bible.BookTranslation.objects.create(
            version=version, book=book, translation='Matius')
        for number, text in ((1, 'Verse one text'), (2, 'Verse two text')):
            bible.Verse.objects.create(
                book_translation=translation, chapter=5, verse=number, text=text)
        tatib.ServiceEntry.objects.create(
            tatib=self.service, kind=tatib.ServiceEntryKind.SCRIPTURE, order_number=10,
            title='Firman', book_translation=translation, chapter=5,
            verse_start=1, verse_end=2)
        self._playwright = sync_playwright().start()
        try:
            self.browser = self._playwright.chromium.launch()
        except Exception as error:  # pragma: no cover
            self._playwright.stop()
            raise unittest.SkipTest(f'playwright browser unavailable: {error}')

    def tearDown(self):
        # A route callback still in flight when a context closes can break the
        # next test's new_context with TargetClosedError.
        for context in self.browser.contexts:
            for page in context.pages:
                try:
                    page.unroute_all(behavior='ignoreErrors')
                except Exception:
                    pass
        self.browser.close()
        self._playwright.stop()
        super().tearDown()

    def _close_context(self, context):
        for page in context.pages:
            try:
                page.unroute_all(behavior='ignoreErrors')
            except Exception:
                pass
        context.close()

    # ---------- helpers -----------------------------------------------------

    def _serve_bytes(self, page, missing=(), hold=()):
        self._held_routes = {}
        def serve(route):
            url = route.request.url
            sha = url.rsplit('/', 1)[-1]
            if sha in hold:
                self._held_routes[sha] = route
                return
            headers = {'Access-Control-Allow-Origin': route.request.headers.get('origin', '*'),
                       'Content-Type': 'application/octet-stream'}
            ok = sha in self.files and sha not in missing
            route.fulfill(status=200 if ok else 404, headers=headers,
                          body=self.files.get(sha, b'') if ok else b'')
        page.route('http://127.0.0.1:63174/v1/files/**', serve)
        page.route('http://127.0.0.1:63174/v1/slides/**', serve)

        def companion(route):
            url = route.request.url
            headers = {'Access-Control-Allow-Origin': route.request.headers.get('origin', '*'),
                       'Content-Type': 'application/json'}
            if url.endswith('/v1/status'):
                route.fulfill(status=200, headers=headers, body='{"write_token":"tok"}')
            elif url.endswith('/v1/transfers'):
                route.fulfill(status=200, headers=headers, body='{"transfers":[],"retrying":[]}')
            elif url.endswith('/v1/files'):
                files = [{'sha256': s} for s in self.files if s not in missing]
                import json as _json
                route.fulfill(status=200, headers=headers, body=_json.dumps({'files': files}))
            else:
                route.fulfill(status=404, headers=headers, body='{}')
        page.route('http://127.0.0.1:63174/v1/status', companion)
        page.route('http://127.0.0.1:63174/v1/files', companion)
        page.route('http://127.0.0.1:63174/v1/transfers', companion)

    def _open_pair(self, missing=(), hold=()):
        context = self.browser.new_context(viewport={'width': 1280, 'height': 900})
        context.add_init_script(
            "window.GKPS_MEDIA_POLL_MS = 300; window.GKPS_FRESHNESS_INTERVAL = 300;")
        dock = context.new_page()
        self._serve_bytes(dock, missing)
        dock.goto(self.live_server_url + '/obs/dock')
        dock.locator('.servicerow[data-name="Media Source Service"]').first.click()
        dock.wait_for_selector('.entryrow')
        source = context.new_page()
        source.set_viewport_size({'width': 1280, 'height': 720})
        self._serve_bytes(source, missing, hold)
        source.goto(self.live_server_url + '/obs/source/media')
        return context, dock, source

    def _project(self, dock, index):
        header = dock.locator(f'.entryli[data-index="{index}"] .entryrow').first
        header.scroll_into_view_if_needed()
        header.click()
        dock.wait_for_selector(f'.entryli[data-index="{index}"] .screenerow')
        # The pinned live header can sit over the screenerow's centre; the
        # row's own click handler is the behaviour under test, so invoke it
        # on the element after scrolling it clear of the pin.
        dock.evaluate(
            "i => { const li = document.querySelector('.entryli[data-index=\"' + i + '\"]');"
            " const row = li.querySelector('.screenerow');"
            " row.scrollIntoView({block: 'center'}); row.click(); }", index)

    def _info(self, page):
        return page.evaluate("() => JSON.parse(localStorage.getItem('gkps-media-info') || 'null')")

    def _memory(self, page):
        return page.evaluate("() => JSON.parse(localStorage.getItem('gkps-media-memory') || 'null')")

    def _stable_pad_box(self, dock):
        # The pad row morphs by height and bounding_box() itself scrolls;
        # only coordinates sampled twice, unchanged, are safe to press at.
        dock.wait_for_function(
            "() => document.getElementById('mediaDpad').getBoundingClientRect().height >= 100")
        box = dock.locator('#mediaDpad').bounding_box()
        for _ in range(10):
            dock.wait_for_timeout(150)
            again = dock.locator('#mediaDpad').bounding_box()
            if abs(again['x'] - box['x']) < 1 and abs(again['y'] - box['y']) < 1:
                return again
            box = again
        return box

    def _hold_dir(self, dock, direction, hold_ms):
        box = dock.locator(f'#mediaDpad [data-dir="{direction}"]').bounding_box()
        cx, cy = box['x'] + box['width'] / 2, box['y'] + box['height'] / 2
        dock.mouse.move(cx, cy)
        dock.mouse.down()
        dock.wait_for_timeout(hold_ms)
        return cx, cy

    def _wait_painted(self, page, selector):
        page.wait_for_function(
            "([s]) => { const el = document.querySelector(s);"
            " return el && el.getBoundingClientRect().width > 0; }", arg=[selector])

    def _wait_info(self, page, key_fragment=''):
        # entry_key is the island's own key (`entry-<pk>`); any held entry settles the wait.
        page.wait_for_function(
            "() => { const i = JSON.parse(localStorage.getItem('gkps-media-info') || 'null');"
            " return i && i.entry_key; }")

    # ---------- US1: follow, hold, memory -----------------------------------

    def test_media_source_paints_nothing_without_state_and_has_no_focusable_controls(self):
        context, dock, source = self._open_pair()
        source.wait_for_timeout(500)
        focusables = source.evaluate(
            "() => document.querySelectorAll('a[href],button,input,select,textarea,[tabindex]').length")
        self.assertEqual(focusables, 0)
        images = source.locator('#mediaStage .media-host img').count()
        self.assertEqual(images, 0)
        self._close_context(context)

    def test_media_source_holds_held_entry_across_a_song_entry(self):
        context, dock, source = self._open_pair()
        self._project(dock, self.IMAGE)
        self._wait_painted(source, '#mediaStage .media-host img')
        self._wait_info(source, 'media-')
        held_src = source.evaluate("() => document.querySelector('#mediaStage .media-host img').src")
        self._project(dock, self.TEXT)
        source.wait_for_timeout(700)
        self._wait_painted(source, '#mediaStage .media-host img')
        self.assertEqual(
            source.evaluate("() => document.querySelector('#mediaStage .media-host img').src"), held_src)
        self._close_context(context)

    def test_media_source_paints_nothing_when_bytes_are_missing_locally(self):
        context, dock, source = self._open_pair(missing=('a' * 64,))
        self._project(dock, self.IMAGE)
        source.wait_for_timeout(900)
        self.assertEqual(source.locator('#mediaStage .media-host img:visible').count(), 0)
        self._close_context(context)

    def test_deck_has_no_fit_toggle_or_pad_row(self):
        context, dock, source = self._open_pair()
        self._project(dock, self.SLIDES)
        self._wait_painted(source, '#mediaStage canvas')
        self.assertFalse(dock.locator('#fitChip').is_visible())
        self.assertFalse(dock.locator('#mediaPadRow').evaluate("el => el.classList.contains('is-open')"))
        self._close_context(context)

    def test_page_strip_jumps_pages_and_remembers_per_entry(self):
        context, dock, source = self._open_pair()
        self._project(dock, self.PDF)
        self._wait_painted(source, '#mediaStage canvas')
        dock.wait_for_selector('#mediaPages .bait[data-page="2"]')
        dock.locator('#mediaPages .bait[data-page="2"]').click()
        source.wait_for_function(
            "() => { const i = JSON.parse(localStorage.getItem('gkps-media-info') || 'null');"
            " return i && i.page === 2; }")
        self._project(dock, self.TEXT)
        self._project(dock, self.PDF)
        dock.wait_for_function(
            "() => { const c = document.querySelector('#mediaPages .bait[data-page=\"2\"]');"
            " return c && c.getAttribute('aria-pressed') === 'true'; }")
        self._close_context(context)

    # ---------- US2: video ---------------------------------------------------

    def _play_video(self, dock, source, seconds=1.4):
        self._project(dock, self.VIDEO)
        self._wait_info(source, 'media-')
        source.wait_for_selector('#mediaStage video')
        dock.locator('#playPauseBtn').click()
        source.wait_for_function(
            "() => { const i = JSON.parse(localStorage.getItem('gkps-media-info') || 'null');"
            " return i && i.playing === true; }")
        source.wait_for_timeout(int(seconds * 1000))

    def test_video_loads_paused_at_remembered_position_contain_fit(self):
        context, dock, source = self._open_pair()
        self._project(dock, self.VIDEO)
        self._wait_info(source, 'media-')
        source.wait_for_selector('#mediaStage video')
        self.assertTrue(source.evaluate(
            "() => document.querySelector('#mediaStage video').paused"))
        dock.locator('#playPauseBtn').click()
        source.wait_for_function(
            "() => { const i = JSON.parse(localStorage.getItem('gkps-media-info') || 'null');"
            " return i && i.playing === true; }")
        source.wait_for_timeout(1400)
        dock.locator('#playPauseBtn').click()   # pause (toggle now offers pause→play)
        source.wait_for_function(
            "() => { const i = JSON.parse(localStorage.getItem('gkps-media-info') || 'null');"
            " return i && i.playing === false && i.position_s > 0.4; }")
        self._project(dock, self.TEXT)
        self._project(dock, self.VIDEO)
        source.wait_for_timeout(700)
        self.assertTrue(source.evaluate(
            "() => document.querySelector('#mediaStage video').paused"))
        self.assertGreater(self._info(source)['position_s'], 0.4)
        self._close_context(context)

    def test_returning_to_a_video_entry_stays_paused_until_play(self):
        context, dock, source = self._open_pair()
        self._play_video(dock, source)
        dock.locator('#playPauseBtn').click()   # pause deliberately
        source.wait_for_function(
            "() => { const i = JSON.parse(localStorage.getItem('gkps-media-info') || 'null');"
            " return i && i.playing === false; }")
        # navigate away (no guard: paused) and back; still paused, frame held
        self._project(dock, self.TEXT)
        self._project(dock, self.VIDEO)
        source.wait_for_timeout(700)
        self.assertTrue(source.evaluate(
            "() => document.querySelector('#mediaStage video').paused"))
        dock.locator('#playPauseBtn').click()
        source.wait_for_function(
            "() => { const i = JSON.parse(localStorage.getItem('gkps-media-info') || 'null');"
            " return i && i.playing === true; }")
        self._close_context(context)

    def test_scene_entry_restarts_held_video_from_beginning(self):
        context, dock, source = self._open_pair()
        self._play_video(dock, source)
        self.assertGreater(self._info(source)['position_s'], 0.5)
        source.evaluate(
            "() => window.dispatchEvent(new CustomEvent('obsSourceActiveChanged',"
            " {detail: {active: true}}))")
        source.wait_for_function(
            "() => { const i = JSON.parse(localStorage.getItem('gkps-media-info') || 'null');"
            " return i && i.playing === true && i.position_s < 0.6; }")
        self._close_context(context)

    def test_play_after_scene_exit_stop_plays_again(self):
        """Regression (live report): a repeated play press after a scene-exit
        stop rewound the clip must act, even though the stored intent value
        is unchanged ('play' -> 'play' — intents are edges, stamped by seq)."""
        context, dock, source = self._open_pair()
        self._play_video(dock, source, seconds=1.2)
        source.evaluate(
            "() => window.dispatchEvent(new CustomEvent('obsSourceActiveChanged',"
            " {detail: {active: false}}))")
        source.wait_for_function(
            "() => { const i = JSON.parse(localStorage.getItem('gkps-media-info') || 'null');"
            " return i && i.playing === false && i.position_s < 0.05; }")
        dock.locator('#playPauseBtn').click()
        source.wait_for_function(
            "() => { const i = JSON.parse(localStorage.getItem('gkps-media-info') || 'null');"
            " return i && i.playing === true; }")
        self._close_context(context)

    def test_unmuted_play_blocked_stays_paused_not_muted_autoplay(self):
        """Chrome tabs without activation in the source document reject
        unmuted play() (NotAllowedError), and unmuting a muted start is
        policed too (the element is paused). The source must stay paused —
        never silently autoplay on air — and the dock glyph stays 'play'."""
        context, dock, source = self._open_pair()
        source.evaluate(
            "() => { HTMLMediaElement.prototype.play = function () {"
            "   const e = new Error('blocked'); e.name = 'NotAllowedError';"
            "   return Promise.reject(e); }; }")
        self._project(dock, self.VIDEO)
        self._wait_info(source, 'media-')
        source.wait_for_selector('#mediaStage video')
        dock.locator('#playPauseBtn').click()
        source.wait_for_timeout(1200)
        info = self._info(source)
        self.assertFalse(info['playing'])
        self.assertTrue(source.evaluate(
            "() => document.querySelector('#mediaStage video').paused"))
        self._close_context(context)

    def test_guard_prompts_when_stepping_to_video_rest_row(self):
        """Stepping within the video entry to its trailing rest row leaves the
        playing screen, so the guard must prompt exactly like an entry switch."""
        context, dock, source = self._open_pair()
        self._play_video(dock, source, seconds=1.0)
        before = dock.evaluate("() => localStorage.getItem('gkps-display')")
        dock.locator('#nextBtn').click()
        dock.wait_for_selector('#mediaSwitchPrompt:not([hidden])')
        self.assertEqual(dock.evaluate("() => localStorage.getItem('gkps-display')"), before)
        dock.locator('#mediaPromptStay').click()
        source.wait_for_timeout(500)
        self.assertTrue(self._info(source)['playing'])
        dock.locator('#nextBtn').click()
        dock.wait_for_selector('#mediaSwitchPrompt:not([hidden])')
        dock.locator('#mediaPromptSwitch').click()
        source.wait_for_function(
            "() => { const i = JSON.parse(localStorage.getItem('gkps-media-info') || 'null');"
            " return i && i.playing === false; }")
        source.wait_for_function(
            "() => document.getElementById('mediaPlaceholder').classList.contains('is-shown')")
        self._close_context(context)

    def test_video_seek_slider_seeks_and_tracks_position(self):
        context, dock, source = self._open_pair()
        self._project(dock, self.VIDEO)
        self._wait_info(source, 'media-')
        source.wait_for_function(
            "() => { const i = JSON.parse(localStorage.getItem('gkps-media-info') || 'null');"
            " return i && i.duration_s > 5; }")
        self.assertTrue(dock.locator('#mediaSeekWrap').is_visible())
        self.assertFalse(dock.locator('#joypad').is_visible())
        # press-down itself commits the seek (no release needed)
        dock.evaluate(
            "() => { const el = document.getElementById('mediaSeek'); el.value = '250';"
            " el.dispatchEvent(new PointerEvent('pointerdown', {bubbles: true})); }")
        source.wait_for_function(
            "() => { const i = JSON.parse(localStorage.getItem('gkps-media-info') || 'null');"
            " return i && i.position_s > 2 && i.position_s < 5; }")
        dock.evaluate(
            "() => { const el = document.getElementById('mediaSeek'); el.value = '500';"
            " el.dispatchEvent(new Event('input', {bubbles: true}));"
            " el.dispatchEvent(new Event('change', {bubbles: true})); }")
        source.wait_for_function(
            "() => { const i = JSON.parse(localStorage.getItem('gkps-media-info') || 'null');"
            " return i && i.position_s > 3 && i.position_s < 9; }")
        dock.locator('#playPauseBtn').click()
        dock.wait_for_function(
            "() => document.getElementById('mediaSeek').value > 450")
        # switching payloads (seek -> D-pad) still works after the seek:
        # pause first (or the guard prompts), then the PDF opens its D-pad row
        video_row_h = dock.locator('#mediaPadRow').bounding_box()['height']
        dock.locator('#playPauseBtn').click()
        source.wait_for_function(
            "() => { const i = JSON.parse(localStorage.getItem('gkps-media-info') || 'null');"
            " return i && i.playing === false; }")
        self._project(dock, self.PDF)
        self._wait_painted(source, '#mediaStage canvas')
        dock.locator('#fitChip').click()   # width: pad row opens for the D-pad
        dock.wait_for_function(
            "() => document.getElementById('mediaPadRow').classList.contains('is-open')")
        self.assertTrue(dock.locator('#mediaDpad').is_visible())
        dock.wait_for_function(
            "() => document.getElementById('mediaPadRow').getBoundingClientRect().height >= 100")
        dpad_row_h = dock.locator('#mediaPadRow').bounding_box()['height']
        self.assertGreater(dpad_row_h, video_row_h + 40)   # 112px row vs 38px seek row
        self._close_context(context)

    def test_video_transport_play_pause_stop_semantics(self):
        context, dock, source = self._open_pair()
        self._play_video(dock, source, seconds=1.2)
        dock.locator('#playPauseBtn').click()   # pause: position kept
        source.wait_for_function(
            "() => { const i = JSON.parse(localStorage.getItem('gkps-media-info') || 'null');"
            " return i && i.playing === false && i.position_s > 0.3; }")
        dock.locator('#mediaStopBtn').click()   # stop: position forgotten
        source.wait_for_function(
            "() => { const i = JSON.parse(localStorage.getItem('gkps-media-info') || 'null');"
            " return i && i.playing === false && i.position_s < 0.05; }")
        self._close_context(context)

    # ---------- US3: fit, pan, strip, live update ----------------------------

    def test_fit_toggle_cycles_and_t_key_toggles_fit_with_keysheet_line(self):
        context, dock, source = self._open_pair()
        self._project(dock, self.PDF)
        self._wait_painted(source, '#mediaStage canvas')
        fit = dock.locator('#fitChip')
        self.assertFalse(fit.evaluate("el => el.classList.contains('is-fit-active')"))
        fit.click()
        dock.wait_for_function(
            "() => document.getElementById('fitChip').classList.contains('is-fit-active')")
        fit.click()   # height (still active styling)
        dock.wait_for_function(
            "() => document.getElementById('fitChip').title.includes('height')")
        fit.click()   # contain again: primary face gone
        dock.wait_for_function(
            "() => !document.getElementById('fitChip').classList.contains('is-fit-active')")
        dock.evaluate("() => document.getElementById('dockPanel').focus()")
        dock.keyboard.press('t')
        dock.wait_for_function(
            "() => document.getElementById('fitChip').classList.contains('is-fit-active')")
        dock.keyboard.press('k')
        dock.wait_for_selector('#keysheet:not([hidden])')
        self.assertIn('Fit Media', dock.locator('#keysheet').inner_text())
        dock.keyboard.press('Escape')
        self._close_context(context)

    def test_pad_row_appears_only_on_overflow_and_pan_stops_dead_on_release(self):
        context, dock, source = self._open_pair()
        self._project(dock, self.PDF)
        self._wait_painted(source, '#mediaStage canvas')
        self.assertFalse(
            dock.locator('#mediaPadRow').evaluate("el => el.classList.contains('is-open')"))
        dock.locator('#fitChip').click()   # width: portrait page overflows vertically
        dock.wait_for_function(
            "() => document.getElementById('mediaPadRow').classList.contains('is-open')")
        pad = self._stable_pad_box(dock)
        self._hold_dir(dock, 'down', 500)
        self.assertTrue(dock.evaluate(
            "() => document.querySelector('#mediaDpad [data-dir=\"down\"]').classList.contains('is-held')"))
        dock.mouse.up()
        source.wait_for_function(
            "() => { const m = JSON.parse(localStorage.getItem('gkps-media-memory') || 'null');"
            " return m && Object.values(m.entries).some(v => v.pan && v.pan.y < 0); }",
            timeout=5000)
        mem1 = self._memory(source)
        pan1 = [v['pan'] for v in mem1['entries'].values() if 'pan' in v]
        self.assertTrue(pan1 and pan1[0]['y'] < 0, f'no vertical pan recorded: {mem1}')
        dock.wait_for_timeout(600)     # let the release frame land and the pump end
        panA = [v['pan'] for v in self._memory(source)['entries'].values() if 'pan' in v]
        dock.wait_for_timeout(350)
        pan2 = [v['pan'] for v in self._memory(source)['entries'].values() if 'pan' in v]
        self.assertEqual(panA, pan2)   # stop dead on release
        self._close_context(context)

    def test_pan_clamps_to_overflow_and_recenters_on_fit_change(self):
        context, dock, source = self._open_pair()
        self._project(dock, self.PORTRAIT)
        self._wait_painted(source, '#mediaStage .media-host img')
        dock.locator('#fitChip').click()   # width
        dock.wait_for_function(
            "() => document.getElementById('mediaPadRow').classList.contains('is-open')")
        pad = self._stable_pad_box(dock)
        # Width fit overflows vertically only: left/right have nowhere to
        # go and disable; up/down start available (pan centred).
        dock.wait_for_function(
            "() => document.querySelector('#mediaDpad [data-dir=\"left\"]').disabled"
            " && document.querySelector('#mediaDpad [data-dir=\"right\"]').disabled"
            " && !document.querySelector('#mediaDpad [data-dir=\"up\"]').disabled"
            " && !document.querySelector('#mediaDpad [data-dir=\"down\"]').disabled",
            timeout=5000)
        self._hold_dir(dock, 'down', 3000)   # long hold reaches the clamp
        dock.mouse.up()
        source.wait_for_function(
            "() => { const m = JSON.parse(localStorage.getItem('gkps-media-memory') || 'null');"
            " return m && Object.values(m.entries).some(v => v.pan && v.pan.y < -400); }",
            timeout=5000)
        info = self._info(source)
        mem = [v['pan'] for v in self._memory(source)['entries'].values() if 'pan' in v][0]
        self.assertAlmostEqual(mem['y'], -info['overflow']['y'], delta=2)
        # At the bottom clamp the unavailable direction is down — up stays
        # available, and the overflow-free axis stays disabled throughout.
        dock.wait_for_function(
            "() => document.querySelector('#mediaDpad [data-dir=\"down\"]').disabled"
            " && !document.querySelector('#mediaDpad [data-dir=\"up\"]').disabled"
            " && document.querySelector('#mediaDpad [data-dir=\"left\"]').disabled"
            " && document.querySelector('#mediaDpad [data-dir=\"right\"]').disabled",
            timeout=5000)

        def held_face(direction):
            return dock.evaluate(
                "() => { const b = document.querySelector('#mediaDpad [data-dir=\"" + direction + "\"]');"
                " const cs = getComputedStyle(b);"
                " return {held: b.classList.contains('is-held'), shadow: cs.boxShadow,"
                " bg: cs.backgroundColor}; }")

        # Pressing a disabled button must paint no pressed face at all:
        # Chromium still delivers pointerdown to disabled buttons, so the
        # hold must be refused, not merely dimmed.
        self._hold_dir(dock, 'down', 300)
        face = held_face('down')
        self.assertFalse(face['held'])
        self.assertEqual(face['shadow'], 'none')
        self.assertIn(face['bg'], ('rgba(0, 0, 0, 0)', 'transparent'))
        dock.mouse.up()

        # Holding up into the top clamp disables the button mid-hold: the
        # held face must clear then and there, not at release.
        self._hold_dir(dock, 'up', 3500)
        dock.wait_for_function(
            "() => document.querySelector('#mediaDpad [data-dir=\"up\"]').disabled",
            timeout=5000)
        face = held_face('up')
        self.assertFalse(face['held'])
        self.assertEqual(face['shadow'], 'none')
        self.assertIn(face['bg'], ('rgba(0, 0, 0, 0)', 'transparent'))
        dock.mouse.up()
        dock.locator('#fitChip').click()   # height: pan recenters
        dock.wait_for_timeout(400)
        mem = [v['pan'] for v in self._memory(source)['entries'].values() if 'pan' in v][0]
        self.assertEqual(mem, {'x': 0, 'y': 0})
        self._close_context(context)

    def test_overflow_recomputed_on_resize(self):
        context, dock, source = self._open_pair()
        self._project(dock, self.PDF)
        self._wait_painted(source, '#mediaStage canvas')
        dock.locator('#fitChip').click()   # width
        source.wait_for_function(
            "() => { const i = JSON.parse(localStorage.getItem('gkps-media-info') || 'null');"
            " return i && i.overflow && i.overflow.y > 100; }")
        before = self._info(source)['overflow']['y']
        source.set_viewport_size({'width': 800, 'height': 600})
        source.wait_for_function(
            "([before]) => { const i = JSON.parse(localStorage.getItem('gkps-media-info') || 'null');"
            " return i && Math.abs(i.overflow.y - before) > 50; }", arg=[before])
        self._close_context(context)

    def test_page_strip_centres_current_page_like_bait_strip(self):
        context, dock, source = self._open_pair()
        dock.set_viewport_size({'width': 480, 'height': 900})
        self._project(dock, self.LONGPDF)
        self._wait_painted(source, '#mediaStage canvas')
        dock.wait_for_selector('#mediaPages .bait[data-page="9"]')
        dock.locator('#mediaPages .bait[data-page="9"]').click()
        source.wait_for_function(
            "() => { const i = JSON.parse(localStorage.getItem('gkps-media-info') || 'null');"
            " return i && i.page === 9; }")
        # like renderBaits: the current chip is scrolled to the strip's centre
        dock.wait_for_function(
            "() => { const strip = document.getElementById('mediaPageChips');"
            " const chip = strip.querySelector('.bait[data-page=\"9\"]');"
            " if (!chip || !strip.clientWidth) return false;"
            " const s = strip.getBoundingClientRect(), c = chip.getBoundingClientRect();"
            " return Math.abs((c.left + c.width / 2) - (s.left + s.width / 2)) < 70; }",
            timeout=5000)
        self.assertGreater(dock.evaluate(
            "() => document.getElementById('mediaPageChips').scrollLeft"), 0)
        self._close_context(context)

    def test_transport_contextual_slot_by_entry_kind(self):
        context, dock, source = self._open_pair()
        self._project(dock, self.TEXT)
        self.assertFalse(dock.locator('#baitStrip').is_visible())   # no baits on a text entry
        self.assertFalse(dock.locator('#fitChip').is_visible())
        self._project(dock, self.IMAGE)
        self._wait_painted(source, '#mediaStage .media-host img')
        self.assertTrue(dock.locator('#fitChip').is_visible())
        self.assertFalse(dock.locator('#mediaVideoCtl').is_visible())
        self._project(dock, self.VIDEO)
        self._wait_info(source, 'media-')
        self.assertTrue(dock.locator('#mediaVideoCtl').is_visible())
        self._project(dock, self.PDF)
        self._wait_painted(source, '#mediaStage canvas')
        self.assertTrue(dock.locator('#mediaPages').is_visible())
        self._close_context(context)

    def test_replaced_file_takes_over_on_held_source_without_refresh(self):
        context, dock, source = self._open_pair()
        old_sha, new_sha = 'a' * 64, 'd' * 64
        self._project(dock, self.IMAGE)
        self._wait_painted(source, '#mediaStage .media-host img')
        self.assertEqual(self._info(source)['sha256'], old_sha)

        def swapped(route):
            response = route.fetch()
            body = response.body().replace(old_sha.encode(), new_sha.encode())
            route.fulfill(status=response.status, headers=response.headers, body=body)
        source.route('**/projector?service=*', swapped)
        source.wait_for_function(
            "([sha]) => { const i = JSON.parse(localStorage.getItem('gkps-media-info') || 'null');"
            " return i && i.sha256 === sha; }", arg=[new_sha])
        source.wait_for_function(
            "() => { const img = document.querySelector('#mediaStage .media-host img');"
            " return img && img.naturalWidth === 300; }")
        self._close_context(context)

    def _placeholder(self, source):
        return source.evaluate(
            "() => { const p = document.getElementById('mediaPlaceholder');"
            " return {shown: p.classList.contains('is-shown'), kind: p.dataset.kind,"
            " title: document.getElementById('mediaPlaceholderTitle').textContent,"
            " msg: document.getElementById('mediaPlaceholderMsg').textContent}; }")

    def test_empty_placeholder_shows_without_state_and_at_rest(self):
        context, dock, source = self._open_pair()
        source.wait_for_function(
            "() => document.getElementById('mediaPlaceholder').classList.contains('is-shown')")
        # empty state is branding only: washed GKPS logo, no title text shown
        self.assertTrue(source.evaluate(
            "() => { const l = document.getElementById('mediaPlaceholderLogo');"
            " const t = document.getElementById('mediaPlaceholderTitle');"
            " return l && !l.hidden && t.hidden; }"))
        self._project(dock, self.IMAGE)
        self._wait_painted(source, '#mediaStage .media-host img')
        source.wait_for_function(
            "() => !document.getElementById('mediaPlaceholder').classList.contains('is-shown')")
        dock.locator('#nextBtn').click()   # the entry's trailing rest
        source.wait_for_function(
            "() => document.getElementById('mediaPlaceholder').classList.contains('is-shown')")
        self.assertEqual(self._placeholder(source)['kind'], 'empty')
        # the placeholder stacks above the held media (hit-testing skips it:
        # pointer-events none by design, so compare stacking directly)
        self.assertTrue(source.evaluate(
            "() => { const pz = Number(getComputedStyle(document.getElementById('mediaPlaceholder')).zIndex);"
            " const hz = Number(getComputedStyle(document.querySelector('.media-host')).zIndex);"
            " return pz > hz; }"))
        dock.locator('#prevBtn').click()   # back to the media screen
        self._wait_painted(source, '#mediaStage .media-host img')
        source.wait_for_function(
            "() => !document.getElementById('mediaPlaceholder').classList.contains('is-shown')")
        self._close_context(context)

    def test_placeholder_does_not_remorph_on_poll_cycles(self):
        """The 10 s re-read must not restart the placeholder fade: once shown
        at rest, the class stays put across poll cycles (no blink)."""
        context, dock, source = self._open_pair()
        self._project(dock, self.IMAGE)
        self._wait_painted(source, '#mediaStage .media-host img')
        dock.locator('#nextBtn').click()   # trailing rest: empty placeholder
        source.wait_for_function(
            "() => document.getElementById('mediaPlaceholder').classList.contains('is-shown')")
        source.evaluate(
            "() => { window.__phFlips = 0;"
            " const el = document.getElementById('mediaPlaceholder');"
            " new MutationObserver(() => {"
            "   if (!el.classList.contains('is-shown')) window.__phFlips++;"
            " }).observe(el, {attributes: true, attributeFilter: ['class']}); }")
        source.wait_for_timeout(1600)      # >5 poll cycles at the test interval
        self.assertEqual(source.evaluate("() => window.__phFlips"), 0)
        self._close_context(context)

    def test_loading_placeholder_while_bytes_in_flight_then_paints(self):
        context, dock, source = self._open_pair(hold=(self.pdf_sha,))
        self._project(dock, self.PDF)
        source.wait_for_function(
            "() => { const p = document.getElementById('mediaPlaceholder');"
            " return p.classList.contains('is-shown') && p.dataset.kind === 'loading'; }")
        held = self._held_routes[self.pdf_sha]
        held.fulfill(status=200, body=self.files[self.pdf_sha])
        self._wait_painted(source, '#mediaStage canvas')
        source.wait_for_function(
            "() => !document.getElementById('mediaPlaceholder').classList.contains('is-shown')")
        self._close_context(context)

    def test_rest_row_clicked_during_pdf_load_still_shows_placeholder(self):
        """Race: the operator moves to the entry's rest row while its first
        page is still painting. The paint completion must re-evaluate the
        current screen (rest -> empty placeholder), not blindly hide it."""
        context, dock, source = self._open_pair(hold=(self.pdf_sha,))
        self._project(dock, self.PDF)
        source.wait_for_function(
            "() => { const p = document.getElementById('mediaPlaceholder');"
            " return p.classList.contains('is-shown') && p.dataset.kind === 'loading'; }")
        dock.evaluate(
            "(i) => { const li = document.querySelector('.entryli[data-index=\"' + i + '\"]');"
            " li.querySelectorAll('.screenerow')[1].click(); }", self.PDF)
        held = self._held_routes[self.pdf_sha]
        held.fulfill(status=200, body=self.files[self.pdf_sha])
        source.wait_for_function(
            "() => { const p = document.getElementById('mediaPlaceholder');"
            " return p.classList.contains('is-shown') && p.dataset.kind === 'empty'; }")
        self._close_context(context)

    def test_error_placeholder_shows_failure_message(self):
        context, dock, source = self._open_pair(missing=('a' * 64,))
        self._project(dock, self.IMAGE)
        source.wait_for_function(
            "() => { const p = document.getElementById('mediaPlaceholder');"
            " return p.classList.contains('is-shown') && p.dataset.kind === 'error'; }")
        self.assertIn('unavailable', self._placeholder(source)['msg'].lower())
        self._close_context(context)

    def test_arrows_move_pdf_pages_and_cross_at_boundary(self):
        context, dock, source = self._open_pair()
        self._project(dock, self.PDF)
        self._wait_painted(source, '#mediaStage canvas')
        # The canvas exists before the document loads; page stepping needs
        # the published page count, so wait for it before pressing arrows.
        source.wait_for_function(
            "() => { const i = JSON.parse(localStorage.getItem('gkps-media-info') || 'null');"
            " return i && i.page_count === 3; }")
        dock.locator('#nextBtn').click()
        source.wait_for_function(
            "() => { const i = JSON.parse(localStorage.getItem('gkps-media-info') || 'null');"
            " return i && i.page === 2; }")
        dock.locator('#nextBtn').click()
        source.wait_for_function(
            "() => { const i = JSON.parse(localStorage.getItem('gkps-media-info') || 'null');"
            " return i && i.page === 3; }")
        dock.locator('#nextBtn').click()   # boundary: steps to the rest screen
        source.wait_for_function(
            "() => document.getElementById('mediaPlaceholder').classList.contains('is-shown')")
        dock.locator('#prevBtn').click()   # back to the media screen, still page 3
        self._wait_painted(source, '#mediaStage canvas')
        source.wait_for_function(
            "() => { const i = JSON.parse(localStorage.getItem('gkps-media-info') || 'null');"
            " return i && i.page === 3 && !document.getElementById('mediaPlaceholder').classList.contains('is-shown'); }")
        self._close_context(context)

    def test_space_toggles_video_and_eye_disabled_on_media(self):
        context, dock, source = self._open_pair()
        self._project(dock, self.VIDEO)
        self._wait_info(source, 'media-')
        source.wait_for_selector('#mediaStage video')
        dock.wait_for_function(
            "() => document.getElementById('blankBtn').disabled === true")
        dock.evaluate("() => document.getElementById('dockPanel').focus()")
        dock.keyboard.press(' ')
        source.wait_for_function(
            "() => { const i = JSON.parse(localStorage.getItem('gkps-media-info') || 'null');"
            " return i && i.playing === true; }")
        dock.keyboard.press(' ')
        source.wait_for_function(
            "() => { const i = JSON.parse(localStorage.getItem('gkps-media-info') || 'null');"
            " return i && i.playing === false; }")
        self._project(dock, self.TEXT)
        dock.wait_for_function(
            "() => document.getElementById('blankBtn').disabled === false")
        self._close_context(context)

    def test_transport_resets_at_rest_rows_for_every_entry_kind(self):
        """At a rest row the transport's contextual slot is neutral — no fit
        chip, page strip, video transport, seek/D-pad row, bait strip or
        edition chip — whatever kind of entry the rest belongs to. Stepping
        back to the entry's screen restores its controls (memory intact)."""
        context, dock, source = self._open_pair()

        def wait_neutral():
            dock.wait_for_function(
                "() => ['fitChip', 'transChip', 'baitStrip', 'mediaPages',"
                " 'mediaVideoCtl', 'mediaSeekWrap', 'mediaDpad'].every("
                "id => document.getElementById(id).hidden)"
                " && !document.getElementById('mediaPadRow').classList.contains('is-open')",
                timeout=8000)

        def click_rest_row(index):
            dock.evaluate(
                "(i) => { const li = document.querySelector('.entryli[data-index=\"' + i + '\"]');"
                " li.querySelectorAll('.screenerow')[1].click(); }", index)

        # PDF at fit-width: fit chip, page strip and the open pad row all go.
        self._project(dock, self.PDF)
        self._wait_painted(source, '#mediaStage canvas')
        source.wait_for_function(
            "() => { const i = JSON.parse(localStorage.getItem('gkps-media-info') || 'null');"
            " return i && i.page_count === 3; }")
        dock.locator('#fitChip').click()
        dock.wait_for_function(
            "() => document.getElementById('mediaPadRow').classList.contains('is-open')")
        self.assertTrue(dock.locator('#mediaPages').is_visible())
        click_rest_row(self.PDF)
        wait_neutral()
        dock.locator('#prevBtn').click()   # back to the media screen: controls return
        dock.wait_for_function(
            "() => !document.getElementById('fitChip').hidden"
            " && !document.getElementById('mediaPages').hidden")

        # Video (paused, so no guard): transport buttons and the seek row go.
        self._project(dock, self.VIDEO)
        source.wait_for_function(
            "() => { const i = JSON.parse(localStorage.getItem('gkps-media-info') || 'null');"
            " return i && i.duration_s > 5; }")
        self.assertTrue(dock.locator('#mediaVideoCtl').is_visible())
        self.assertTrue(dock.locator('#mediaSeekWrap').is_visible())
        dock.locator('#nextBtn').click()
        wait_neutral()

        # Slides: the page strip goes.
        self._project(dock, self.SLIDES)
        self._wait_painted(source, '#mediaStage canvas')
        dock.wait_for_function(
            "() => !document.getElementById('mediaPages').hidden")
        click_rest_row(self.SLIDES)
        wait_neutral()

        # Text: already neutral, and stays neutral at its rest.
        self._project(dock, self.TEXT)
        dock.locator('#nextBtn').click()
        wait_neutral()

        # Song: the bait strip goes at the bait's rest row.
        self._project(dock, self.SONG)
        dock.wait_for_function(
            "() => !document.getElementById('baitStrip').hidden")
        dock.locator('#nextBtn').click()
        wait_neutral()

        # Passage: the edition chip goes at the trailing rest.
        self._project(dock, self.PASSAGE)
        dock.wait_for_function(
            "() => !document.getElementById('transChip').hidden")
        dock.locator('#nextBtn').click()   # verse 2: chip still there
        dock.locator('#nextBtn').click()   # trailing rest
        wait_neutral()
        self._close_context(context)

    def test_keysheet_media_group_lists_fit_and_play_pause(self):
        context, dock, source = self._open_pair()
        dock.evaluate("() => document.getElementById('dockPanel').focus()")
        dock.keyboard.press('k')
        dock.wait_for_selector('#keysheet:not([hidden])')
        groups = dock.evaluate(
            "() => Array.from(document.querySelectorAll('.ksgroup')).map(g => ({"
            " head: g.querySelector('h4').textContent, text: g.textContent }))")
        media = [g for g in groups if g['head'] == 'Media']
        self.assertTrue(media and 'Fit Media' in media[0]['text']
                        and 'Play / Pause' in media[0]['text'], groups)
        service = [g for g in groups if g['head'] == 'Service'][0]
        self.assertNotIn('Fit Media', service['text'])
        dock.keyboard.press('Escape')
        self._close_context(context)

    def test_dock_reconcile_downloads_missing_bytes_and_marks_ready(self):
        context = self.browser.new_context(viewport={'width': 1280, 'height': 900})
        context.add_init_script(
            "window.GKPS_MEDIA_POLL_MS = 300; window.GKPS_FRESHNESS_INTERVAL = 300;")
        state = {'downloaded': False, 'transfers': 0}
        dock = context.new_page()
        source = context.new_page()
        source.set_viewport_size({'width': 1280, 'height': 720})

        def companion(route):
            url = route.request.url
            headers = {'Access-Control-Allow-Origin': route.request.headers.get('origin', '*'),
                       'Content-Type': 'application/json'}
            if url.endswith('/v1/status'):
                route.fulfill(status=200, headers=headers, body='{"write_token":"tok"}')
            elif url.endswith('/v1/files'):
                files = [{'sha256': 'a' * 64}] if state['downloaded'] else []
                route.fulfill(status=200, headers=headers,
                              body='{"files":' + str(files).replace("'", '"') + '}')
            elif url.endswith('/v1/transfers') and route.request.method == 'GET':
                state['transfers'] += 1
                if state['downloaded']:
                    jobs = [{'sha256': 'a' * 64, 'direction': 'download',
                             'status': 'completed', 'bytes_done': 100, 'size': 100}]
                elif state['transfers'] > 1:
                    jobs = [{'sha256': 'a' * 64, 'direction': 'download',
                             'status': 'active', 'bytes_done': 50, 'size': 100}]
                else:
                    jobs = []
                route.fulfill(status=200, headers=headers,
                              body='{"transfers":' + str(jobs).replace("'", '"') + ',"retrying":[]}')
            elif url.endswith('/v1/transfers'):
                state['downloaded'] = True
                route.fulfill(status=200, headers=headers, body='{}')
            elif url.endswith('/v1/auto-downloads/sync'):
                route.fulfill(status=200, headers=headers, body='{}')
            elif '/v1/files/' in url:
                headers = {'Access-Control-Allow-Origin': route.request.headers.get('origin', '*'),
                           'Content-Type': 'application/octet-stream'}
                ok = state['downloaded']
                route.fulfill(status=200 if ok else 404, headers=headers,
                              body=self.files['a' * 64] if ok else b'')
            else:
                route.fulfill(status=404, headers=headers, body='{}')
        for page in (dock, source):
            page.route('http://127.0.0.1:63174/**', companion)
        import re
        dock.route(re.compile(r'/media-library/cloud/manifest/'), lambda r: r.fulfill(
            status=200, content_type='application/json',
            body='{"files":[{"sha256":"' + 'a' * 64 + '","eligible_until":"2999-01-01T00:00:00Z"}]}'))
        dock.route(re.compile(r'/media-library/cloud/[0-9a-f]+/download/'), lambda r: r.fulfill(
            status=200, content_type='application/json', body='{"url":"https://r2.test/x"}'))
        dock.goto(self.live_server_url + '/obs/dock')
        dock.locator('.servicerow[data-name="Media Source Service"]').first.click()
        dock.wait_for_selector('.entryrow')
        source.goto(self.live_server_url + '/obs/source/media')
        self._project(dock, self.IMAGE)
        self._wait_painted(source, '#mediaStage .media-host img')
        self._close_context(context)
