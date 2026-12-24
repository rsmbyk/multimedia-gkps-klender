"""Media Library rows on phone: tap opens the sheet (spec 296, US6).

The companion and references endpoints are mocked at the route layer,
mirroring test_media_row_actions.py. The cloud control stays on the row in
all three states; only Remove moves into the sheet.
"""
import json
import unittest

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import override_settings, tag
from django.urls import reverse

try:
    from playwright.sync_api import expect
    from tests.e2e.browser import sync_playwright
    HAS_PLAYWRIGHT = True
except ImportError:  # pragma: no cover - depends on environment
    HAS_PLAYWRIGHT = False

IMG_SHA = 'b' * 64
AUD_SHA = 'c' * 64


def sample_file(sha, name, family, size):
    return {'sha256': sha, 'name': name, 'family': family, 'size': size,
            'uploaded_at': '2026-10-17T12:00:00+00:00', 'unused_since': None, 'delete_at': None}


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class MobileMediaLibraryE2ETests(StaticLiveServerTestCase):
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

    def phone_page(self, online=(IMG_SHA,)):
        files = [sample_file(AUD_SHA, 'hymn.mp3', 'audio', 8192),
                 sample_file(IMG_SHA, 'photo.jpg', 'image', 4096)]
        context = self.browser.new_context(
            viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True)
        page = context.new_page()
        origin = self.live_server_url

        def companion(route):
            url = route.request.url
            headers = {'Access-Control-Allow-Origin': origin}
            if url.endswith('/status'):
                payload = {'connection': 'connected', 'file_count': len(files),
                           'total_size': sum(f['size'] for f in files),
                           'retention': '30', 'write_token': 'test-token'}
                route.fulfill(status=200, content_type='application/json',
                              body=json.dumps(payload), headers=headers)
            elif url.endswith('/transfers'):
                route.fulfill(status=200, content_type='application/json',
                              body=json.dumps({'transfers': [], 'retrying': []}), headers=headers)
            elif url.endswith('/files') or url.endswith('/references'):
                route.fulfill(status=200, content_type='application/json',
                              body=json.dumps({'files': files}), headers=headers)
            else:
                route.fulfill(status=404, content_type='application/json',
                              body=json.dumps({'error': 'Not found'}), headers=headers)

        def references(route):
            route.fulfill(status=200, content_type='application/json',
                          body=json.dumps({'uses': {}, 'protected': []}))

        page.route('http://127.0.0.1:63174/**', companion)
        page.route('**/media-library/references/**', references)
        page.route('**/media-library/cloud/status/**', lambda route: route.fulfill(
            status=200, content_type='application/json',
            body=json.dumps({'online': {sha: '2026-12-31T00:00:00+00:00' for sha in online}})))
        page.on('dialog', lambda dialog: dialog.dismiss())
        page.goto(self.live_server_url + reverse('web-media-library'))
        page.wait_for_selector('.media-library__file', timeout=15000)
        page.wait_for_selector('.media-library__filename', timeout=30000)
        return page

    def test_remove_off_row_but_cloud_control_stays(self):
        page = self.phone_page()
        row = page.locator('.media-library__file', has_text='hymn.mp3')
        expect(row.locator('.media-library__remove')).to_be_hidden()
        # not-yet-shared file: the Share online cloud button is still on the row
        expect(row.locator('.media-library__cloud-button')).to_be_visible()
        expect(row.locator('.media-library__cloud-button')).to_have_attribute(
            'aria-label', 'Share hymn.mp3 online')
        page.context.close()

    def tap_row_opening_sheet(self, page):
        # rows rebuild on the 2s companion poll, so a coordinate tap can land
        # on a node replaced mid-gesture; dispatch the click on the fresh
        # filename element instead (the row's own click handler is under test).
        for _ in range(4):
            page.evaluate("""() => {
              const row = [...document.querySelectorAll('.media-library__file')]
                .find((r) => r.textContent.includes('hymn.mp3'));
              const f = row && row.querySelector('.media-library__filename');
              if (f) f.dispatchEvent(new MouseEvent(
                'click', {bubbles: true, cancelable: true}));
            }""")
            try:
                page.wait_for_selector('#actionSheet[open]', timeout=1500)
                page.wait_for_timeout(400)  # entrance animation settles
                return
            except Exception:
                continue
        page.wait_for_selector('#actionSheet[open]', timeout=10000)
        page.wait_for_timeout(400)

    def test_row_tap_opens_sheet_not_preview(self):
        page = self.phone_page()
        self.tap_row_opening_sheet(page)
        sheet = page.locator('#actionSheet[open]')
        expect(sheet).to_be_visible()
        expect(sheet).to_contain_text('hymn.mp3')
        expect(page.locator('#previewModal[open]')).to_have_count(0)
        page.context.close()

    def tap_sheet_action_until(self, page, action, target_sel):
        # The 2s poll can rebuild the rows under an open sheet; the app
        # re-resolves live buttons at tap time, but a tap that lands
        # mid-rebuild can still miss — retry the whole cycle like a user
        # would (the helper already retries opening the sheet itself).
        for _ in range(3):
            self.tap_row_opening_sheet(page)
            page.locator('#actionSheet [data-sheet-action]', has_text=action).tap(force=True)
            try:
                page.wait_for_selector(target_sel, timeout=2500)
                return
            except Exception:
                continue
        expect(page.locator(target_sel)).to_be_visible()

    def test_sheet_preview_and_remove_run_todays_flows(self):
        page = self.phone_page()
        self.tap_sheet_action_until(page, 'Preview', '#previewModal[open]')
        page.keyboard.press('Escape')
        page.wait_for_selector('#previewModal[open]', state='detached')
        # reopen the sheet and take Remove into today's confirmation
        self.tap_sheet_action_until(page, 'Remove', '#mediaRemoveDialog[open]')
        expect(page.locator('#mediaRemoveDialog[open]')).to_be_visible()
        page.context.close()
