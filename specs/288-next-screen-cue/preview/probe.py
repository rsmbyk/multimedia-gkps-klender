"""Measure the next-screen congregation cue in the static preview.

Run from the repo root:
    .venv/bin/python specs/288-next-screen-cue/preview/probe.py

Writes shots/ under the preview folder and prints one line per width and state.
"""
from pathlib import Path
import json
import sys

from playwright.sync_api import sync_playwright

PREVIEW = Path(__file__).resolve().parent
SHOT_DIR = PREVIEW / "shots"
WIDTHS = (1440, 900, 600, 375)
URL = f"file://{PREVIEW / 'index.html'}"


def box(page, selector):
    return page.locator(selector).evaluate(
        """el => {
            const r = el.getBoundingClientRect();
            return {x: r.x, y: r.y, width: r.width, height: r.height,
                    display: getComputedStyle(el).display,
                    color: getComputedStyle(el).color,
                    ariaLabel: el.getAttribute('aria-label')};
        }"""
    )


def main():
    SHOT_DIR.mkdir(exist_ok=True)
    results = []
    failures = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for width in WIDTHS:
            page = browser.new_page(viewport={"width": width, "height": 700})
            page.goto(URL)
            page.wait_for_timeout(150)
            for state, press in (("congregational", "state-congregational"),
                                ("plain", "state-plain")):
                page.locator(f"#{press}").click()
                page.wait_for_timeout(80)
                cue = box(page, "#corner-cue")
                nxt = box(page, "#cue-next")
                keys = box(page, ".keys")
                icon = box(page, "#cue-congregation")
                glyph = (box(page, "#cue-congregation svg")
                         if icon["display"] != "none" else None)
                overflow = page.evaluate(
                    "() => document.getElementById('corner-cue').scrollWidth"
                    " > document.getElementById('corner-cue').clientWidth + 1")
                results.append({
                    "width": width, "state": state, "cue": cue, "next": nxt,
                    "keys": keys, "icon": icon, "glyph": glyph, "overflow": overflow,
                    "next_visible": nxt["display"] != "none" and nxt["width"] > 0,
                })
                page.screenshot(path=str(SHOT_DIR / f"cue-{width}-{state}.png"))
            page.close()
        browser.close()

    for row in results:
        icon = row["icon"]
        shown = icon["display"] != "none" and icon["width"] > 0
        print(json.dumps({
            "width": row["width"], "state": row["state"],
            "icon_shown": shown,
            "icon": None if not shown else {
                "w": round(icon["width"], 2), "h": round(icon["height"], 2),
                "color": icon["color"], "aria": icon["ariaLabel"],
            },
            "glyph": None if not row["glyph"] else {
                "w": round(row["glyph"]["width"], 2), "h": round(row["glyph"]["height"], 2),
            },
            "cue": {k: round(v, 2) if isinstance(v, float) else v
                    for k, v in row["cue"].items()},
            "next_visible": row["next"]["display"] != "none" and row["next"]["width"] > 0,
            "overflow": row["overflow"],
            "gap": (round(row["keys"]["x"] - (icon["x"] + icon["width"]), 2)
                                        if shown else None),
        }))

    for row in results:
        icon = row["icon"]
        shown = icon["display"] != "none" and icon["width"] > 0
        if row["state"] == "congregational" and not shown:
            failures.append(f"{row['width']}: icon hidden in congregational state")
        if row["state"] == "plain" and shown:
            failures.append(f"{row['width']}: icon shown in plain state")
        if row["overflow"]:
            failures.append(f"{row['width']}: cue overflows")
        if not row["next_visible"]:
            failures.append(f"{row['width']}: next entry hidden")
        if shown and abs(icon["width"] - 34) > 0.6:
            failures.append(f"{row['width']}: icon box {icon['width']} != 34")
        if shown and abs(icon["height"] - 24) > 0.6:
            failures.append(f"{row['width']}: icon box {icon['height']} != 24")
        if shown and (abs(row["glyph"]["width"] - 34) > 0.6 or abs(row["glyph"]["height"] - 24) > 0.6):
            failures.append(f"{row['width']}: glyph "
                            f"{row['glyph']['width']}x{row['glyph']['height']} != 34x24")
        if shown and icon["color"] != "rgb(232, 228, 220)":
            failures.append(f"{row['width']}: mark colour {icon['color']} != "
                            f"bright --on rgb(232, 228, 220)")
        if row["keys"]["display"] == "none" or row["keys"]["width"] <= 0:
            failures.append(f"{row['width']}: keyboard button hidden")
        if shown:
            gap = row["keys"]["x"] - (icon["x"] + icon["width"])
            if not (4 <= gap <= 12):
                failures.append(f"{row['width']}: mark not left of keyboard button "
                                f"(gap {gap:.1f}px)")
            if abs(row["keys"]["y"] - icon["y"]) > 1 or abs(
                    (row["keys"]["y"] + row["keys"]["height"]) -
                    (icon["y"] + icon["height"])) > 1:
                failures.append(f"{row['width']}: mark not aligned with keyboard button")

    print("\nFAILURES:", failures or "none")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())