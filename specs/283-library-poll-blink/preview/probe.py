"""Measure idle redraws of the Media Library file list (spec 283).

Loads the live page with the companion mocked at the route layer (the real
handoff poll still runs on its 2-second timer against the mock), focuses the
first row, waits 5 idle seconds, and reports: how many times the list's
children were replaced, whether the originally drawn row node is still the
live one, and whether focus survived.

Usage:
  DJANGO_DEVELOPMENT_MODE=true <venv>/python manage.py runserver 127.0.0.1:8767 --noreload
  <venv>/python specs/283-library-poll-blink/preview/probe.py [base_url] [before|after]
"""
import json
import sys

from playwright.sync_api import sync_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8767"
LABEL = sys.argv[2] if len(sys.argv) > 2 else "run"
SAMPLE = {'sha256': 'a' * 64, 'name': 'notes.pdf', 'family': 'pdf', 'size': 2048,
          'uploaded_at': '2026-10-17T12:00:00+00:00', 'unused_since': None, 'delete_at': None}


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={'width': 1440, 'height': 900})

        def companion(route):
            url = route.request.url
            if url.endswith('/status'):
                payload = {'connection': 'connected', 'file_count': 1, 'total_size': 2048,
                           'retention': '30', 'write_token': 'test-token'}
            elif url.endswith('/files') or url.endswith('/references'):
                payload = {'files': [SAMPLE]}
            elif url.endswith('/transfers'):
                payload = {'transfers': [], 'retrying': []}
            else:
                payload = {'error': 'Not found'}
            route.fulfill(status=200, content_type='application/json', body=json.dumps(payload),
                          headers={'Access-Control-Allow-Origin': BASE})

        page.route('http://127.0.0.1:63174/**', companion)
        page.route('**/media-library/references/**', lambda route: route.fulfill(
            status=200, content_type='application/json',
            body=json.dumps({'uses': {}, 'protected': []})))
        page.route('**/media-library/cloud/status/**', lambda route: route.fulfill(
            status=200, content_type='application/json', body=json.dumps({'online': {}})))
        page.goto(BASE + '/media-library/')
        page.wait_for_selector('#mediaFileList .media-library__file', timeout=15000)
        page.evaluate("""() => {
          window.__replacements = 0;
          window.__firstRow = document.querySelector('#mediaFileList .media-library__file');
          new MutationObserver((muts) => {
            for (const m of muts) if (m.type === 'childList' && m.addedNodes.length) window.__replacements++;
          }).observe(document.querySelector('#mediaFileList'), {childList: true});
          window.__firstRow.focus();
        }""")
        page.wait_for_timeout(5200)
        out = page.evaluate("""() => ({
          replacementsIn5s: window.__replacements,
          firstRowStillLive: window.__firstRow === document.querySelector('#mediaFileList .media-library__file'),
          focusSurvived: document.activeElement === window.__firstRow,
        })""")
        print(json.dumps({'run': LABEL, **out}, indent=1))
        browser.close()


if __name__ == '__main__':
    main()
