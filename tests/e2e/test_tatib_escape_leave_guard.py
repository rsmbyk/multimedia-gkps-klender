"""The generate (create) modal's Escape handling: while the form is dirty, Escape
must never close the modal and must never leave an orphaned leave prompt — it
toggles the leave confirmation instead. A clean modal still closes on Escape, and
Escape must not be swallowed when a dialog (the entry editor) is open on top.

Regression: ESC pressed to dismiss the leave prompt used to also close the modal,
because the modal was being closed by the browser's own default rather than by the
app's Escape handler.
"""
import unittest
from datetime import date

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import override_settings, tag
from django.urls import reverse

from multimedia.tatib import models as tatib

try:
    from playwright.sync_api import sync_playwright
    HAS_PLAYWRIGHT = True
except ImportError:  # pragma: no cover - depends on environment
    HAS_PLAYWRIGHT = False


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class GenerateEscapeLeaveGuard(StaticLiveServerTestCase):
    def setUp(self):
        super().setUp()
        self.template = tatib.TataIbadah.objects.create(
            name='Escape Tpl', kind=tatib.TataIbadahKind.TEMPLATE, date=None, is_active=True)
        self.playwright = sync_playwright().start()
        self.browser = getattr(self.playwright, 'chromium').launch()
        self.page = self.browser.new_page(viewport={'width': 1440, 'height': 900})

    def tearDown(self):
        self.browser.close()
        self.playwright.stop()
        super().tearDown()

    def _state(self):
        return self.page.evaluate("""() => {
            const gm = document.getElementById('generateModal');
            const gl = gm && gm.querySelector('[data-generate-leave]');
            return {gm: !!gm.open, gl: gl ? !gl.hidden : null};
        }""")

    def _open_dirty(self):
        p = self.page
        p.goto(self.live_server_url + reverse('web-tatib-service', args=[self.template.pk]))
        p.wait_for_load_state('networkidle')
        p.wait_for_function(
            "document.querySelector('#readName') && document.querySelector('#readName').textContent.trim() === 'Escape Tpl'")
        p.locator('[data-generate-open]').click()
        p.wait_for_function("document.getElementById('generateModal').open")
        p.locator('[data-generate-next]').click()
        p.wait_for_timeout(150)
        p.fill('[data-generate-name-input]', 'Generated')
        p.wait_for_timeout(250)

    def test_dirty_escape_never_closes_and_toggles_the_prompt(self):
        """The reported bug: repeated ESC to dismiss the leave prompt used to close
        the modal too. While dirty the modal stays open and ESC toggles the prompt."""
        p = self.page
        self._open_dirty()
        seen_prompt = False
        for i in range(1, 9):
            p.keyboard.press('Escape')
            p.wait_for_timeout(200)
            s = self._state()
            self.assertTrue(s['gm'], f"dirty modal closed on ESC{i} (leave={s['gl']})")
            if s['gl']:
                seen_prompt = True
        self.assertTrue(seen_prompt, "leave prompt never appeared")

    def test_leave_prompt_toggles(self):
        p = self.page
        self._open_dirty()
        p.keyboard.press('Escape')
        p.wait_for_timeout(200)
        self.assertTrue(self._state()['gl'], "first ESC did not raise the leave prompt")
        p.keyboard.press('Escape')
        p.wait_for_timeout(200)
        self.assertFalse(self._state()['gl'], "second ESC did not dismiss the leave prompt")
        self.assertTrue(self._state()['gm'], "modal closed while only dismissing the prompt")

    def test_clean_escape_closes_the_modal(self):
        """Escape on a clean modal still closes it (no spurious prompt, no stuck open)."""
        p = self.page
        # open a clean modal (do not fill anything)
        p.goto(self.live_server_url + reverse('web-tatib-service', args=[self.template.pk]))
        p.wait_for_load_state('networkidle')
        p.wait_for_function(
            "document.querySelector('#readName') && document.querySelector('#readName').textContent.trim() === 'Escape Tpl'")
        p.locator('[data-generate-open]').click()
        p.wait_for_function("document.getElementById('generateModal').open")
        p.keyboard.press('Escape')
        p.wait_for_timeout(300)
        self.assertFalse(self._state()['gm'], "clean modal did not close on Escape")

    def test_escape_does_not_leave_an_orphaned_prompt(self):
        """The leave layer must never remain visible once the modal is gone. Closing a
        dirty form means accepting the leave prompt; afterwards nothing may be orphaned."""
        p = self.page
        self._open_dirty()
        p.keyboard.press('Escape')  # raise the leave prompt
        p.wait_for_timeout(200)
        p.click('[data-leave-accept]')  # actually leave: closes the modal
        p.wait_for_timeout(400)
        s = self._state()
        self.assertFalse(s['gm'], "modal did not close after accepting leave")
        self.assertFalse(s['gl'], "leave prompt orphaned after the modal closed")


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class EditorEscapeLeaveGuard(StaticLiveServerTestCase):
    """The sidebar "Add Tata Ibadah" editor modal's Escape handling (the reported
    bug). While the form is dirty, Escape must never close the modal: it opens the
    leave prompt, and a further Escape dismisses the prompt without closing the
    modal. This must hold when Escape is pressed after a click on the modal or the
    prompt surface too — the dialog's `cancel` can arrive non-cancelable there, so
    the app intercepts Escape at the keydown and drives the prompt explicitly.

    Regression: ESC pressed to dismiss the leave prompt used to also close the
    editor modal, because the modal was being closed by the browser's own default
    rather than by the app's Escape handler.
    """

    def setUp(self):
        super().setUp()
        self.template = tatib.TataIbadah.objects.create(
            name='Escape Tpl', kind=tatib.TataIbadahKind.TEMPLATE, date=None, is_active=True)
        self.playwright = sync_playwright().start()
        self.browser = getattr(self.playwright, 'chromium').launch()
        self.page = self.browser.new_page(viewport={'width': 1440, 'height': 900})

    def tearDown(self):
        self.browser.close()
        self.playwright.stop()
        super().tearDown()

    def _state(self):
        return self.page.evaluate("""() => {
            const m = document.getElementById('editorModal');
            const l = document.getElementById('editorLeaveDialog');
            return {m: !!m.open, l: !!l.open};
        }""")

    def _open_editor_dirty(self):
        p = self.page
        p.goto(self.live_server_url + reverse('web-tatib-service', args=[self.template.pk]))
        p.wait_for_load_state('networkidle')
        p.locator('#panelAdd').click()
        p.wait_for_function("document.getElementById('editorModal').open")
        p.wait_for_selector("#editorModal input[name='name']", state='visible')
        p.locator("#editorModal input[name='name']").fill('Edited')
        p.wait_for_timeout(200)

    def _esc(self, n=1, wait=250):
        for _ in range(n):
            self.page.keyboard.press('Escape')
            self.page.wait_for_timeout(wait)

    def test_dirty_escape_never_closes_the_editor_modal(self):
        """The reported bug: repeated ESC to dismiss the leave prompt used to close
        the modal too. While dirty the modal stays open and ESC toggles the prompt."""
        self._open_editor_dirty()
        seen_prompt = False
        for i in range(1, 9):
            self._esc()
            s = self._state()
            self.assertTrue(s['m'], f"dirty editor modal closed on ESC{i} (leave={s['l']})")
            if s['l']:
                seen_prompt = True
        self.assertTrue(seen_prompt, "leave prompt never appeared")

    def test_click_before_escape_does_not_close_the_modal(self):
        """A click on the modal surface (or the prompt surface) before ESC must not
        change that: the modal stays open and ESC still toggles the prompt."""
        p = self.page
        self._open_editor_dirty()
        self._esc(2)  # prompt up, then dismissed
        p.locator("#editorModal input[name='name']").click()
        p.wait_for_timeout(200)
        for i in range(6):
            self._esc()
            s = self._state()
            self.assertTrue(s['m'], f"modal closed on ESC{i} after a click (leave={s['l']})")

    def test_clean_escape_closes_the_editor_modal(self):
        """Escape on a clean editor modal still closes it (no spurious prompt)."""
        p = self.page
        p.goto(self.live_server_url + reverse('web-tatib-service', args=[self.template.pk]))
        p.wait_for_load_state('networkidle')
        p.locator('#panelAdd').click()
        p.wait_for_function("document.getElementById('editorModal').open")
        p.wait_for_selector("#editorModal input[name='name']", state='visible')
        p.keyboard.press('Escape')
        p.wait_for_timeout(300)
        self.assertFalse(self._state()['m'], "clean editor modal did not close on Escape")

    def test_leave_buttons_still_work(self):
        """Stay keeps the modal and the typed value; Leave closes it."""
        p = self.page
        self._open_editor_dirty()
        self._esc()  # raise the prompt
        p.click('#editorLeaveDialog [data-leave-stay]')
        p.wait_for_timeout(300)
        s = self._state()
        self.assertTrue(s['m'], "Stay closed the modal")
        self.assertFalse(s['l'], "Stay did not dismiss the prompt")
        self.assertEqual(p.input_value("#editorModal input[name='name']"), 'Edited')

        self._esc()  # raise the prompt again
        p.click('#editorLeaveDialog [data-leave-accept]')
        p.wait_for_timeout(400)
        self.assertFalse(self._state()['m'], "Leave did not close the modal")

    def test_leave_cancel_via_cancel_button_returns_focus_to_the_field(self):
        """Cancelling the prompt hands focus back to the field the user was editing.

        The form's Cancel button raises the prompt, and the button takes focus when
        it does — so a naive restore would land on the button instead of the field.
        """
        p = self.page
        self._open_editor_dirty()
        # Raise the prompt from the form's Cancel button, which is focused when the
        # prompt opens. Focus must not be left on that button once it is cancelled.
        p.locator("#editorModal [data-editor-close]").focus()
        p.locator("#editorModal [data-editor-close]").click()
        p.wait_for_function("document.getElementById('editorLeaveDialog').open")
        p.click('#editorLeaveDialog [data-leave-stay]')
        p.wait_for_timeout(250)
        self.assertTrue(self._state()['m'], "Stay closed the modal")
        self.assertFalse(self._state()['l'], "Stay did not dismiss the prompt")
        self.assertTrue(
            p.evaluate(
                "document.activeElement === document.querySelector(\"#editorModal input[name='name']\")"
            ),
            "focus did not return to the edited field after cancelling the prompt",
        )

    def test_leave_escape_cancel_returns_focus_to_the_field(self):
        """Esc to dismiss the prompt returns focus to the edited field, not the dialog."""
        p = self.page
        self._open_editor_dirty()
        p.locator("#editorModal input[name='name']").focus()
        p.keyboard.press('Escape')  # raise the prompt
        p.wait_for_function("document.getElementById('editorLeaveDialog').open")
        p.keyboard.press('Escape')  # cancel the prompt
        p.wait_for_timeout(250)
        self.assertTrue(self._state()['m'], "modal closed while cancelling the prompt")
        self.assertFalse(self._state()['l'], "prompt did not dismiss on Escape")
        self.assertTrue(
            p.evaluate(
                "document.activeElement === document.querySelector(\"#editorModal input[name='name']\")"
            ),
            "focus did not return to the edited field after Escape cancelled the prompt",
        )