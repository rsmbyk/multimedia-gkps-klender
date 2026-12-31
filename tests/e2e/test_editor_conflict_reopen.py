"""Spec 324 FR-012: a conflict-refused save keeps the typed text and re-opens the entry fresh."""
import unittest
from concurrent.futures import ThreadPoolExecutor

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.db import connections
from django.db.models import F
from django.test import override_settings, tag

from multimedia.tatib import models as tatib

try:
    from tests.e2e.browser import sync_playwright
    HAS_PLAYWRIGHT = True
except ImportError:  # pragma: no cover
    HAS_PLAYWRIGHT = False

from tests.e2e.test_freshness_in_place import FreshnessFixtures

TYPED = 'Teks yang sedang saya ketik, belum disimpan.'
EXTERNAL = 'Teks dari komputer lain.'
VERSION_INPUT = ('() => { const m = document.getElementById(\'editorModal\');'
                 ' if (!m || !m.open) return -1;'
                 ' const f = m.querySelector(\'form[data-entry-id] input[name="expected_version"]\');'
                 ' return f ? Number(f.value) : -1; }')


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class EditorConflictReopenE2ETests(FreshnessFixtures, StaticLiveServerTestCase):
    def setUp(self):
        super().setUp()
        self.make_fixtures()
        self.playwright = sync_playwright().start()
        try:
            self.browser = self.playwright.chromium.launch()
        except Exception as error:  # pragma: no cover
            self.playwright.stop()
            raise unittest.SkipTest(f'playwright browser unavailable: {error}')

    def tearDown(self):
        if getattr(self, 'browser', None):
            self.browser.close()
        if getattr(self, 'playwright', None):
            self.playwright.stop()
        super().tearDown()

    def _open_editor(self, typed=TYPED):
        page = self.browser.new_page(viewport={'width': 1440, 'height': 900}, device_scale_factor=1)
        page.add_init_script('window.GKPS_FRESHNESS_INTERVAL = 100;')
        page.goto(self._service_url())
        page.wait_for_selector('#read', state='attached')
        page.eval_on_selector('[data-entry-edit]', 'el => el.click()')
        page.wait_for_selector('#editorModal[open]')
        page.locator('#editorModal textarea[name="text"]').fill(typed)
        return page

    def _external_edit(self):
        """Another computer saves the same entry (its version and the service's move ahead)."""
        def work():
            try:
                tatib.ServiceEntry.objects.filter(pk=self.entry.pk).update(
                    text=EXTERNAL, version=F('version') + 1)
                tatib.TataIbadah.objects.filter(pk=self.service.pk).update(version=F('version') + 1)
            finally:
                connections.close_all()
        with ThreadPoolExecutor(max_workers=1) as pool:
            pool.submit(work).result()
        self.entry.refresh_from_db()

    def _wait_update_landed(self, page):
        page.wait_for_function(
            "v => { const r = document.getElementById('read');"
            " return !!r && Number(r.dataset.pageVersion) === v; }",
            arg=self.service_version + 1, timeout=5000)

    def _save(self, page):
        page.locator('#editorModal button[type="submit"]').click()

    def test_conflict_save_keeps_typed_text_and_reopens_fresh(self):
        page = self._open_editor()
        self._external_edit()
        self._wait_update_landed(page)
        self.assertTrue(page.evaluate("() => document.getElementById('editorModal').open"))
        self.assertEqual(page.locator('#editorModal textarea[name="text"]').input_value(), TYPED)
        self._save(page)
        fresh_version = self.entry.version
        page.wait_for_function(VERSION_INPUT)
        page.wait_for_function(
            "v => { const f = document.querySelector('#editorModal form[data-entry-id]"
            " input[name=\"expected_version\"]'); return f && Number(f.value) === v; }",
            arg=fresh_version, timeout=5000)
        self.assertTrue(page.evaluate("() => document.getElementById('editorModal').open"))
        self.assertEqual(page.locator('#editorModal textarea[name="text"]').input_value(), TYPED)
        page.close()

    def test_second_save_applies_the_text(self):
        page = self._open_editor()
        self._external_edit()
        self._wait_update_landed(page)
        self._save(page)
        fresh_version = self.entry.version
        page.wait_for_function(
            "v => { const f = document.querySelector('#editorModal form[data-entry-id]"
            " input[name=\"expected_version\"]'); return f && Number(f.value) === v; }",
            arg=fresh_version, timeout=5000)
        self._save(page)
        page.wait_for_function(
            "() => { const m = document.getElementById('editorModal'); return m && !m.open; }",
            timeout=5000)
        self.entry.refresh_from_db()
        self.assertEqual(self.entry.text, TYPED)
        page.wait_for_function(
            "() => document.getElementById('readBody').textContent.includes('belum disimpan')",
            timeout=5000)
        page.close()

    def test_conflict_reopen_saves_nothing_until_save(self):
        page = self._open_editor()
        self._external_edit()
        self._wait_update_landed(page)
        self._save(page)
        fresh_version = self.entry.version
        page.wait_for_function(
            "v => { const f = document.querySelector('#editorModal form[data-entry-id]"
            " input[name=\"expected_version\"]'); return f && Number(f.value) === v; }",
            arg=fresh_version, timeout=5000)
        page.wait_for_timeout(300)
        self.entry.refresh_from_db()
        self.assertEqual(self.entry.text, EXTERNAL)    # nothing was saved on its own
        self.assertTrue(page.evaluate("() => document.getElementById('editorModal').open"))
        page.close()

    def test_conflict_reopen_works_for_text_entry_textarea(self):
        multiline = 'baris satu\nbaris dua\nbaris tiga'
        page = self._open_editor(typed=multiline)
        self._external_edit()
        self._wait_update_landed(page)
        self._save(page)
        fresh_version = self.entry.version
        page.wait_for_function(
            "v => { const f = document.querySelector('#editorModal form[data-entry-id]"
            " input[name=\"expected_version\"]'); return f && Number(f.value) === v; }",
            arg=fresh_version, timeout=5000)
        self.assertEqual(page.locator('#editorModal textarea[name="text"]').input_value(), multiline)
        self.assertFalse(page.locator('#editorModal button[type="submit"]').is_disabled())
        page.close()
