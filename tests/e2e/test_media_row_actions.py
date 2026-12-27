"""Browser acceptance for Media Library file-row actions (spec 282, ITEM-345).

The companion and the Django references endpoint are mocked at the route layer,
mirroring test_media_library.py. Sample files: notes.pdf (unused, protected in
some tests), photo.jpg (used by a service, available online), hymn.mp3 (plain).
"""
import base64
import json
import unittest
from datetime import datetime, timedelta, timezone

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import override_settings, tag
from django.urls import reverse

try:
    from playwright.sync_api import expect
    from tests.e2e.browser import sync_playwright
    HAS_PLAYWRIGHT = True
except ImportError:
    HAS_PLAYWRIGHT = False

PDF_SHA = 'a' * 64
IMG_SHA = 'b' * 64
AUD_SHA = 'c' * 64
VID_SHA = 'd' * 64
SLIDES_SHA = 'e' * 64
PNG_1PX = base64.b64decode(
    'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII=')


def sample_file(sha, name, family, size):
    return {'sha256': sha, 'name': name, 'family': family, 'size': size,
            'uploaded_at': '2026-10-17T12:00:00+00:00', 'unused_since': None, 'delete_at': None}


PDF = sample_file(PDF_SHA, 'notes.pdf', 'pdf', 2048)
IMG = sample_file(IMG_SHA, 'photo.jpg', 'image', 4096)
AUD = sample_file(AUD_SHA, 'hymn.mp3', 'audio', 8192)
VID = sample_file(VID_SHA, 'clip.mp4', 'video', 16384)
SLIDES = sample_file(SLIDES_SHA, 'deck.pptx', 'slides', 32768)

