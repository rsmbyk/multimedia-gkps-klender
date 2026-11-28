"""Measure the 259 display-transition preview with the repo's Playwright."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
PAGE = HERE / "index.html"
OUT = HERE / "shots"
OUT.mkdir(exist_ok=True)

STATES = ["base", "add", "title", "content", "passage-keep", "passage-reset",
          "song-lyric", "song-deleted", "entry-deleted"]


def read_state(page, name):
    page.eval_on_selector(f'.preview-bar button[data-state="{name}"]', 'el => el.click()')
    page.wait_for_timeout(300)
    return page.evaluate("""() => ({
      current: document.getElementById('current').textContent,
      decision: document.getElementById('decision').textContent,
      header: document.getElementById('screenHeader').textContent,
      dock: Array.from(document.querySelectorAll('#dockList li')).map(li => li.getAttribute('data-key')),
      live: document.querySelector('#dockList li.is-live')?.getAttribute('data-key'),
      animation: getComputedStyle(document.getElementById('screen')).animationDuration,
      frames: Array.from(document.querySelectorAll('#frames li')).map(li => li.textContent),
      hash: location.hash
    })""")


report = {}
with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
    page.goto(PAGE.as_uri())
    page.evaluate("document.fonts.ready")
    report["states"] = {state: read_state(page, state) for state in STATES}
    page.eval_on_selector('.preview-bar button[data-state="base"]', 'el => el.click()')
    page.keyboard.press('ArrowRight')
    page.wait_for_timeout(80)
    report["keyboard"] = page.evaluate("location.hash")
    page.goto(PAGE.as_uri() + '#song-lyric')
    page.reload()
    page.wait_for_timeout(80)
    report["deeplink"] = page.evaluate("document.getElementById('decision').textContent")
    page.screenshot(path=str(OUT / "song-lyric.png"), full_page=False)
    page.close()
    browser.close()

(OUT / "probe.json").write_text(json.dumps(report, indent=2))
print(json.dumps(report, indent=2))
