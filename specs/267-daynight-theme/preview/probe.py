"""Measure the 267 Day/night preview with the repo's own Playwright."""
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
PAGE = HERE / "index.html"
OUT = HERE / "shots"
OUT.mkdir(exist_ok=True)

SETTLE = 350  # longer than --ease (200ms), so the glyph crossfade has finished


def read_state(page, with_tip=False):
    return page.evaluate(
        """(withTip) => {
      const btn = document.getElementById('themeBtn');
      const r = el => { const b = el.getBoundingClientRect(); return {
        x: Math.round(b.x * 10) / 10, y: Math.round(b.y * 10) / 10,
        w: Math.round(b.width * 10) / 10, h: Math.round(b.height * 10) / 10,
        right: Math.round((b.x + b.width) * 10) / 10,
        bottom: Math.round((b.y + b.height) * 10) / 10 }; };
      const glyphs = Array.from(btn.querySelectorAll('svg')).map(svg => ({
        cls: svg.getAttribute('class'),
        opacity: getComputedStyle(svg).opacity,
        transform: getComputedStyle(svg).transform,
        box: r(svg)
      }));
      const after = getComputedStyle(btn, '::after');
      const cs = getComputedStyle(btn);
      let tip = null;
      if (withTip) {
        const probe = document.createElement('span');
        probe.textContent = after.content.replace(/^"|"$/g, '');
        probe.style.cssText = 'position:absolute;visibility:hidden;white-space:nowrap;' +
          'padding:7px 11px;font:500 13px/1.25 ui-sans-serif,system-ui,-apple-system,sans-serif;' +
          'letter-spacing:-.005em';
        document.body.appendChild(probe);
        const w = probe.getBoundingClientRect().width;
        probe.remove();
        const b = btn.getBoundingClientRect();
        const left = b.x + parseFloat(after.left);
        tip = {
          text: after.content.replace(/^"|"$/g, ''),
          left: Math.round(left * 10) / 10,
          right: Math.round((left + w) * 10) / 10,
          width: Math.round(w * 10) / 10,
          opacity: after.opacity,
          onScreen: left >= 0 && left + w <= innerWidth
        };
      }
      return {
        mode: document.documentElement.dataset.themeMode,
        theme: document.documentElement.dataset.theme,
        label: btn.getAttribute('aria-label'),
        tip: btn.getAttribute('data-tip'),
        tipOpen: btn.getAttribute('data-tip-open'),
        button: r(btn),
        glyphs,
        visibleGlyph: glyphs.find(g => Number(g.opacity) === 1)?.cls ?? null,
        tipStyle: { content: after.content, left: after.left, right: after.right, opacity: after.opacity },
        tipBox: tip,
        focusRing: {
          outlineWidth: cs.outlineWidth,
          outlineStyle: cs.outlineStyle,
          outlineColor: cs.outlineColor,
          outlineOffset: cs.outlineOffset
        },
        viewport: { w: innerWidth, h: innerHeight },
        scrollWidth: document.documentElement.scrollWidth
      };
    }""",
        with_tip,
    )


def set_mode(page, mode):
    page.click(f'[data-mode="{mode}"]')
    page.wait_for_timeout(SETTLE)


def set_sun(page, sun):
    page.click(f'[data-sun="{sun}"]')
    page.wait_for_timeout(SETTLE)


def set_os(page, dark):
    pressed = page.get_attribute("[data-os]", "aria-pressed") == "true"
    if pressed != dark:
        page.click("[data-os]")
        page.wait_for_timeout(SETTLE)


def open_tip(page):
    page.hover("#themeBtn")
    page.wait_for_timeout(750)


report = {
    "states": {},
    "cycle": [],
    "tooltip": {},
    "focus": {},
    "responsive": {},
    "short": {},
}


def measure_placement(page):
    return page.evaluate(
        """() => {
      const btn = document.getElementById('themeBtn');
      const foot = btn.closest('.rail__foot');
      const topbar = document.querySelector('.topbar');
      const menu = document.querySelector('.rail__menu');
      const r = el => { const b = el.getBoundingClientRect(); return {
        x: Math.round(b.x * 10) / 10, y: Math.round(b.y * 10) / 10,
        w: Math.round(b.width * 10) / 10, h: Math.round(b.height * 10) / 10,
        bottom: Math.round((b.y + b.height) * 10) / 10 }; };
      return {
        inTopbarBand: r(btn).y < r(topbar).h + 1,
        foot: r(foot),
        topbar: r(topbar),
        topbarDisplay: getComputedStyle(topbar).display,
        menu: r(menu),
        menuOverlapsFoot: r(menu).bottom > r(foot).y
      };
    }"""
    )


