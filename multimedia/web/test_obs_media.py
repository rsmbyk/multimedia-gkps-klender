"""Spec 276 units: the media source route and the dock's media transport markup."""
from django.test import TestCase, override_settings
from django.urls import reverse


@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class ObsMediaSurfaceTest(TestCase):
    def test_media_source_route_serves_the_listen_only_page(self):
        response = self.client.get(reverse('web-obs-media'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'reading/obs_media.html')
        self.assertContains(response, 'id="mediaStage"')
        self.assertContains(response, 'obs-media.js')
        self.assertContains(response, 'media-fit.js')

    def test_media_source_page_has_no_controls_of_its_own(self):
        response = self.client.get(reverse('web-obs-media'))
        self.assertNotContains(response, '<button')
        self.assertNotContains(response, 'tabindex=')

    def test_dock_carries_the_media_transport_markup(self):
        response = self.client.get(reverse('web-obs-dock'))
        for marker in ('id="fitChip"', 'id="mediaPages"', 'id="mediaPadRow"',
                       'id="playPauseBtn"', 'id="mediaStopBtn"',
                       'id="mediaSwitchPrompt"', 'id="mediaByteState"'):
            self.assertContains(response, marker)

    def test_dock_keysheet_lists_the_fit_shortcut(self):
        response = self.client.get(reverse('web-obs-dock'))
        self.assertContains(response, 'Fit Media')
