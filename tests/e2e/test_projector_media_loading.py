"""The projector media loading ring (spec 280 / ITEM-304).

While a media entry loads or renders on the projector the stage shows a centred
ring instead of blank canvas; it ends on ready, on the missing glyph, and never
shows on a rest screen. Companion responses are held (the pending pattern from
test_image_display) so each pending window can be read before it settles.
"""
import hashlib
import io
import struct
import unittest
import wave
import zlib
from datetime import date
from pathlib import Path

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import override_settings, tag

from multimedia.tatib import models as tatib

try:
    from playwright.sync_api import expect
    from tests.e2e.browser import sync_playwright
    HAS_PLAYWRIGHT = True
except ImportError:  # pragma: no cover
    HAS_PLAYWRIGHT = False


def _png(width=12, height=6):
    def chunk(kind, content):
        return (struct.pack('!I', len(content)) + kind + content
                + struct.pack('!I', zlib.crc32(kind + content) & 0xffffffff))
    rows = b''.join(b'\0' + bytes((33, 93, 65, 255)) * width for _ in range(height))
    return (b'\x89PNG\r\n\x1a\n'
            + chunk(b'IHDR', struct.pack('!2I5B', width, height, 8, 6, 0, 0, 0))
            + chunk(b'IDAT', zlib.compress(rows)) + chunk(b'IEND', b''))


def _wav():
    output = io.BytesIO()
    with wave.open(output, 'wb') as audio:
        audio.setnchannels(1)
        audio.setsampwidth(1)
        audio.setframerate(8000)
        audio.writeframes(bytes([128, 144, 160, 144]) * 20000)
    return output.getvalue()


def _webm():
    return (Path(__file__).resolve().parents[2]
            / 'specs/116-video-media-display/demo.webm').read_bytes()


