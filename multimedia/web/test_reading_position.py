"""Reading-page IP position and its cache header (spec 267 FR-022).

The rules a single page cannot prove: the platform's coordinates reach the
page rounded to one decimal, an absent or malformed pair reaches nothing, the
coordinate-bearing response is never shared, and the values are never logged.
"""

import logging

from django.test import TestCase, override_settings
from django.urls import reverse

# Platform edge headers (the Vercel-shaped names the parser reads), as Django sees them on META.
LAT_HEADER = 'HTTP_X_VERCEL_IP_LATITUDE'
LON_HEADER = 'HTTP_X_VERCEL_IP_LONGITUDE'


@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class ReadingPositionTests(TestCase):
    """Fixture: a reading-page GET with the platform headers under control."""

    def reading_page(self, lat='-6.24', lon='106.84', **extra):
        """GET the reading page with optional platform edge headers (``x-vercel-ip-*``).

        ``lat=None`` (or ``lon=None``) omits that header entirely, which is
        how the local and no-proxy cases arrive.
        """
        headers = dict(extra)
        if lat is not None:
            headers[LAT_HEADER] = lat
        if lon is not None:
            headers[LON_HEADER] = lon
        return self.client.get(reverse('web-index'), **headers)

    # --- FR-022 -----------------------------------------------------------

    def test_reading_page_carries_rounded_ip_coordinates(self):
        response = self.reading_page(lat='-6.24', lon='106.84')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['ip_position'],
                         {'lat': '-6.2', 'lon': '106.8'})
        self.assertContains(response, 'data-ip-lat="-6.2"')
        self.assertContains(response, 'data-ip-lon="106.8"')

    def test_absent_headers_leave_the_page_without_coordinates(self):
        response = self.reading_page(lat=None, lon=None)
        self.assertEqual(response.status_code, 200)
        self.assertIsNone(response.context['ip_position'])
        self.assertNotContains(response, 'data-ip-lat')

    def test_out_of_range_or_malformed_coordinates_are_ignored(self):
        for lat, lon in (('999', '106.84'), ('-6.24', '200'),
                         ('not-a-number', '106.84'), ('-6.24', '')):
            with self.subTest(lat=lat, lon=lon):
                response = self.reading_page(lat=lat, lon=lon)
                self.assertIsNone(response.context['ip_position'])
                self.assertNotContains(response, 'data-ip-lat')

    def test_coordinate_bearing_page_is_not_shared_in_a_cache(self):
        with_coords = self.reading_page()
        self.assertEqual(with_coords['Cache-Control'],
                         'private, max-age=0, must-revalidate')
        without_coords = self.reading_page(lat=None, lon=None)
        self.assertNotIn('Cache-Control', without_coords.headers)

    def test_coordinates_are_never_logged(self):
        # No logger at any level may carry the values while the page renders.
        with self.assertNoLogs('', level='DEBUG'):
            response = self.reading_page()
        self.assertEqual(response.status_code, 200)

    def test_dock_page_carries_no_coordinates(self):
        response = self.client.get(reverse('web-obs-dock'),
                                   **{LAT_HEADER: '-6.24',
                                      LON_HEADER: '106.84'})
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, 'data-ip-lat')
