"""The media play controls: one state family in the reading Preview (spec 266).

Three controls share the family — the audio player's 48px circle, the video overlay's
58px circle and the video control's 34px circle. Each declares rest, hover, pressed-down
tint and disabled; none scales or moves on press, and the box is identical in all states.

The fills are deliberate: the reading page is a light canvas, so the audio play wears the
filled-primary face, while the media stages are dark, so the video plays wear a neutral
grey. The state contract is the same on both.
"""
import hashlib
import io
import re
import unittest
import wave
from datetime import date
from pathlib import Path

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import override_settings, tag
from django.urls import reverse

from multimedia.tatib import models as tatib

try:
    from playwright.sync_api import expect
    from tests.e2e.browser import sync_playwright
    HAS_PLAYWRIGHT = True
except ImportError:  # pragma: no cover
    HAS_PLAYWRIGHT = False


def _wav():
    output = io.BytesIO()
    with wave.open(output, 'wb') as audio:
        audio.setnchannels(1)
        audio.setsampwidth(1)
        audio.setframerate(8000)
        audio.writeframes(bytes([128, 144, 160, 144]) * 20000)
    return output.getvalue()


def _states(page, selector):
    return page.evaluate("""(selector) => {
      const el = document.querySelector(selector);
      if (!el) return null;
      const cs = getComputedStyle(el);
      const r = el.getBoundingClientRect();
      return { bg: cs.backgroundColor, transform: cs.transform,
               box: [Math.round(r.width), Math.round(r.height)] };
    }""", selector)


def _rgb(value):
    match = re.search(r'[\d.]+', value or '')
    return [float(match.group(i)) for i in (1, 2, 3)] if match else []


def _same_box(left, right, tolerance=1):
    return all(abs(a - b) <= tolerance for a, b in zip(left, right))


def _channel(bg, index):
    if (bg or '').startswith('color(srgb'):
        return float(re.findall(r'[\d.]+', bg)[index]) * 255
    return float(re.findall(r'[\d.]+', bg or '')[index])


def _press(page, selector):
    page.hover(selector)
    page.wait_for_timeout(250)
    page.mouse.down()
    page.wait_for_timeout(250)


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class MediaPlayStatesE2ETests(StaticLiveServerTestCase):
    def setUp(self):
        super().setUp()
        self.video_bytes = (Path(__file__).resolve().parents[2]
                            / 'specs/116-video-media-display/demo.webm').read_bytes()
        self.video_sha = hashlib.sha256(self.video_bytes).hexdigest()
        self.wav = _wav()
        self.wav_sha = hashlib.sha256(self.wav).hexdigest()
        self.service = tatib.TataIbadah.objects.create(
            name='Play service', date=date(2026, 11, 2), is_active=True)
        self.video = tatib.MediaIdentity.objects.create(
            sha256=self.video_sha, byte_count=len(self.video_bytes), family='video',
            display_filename='clip.mp4')
        self.sound = tatib.MediaIdentity.objects.create(
            sha256=self.wav_sha, byte_count=len(self.wav), family='audio',
            display_filename='recording.wav')
        self.audio_entry = tatib.ServiceEntry.objects.create(
            tatib=self.service, kind=tatib.ServiceEntryKind.MEDIA, order_number=1,
            media=self.sound, media_filename='recording.wav', title='Musik persembahan')
        self.video_entry = tatib.ServiceEntry.objects.create(
            tatib=self.service, kind=tatib.ServiceEntryKind.MEDIA, order_number=2,
            media=self.video, media_filename='clip.mp4', title='Video penyembahan')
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

    def _page(self):
        page = self.browser.new_page(viewport={'width': 1440, 'height': 1000})

        def serve(route, payload):
            route.fulfill(status=200, headers={
                'Access-Control-Allow-Origin': route.request.headers.get('origin', '*'),
                'Content-Type': 'application/octet-stream'}, body=payload)

        page.route('http://127.0.0.1:63174/v1/files/' + self.wav_sha,
                   lambda route: serve(route, self.wav))
        page.route('http://127.0.0.1:63174/v1/files/' + self.video_sha,
                   lambda route: serve(route, self.video_bytes))
        page.goto(self.live_server_url + reverse('web-tatib-service', args=[self.service.pk]))
        return page

    def _open(self, page, entry):
        page.locator('#ti-e' + str(entry.pk)).scroll_into_view_if_needed()
        page.locator('#ti-e' + str(entry.pk) + ' [data-preview-open]') \
            .evaluate('(button) => button.click()')
        expect(page.locator('.preview__body')).to_be_visible()

    def test_reading_video_plays_share_the_family_without_scaling(self):
        page = self._page()
        self._open(page, self.video_entry)
        expect(page.locator('.preview__video')).to_be_visible()

        overlay = '.preview__video-overlay-play'
        control = '.preview__video-play'

        rest = _states(page, overlay)
        assert 57 <= rest['box'][0] <= 58 and 57 <= rest['box'][1] <= 58, rest
        assert 'scale' not in rest['transform'], rest

        page.hover(overlay)
        page.wait_for_timeout(300)
        hover = _states(page, overlay)
        assert _same_box(hover['box'], rest['box']), (hover, rest)
        assert _channel(hover['bg'], 0) > _channel(rest['bg'], 0), (hover, rest)

        _press(page, control)
        pressed = _states(page, control)
        assert 33 <= pressed['box'][0] <= 34 and 33 <= pressed['box'][1] <= 34, pressed
        assert 'scale' not in pressed['transform'], pressed
        assert _channel(pressed['bg'], 0) < _channel(hover['bg'], 0), (pressed, hover)
        page.mouse.up()
        page.keyboard.press('Escape')
        page.close()

    def test_reading_audio_play_shares_the_family(self):
        page = self._page()
        self._open(page, self.audio_entry)
        expect(page.locator('.audio-player')).to_be_visible()

        play = '.audio-player__play'
        rest = _states(page, play)
        assert _same_box(rest['box'], [48, 48], 1), rest
        assert 'scale' not in rest['transform'], rest

        page.hover(play)
        page.wait_for_timeout(300)
        hover = _states(page, play)
        assert _same_box(hover['box'], rest['box']), (hover, rest)
        assert _channel(hover['bg'], 0) > _channel(rest['bg'], 0), (hover, rest)

        _press(page, play)
        pressed = _states(page, play)
        assert _same_box(pressed['box'], rest['box']), (pressed, rest)
        assert 'scale' not in pressed['transform'], pressed
        assert _channel(pressed['bg'], 0) < _channel(hover['bg'], 0), (pressed, hover)
        page.mouse.up()
        page.keyboard.press('Escape')
        page.close()