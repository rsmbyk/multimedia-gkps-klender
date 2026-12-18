"""Shared base for E2E test classes that need a ready page (spec 306).

Spec 303's search layout tests import ``E2ECase`` from here.  It is a
``StaticLiveServerTestCase`` with one fresh context and page per test, using
the suite's shared worker browser.
"""
import unittest

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import override_settings, tag

from tests.e2e.browser import sync_playwright

try:
    from playwright.sync_api import expect

    HAS_PLAYWRIGHT = True
except ImportError:  # pragma: no cover - depends on environment
    HAS_PLAYWRIGHT = False


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class E2ECase(StaticLiveServerTestCase):
    viewport = {'width': 1440, 'height': 900}

    def setUp(self):
        super().setUp()
        self._playwright = sync_playwright().start()
        self.browser = self._playwright.chromium.launch()
        self.context = self.browser.new_context(viewport=self.viewport)
        self.page = self.context.new_page()

    def tearDown(self):
        if getattr(self, 'context', None) is not None:
            try:
                self.context.close()
            except Exception:
                pass
        if getattr(self, '_playwright', None) is not None:
            self._playwright.stop()
            self._playwright = None
        super().tearDown()
