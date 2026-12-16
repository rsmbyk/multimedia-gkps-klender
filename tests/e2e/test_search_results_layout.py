"""Playwright E2E tests for spec 303: two-region search results, corpus filter,
sticky scroll pinning, and top-bar #pvPh-results placeholder."""

import re

from django.test import override_settings
from playwright.sync_api import expect

from tests.e2e.conftest import E2ECase


@override_settings(DEBUG=True)
class TestSearchResultsLayoutAndFilter(E2ECase):
    def test_desktop_two_region_layout_and_sticky_scroll(self):
        self.page.set_viewport_size({'width': 1440, 'height': 900})
        self.page.goto(f'{self.live_server_url}/search?q=kasih')
        self.page.wait_for_selector('#searchResults')

        box = self.page.evaluate("""() => {
            const main = document.querySelector('.search-main').getBoundingClientRect();
            const aside = document.querySelector('#searchAside').getBoundingClientRect();
            const inp = document.querySelector('#searchQuery').getBoundingClientRect();
            const res = document.querySelector('#searchResults').getBoundingClientRect();
            const stage = document.querySelector('#stage').getBoundingClientRect();
            return { main, aside, inp, res, stage };
        }""")
        assert abs(box['aside']['width'] - 240) <= 1
        main_mid = box['main']['left'] + box['main']['width'] / 2
        inp_mid = box['inp']['left'] + box['inp']['width'] / 2
        res_mid = box['res']['left'] + box['res']['width'] / 2
        stage_mid = box['stage']['left'] + box['stage']['width'] / 2
        assert abs(inp_mid - main_mid) <= 1.5
        assert abs(res_mid - main_mid) <= 1.5
        assert inp_mid < stage_mid - 40
        assert abs(box['inp']['top'] - 46) <= 1.5
        assert abs(box['res']['top'] - 128) <= 1.5

        self.page.evaluate('window.scrollTo(0, 140)')
        scrolled = self.page.evaluate("""() => ({
            homeTop: document.querySelector('.search-home').getBoundingClientRect().top,
            barTop: document.querySelector('.search-results__bar').getBoundingClientRect().top,
        })""")
        assert abs(scrolled['homeTop']) <= 1.5
        assert abs(scrolled['barTop'] - 88) <= 1.5

    def test_corpus_filter_url_persistence_and_new_query(self):
        self.page.set_viewport_size({'width': 1440, 'height': 900})
        self.page.goto(f'{self.live_server_url}/search?q=kasih')
        self.page.click('#searchAside [data-corpus-filter="bible"]')
        self.page.wait_for_url(re.compile(r'type=bible'))
        expect(self.page.locator('#searchResults .result-group[data-kind="bible"]')).to_be_visible()
        expect(self.page.locator('#searchResults .result-group[data-kind="songs"]')).to_have_count(0)

        self.page.fill('#searchQuery', 'Allah')
        self.page.press('#searchQuery', 'Enter')
        self.page.wait_for_url(re.compile(r'q=Allah.*type=bible|type=bible.*q=Allah'))

        self.page.go_back()
        self.page.wait_for_url(re.compile(r'q=kasih.*type=bible|type=bible.*q=kasih'))

    def test_phone_option3_filter_sheet_and_sticky_scroll(self):
        self.page.set_viewport_size({'width': 390, 'height': 844})
        self.page.goto(f'{self.live_server_url}/search?q=kasih')
        self.page.wait_for_selector('#searchFilterTrigger')
        expect(self.page.locator('#searchAside')).to_be_hidden()
        expect(self.page.locator('#searchFilterTrigger')).to_be_visible()

        self.page.evaluate('document.getElementById("stage").scrollTop = 200')
        pinned = self.page.evaluate("""() => ({
            homeTop: document.querySelector('.search-home').getBoundingClientRect().top,
            barTop: document.querySelector('.search-results__bar').getBoundingClientRect().top,
            trigTop: document.querySelector('#searchFilterTrigger').getBoundingClientRect().top,
        })""")
        assert abs(pinned['homeTop'] - 76) <= 1.5
        assert abs(pinned['barTop'] - 164) <= 1.5
        assert abs(pinned['trigTop'] - 164) <= 1.5

        self.page.click('#searchFilterTrigger')
        expect(self.page.locator('#searchFilterSheet')).to_be_visible()
        self.page.click('#searchFilterSheet [data-corpus-filter="songs"]')
        self.page.wait_for_url(re.compile(r'type=songs'))