with sync_playwright() as p:
    browser = p.chromium.launch()

    # ---------- desktop states ----------
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    page.goto(PAGE.as_uri())
    page.evaluate("document.fonts.ready")
    page.wait_for_timeout(120)

    set_sun(page, "day")
    set_mode(page, "daynight")
    report["states"]["daynight-day"] = read_state(page)
    page.screenshot(path=str(OUT / "desktop-daynight-day.png"))

    set_sun(page, "night")
    report["states"]["daynight-night"] = read_state(page)
    page.screenshot(path=str(OUT / "desktop-daynight-night.png"))

    set_sun(page, "day")
    for mode in ("light", "dark"):
        set_mode(page, mode)
        report["states"][mode] = read_state(page)
        page.screenshot(path=str(OUT / f"desktop-{mode}.png"))

    set_mode(page, "system")
    set_os(page, False)
    report["states"]["system-light"] = read_state(page)
    page.screenshot(path=str(OUT / "desktop-system-light.png"))
    set_os(page, True)
    report["states"]["system-dark"] = read_state(page)
    page.screenshot(path=str(OUT / "desktop-system-dark.png"))

    # ---------- cycle from Day/night ----------
    set_mode(page, "daynight")
    set_sun(page, "day")
    report["cycle"].append(read_state(page)["mode"])
    for _ in range(4):
        page.click("#themeBtn")
        page.wait_for_timeout(SETTLE)
        report["cycle"].append(read_state(page)["mode"])

    # ---------- hover tooltip ----------
    set_mode(page, "daynight")
    open_tip(page)
    report["tooltip"]["hover"] = read_state(page, with_tip=True)
    page.screenshot(path=str(OUT / "desktop-hover.png"))

    # ---------- keyboard focus ----------
    page.mouse.move(700, 400)
    page.evaluate("document.activeElement && document.activeElement.blur()")
    page.wait_for_timeout(100)
    focused = False
    for _ in range(16):
        page.keyboard.press("Tab")
        if page.evaluate("document.activeElement && document.activeElement.id === 'themeBtn'"):
            focused = True
            break
    page.wait_for_timeout(SETTLE)
    report["focus"]["reached"] = focused
    report["focus"]["state"] = read_state(page, with_tip=True)
    report["focus"]["focusVisible"] = page.evaluate(
        "document.getElementById('themeBtn').matches(':focus-visible')"
    )
    page.screenshot(path=str(OUT / "desktop-focus.png"))
    page.close()

    # ---------- responsive ----------
    for width, height in ((1440, 900), (1280, 800), (720, 800), (560, 800), (500, 800), (320, 800)):
        page = browser.new_page(viewport={"width": width, "height": height})
        page.goto(PAGE.as_uri())
        page.evaluate("document.fonts.ready")
        page.wait_for_timeout(120)
        set_sun(page, "day")
        set_mode(page, "daynight")
        state = read_state(page)
        state["placement"] = measure_placement(page)
        open_tip(page)
        state["tipOpenState"] = read_state(page, with_tip=True)["tipBox"]
        report["responsive"][str(width)] = state
        if width in (560, 500, 320):
            page.screenshot(path=str(OUT / f"mobile-{width}-daynight-day.png"))
        if width == 320:
            page.screenshot(path=str(OUT / "mobile-320-tooltip.png"))
        page.close()

    # ---------- short desktop viewport ----------
    page = browser.new_page(viewport={"width": 1440, "height": 360})
    page.goto(PAGE.as_uri())
    page.evaluate("document.fonts.ready")
    page.wait_for_timeout(120)
    set_sun(page, "day")
    set_mode(page, "daynight")
    report["short"]["1440x360"] = read_state(page)
    report["short"]["1440x360"]["placement"] = measure_placement(page)
    page.screenshot(path=str(OUT / "desktop-1440x360.png"))
    page.close()

    browser.close()

(OUT / "probe.json").write_text(json.dumps(report, indent=2))
print(json.dumps(report, indent=2))
