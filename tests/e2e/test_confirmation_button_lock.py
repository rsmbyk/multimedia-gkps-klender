"""Browser acceptance for the Copy as template and Generate confirmation locks (spec 291)."""

import unittest
from datetime import date

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import override_settings, tag
from django.urls import reverse

from multimedia.tatib import models as tatib

try:
    from playwright.sync_api import expect, sync_playwright
    HAS_PLAYWRIGHT = True
except ImportError:  # pragma: no cover - depends on environment
    HAS_PLAYWRIGHT = False


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class ConfirmationButtonLockE2ETests(StaticLiveServerTestCase):
    def setUp(self):
        super().setUp()
        self.service = tatib.TataIbadah.objects.create(
            name='Ibadah Minggu', date=date(2026, 11, 1), is_active=True)
        tatib.ServiceEntry.objects.create(
            tatib=self.service, kind=tatib.ServiceEntryKind.TEXT, order_number=1,
            title='Votum', text='Pertolongan kita adalah dalam nama Tuhan.')
        self.template = tatib.TataIbadah.objects.create(name='Skeleton', is_active=True)
        tatib.ServiceEntry.objects.create(
            tatib=self.template, kind=tatib.ServiceEntryKind.TEXT, order_number=1,
            title='Votum', text='Pertolongan kita adalah dalam nama Tuhan.')
        self.playwright = sync_playwright().start()
        try:
            self.browser = self.playwright.chromium.launch()
        except Exception as error:  # pragma: no cover - depends on environment
            self.playwright.stop()
            raise unittest.SkipTest(f'playwright browser unavailable: {error}')

    def tearDown(self):
        self.browser.close()
        self.playwright.stop()
        super().tearDown()

    def open_editor(self, record):
        page = self.browser.new_page(viewport={'width': 1440, 'height': 900})
        page.goto(self.live_server_url + reverse('web-tatib-service', args=[record.pk]))
        page.eval_on_selector(
            f'[data-editor-open="tatib"][data-editor-id="{record.pk}"]',
            'el => el.click()')
        expect(page.locator('#editorContent [data-copy-open]')).to_be_visible()
        return page

    def copy_confirm(self, page):
        page.locator('#editorContent [data-copy-open]').click()
        expect(page.locator('[data-copy-confirm]')).to_be_visible()
        return page.locator('#editorContent [data-copy-open]')

    def generate_step2(self, page):
        page.goto(self.live_server_url + reverse('web-tatib-service', args=[self.template.pk]))
        page.locator('[data-generate-open]').click()
        expect(page.locator('#generateModal')).to_be_visible()
        page.locator('[data-generate-next]').evaluate(
            'el => { el.disabled = false; el.click(); }')
        expect(page.locator('[data-generate-step="2"]')).to_be_visible()
        return page.locator('[data-generate-create]')

    def test_opening_disables_the_header_button(self):
        page = self.open_editor(self.service)
        opener = self.copy_confirm(page)
        expect(opener).to_be_disabled()
        page.close()

    def test_leave_guard_keeps_the_button_disabled_until_leave(self):
        page = self.open_editor(self.service)
        opener = self.copy_confirm(page)
        page.fill('[data-copy-name]', 'Model Lain')
        page.keyboard.press('Escape')
        page.wait_for_timeout(200)
        expect(page.locator('[data-copy-leave]')).to_be_visible()
        expect(opener).to_be_disabled()
        page.locator('[data-copy-leave-stay]').click()
        page.wait_for_timeout(150)
        expect(page.locator('[data-copy-confirm]')).to_be_visible()
        expect(opener).to_be_disabled()
        page.keyboard.press('Escape')
        page.wait_for_timeout(200)
        page.locator('[data-copy-leave-accept]').click()
        page.wait_for_timeout(150)
        expect(page.locator('[data-copy-confirm]')).to_be_hidden()
        expect(opener).to_be_enabled()
        page.close()

    def test_copy_every_close_route_hands_the_button_back(self):
        page = self.open_editor(self.service)
        opener = self.copy_confirm(page)
        page.locator('[data-copy-cancel]').click()
        page.wait_for_timeout(150)
        expect(opener).to_be_enabled()
        for route in ('escape', 'scrim'):
            self.copy_confirm(page)
            expect(opener).to_be_disabled()
            if route == 'escape':
                page.keyboard.press('Escape')
            else:
                page.mouse.click(20, 20)
            page.wait_for_timeout(150)
            expect(opener).to_be_enabled()
        page.close()

    def test_failed_accept_stays_disabled_until_reopen(self):
        page = self.open_editor(self.service)
        copy_url = page.locator('#editorContent [data-copy-open]').get_attribute('data-copy-url')
        page.route(copy_url, lambda route: route.fulfill(
            status=500, content_type='application/json', body='{"error":"boom"}'))
        opener = self.copy_confirm(page)
        accept = page.locator('[data-copy-accept]')
        accept.click()
        page.wait_for_timeout(250)
        expect(accept).to_be_disabled()
        expect(opener).to_be_disabled()
        page.fill('[data-copy-name]', 'Model Lain')
        expect(accept).to_be_disabled()
        page.locator('[data-copy-cancel]').click()
        page.wait_for_timeout(150)
        expect(opener).to_be_enabled()
        self.copy_confirm(page)
        expect(page.locator('[data-copy-accept]')).to_be_enabled()
        page.close()

    def test_a_re_rendered_fragment_starts_unlocked(self):
        page = self.open_editor(self.service)
        original = page.locator('#editorContent').inner_html()
        self.copy_confirm(page)
        page.evaluate("html => { document.getElementById('editorContent').innerHTML = html; }",
                      original)
        page.wait_for_timeout(150)
        expect(page.locator('#editorContent [data-copy-open]')).to_be_enabled()
        page.close()

    def test_opening_disables_create(self):
        page = self.browser.new_page(viewport={'width': 1440, 'height': 900})
        create = self.generate_step2(page)
        create.evaluate('el => el.click()')
        expect(page.locator('[data-generate-confirm]')).to_be_visible()
        expect(create).to_be_disabled()
        page.close()

    def test_generate_every_close_route_hands_the_button_back(self):
        page = self.browser.new_page(viewport={'width': 1440, 'height': 900})
        create = self.generate_step2(page)
        for action in ('cancel', 'escape', 'layer'):
            create.evaluate('el => el.click()')
            expect(page.locator('[data-generate-confirm]')).to_be_visible()
            expect(create).to_be_disabled()
            if action == 'cancel':
                page.locator('[data-generate-cancel]').click()
            elif action == 'escape':
                page.keyboard.press('Escape')
            else:
                box = page.locator('[data-generate-confirm]').bounding_box()
                page.mouse.click(box['x'] + 8, box['y'] + 8)
            page.wait_for_timeout(150)
            expect(page.locator('[data-generate-confirm]')).to_be_hidden()
            expect(create).to_be_enabled()
        page.close()

    def test_close_refusal_and_fresh_open_unlock(self):
        page = self.browser.new_page(viewport={'width': 1440, 'height': 900})
        create = self.generate_step2(page)
        create.evaluate('el => el.click()')
        expect(create).to_be_disabled()
        page.locator('[data-generate-cancel]').click()
        page.wait_for_timeout(150)
        page.locator('[data-generate-close]').click()
        page.wait_for_timeout(200)
        if page.locator('[data-generate-leave]:not([hidden])').count():
            page.locator('[data-generate-leave] [data-leave-accept]').click()
        page.wait_for_timeout(400)
        expect(page.locator('#generateModal')).to_be_hidden()
        page.locator('[data-generate-open]').click()
        expect(page.locator('#generateModal')).to_be_visible()
        expect(page.locator('[data-generate-confirm]')).to_be_hidden()
        expect(page.locator('[data-generate-create]')).to_be_enabled()
        page.close()

    def test_invalid_create_never_locks(self):
        page = self.browser.new_page(viewport={'width': 1440, 'height': 900})
        create = self.generate_step2(page)
        page.locator('[data-generate-name-input]').fill('')
        page.locator('[data-generate-date]').evaluate("el => { el.value = ''; el.dispatchEvent(new Event('change', {bubbles:true})); }")
        create.evaluate('el => el.click()')
        expect(page.locator('[data-generate-confirm]')).to_be_hidden()
        expect(create).to_be_enabled()
        page.close()

    def test_failed_accept_stays_disabled_until_reopen(self):
        page = self.browser.new_page(viewport={'width': 1440, 'height': 900})
        create = self.generate_step2(page)
        def fail_generate(route):
            if '/generate/' in route.request.url:
                route.abort()
            else:
                route.continue_()
        page.route('**/*', fail_generate)
        create.evaluate('el => el.click()')
        accept = page.locator('[data-generate-accept]')
        accept.click()
        page.wait_for_timeout(250)
        expect(page.locator('[data-generate-confirm]')).to_be_visible()
        expect(accept).to_be_disabled()
        expect(create).to_be_disabled()
        page.locator('[data-generate-cancel]').click()
        page.wait_for_timeout(150)
        expect(create).to_be_enabled()
        create.evaluate('el => el.click()')
        expect(page.locator('[data-generate-accept]')).to_be_enabled()
        page.close()
