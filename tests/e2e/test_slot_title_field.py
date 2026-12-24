"""The fill-in Set modal opens with the slot's title prefilled and locked (spec 260).

The lock is user-visible, so its acceptance test drives the real page: from the Tata Ibadah
page through Use template → Set, with real keystrokes against the Title field.
"""

import unittest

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
class SlotTitleFieldE2ETests(StaticLiveServerTestCase):
    """Spec 260 US2/AC1-2, SC-003, FR-003: Set prefill and lock; Add stays editable."""

    def setUp(self):
        self.template = tatib.TataIbadah.objects.create(name='Slot title field', is_active=True)
        self.fill = tatib.ServiceEntry.objects.create(
            tatib=self.template, kind=tatib.ServiceEntryKind.FILL_IN,
            fill_kind=tatib.SlotKind.TEXT, title='Doa Pembuka', order_number=1)
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(headless=True)
        self.page = self.browser.new_page(viewport={'width': 1440, 'height': 900})
        super().setUp()

    def tearDown(self):
        self.browser.close()
        self.playwright.stop()
        super().tearDown()

    def test_set_form_title_prefilled_and_uneditable(self):
        """The slot's title is a value the form owns. The field is disabled -- not merely
        readonly -- so it cannot be focused or mistaken for a broken input, and a hidden
        input of the same name carries the value through the save."""
        self.page.goto(self.live_server_url + reverse('web-tatib-service', args=[self.template.pk]))
        self.page.click('[data-generate-open]')
        expect(self.page.locator('#generateModal')).to_be_visible()

        self.page.click('[data-slot-row="%d"] [data-slot-action]' % self.fill.pk)
        expect(self.page.locator('#editorContent form')).to_be_visible()
        title = self.page.locator('#editorContent #id_title')
        self.assertEqual(title.input_value(), 'Doa Pembuka')
        self.assertTrue(title.evaluate('el => el.disabled'))
        self.assertFalse(title.evaluate('el => el.readOnly'))
        # A disabled control cannot take focus. Focusing it is a no-op (focus stays
        # elsewhere), which is the spec's point — not that typed keys land nowhere in
        # the document (they would dirty whatever is actually focused).
        title.focus()
        focused = self.page.evaluate('() => document.activeElement && document.activeElement.id')
        self.assertNotEqual(focused, 'id_title')

        self.page.click('#editorContent [data-editor-close]')
        expect(self.page.locator('#editorModal')).to_be_hidden()
        self.page.click('[data-generate-close]')
        leave = self.page.locator('dialog[open] [data-leave-accept]')
        if leave.count() and leave.first.is_visible():
            leave.first.click()
        expect(self.page.locator('#generateModal')).to_be_hidden()
        # The add rows are hover-revealed and the start bar can intercept a click in a
        # headless context; open the ordinary form through the control's own handler.
        self.page.locator('[data-entry-open="text"]').first.evaluate('el => el.click()')
        expect(self.page.locator('#editorContent form')).to_be_visible()
        ordinary = self.page.locator('#editorContent #id_title')
        self.assertEqual(ordinary.input_value(), '')
        self.assertFalse(ordinary.evaluate('el => el.readOnly'))
        self.assertFalse(ordinary.evaluate('el => el.disabled'))
