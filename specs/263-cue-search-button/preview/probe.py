#!/usr/bin/env python3
"""Measure the projector corner cue on base and slice from the live routes.

Usage: python specs/263-cue-search-button/preview/probe.py
Writes one compact JSON object per line; no credentials or secrets are read.
"""
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8788/projector?service=312"
SLICE = "http://127.0.0.1:8787/projector?service=312"
SHOTS = Path(__file__).parent / "shots"


def box(page, selector):
    el = page.locator(selector)
    if el.count() == 0:
        return None
    r = el.first.bounding_box()
    if not r:
        return None
    return {k: round(v, 1) for k, v in r.items()}


def inspect(page, label):
    cue = page.locator("#corner-cue")
    cue.wait_for(state="attached")
    page.wait_for_timeout(500)
    data = {
        "side": label,
        "url": page.url,
        "cue": box(page, "#corner-cue"),
        "service": box(page, "#cue-service"),
        "find": box(page, "#cue-find"),
        "separator": box(page, ".cue-separator"),
        "prefix": box(page, "#cue-prefix"),
        "next": box(page, "#cue-next"),
        "keys": box(page, ".keys"),
    }
    if data["find"]:
        data["find_style"] = page.eval_on_selector(
            "#cue-find",
            "el => { const s = getComputedStyle(el); return {color: s.color, background: s.backgroundColor, radius: s.borderRadius, cursor: s.cursor}; }",
        )
        data["icon"] = page.eval_on_selector(
            "#cue-find svg",
            "el => { const s = getComputedStyle(el); return {width: s.width, height: s.height, stroke: s.stroke}; }",
        )
        data["aria"] = page.locator("#cue-find").get_attribute("aria-expanded")
        page.locator("#cue-find").hover()
        page.wait_for_timeout(160)
        data["hover_style"] = page.eval_on_selector(
            "#cue-find", "el => { const s = getComputedStyle(el); return {color: s.color, background: s.backgroundColor}; }"
        )
        page.mouse.move(500, 500)
        page.wait_for_timeout(160)
        spot = data["find"]
        page.mouse.move(spot["x"] + 12, spot["y"] + 12)
        page.mouse.down()
        page.wait_for_timeout(160)
        data["active_style"] = page.eval_on_selector(
            "#cue-find", "el => { const s = getComputedStyle(el); return {color: s.color, background: s.backgroundColor}; }"
        )
        page.mouse.up()
        page.wait_for_timeout(250)
        data["open_style"] = page.eval_on_selector(
            "#cue-find", "el => { const s = getComputedStyle(el); return {color: s.color, background: s.backgroundColor}; }"
        )
        data["open_aria"] = page.locator("#cue-find").get_attribute("aria-expanded")
        page.keyboard.press("Escape")
        page.wait_for_timeout(250)
    return data


def run(page, url, label):
    page.goto(url, wait_until="domcontentloaded")
    page.wait_for_function(
        "() => document.querySelectorAll('.screen').length > 0 && "
        "document.getElementById('cue-prefix').textContent.trim().length > 0",
        timeout=15000,
    )
    print(json.dumps(inspect(page, label), separators=(",", ":")))
    if label == "base":
        return
    find = page.locator("#cue-find")
    find.click()
    page.wait_for_timeout(250)
    print(json.dumps({
        "side": label, "step": "clicked",
        "find_open": page.evaluate("() => document.body.classList.contains('find-open')"),
        "panel_visible": page.locator("#projectorFind").is_visible(),
        "input_focused": page.evaluate("() => document.activeElement && document.activeElement.id"),
        "aria": find.get_attribute("aria-expanded"),
    }, separators=(",", ":")))
    SHOTS.mkdir(exist_ok=True)
    page.screenshot(path=str(SHOTS / "slice-find-open.png"))
    page.keyboard.press("Escape")
    page.wait_for_timeout(250)
    print(json.dumps({
        "side": label, "step": "escaped",
        "find_open": page.evaluate("() => document.body.classList.contains('find-open')"),
        "aria": find.get_attribute("aria-expanded"),
        "focus": page.evaluate("() => document.activeElement && document.activeElement.id"),
    }, separators=(",", ":")))
    page.keyboard.press("g")
    page.wait_for_timeout(250)
    print(json.dumps({
        "side": label, "step": "g-key",
        "find_open": page.evaluate("() => document.body.classList.contains('find-open')"),
        "aria": find.get_attribute("aria-expanded"),
    }, separators=(",", ":")))
    # The panel's dismiss overlay is above the cue (z-index 7 vs 5), so a click at
    # the button's own coordinates while open closes through the overlay.
    spot = box(page, "#cue-find")
    page.mouse.click(spot["x"] + spot["width"] / 2, spot["y"] + spot["height"] / 2)
    page.wait_for_timeout(250)
    print(json.dumps({
        "side": label, "step": "overlay-click-over-button",
        "find_open": page.evaluate("() => document.body.classList.contains('find-open')"),
        "aria": find.get_attribute("aria-expanded"),
        "focus": page.evaluate("() => document.activeElement && document.activeElement.id"),
    }, separators=(",", ":")))
    # Empty service: R2 requires the cue to keep its Go To control.
    page.goto("http://127.0.0.1:8787/projector?service=323", wait_until="domcontentloaded")
    page.wait_for_timeout(400)
    print(json.dumps({
        "side": label, "step": "empty-service",
        "find_visible": page.locator("#cue-find").is_visible(),
        "find_box": box(page, "#cue-find"),
    }, separators=(",", ":")))


with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True)
    for url, label in ((BASE, "base"), (SLICE, "slice")):
        context = browser.new_context(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
        page = context.new_page()
        run(page, url, label)
        if label == "slice":
            page.screenshot(path=str(SHOTS / "slice-cue.png"))
        context.close()
    browser.close()
