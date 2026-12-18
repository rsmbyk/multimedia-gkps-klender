"""The unsaved-changes guard (spec 266 P4) must cover every editable form in the
shared #editorModal, not just the entry form.

The sidebar editor (_editor_form.html) and the legacy row form (_old_item_form.html)
render a form.editor__form with no data-entry-form, so they were the gaps. The
delete confirmation is a form.editor__form too but is a confirmation, not an edit,
and must stay excluded. Entry forms were already covered.

Clean forms still close silently: the snapshot is taken after onLoad, so the date
picker's prefill and the slot's locked title are part of the clean state, not edits.
"""

import unittest
from datetime import date

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import override_settings, tag
from django.urls import reverse

from multimedia.tatib import models as tatib

try:
    from playwright.sync_api import expect
    from tests.e2e.browser import sync_playwright
    HAS_PLAYWRIGHT = True
except ImportError:  # pragma: no cover - depends on environment
    HAS_PLAYWRIGHT = False


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class DirtyGuardAllFormsE2ETests(StaticLiveServerTestCase):
    def setUp(self):
        super().setUp()
        self.service = tatib.TataIbadah.objects.create(
            name='Guard Service', date=date(2026, 10, 25), is_active=True)
        self.legacy = tatib.TataIbadahItem.objects.create(
            tatib=self.service, item_type=tatib.TataIbadahItemType.TEXT,
            title='Pembukaan', text='KJ 120', order_number=1)
        self.playwright = sync_playwright().start()
        try:
            self.browser = self.playwright.chromium.launch()
        except Exception as error:  # pragma: no cover - depends on environment
            self.playwright.stop()
            raise unittest.SkipTest(f'playwright browser unavailable: {error}')
        self.page = self.browser.new_page(viewport={'width': 1440, 'height': 900})

    def tearDown(self):
        self.browser.close()
        self.playwright.stop()
        super().tearDown()

    def _open_service(self):
        page = self.page
        page.goto(self.live_server_url + reverse('web-index'))
        page.wait_for_load_state('networkidle')
        page.locator('[data-panel="tatib"]').click()
        page.locator(
            f'.book[href="{reverse("web-tatib-service", args=[self.service.pk])}"]'
        ).click()
        page.wait_for_function(
            "document.querySelector('#readName').textContent.trim() === 'Guard Service'")
        return page

    def _leave_open(self):
        return self.page.evaluate(
            "() => !!document.querySelector('#editorLeaveDialog')?.open")

    def _modal_open(self):
        return self.page.evaluate("() => document.querySelector('#editorModal').open")

    def _cancel_editor(self):
        self.page.click('#editorContent [data-editor-close]')

    # --- the sidebar editor (previously unguarded: no data-entry-form) ---------

    def test_sidebar_tatib_edit_close_prompts_leave_and_leave_discards(self):
        page = self._open_service()
        row = page.locator(
            f'#panelBody [data-editor-open="tatib"][data-editor-id="{self.service.pk}"]')
        row.locator('xpath=ancestor::li[1]').hover()
        row.click()
        page.wait_for_selector('dialog[open]')
        expect(page.locator('#editorTitle')).to_have_text('Edit Tata Ibadah')

        page.fill('#editorContent [name="name"]', 'Guard Renamed')

        self._cancel_editor()
        expect(page.locator('#editorLeaveDialog')).to_be_visible()
        self.assertTrue(self._leave_open(), 'Leave dialog did not open for a dirty sidebar edit')

        # Stay keeps the form and the edits.
        page.click('[data-leave-stay]')
        page.wait_for_timeout(200)
        self.assertTrue(self._modal_open(), 'Stay closed the editor instead of keeping it')
        expect(page.locator('#editorContent [name="name"]')).to_have_value('Guard Renamed')

        # Trigger close again to reopen the leave dialog, then Leave discards.
        self._cancel_editor()
        expect(page.locator('#editorLeaveDialog')).to_be_visible()
        page.click('[data-leave-accept]')
        page.wait_for_function("!document.querySelector('#editorModal').open")
        expect(page.locator('#readName')).to_have_text('Guard Service')

    def test_sidebar_tatib_clean_close_does_not_prompt(self):
        """Opening and closing without editing must not raise a false positive.

        The date picker pre-fills on load; that prefill is part of the clean snapshot.
        """
        page = self._open_service()
        row = page.locator(
            f'#panelBody [data-editor-open="tatib"][data-editor-id="{self.service.pk}"]')
        row.locator('xpath=ancestor::li[1]').hover()
        row.click()
        page.wait_for_selector('dialog[open]')

        self._cancel_editor()
        page.wait_for_timeout(300)
        self.assertFalse(self._leave_open(), 'clean sidebar close wrongly prompted to leave')
        self.assertFalse(self._modal_open(), 'clean sidebar close did not close the editor')

    # --- the legacy row form (previously unguarded: no data-entry-form) --------

    def _open_legacy_edit(self):
        page = self.page
        page.goto(self.live_server_url + reverse('web-index'))
        page.wait_for_load_state('networkidle')
        page.locator('[data-panel="tatib"]').click()
        page.locator(
            f'.book[href="{reverse("web-tatib-service", args=[self.service.pk])}"]'
        ).click()
        page.wait_for_function(
            "document.querySelector('#readName').textContent.trim() === 'Guard Service'")
        page.locator(f'#readBody [data-old-item-pk="{self.legacy.pk}"]').first.hover()
        page.locator(f'[data-old-item-edit="{self.legacy.pk}"]').click()
        page.wait_for_selector('dialog[open]')
        return page

    def test_legacy_item_edit_close_prompts_leave(self):
        page = self._open_legacy_edit()
        expect(page.locator('[data-old-item-form="text"]')).to_be_visible()
        page.fill('[name="text"]', 'KJ 152')

        self._cancel_editor()
        expect(page.locator('#editorLeaveDialog')).to_be_visible()
        self.assertTrue(self._leave_open(), 'Leave dialog did not open for a dirty legacy edit')

        page.click('[data-leave-accept]')
        page.wait_for_function("!document.querySelector('#editorModal').open")
        expect(page.locator('#readBody')).to_contain_text('KJ 120')

    def test_legacy_item_clean_close_does_not_prompt(self):
        page = self._open_legacy_edit()
        self._cancel_editor()
        page.wait_for_timeout(300)
        self.assertFalse(self._leave_open(), 'clean legacy close wrongly prompted to leave')
        self.assertFalse(self._modal_open(), 'clean legacy close did not close the editor')

    # --- the delete confirmation stays excluded -------------------------------

    def test_delete_confirm_close_still_does_not_prompt(self):
        page = self._open_service()
        page.locator(
            f'#panelBody [data-editor-delete="tatib"][data-editor-id="{self.service.pk}"]'
        ).hover()
        # the delete control rides the same row as the edit control
        row = page.locator(
            f'#panelBody li:has([data-editor-open="tatib"][data-editor-id="{self.service.pk}"])')
        row.hover()
        row.locator('[data-editor-delete="tatib"]').click()
        page.wait_for_selector('dialog[open]')
        expect(page.locator('#editorContent')).to_contain_text('Delete')

        self._cancel_editor()
        page.wait_for_timeout(300)
        self.assertFalse(self._leave_open(), 'delete confirmation wrongly prompted to leave')
        self.assertFalse(self._modal_open(), 'delete confirmation did not close')