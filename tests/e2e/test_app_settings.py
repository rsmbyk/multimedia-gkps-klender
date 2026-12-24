"""End-to-end Playwright tests for the hidden /settings/ console (spec 298)."""

import re
import unittest
from datetime import datetime, timedelta, timezone as dt_timezone

from django.contrib.auth import get_user_model
from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import override_settings, tag

from multimedia.app_settings import totp
from multimedia.app_settings.models import ActivityAction, ActivityLog, ActivityObjectType

try:
    from playwright.sync_api import expect
    from tests.e2e.browser import sync_playwright

    HAS_PLAYWRIGHT = True
except ImportError:  # pragma: no cover - depends on environment
    HAS_PLAYWRIGHT = False

E2E_TOTP_SECRET = 'GEZDGNBVGY3TQOJQGEZDGNBVGY3TQOJQ'


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(
    STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage',
    APP_SETTINGS_TOTP_SECRET=E2E_TOTP_SECRET,
)
@tag('e2e')
class AppSettingsE2ETests(StaticLiveServerTestCase):
    def setUp(self):
        super().setUp()
        self.owner = get_user_model().objects.create_superuser(
            username='settings-e2e-owner',
            email='settings-e2e@example.com',
            password='e2e-owner-password',
        )
        self._playwright = sync_playwright().start()
        try:
            self.browser = self._playwright.chromium.launch()
        except Exception as error:  # pragma: no cover - depends on environment
            self._playwright.stop()
            self._playwright = None
            raise unittest.SkipTest(f'playwright browser unavailable: {error}')

    def tearDown(self):
        self._close_browser()
        super().tearDown()

    def _close_browser(self):
        if getattr(self, '_playwright', None) is not None:
            self.browser.close()
            self._playwright.stop()
            self._playwright = None

    def _new_page(self, viewport=None):
        return self.browser.new_page(viewport=viewport or {'width': 1280, 'height': 840})

    def test_signin_mode_toggle_totp_qr_modal_and_signout(self):
        page = self._new_page()
        page.goto(f'{self.live_server_url}/settings/')
        page.wait_for_load_state('networkidle')

        body_lower = page.content().lower()
        self.assertNotIn('superuser', body_lower)
        self.assertNotIn('django', body_lower)

        expect(page.locator('#signinTotpPanel')).to_be_visible()
        expect(page.locator('#signinPasswordPanel')).to_be_hidden()
        expect(page.locator('#signinLead')).to_contain_text('6-digit code')

        page.locator('#signinModeToggle').click()
        expect(page.locator('#signinPasswordPanel')).to_be_visible()
        expect(page.locator('#signinTotpPanel')).to_be_hidden()
        expect(page.locator('#signinLead')).to_contain_text('username and password')

        page.fill('#signinUsername', 'settings-e2e-owner')
        page.fill('#signinPassword', 'e2e-owner-password')
        page.locator('#signinSubmit').click()
        page.wait_for_url('**/settings/general/')

        page.locator('#navSecurity').click()
        page.wait_for_url('**/settings/security/')

        security_html = page.content()
        self.assertNotIn(E2E_TOTP_SECRET, security_html)
        self.assertNotIn('Session expiry', security_html)
        self.assertNotIn('Django admin', security_html)
        expect(page.locator('#securityTotpStatus')).to_have_text('Configured')

        page.locator('#securityShowQr').click()
        dialog = page.locator('#securityQrDialog')
        expect(dialog).to_have_attribute('open', '')
        expect(page.locator('#qrDialogContent')).to_be_visible()
        expect(page.locator('#qrSvgSlot svg.settings-qr__svg')).to_be_visible()
        expect(page.locator('#qrManualKey')).to_have_text(totp.format_manual_key(E2E_TOTP_SECRET))

        page.locator('#qrDialogClose').click()
        expect(dialog).not_to_have_attribute('open', '')
        self.assertEqual(page.locator('#qrManualKey').inner_text(), '')
        self.assertEqual(page.locator('#qrSvgSlot').inner_html(), '')

        page.locator('#sidebarSignout').click()
        page.wait_for_url('**/settings/')
        page.close()

    def test_activity_logs_in_header_multiselect_filters_pagination_and_mobile_drawer(self):
        base_dt = datetime(2026, 12, 15, 0, 0, tzinfo=dt_timezone.utc)
        for idx in range(55):
            is_choice = idx < 5
            row = ActivityLog.objects.create(
                object_type=(
                    ActivityObjectType.CHOICE_OPTION
                    if is_choice else ActivityObjectType.SONG
                ),
                action=ActivityAction.DELETE if is_choice else ActivityAction.CREATE,
                object_id=100 + idx,
                object_label=f'E2E Target #{idx:02d}',
                ip_address='198.51.100.20' if is_choice else '203.0.113.10',
            )
            ActivityLog.objects.filter(pk=row.pk).update(created_at=base_dt + timedelta(minutes=idx))

        page = self._new_page()
        page.goto(f'{self.live_server_url}/settings/')
        page.wait_for_load_state('networkidle')
        page.fill('#totpCode', totp.totp_code(E2E_TOTP_SECRET))
        page.locator('#signinSubmit').click()
        page.wait_for_url('**/settings/general/')

        page.locator('#navActivity').click()
        page.wait_for_url('**/settings/activity-logs/**')
        expect(page.locator('#activityPageInfoTop')).to_contain_text('Showing 1')
        expect(page.locator('#activityPageInfoTop')).to_contain_text('of 55 logs (Page 1 of 2)')
        expect(page.locator('#activityPageInfoBottom')).to_contain_text('of 55 logs (Page 1 of 2)')

        page.locator('#activityNextBtnTop').click()
        page.wait_for_function("() => location.search.includes('page=2')")
        expect(page.locator('#activityPageInfoTop')).to_contain_text('Showing 51')
        expect(page.locator('#activityTableBody tr')).to_have_count(5)

        ip_dd = page.locator('#activityIpDropdown')
        obj_dd = page.locator('#activityObjectDropdown')
        ip_dd.locator('summary').click()
        expect(ip_dd).to_have_attribute('open', '')

        obj_dd.locator('summary').click()
        expect(obj_dd).to_have_attribute('open', '')
        expect(ip_dd).not_to_have_attribute('open', '')

        obj_dd.locator('input[value="choice_option"]').check()
        obj_dd.locator('.settings-multiselect__apply').click()
        page.wait_for_load_state('networkidle')
        expect(page.locator('#activityClearFilters')).to_be_visible()
        expect(page.locator('#activityTableBody tr')).to_have_count(5)

        obj_dd = page.locator('#activityObjectDropdown')
        obj_dd.locator('summary').click()
        obj_dd.locator('[data-reset-dropdown="activityObjectDropdown"]').click()
        page.wait_for_load_state('networkidle')
        expect(page.locator('#activityPageInfoTop')).to_contain_text('of 55 logs')

        page.set_viewport_size({'width': 390, 'height': 844})
        shell = page.locator('#screenShell')
        expect(page.locator('#drawerToggle')).to_be_visible()
        page.locator('#drawerToggle').click()
        expect(shell).to_have_class(re.compile(r'\bis-drawer-open\b'))
        page.keyboard.press('Escape')
        expect(shell).not_to_have_class(re.compile(r'\bis-drawer-open\b'))
        page.close()
