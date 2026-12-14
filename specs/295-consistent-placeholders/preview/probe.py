import asyncio
import json
import sys

from playwright.async_api import async_playwright

PREVIEW = 'file://' + __file__.rsplit('/', 1)[0] + '/index.html'

AFTER = {
    'chapter_sidebar': {'kind': 'bible', 'name': 'Kejadian', 'no': '2'},
    'chapter_refresh': {'kind': 'bible', 'name': 'Kejadian', 'no': '2'},
    'song_sidebar': {'kind': 'song', 'name': 'Jahowa Sihol Pujionku', 'eyebrow': 'HAL 1'},
    'song_search': {'kind': 'song', 'name': 'Jahowa Sihol Pujionku', 'eyebrow': 'HAL 1'},
    'service_sidebar': {'kind': 'tatib', 'name': 'Persembahan', 'eyebrow': 'Tata Ibadah'},
    'service_search': {'kind': 'tatib', 'name': 'Persembahan', 'eyebrow': 'Tata Ibadah'},
    'search_click': {'results': 'Yoh 3:16'},
    'search_refresh': {'results': 'Yoh 3:16'},
    'media_rail': {'kind': 'media-library', 'files': 3},
    'media_direct': {'kind': 'media-library', 'files': 3},
}

NOW = {
    'chapter_refresh': {'kind': 'bible', 'no_seed': True},
    'song_search': {'kind': 'bible', 'no_seed': True},
    'service_search': {'kind': 'bible', 'no_seed': True},
    'search_refresh': {'kind': 'bible', 'no_seed': True},
    'media_direct': {'empty': True},
}


async def capture(page):
    return await page.evaluate("""() => {
      const active = document.querySelector('#pvPh-active');
      const stage = document.querySelector('.stage');
      const bar = document.getElementById('pvStagebar');
      const read = active && active.querySelector('.read');
      const name = active && active.querySelector('.pv-ph-name');
      const no = active && active.querySelector('.pv-ph-no');
      const eyebrow = active && active.querySelector('.read__eyebrow');
      const results = active && active.querySelector('.search-results');
      const intro = active && active.querySelector('.search-results__intro');
      const media = active && active.querySelector('.media-library');
      const empty = active && active.querySelector('.media-library__empty');
      return {
        kind: read ? read.getAttribute('data-kind') : (results ? 'search-results' : null),
        name: name ? name.textContent : null,
        no: no && !no.hidden ? no.textContent : null,
        eyebrow: eyebrow && !eyebrow.hidden ? eyebrow.textContent : null,
        intro: intro ? intro.textContent.trim() : null,
        busy: stage.getAttribute('aria-busy') || null,
        bar: !bar.hidden,
        results: !!results,
        files: media ? media.querySelectorAll('.media-library__file').length : 0,
        empty: empty && !empty.hidden ? empty.textContent.trim() : null
      };
    }""")


def matches(state, want):
    if want.get('results'):
        return state['results'] and want['results'] in (state.get('intro') or '')
    if want.get('empty'):
        return state['empty'] is not None and 'Loading files' in state['empty'] and state['files'] == 0
    if want.get('no_seed'):
        return state['kind'] == want['kind'] and state['name'] is None and state['no'] is None
    ok = state['kind'] == want['kind']
    if 'name' in want:
        ok = ok and state['name'] == want['name']
    if 'no' in want:
        ok = ok and state['no'] == want['no']
    if 'eyebrow' in want:
        ok = ok and state['eyebrow'] == want['eyebrow']
    if 'files' in want:
        ok = ok and state['files'] == want['files']
    return ok


async def main():
    rows = []
    failures = []
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        ctx = await browser.new_context(viewport={"width": 1440, "height": 900}, color_scheme="dark", device_scale_factor=1)
        page = await ctx.new_page()
        await page.goto(PREVIEW, wait_until='load')
        await page.wait_for_timeout(400)

        for case, want in AFTER.items():
            await page.click(f'[data-case="{case}"]')
            await page.wait_for_timeout(400)
            state = await capture(page)
            ok = matches(state, want)
            rows.append((case, 'after', 'PASS' if ok else 'FAIL', json.dumps(state, ensure_ascii=False)))
            if not ok:
                failures.append((case, 'after', want, state))

        await page.click('#pvMode')
        for case, want in NOW.items():
            await page.click(f'[data-case="{case}"]')
            await page.wait_for_timeout(400)
            state = await capture(page)
            ok = matches(state, want)
            rows.append((case, 'now', 'PASS' if ok else 'FAIL', json.dumps(state, ensure_ascii=False)))
            if not ok:
                failures.append((case, 'now', want, state))

        for row in rows:
            print(f'{row[0]:<22} {row[1]:<6} {row[2]:<4} {row[3]}')
        print()
        print(f'{len(rows) - len(failures)}/{len(rows)} checks passed')
        await browser.close()

    if failures:
        print('\nFAILURES:')
        for failure in failures:
            print(failure)
        sys.exit(1)


asyncio.run(main())