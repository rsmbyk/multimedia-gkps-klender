#!/usr/bin/env python3
"""Probe the spec 319 static preview: every Escape state, by real key press.

Run from the preview folder with the repo venv:
    ../../../../.venv/bin/python probe.py
or with any interpreter that has playwright + a Chromium browser.
"""
import pathlib
import sys

from playwright.sync_api import sync_playwright

URL = pathlib.Path(__file__).resolve().with_name("index.html").as_uri()


def state(page):
    return page.evaluate(
        """() => {
          const el = document.activeElement;
          return {
            section: document.documentElement.dataset.section,
            nav: document.documentElement.dataset.nav,
            ch: document.documentElement.dataset.ch,
            focus: el && el.dataset && el.dataset.panel
              ? 'rail:' + el.dataset.panel
              : (el ? (el.id || el.className || el.tagName) : 'none')
          };
        }"""
    )


def press(page):
    page.keyboard.press("Escape")


def check(page, label, setup, expected):
    page.click(f'[data-setup="{setup}"]')
    page.wait_for_timeout(50)
    before = state(page)
    press(page)
    after = state(page)
    ok = all(after.get(key) == value for key, value in expected.items())
    print(f"{'PASS' if ok else 'FAIL'}  {label}")
    print(f"      before: {before}")
    print(f"       after: {after}")
    if not ok:
        print(f"      want:   {expected}")
    return ok


def main():
    failures = 0
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page()
        page.goto(URL)
        page.wait_for_timeout(100)

        failures += 0 if check(
            page, "Alkitab open + book row -> mini",
            "alkitab-open",
            {"nav": "mini", "ch": "open", "focus": "rail:alkitab"},
        ) else 1

        failures += 0 if check(
            page, "Alkitab mini + mini row -> closed",
            "mini",
            {"nav": "closed", "ch": "open", "focus": "rail:alkitab"},
        ) else 1

        failures += 0 if check(
            page, "Contents row -> only contents closes",
            "contents",
            {"nav": "open", "ch": "closed", "focus": "rail:alkitab"},
        ) else 1

        failures += 0 if check(
            page, "Stage focus -> nothing closes",
            "stage",
            {"nav": "open", "ch": "open", "focus": "read"},
        ) else 1

        failures += 0 if check(
            page, "Kidung + book row -> Kidung closes",
            "kidung",
            {"nav": "closed", "ch": "open", "focus": "rail:kidung"},
        ) else 1

        failures += 0 if check(
            page, "Tata Ibadah + book row -> Tata Ibadah closes",
            "tatib",
            {"nav": "closed", "ch": "open", "focus": "rail:tatib"},
        ) else 1

        failures += 0 if check(
            page, "Narrow drawer stack -> whole stack closes",
            "narrow",
            {"nav": "closed", "ch": "closed", "focus": "rail:alkitab"},
        ) else 1

        # Filter with text: cleared, nothing minimized or closed.
        page.click('[data-setup="filter-text"]')
        page.wait_for_timeout(50)
        before = state(page)
        press(page)
        after = state(page)
        ok = after["nav"] == "open" and after["ch"] == "open" and page.input_value("#bookFilter") == ""
        print(f"{'PASS' if ok else 'FAIL'}  Filter with text -> cleared, nothing closes")
        print(f"      before: {before}")
        print(f"       after: {after}")
        failures += 0 if ok else 1

        # Empty filter: minimizes.
        failures += 0 if check(
            page, "Empty filter -> minimizes",
            "filter-empty",
            {"nav": "mini", "ch": "open", "focus": "rail:alkitab"},
        ) else 1

        # Dialog owns Escape; the sidebars stay open.
        page.click('[data-setup="dialog"]')
        page.wait_for_timeout(100)
        dialog_open = page.evaluate("() => !!document.querySelector('dialog[open]')")
        press(page)
        page.wait_for_timeout(100)
        dialog_closed = page.evaluate("() => !document.querySelector('dialog[open]')")
        after = state(page)
        ok = dialog_open and dialog_closed and after["nav"] == "open" and after["ch"] == "open"
        print(f"{'PASS' if ok else 'FAIL'}  Dialog open -> dialog closes, sidebars stay open")
        print(f"      after: {after}")
        failures += 0 if ok else 1

        browser.close()

    print()
    if failures:
        print(f"{failures} check(s) failed")
        sys.exit(1)
    print("all checks passed")


if __name__ == "__main__":
    main()