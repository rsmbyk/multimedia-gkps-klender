"""Spec 263 — the corner cue's Go To button.

The button is a pointer path to the same Go To panel the `G` key opens. These tests drive the
real projector route: focus, overlay interception, the shared aria state and the cue geometry.
"""

import io
import unittest
import wave
from datetime import date

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import override_settings, tag

from multimedia.songs import models as songs
from multimedia.tatib import models as tatib

try:
    from playwright.sync_api import sync_playwright

    HAS_PLAYWRIGHT = True
except ImportError:  # pragma: no cover - depends on environment
    HAS_PLAYWRIGHT = False


def _wav():
    output = io.BytesIO()
    with wave.open(output, 'wb') as audio:
        audio.setnchannels(1)
        audio.setsampwidth(1)
        audio.setframerate(8000)
        audio.writeframes(bytes([128, 144, 160, 144]) * 20000)
    return output.getvalue()


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class CueSearchButtonE2ETests(StaticLiveServerTestCase):
    def setUp(self):
        super().setUp()
        self.service = tatib.TataIbadah.objects.create(
            name='Ibadah Cue', date=date(2026, 11, 30), is_active=True)
        for order, text in enumerate(('Salam', 'Doa', 'Firman'), 1):
            tatib.ServiceEntry.objects.create(
                tatib=self.service, kind=tatib.ServiceEntryKind.TEXT, order_number=order,
                title=text, text=f'{text} umat Tuhan.\n\nHaleluya.')
        self.empty = tatib.TataIbadah.objects.create(
            name='Ibadah Kosong', date=date(2026, 11, 30), is_active=True)
        self.audio_service = tatib.TataIbadah.objects.create(
            name='Ibadah Musik', date=date(2026, 11, 30), is_active=True)
        media = tatib.MediaIdentity.objects.create(
            sha256='b' * 64, byte_count=len(_wav()), family='audio',
            display_filename='recording.wav')
        tatib.ServiceEntry.objects.create(
            tatib=self.audio_service, kind=tatib.ServiceEntryKind.MEDIA, order_number=1,
            media=media, media_filename='recording.wav', title='Musik')

        book = songs.Book.objects.create(
            name='Nyanyian Kidung Baru', short_name='NKB', is_hymn_book=True)
        song = songs.Song.objects.create(book=book, number=43, title='Sinar Matahari Pagi')
        songs.Verse.objects.create(song=song, number=1, lyric='Sinar matahari pagi')

        self._playwright = sync_playwright().start()
        try:
            self.browser = self._playwright.chromium.launch()
        except Exception as error:  # pragma: no cover - depends on environment
            self._playwright.stop()
            raise unittest.SkipTest(f'playwright browser unavailable: {error}')

    def tearDown(self):
        if getattr(self, '_playwright', None) is not None:
            self.browser.close()
            self._playwright.stop()
            self._playwright = None
        super().tearDown()

    # ---------- helpers -------------------------------------------------------

    def _context(self, width=1920, height=1080, audio=False):
        context = self.browser.new_context(viewport={'width': width, 'height': height})
        if audio:
            body = _wav()
            context.route('**/v1/files/**', lambda route: route.fulfill(
                status=200, body=body, headers={
                    'Content-Type': 'audio/wav',
                    'Access-Control-Allow-Origin': '*',
                }))
        return context

    def _projector(self, context, service=None, width=1920, height=1080):
        page = context.new_page()
        page.set_default_timeout(3000)
        service = self.service if service is None else service
        page.goto(self.live_server_url + f'/projector?service={service.pk}')
        page.wait_for_selector('.screen', state='attached')
        return page

    def _find(self, page):
        page.wait_for_selector('#cue-find', state='attached')
        return page.locator('#cue-find')

    def _rect(self, page, selector):
        box = page.locator(selector).first.bounding_box()
        self.assertIsNotNone(box, selector)
        return box

    def _style(self, page, selector, *names):
        return page.eval_on_selector(
            selector,
            "(el, names) => Object.fromEntries(names.map(n => [n, getComputedStyle(el)[n]]))",
            list(names))

    def _flags(self, page):
        return page.evaluate("""() => ({
          open: document.body.classList.contains('find-open'),
          hidden: document.getElementById('projectorFind').hidden,
          aria: (document.getElementById('cue-find') || {}).getAttribute
            ? document.getElementById('cue-find').getAttribute('aria-expanded') : null,
          focus: document.activeElement && document.activeElement.id,
        })""")

    # ---------- US1: pointer opens Go To --------------------------------------

    def test_click_opens_go_to_and_focuses_input(self):
        context = self._context()
        page = self._projector(context)
        self._find(page).click()
        page.wait_for_function("() => document.body.classList.contains('find-open')")
        flags = self._flags(page)
        self.assertFalse(flags['hidden'])
        self.assertEqual(flags['focus'], 'projectorFindInput')
        self.assertEqual(flags['aria'], 'true')
        context.close()

    def test_button_states_match_service_list(self):
        context = self._context()
        page = self._projector(context)
        find = self._find(page)
        rest = self._style(page, '#cue-find', 'color', 'backgroundColor', 'borderRadius')
        self.assertEqual(rest['color'], 'rgb(81, 77, 71)')
        self.assertEqual(rest['borderRadius'], '5px')
        find.hover()
        page.wait_for_timeout(180)
        hover = self._style(page, '#cue-find', 'color', 'backgroundColor')
        self.assertEqual(hover['color'], 'rgb(129, 125, 116)')
        self.assertEqual(hover['backgroundColor'], 'rgb(42, 39, 34)')
        box = self._rect(page, '#cue-find')
        page.mouse.move(box['x'] + 12, box['y'] + 12)
        page.mouse.down()
        page.wait_for_timeout(180)
        active = self._style(page, '#cue-find', 'color', 'backgroundColor')
        self.assertEqual(active['color'], 'rgb(232, 228, 220)')
        self.assertEqual(active['backgroundColor'], 'rgb(42, 39, 34)')
        page.mouse.up()
        page.wait_for_timeout(200)
        opened = self._style(page, '#cue-find', 'color', 'backgroundColor')
        self.assertEqual(opened, active)
        context.close()

    def test_focus_visible_outline(self):
        context = self._context()
        page = self._projector(context)
        for _ in range(8):
            page.keyboard.press('Tab')
            if page.evaluate("() => document.activeElement && document.activeElement.id") == 'cue-find':
                break
        self.assertEqual(page.evaluate("() => document.activeElement.id"), 'cue-find')
        focus = page.eval_on_selector('#cue-find', """el => ({
          visible: el.matches(':focus-visible'),
          width: getComputedStyle(el).outlineWidth,
          offset: getComputedStyle(el).outlineOffset,
        })""")
        self.assertTrue(focus['visible'])
        self.assertEqual(focus['width'], '1px')
        self.assertEqual(focus['offset'], '3px')
        context.close()

    def test_chosen_result_follows_existing_go_to_flow(self):
        context = self._context()
        page = self._projector(context)
        page.wait_for_function("() => window.GKPSProjectorLibrary.ready()")
        self._find(page).click()
        page.fill('#projectorFindInput', 'NKB 43')
        page.wait_for_timeout(400)
        page.keyboard.press('Enter')
        page.wait_for_function(
            "() => !!document.querySelector('.projector-detour.is-active')")
        label = page.eval_on_selector(
            '#cue-prefix', 'el => el.textContent')
        self.assertIn('NKB 43', label)
        context.close()

    def test_cue_geometry_shifts_by_26px(self):
        context = self._context()
        page = self._projector(context)
        page.wait_for_function("() => document.getElementById('cue-prefix').textContent.trim()")
        service = self._rect(page, '#cue-service')
        find = self._rect(page, '#cue-find')
        separator = self._rect(page, '.cue-separator')
        prefix = self._rect(page, '#cue-prefix')
        next_box = self._rect(page, '#cue-next')
        keys = self._rect(page, '.keys')
        self.assertEqual(round(service['x']), 32)
        self.assertEqual(round(find['x']), 58)
        self.assertEqual(round(find['width']), 24)
        self.assertEqual(round(find['height']), 24)
        # Base numbers for this fixture (measured in the detached base worktree):
        # separator 61.1, prefix 73, next 170.45, keys 1854. The live spec freezes
        # service 312's wider label; this fixture checks the same uniform +26px shift.
        self.assertAlmostEqual(separator['x'], 87.1, delta=2)
        self.assertAlmostEqual(prefix['x'], 99, delta=2)
        self.assertAlmostEqual(next_box['x'], 196.45, delta=2)
        self.assertEqual(round(keys['x']), 1854)
        context.close()

    # ---------- US2: the existing gates still hold ----------------------------

    def test_empty_stage_keeps_cue_find(self):
        context = self._context()
        page = self._projector(context, service=self.empty)
        find = self._find(page)
        self.assertTrue(find.is_visible())
        box = self._rect(page, '#cue-find')
        self.assertEqual(round(box['x']), 58)
        find.click()
        page.wait_for_function("() => document.body.classList.contains('find-open')")
        context.close()

    def test_overlay_click_over_button_closes_panel(self):
        context = self._context()
        page = self._projector(context)
        find = self._find(page)
        find.click()
        page.wait_for_function("() => document.body.classList.contains('find-open')")
        box = self._rect(page, '#cue-find')
        page.mouse.click(box['x'] + 12, box['y'] + 12)
        page.wait_for_function("() => !document.body.classList.contains('find-open')")
        flags = self._flags(page)
        self.assertEqual(flags['aria'], 'false')
        self.assertEqual(flags['focus'], '')
        context.close()

    def test_audio_playback_ignores_cue_find(self):
        context = self._context(audio=True)
        page = self._projector(context, service=self.audio_service)
        page.wait_for_selector('[data-audio-play]')
        page.locator('[data-audio-play]').click()
        page.wait_for_function(
            "() => (document.querySelector('[data-audio-play]') || {}).dataset.playing === 'true'",
            timeout=6000)
        page.evaluate("() => document.getElementById('cue-find').click()")
        page.wait_for_timeout(200)
        self.assertFalse(self._flags(page)['open'])
        self.assertEqual(self._flags(page)['aria'], 'false')
        context.close()

    def test_go_to_key_and_escape_mirror_button(self):
        context = self._context()
        page = self._projector(context)
        page.keyboard.press('g')
        page.wait_for_function("() => document.body.classList.contains('find-open')")
        self.assertEqual(self._flags(page)['aria'], 'true')
        page.keyboard.press('Escape')
        page.wait_for_function("() => !document.body.classList.contains('find-open')")
        self.assertEqual(self._flags(page)['aria'], 'false')
        self._find(page).click()
        page.wait_for_function("() => document.body.classList.contains('find-open')")
        self.assertEqual(self._flags(page)['aria'], 'true')
        context.close()

    def test_corner_hidden_hides_cue_find(self):
        context = self._context()
        page = self._projector(context)
        find = self._find(page)
        self.assertTrue(find.is_visible())
        page.keyboard.press('c')
        page.wait_for_function("() => document.getElementById('corner-cue').hidden")
        self.assertFalse(find.is_visible())
        page.keyboard.press('c')
        page.wait_for_function("() => !document.getElementById('corner-cue').hidden")
        self.assertTrue(find.is_visible())
        context.close()

    # ---------- Edges ---------------------------------------------------------

    def test_other_layers_block_cue_find(self):
        context = self._context()
        page = self._projector(context)
        page.keyboard.press('k')
        page.wait_for_function("() => document.body.classList.contains('keys-open')")
        page.evaluate("() => document.getElementById('cue-find').click()")
        self.assertFalse(self._flags(page)['open'])
        page.keyboard.press('k')
        page.wait_for_function("() => !document.body.classList.contains('keys-open')")
        page.locator('#cue-service').click()
        page.wait_for_function("() => document.body.classList.contains('entry-list-open')")
        page.evaluate("() => document.getElementById('cue-find').click()")
        self.assertFalse(self._flags(page)['open'])
        context.close()

    def test_narrow_window_keeps_button_box(self):
        context = self._context(width=1280, height=720)
        page = self._projector(context)
        service = self._rect(page, '#cue-service')
        find = self._rect(page, '#cue-find')
        self.assertEqual(round(find['width']), 24)
        self.assertEqual(round(find['height']), 24)
        self.assertAlmostEqual(find['x'] - (service['x'] + service['width']), 2, delta=1)
        context.close()