def _pdf():
    """A three-page PDF; no external fixture (test_pdf_display's builder)."""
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


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class ProjectorMediaLoadingE2ETests(StaticLiveServerTestCase):
    def setUp(self):
        super().setUp()
        self.service = tatib.TataIbadah.objects.create(
            name='Loading indicator service', date=date(2026, 12, 12), is_active=True)
        tatib.ServiceEntry.objects.create(tatib=self.service, kind=tatib.ServiceEntryKind.TEXT,
                                          order_number=1, title='Opening', text='Welcome')
        self.files = {}
        self.entries = {}
        kinds = (
            ('image', 'a' * 64, _png(), 'image', 'church.png', 'Church image'),
            ('audio', 'b' * 64, _wav(), 'audio', 'recording.wav', 'Musik persembahan'),
            ('video', None, _webm(), 'video', 'library-demo.webm', 'Welcome video'),
            ('pdf', None, _pdf(), 'pdf', 'order.pdf', 'Order of service'),
        )
        for order, (slug, sha, body, family, filename, title) in enumerate(kinds, start=2):
            sha = sha or hashlib.sha256(body).hexdigest()
            media = tatib.MediaIdentity.objects.create(
                sha256=sha, byte_count=len(body), family=family, display_filename=filename)
            self.files[sha] = body
            self.entries[slug] = tatib.ServiceEntry.objects.create(
                tatib=self.service, kind=tatib.ServiceEntryKind.MEDIA, order_number=order,
                media=media, media_filename=filename, title=title)
        tatib.ServiceEntry.objects.create(tatib=self.service, kind=tatib.ServiceEntryKind.TEXT,
                                          order_number=6, title='Closing', text='Amen')
        self.playwright = sync_playwright().start()
        try:
            self.browser = self.playwright.chromium.launch()
        except Exception as error:  # pragma: no cover
            self.playwright.stop()
            raise unittest.SkipTest(f'playwright browser unavailable: {error}')

    def tearDown(self):
        self.browser.close()
        self.playwright.stop()
        super().tearDown()

    def _headers(self, route):
        return {'Access-Control-Allow-Origin': route.request.headers.get('origin', '*'),
                'Content-Type': 'application/octet-stream'}

    # One-argument handlers only: Playwright Python calls a two-argument handler
    # as (route, request), so a defaulted second parameter would receive the
    # Request object (the neighbour tests' handlers are all one-argument).
    def _serve_handler(self, body):
        def handler(route):
            route.fulfill(status=200, headers=self._headers(route), body=body)
        return handler

    def _fail_handler(self):
        def handler(route):
            route.fulfill(status=404, headers=self._headers(route), body=b'')
        return handler

    def _hold_handler(self, sha):
        def handler(route):
            # Answered by nothing until the test releases it: the media screen
            # stays pending, which is the state under test.
            self.held_routes[sha].append(route)
        return handler

    def _page(self, held=(), failed=()):
        page = self.browser.new_page(viewport={'width': 1440, 'height': 900})
        self.held_routes = {sha: [] for sha in held}
        for sha, body in self.files.items():
            if sha in self.held_routes:
                handler = self._hold_handler(sha)
            elif sha in failed:
                handler = self._fail_handler()
            else:
                handler = self._serve_handler(body)
            page.route('http://127.0.0.1:63174/v1/files/' + sha, handler)
        page.goto(self.live_server_url + f'/projector?service={self.service.pk}')
        page.keyboard.press('Space')
        return page

    def _goto_entry(self, page, slug):
        """Step entry-by-entry from Opening (screen 0) to the named media entry."""
        order = self.entries[slug].order_number
        for _ in range(order - 1):
            page.keyboard.press('Control+ArrowRight')

    def _ring(self, page):
        return page.locator('.screen.is-active .screen__media-loading')

    def _assert_ring_pending(self, page, box_selector):
        # In-page wait, not expect-polled visibility: while the companion route is
        # held, driver-side polling assertions desync in this Playwright version
        # (the neighbour pending tests assert the same way). Single-shot reads after.
        page.wait_for_function(
            "() => { const r = document.querySelector('.screen.is-active .screen__media-loading');"
            " return Boolean(r) && !r.hidden; }")
        self.assertTrue(self._ring(page).is_visible())
        self.assertEqual(page.locator(box_selector).get_attribute('aria-busy'), 'true')

    def _release(self, sha):
        for route in self.held_routes.pop(sha, []):
            route.fulfill(status=200, headers=self._headers(route), body=self.files[sha])

    def _abort_held(self):
        for routes in self.held_routes.values():
            for route in routes:
                route.abort()

    def test_an_image_screen_shows_the_ring_while_held_then_paints(self):
        """FR-001/FR-005, SC-001: 44px ring centred in the box, aria-busy, then the fit."""
        sha = self.entries['image'].media.sha256
        page = self._page(held=(sha,))
        try:
            self._goto_entry(page, 'image')
            self._assert_ring_pending(page, '.screen.is-active [data-media-image]')
            expect(page.locator('.screen.is-active .screen__image')).to_be_hidden()
            expect(page.locator('.screen.is-active .screen__image-missing')).to_be_hidden()
            # Reduced motion stops the spin, which also makes the ring's box measurable.
            page.emulate_media(reduced_motion='reduce')
            measured = page.evaluate("""(boxSel) => {
              const host = document.querySelector(boxSel);
              const ring = host.querySelector('.screen__media-loading');
              const h = host.getBoundingClientRect(), r = ring.getBoundingClientRect();
              return {w: r.width, h: r.height,
                      dcx: Math.abs((r.left + r.width / 2) - (h.left + h.width / 2)),
                      dcy: Math.abs((r.top + r.height / 2) - (h.top + h.height / 2)),
                      label: ring.getAttribute('aria-label'),
                      anim: getComputedStyle(ring).animationName};
            }""", arg='.screen.is-active [data-media-image]')
            self.assertAlmostEqual(measured['w'], 44, delta=1.5)
            self.assertAlmostEqual(measured['h'], 44, delta=1.5)
            self.assertLessEqual(measured['dcx'], 1.5)
            self.assertLessEqual(measured['dcy'], 1.5)
            self.assertEqual(measured['label'], 'Loading media')
            self.assertEqual(measured['anim'], 'none')

            self._release(sha)
            expect(page.locator('.screen.is-active .screen__image')).to_be_visible()
            expect(self._ring(page)).to_be_hidden()
            self.assertIsNone(page.locator(
                '.screen.is-active [data-media-image]').get_attribute('aria-busy'))
        finally:
            self._abort_held()
            page.close()

    def test_a_failed_image_load_shows_the_glyph_without_the_ring(self):
        """FR-003, SC-004: failure paints the glyph alone; the ring does not remain."""
        sha = self.entries['image'].media.sha256
        page = self._page(failed=(sha,))
        self._goto_entry(page, 'image')
        expect(page.locator('.screen.is-active .screen__image-missing')).to_be_visible()
        expect(self._ring(page)).to_be_hidden()
        page.close()

    def test_an_audio_screen_shows_the_ring_until_ready(self):
        """FR-002, SC-002: ring in place of the hidden player until the recording is ready."""
        sha = self.entries['audio'].media.sha256
        page = self._page(held=(sha,))
        try:
            self._goto_entry(page, 'audio')
            self._assert_ring_pending(page, '.screen.is-active [data-media-audio]')
            expect(page.locator('.screen.is-active .screen__audio-player')).to_be_hidden()

            self._release(sha)
            expect(page.locator('.screen.is-active .screen__audio-player')).to_be_visible()
            expect(self._ring(page)).to_be_hidden()
        finally:
            self._abort_held()
            page.close()

    def test_a_video_screen_shows_the_ring_and_hides_play_until_ready(self):
        """FR-002, SC-002: ring centred on play's seat; play hidden until loadedmetadata."""
        sha = self.entries['video'].media.sha256
        page = self._page(held=(sha,))
        try:
            self._goto_entry(page, 'video')
            self._assert_ring_pending(page, '.screen.is-active [data-media-video]')
            expect(page.locator('.screen.is-active .screen__video')).to_be_hidden()
            expect(page.locator('.screen.is-active .screen__video-play')).to_be_hidden()

            self._release(sha)
            expect(page.locator('.screen.is-active .screen__video')).to_be_visible()
            expect(page.locator('.screen.is-active .screen__video-play')).to_be_visible()
            expect(self._ring(page)).to_be_hidden()
        finally:
            self._abort_held()
            page.close()

    def test_a_pdf_screen_shows_the_ring_until_its_first_page_paints(self):
        """FR-001, SC-003: ring from activation until the first page paints."""
        sha = self.entries['pdf'].media.sha256
        page = self._page(held=(sha,))
        try:
            self._goto_entry(page, 'pdf')
            self._assert_ring_pending(page, '.screen.is-active [data-media-pdf]')
            expect(page.locator('.screen.is-active .screen__pdf-page')).to_be_hidden()

            self._release(sha)
            page.wait_for_function(
                "() => { const c = document.querySelector('.screen.is-active .screen__pdf-page');"
                " return Boolean(c) && !c.hidden && c.style.width !== ''; }")
            expect(self._ring(page)).to_be_hidden()
        finally:
            self._abort_held()
            page.close()

    def test_no_ring_on_the_rest_after_a_media_entry(self):
        """FR-004, SC-004: the built-in rest after a media screen is blank, ring-free."""
        sha = self.entries['image'].media.sha256
        page = self._page(held=(sha,))
        try:
            self._goto_entry(page, 'image')
            page.keyboard.press('ArrowRight')   # the image entry's rest screen
            self.assertEqual(
                page.locator('.screen.is-active .screen__media-loading').count(), 0)
            self.assertEqual(
                page.locator('.screen.is-active').get_attribute('class'), 'screen is-blank is-active')
        finally:
            self._abort_held()
            page.close()
