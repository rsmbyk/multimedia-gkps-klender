"""Check the static preview's seven states against the spec 286 table."""
import pathlib
import sys

from playwright.sync_api import sync_playwright

BASE = pathlib.Path(__file__).resolve().parent
PAGE = BASE / 'song-verse-picker-preview.html'

EXPECTED = {
    'fresh': ('Bait 1', 1, False, False),
    'keep': ('Bait 1–2, 4', 3, False, False),
    'edit': ('Bait 1, 3, 5', 3, False, False),
    'different': ('Bait 1', 1, False, False),
    'empty': ('No verses: keep at least one', 0, True, False),
    'noverses': ('This song has no verses', 0, True, False),
    'nosong': ('Pick a song first', 0, True, True),
}


def main() -> int:
    failures = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page()
        page.goto(PAGE.as_uri())
        page.wait_for_function(
            "document.querySelectorAll('#entry-verses input[type=checkbox]').length === 12")
        for name, (exp_summary, exp_ticks, exp_save_disabled, exp_panel_hidden) in EXPECTED.items():
            page.locator(f'[data-state="{name}"]').first.click()
            page.wait_for_timeout(120)
            actual_summary = page.locator('[data-verses-summary]').inner_text()
            checked = page.evaluate(
                "[...document.querySelectorAll('#entry-verses input[type=checkbox]')]"
                ".filter(i => i.checked).length")
            actual_save_disabled = page.evaluate("document.getElementById('pvSave').disabled")
            actual_panel_hidden = page.evaluate("document.querySelector('[data-verse-panel]').hidden")
            ok = (actual_summary == exp_summary and checked == exp_ticks
                  and actual_save_disabled == exp_save_disabled
                  and actual_panel_hidden == exp_panel_hidden)
            print(f"{'PASS' if ok else 'FAIL'} {name}: summary={actual_summary!r} "
                  f"checked={checked} save_disabled={actual_save_disabled} "
                  f"panel_hidden={actual_panel_hidden}")
            if not ok:
                failures.append(name)
        browser.close()
    if failures:
        print('FAILURES:', ', '.join(failures))
        return 1
    print(f'ALL {len(EXPECTED)} STATES PASS')
    return 0


if __name__ == '__main__':
    sys.exit(main())