BOXES_JS = """(name) => {
  const row = [...document.querySelectorAll('.media-library__file')]
    .find((r) => r.textContent.includes(name));
  const box = (el) => { if (!el) return null; const b = el.getBoundingClientRect();
    return {x: b.x, y: b.y, width: b.width, height: b.height}; };
  const cs = (el, p) => el ? getComputedStyle(el)[p] : null;
  const cloud = row.querySelector('.media-library__cloud-button');
  const remove = row.querySelector('.media-library__remove');
  return {row: box(row), cloud: box(cloud), remove: box(remove),
          cloudOpacity: cs(cloud, 'opacity'), cloudPointerEvents: cs(cloud, 'pointerEvents'),
          removeOpacity: cs(remove, 'opacity'), rowBg: cs(row, 'backgroundColor'),
          borderLeftWidth: cs(row, 'borderLeftWidth')};
}"""


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class MediaRowActionsE2ETests(StaticLiveServerTestCase):
    def setUp(self):
        self.playwright = sync_playwright().start()
        try:
            self.browser = self.playwright.chromium.launch()
        except Exception as error:
            self.playwright.stop()
            raise unittest.SkipTest(f'playwright browser unavailable: {error}')

    def tearDown(self):
        self.browser.close()
        self.playwright.stop()

    def connected_page(self, files=(PDF, IMG, AUD), uses=None, protected=(), online=(),
                       viewport={'width': 1440, 'height': 900}, touch=False):
        context = self.browser.new_context(viewport=viewport, has_touch=touch, is_mobile=touch)
        page = context.new_page()
        origin = self.live_server_url
        file_list = list(files)

        def companion(route):
            url = route.request.url
            headers = {'Access-Control-Allow-Origin': origin}
            if url.endswith('/status'):
                payload = {'connection': 'connected', 'file_count': len(file_list),
                           'total_size': sum(f['size'] for f in file_list),
                           'retention': '30', 'write_token': 'test-token'}
                route.fulfill(status=200, content_type='application/json',
                              body=json.dumps(payload), headers=headers)
            elif url.endswith('/transfers'):
                route.fulfill(status=200, content_type='application/json',
                              body=json.dumps({'transfers': [], 'retrying': []}), headers=headers)
            elif url.endswith('/files') or url.endswith('/references'):
                route.fulfill(status=200, content_type='application/json',
                              body=json.dumps({'files': file_list}), headers=headers)
            elif '/files/' + IMG_SHA in url:
                route.fulfill(status=200, content_type='image/png', body=PNG_1PX, headers=headers)
            elif '/files/' in url:
                route.fulfill(status=404, content_type='application/json',
                              body=json.dumps({'error': 'Not found'}), headers=headers)
            else:
                route.fulfill(status=404, content_type='application/json',
                              body=json.dumps({'error': 'Not found'}), headers=headers)

        def references(route):
            route.fulfill(status=200, content_type='application/json',
                          body=json.dumps({'uses': uses or {}, 'protected': list(protected)}))

        page.route('http://127.0.0.1:63174/**', companion)
        page.route('**/media-library/references/**', references)
        if online:
            deadline = (datetime.now(timezone.utc) + timedelta(days=3)).isoformat()
            page.route('**/media-library/cloud/status/**', lambda route: route.fulfill(
                status=200, content_type='application/json',
                body=json.dumps({'online': {sha: deadline for sha in online}})))
        page.on('dialog', lambda dialog: dialog.dismiss())
        page.goto(self.live_server_url + reverse('web-media-library'))
        page.wait_for_selector('.media-library__file', timeout=15000)
        if online:
            page.wait_for_selector('.media-library__cloud-available', timeout=10000)
        return page

    def row(self, page, name):
        return page.locator('.media-library__file', has_text=name)

    def boxes(self, page, name):
        return page.evaluate(BOXES_JS, name)

    def wait_opacity(self, page, name, selector='.media-library__cloud-button', want='1'):
        page.wait_for_function(
            """([name, sel, want]) => {
              const row = [...document.querySelectorAll('#mediaFileList .media-library__file')]
                .find((r) => r.textContent.includes(name));
              const el = row && row.querySelector(sel);
              return !!el && getComputedStyle(el).opacity === want;
            }""", arg=[name, selector, want], timeout=5000)

    # -- US1: buttons side by side ------------------------------------------

    def test_the_row_buttons_sit_side_by_side_at_desktop_and_narrow_widths(self):
        page = self.connected_page()
        for name in ('notes.pdf', 'hymn.mp3'):
            got = self.boxes(page, name)
            self.assertAlmostEqual(got['cloud']['height'], 36, delta=0.5, msg=(name, got))
            self.assertAlmostEqual(got['remove']['height'], 36, delta=0.5, msg=(name, got))
            self.assertAlmostEqual(got['cloud']['y'], got['remove']['y'], delta=1, msg=(name, got))
            self.assertLess(got['cloud']['x'], got['remove']['x'], (name, got))
            self.assertLessEqual(got['row']['height'], 105, (name, got))
        page.context.close()

        page = self.connected_page(uses={IMG_SHA: [{'service': 'Ibadah Minggu',
                                                     'date': '2026-10-18', 'title': 'Photo',
                                                     'url': '/editor/tatib/1/'}]},
                                   viewport={'width': 390, 'height': 844})
        got = self.boxes(page, 'hymn.mp3')
        # spec 296 US6 supersedes the narrow-width half of this test: at phone
        # width the remove button leaves the row for the sheet; the cloud
        # control stays. Desktop assertions above are unchanged.
        self.assertEqual(got['remove']['width'], 0, got)
        self.assertGreater(got['cloud']['width'], 0, got)
        self.assertLessEqual(got['row']['height'], 125, got)
        page.context.close()

    # -- US2: hover fill and reveal ------------------------------------------

    def test_a_resting_row_hides_its_buttons_and_hover_reveals_them(self):
        page = self.connected_page()
        rest = self.boxes(page, 'hymn.mp3')
        self.assertEqual(rest['cloudOpacity'], '0', rest)
        self.assertEqual(rest['cloudPointerEvents'], 'none', rest)
        self.row(page, 'hymn.mp3').hover()
        self.wait_opacity(page, 'hymn.mp3')
        hovered = self.boxes(page, 'hymn.mp3')
        for key in ('row', 'cloud', 'remove'):
            for dim in ('x', 'y', 'width', 'height'):
                self.assertAlmostEqual(rest[key][dim], hovered[key][dim], delta=0.5,
                                       msg=(key, dim, rest, hovered))
        self.assertEqual(hovered['cloudPointerEvents'], 'auto', hovered)
        page.context.close()

    def test_focus_reveals_the_buttons_without_a_hover(self):
        page = self.connected_page()
        page.mouse.move(5, 5)
        # a background status poll re-renders the list and can take the focus with it;
        # re-focus a few times, as a person tabbing back would
        for _ in range(6):
            page.evaluate("() => [...document.querySelectorAll('#mediaFileList .media-library__file')]"
                          ".find((r) => r.textContent.includes('hymn.mp3')).focus()")
            try:
                page.wait_for_function(
                    "() => { const r = [...document.querySelectorAll('#mediaFileList .media-library__file')]"
                    ".find((x) => x.textContent.includes('hymn.mp3'));"
                    " const b = r && r.querySelector('.media-library__cloud-button');"
                    " return !!b && getComputedStyle(b).opacity === '1'; }", timeout=800)
                break
            except Exception:
                continue
        self.wait_opacity(page, 'hymn.mp3')
        self.assertFalse(page.evaluate(
            "() => [...document.querySelectorAll('.media-library__file')]"
            ".find((r) => r.textContent.includes('hymn.mp3')).matches(':hover')"))
        page.context.close()

    def test_touch_shows_the_buttons_without_a_hover(self):
        page = self.connected_page(viewport={'width': 390, 'height': 844}, touch=True)
        got = self.boxes(page, 'hymn.mp3')
        self.assertEqual(got['cloudOpacity'], '1', got)
        self.assertEqual(got['cloudPointerEvents'], 'auto', got)
        page.context.close()

    def test_an_unused_row_keeps_its_left_border_under_the_hover_fill(self):
        page = self.connected_page()
        page.evaluate("() => { document.documentElement.dataset.theme = 'light'; }")
        page.wait_for_timeout(150)
        rest = self.boxes(page, 'notes.pdf')
        self.assertEqual(rest['borderLeftWidth'], '3px', rest)
        self.row(page, 'notes.pdf').hover()
        self.wait_opacity(page, 'notes.pdf')
        page.wait_for_function(
            "() => { const r = [...document.querySelectorAll('#mediaFileList .media-library__file')]"
            ".find((x) => x.textContent.includes('notes.pdf'));"
            " return getComputedStyle(r).backgroundColor === 'rgba(31, 31, 29, 0.08)'; }",
            timeout=5000)
        hovered = self.boxes(page, 'notes.pdf')
        self.assertEqual(hovered['borderLeftWidth'], '3px', hovered)
        self.assertEqual(hovered['rowBg'], 'rgba(31, 31, 29, 0.08)', hovered)
        self.assertNotEqual(rest['rowBg'], hovered['rowBg'], (rest, hovered))
        page.context.close()

    def test_a_protected_remove_stays_hidden_under_hover(self):
        page = self.connected_page(protected=(PDF_SHA,))
        remove = self.row(page, 'notes.pdf').locator('.media-library__remove')
        self.assertTrue(remove.is_disabled())
        self.assertEqual(remove.evaluate("el => getComputedStyle(el).visibility"), 'hidden')
        self.row(page, 'notes.pdf').hover()
        page.wait_for_timeout(400)
        self.assertEqual(remove.evaluate("el => getComputedStyle(el).visibility"), 'hidden')
        self.assertTrue(remove.is_disabled())
        page.context.close()

    # -- US3: click / Enter preview ------------------------------------------

    def test_clicking_a_row_opens_that_files_preview(self):
        page = self.connected_page(uses={IMG_SHA: [{'service': 'Ibadah Minggu',
                                                     'date': '2026-10-18', 'title': 'Photo',
                                                     'url': '/editor/tatib/1/'}]})
        self.row(page, 'photo.jpg').locator('.media-library__filename').click()
        modal = page.locator('#previewModal')
        expect(modal).to_be_visible()
        self.assertEqual(page.evaluate(
            "() => document.querySelector('#previewModal [data-preview-image]').dataset.previewImage"),
            IMG_SHA)
        page.wait_for_function(
            "() => { const i = document.querySelector('#previewModal .preview__image img');"
            " return i && !i.hidden && i.naturalWidth > 0; }", timeout=6000)
        page.keyboard.press('Escape')
        page.wait_for_function("() => !document.querySelector('#previewModal').open", timeout=5000)

        self.row(page, 'notes.pdf').locator('.media-library__filename').click()
        expect(modal).to_be_visible()
        self.assertEqual(page.evaluate(
            "() => document.querySelector('#previewModal [data-preview-pdf]').dataset.previewPdf"),
            PDF_SHA)
        expect(page.locator('#previewModal .preview__pdf-unavailable')).to_be_visible(timeout=6000)
        page.keyboard.press('Escape')
        page.context.close()

    def test_every_family_carries_a_preview_payload(self):
        page = self.connected_page(files=(PDF, IMG, AUD, VID, SLIDES))
        expected = {'notes.pdf': ('data-preview-pdf', PDF_SHA, 'is-pdf-preview'),
                    'photo.jpg': ('data-preview-image', IMG_SHA, 'is-image-preview'),
                    'hymn.mp3': ('data-preview-audio', AUD_SHA, 'is-audio-preview'),
                    'clip.mp4': ('data-preview-video', VID_SHA, 'is-video-preview'),
                    'deck.pptx': ('data-preview-slides', SLIDES_SHA, 'is-pdf-preview')}
        for name, (attr, sha, klass) in expected.items():
            payload = page.evaluate(
                """([name, attr, sha]) => {
                  const row = [...document.querySelectorAll('.media-library__file')]
                    .find((r) => r.textContent.includes(name));
                  const src = row && row.querySelector('.entry__preview-src');
                  return src ? {for_: src.dataset.previewFor,
                                carries: src.textContent.includes(attr + '="' + sha)} : null;
                }""", [name, attr, sha])
            self.assertEqual(payload, {'for_': sha, 'carries': True}, (name, payload))
            self.row(page, name).locator('.media-library__filename').click()
            page.wait_for_selector('#previewModal[open]', timeout=6000)
            self.assertIn(klass, page.locator('#previewModal').get_attribute('class') or '')
            page.keyboard.press('Escape')
            page.wait_for_function("() => !document.querySelector('#previewModal').open",
                                   timeout=5000)
            page.wait_for_timeout(200)
        page.context.close()

    def test_buttons_and_service_links_do_not_open_the_preview(self):
        page = self.connected_page(uses={IMG_SHA: [{'service': 'Ibadah Minggu',
                                                     'date': '2026-10-18', 'title': 'Photo',
                                                     'url': '/editor/tatib/1/'}]})
        self.row(page, 'hymn.mp3').hover()
        self.wait_opacity(page, 'hymn.mp3')
        self.row(page, 'hymn.mp3').locator('.media-library__cloud-button').click()
        page.wait_for_timeout(500)
        self.assertFalse(page.evaluate("() => document.querySelector('#previewModal').open"))

        link = self.row(page, 'photo.jpg').locator('.media-library__uses a').first
        link.evaluate("el => el.addEventListener('click', (e) => e.preventDefault(), {once: true})")
        link.click()
        page.wait_for_timeout(300)
        self.assertFalse(page.evaluate("() => document.querySelector('#previewModal').open"))
        page.context.close()

    def test_escape_closes_a_row_preview(self):
        page = self.connected_page()
        self.row(page, 'photo.jpg').locator('.media-library__filename').click()
        page.wait_for_selector('#previewModal[open]', timeout=6000)
        page.keyboard.press('Escape')
        page.wait_for_function("() => !document.querySelector('#previewModal').open", timeout=5000)
        page.context.close()

    def test_the_list_is_one_tab_stop_walked_with_the_arrows(self):
        page = self.connected_page()
        order = page.evaluate(
            "() => [...document.querySelectorAll('#mediaFileList .media-library__file')]"
            ".map((r) => r.dataset.sha)")
        tabindexes = page.evaluate(
            "() => [...document.querySelectorAll('#mediaFileList .media-library__file')]"
            ".map((r) => r.tabIndex)")
        self.assertEqual(tabindexes.count(0), 1, tabindexes)
        self.assertEqual(tabindexes.count(-1), len(order) - 1, tabindexes)
        stops = page.evaluate(
            "() => [...document.querySelectorAll("
            "'#mediaFileList .media-library__acts button:not([disabled])')]"
            ".filter((b) => b.tabIndex >= 0).length")
        self.assertEqual(stops, 1, stops)

        # a background status poll re-renders the list and can take the focus with it
        # mid-walk; re-focus and re-press, as a person would (bounded)
        for _ in range(6):
            page.evaluate("() => document.querySelector('#mediaFileList .media-library__file').focus()")
            page.keyboard.press('ArrowDown')
            page.wait_for_timeout(150)
            if page.evaluate("() => document.activeElement.dataset.sha") == order[1]:
                break
        self.assertEqual(page.evaluate("() => document.activeElement.dataset.sha"), order[1])
        for _ in range(6):
            page.keyboard.press('Enter')
            try:
                page.wait_for_selector('#previewModal[open]', timeout=800)
                break
            except Exception:
                page.evaluate("(sha) => [...document.querySelectorAll('#mediaFileList .media-library__file')]"
                              ".find((r) => r.dataset.sha === sha).focus()", arg=order[1])
                continue
        page.wait_for_selector('#previewModal[open]', timeout=6000)
        page.keyboard.press('Escape')
        page.wait_for_function("() => !document.querySelector('#previewModal').open", timeout=5000)

        page.evaluate("() => [...document.querySelectorAll('.media-library__file')]"
                      ".find((r) => r.textContent.includes('hymn.mp3')).focus()")
        page.keyboard.press('Tab')
        page.wait_for_timeout(150)
        self.assertIn('media-library__cloud-button',
                      page.evaluate("() => document.activeElement.className"))
        page.keyboard.press('ArrowRight')
        self.assertIn('media-library__remove',
                      page.evaluate("() => document.activeElement.className"))
        page.keyboard.press('ArrowLeft')
        self.assertIn('media-library__cloud-button',
                      page.evaluate("() => document.activeElement.className"))
        page.context.close()

    def test_closing_a_pointer_opened_preview_hides_the_row_buttons_again(self):
        page = self.connected_page()
        page.wait_for_selector(
            '.media-library__file[data-sha="' + IMG_SHA + '"] .media-library__filename',
            timeout=15000)
        page.mouse.move(5, 5)
        self.row(page, 'photo.jpg').locator('.media-library__filename').click()
        page.wait_for_selector('#previewModal[open]', timeout=6000)
        page.keyboard.press('Escape')
        page.wait_for_function("() => !document.querySelector('#previewModal').open",
                               timeout=5000)
        # The pointer that clicked the row is still over it; leaving the row
        # must hide its buttons again, without any further click.
        page.mouse.move(5, 5)
        page.wait_for_timeout(400)
        state = page.evaluate(
            """() => {
              const row = [...document.querySelectorAll('#mediaFileList .media-library__file')]
                .find((r) => r.textContent.includes('photo.jpg'));
              const active = document.activeElement;
              return {
                opacity: getComputedStyle(
                  row.querySelector('.media-library__cloud-button')).opacity,
                pointerEvents: getComputedStyle(
                  row.querySelector('.media-library__cloud-button')).pointerEvents,
                hovered: row.matches(':hover'),
                activeClass: active && active.className,
                activeIsRowOpener: !!(active && active.hasAttribute('data-row-opener')),
                activeQuiet: !!(active && active.classList.contains('focus-restore-quiet')),
                activeIsRow: active === row,
              };
            }""")
        self.assertFalse(state['hovered'], state)
        self.assertEqual(state['opacity'], '0', state)
        self.assertEqual(state['pointerEvents'], 'none', state)
        page.context.close()

    def test_closing_a_keyboard_opened_preview_keeps_the_row_buttons_visible(self):
        page = self.connected_page()
        page.wait_for_selector(
            '.media-library__file[data-sha="' + IMG_SHA + '"] .media-library__filename',
            timeout=15000)
        page.mouse.move(5, 5)
        # a background status poll re-renders the list and can take the focus
        # with it; re-focus a few times, as a person tabbing back would
        for _ in range(6):
            page.evaluate("() => [...document.querySelectorAll('#mediaFileList .media-library__file')]"
                          ".find((r) => r.textContent.includes('photo.jpg'))?.focus()")
            try:
                page.wait_for_function(
                    """(sha) => {
                      const r = document.querySelector(
                        '#mediaFileList .media-library__file[data-sha="' + sha + '"]');
                      const b = r && r.querySelector('.media-library__cloud-button');
                      return !!b && getComputedStyle(b).opacity === '1';
                    }""", arg=IMG_SHA, timeout=800)
                break
            except Exception:
                continue
        self.wait_opacity(page, 'photo.jpg')
        for _ in range(6):
            page.keyboard.press('Enter')
            try:
                page.wait_for_selector('#previewModal[open]', timeout=800)
                break
            except Exception:
                page.evaluate("() => [...document.querySelectorAll('#mediaFileList .media-library__file')]"
                              ".find((r) => r.textContent.includes('photo.jpg'))?.focus()")
                continue
        page.wait_for_selector('#previewModal[open]', timeout=6000)
        page.keyboard.press('Escape')
        page.wait_for_function("() => !document.querySelector('#previewModal').open",
                               timeout=5000)
        page.wait_for_timeout(400)
        state = page.evaluate(
            """() => {
              const row = [...document.querySelectorAll('#mediaFileList .media-library__file')]
                .find((r) => r.textContent.includes('photo.jpg'));
              const active = document.activeElement;
              return {
                opacity: getComputedStyle(
                  row.querySelector('.media-library__cloud-button')).opacity,
                hovered: row.matches(':hover'),
                activeIsRowOpener: !!(active && active.hasAttribute('data-row-opener')),
                activeQuiet: !!(active && active.classList.contains('focus-restore-quiet')),
                activeIsRow: active === row,
              };
            }""")
        self.assertFalse(state['hovered'], state)
        self.assertEqual(state['opacity'], '1', state)
        # Focus is back on the row itself — the list's one Tab stop — so the
        # arrow keys walk rows again straight away.
        self.assertTrue(state['activeIsRow'], state)
        page.keyboard.press('ArrowDown')
        page.wait_for_timeout(300)
        self.assertEqual(page.evaluate("() => document.activeElement.dataset.sha"), AUD_SHA)
        page.context.close()

    def test_the_available_online_glyph_stays_visible_at_rest(self):
        page = self.connected_page(online=(IMG_SHA,))
        glyph = self.row(page, 'photo.jpg').locator('.media-library__cloud-available')
        expect(glyph).to_be_visible()
        rest = self.boxes(page, 'photo.jpg')
        self.assertEqual(rest['removeOpacity'], '0', rest)
        page.context.close()
