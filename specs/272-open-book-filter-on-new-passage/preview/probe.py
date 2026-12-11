#!/usr/bin/env python3
"""Spec 272 probe: a new passage opens with the book filter open; edit does not."""
import json
import sys

from playwright.sync_api import sync_playwright

URL = 'http://127.0.0.1:8793/tatib/151/'
EDIT_PK = 46


def state(page):
    return page.evaluate("""() => {
      const menu = document.querySelector('#entry-book-menu');
      const input = document.querySelector('#entry-book-search');
      const visible = menu && !menu.hidden && menu.matches(':popover-open');
      return {
        dialogOpen: !!document.querySelector('dialog[open]'),
        menuVisible: !!visible,
        inputFocused: document.activeElement === input,
        inputValue: input ? input.value : null,
        optionCount: menu ? menu.querySelectorAll('[data-book]').length : 0,
        bookValue: document.querySelector('[name=book_translation]').value,
        chapterValue: document.querySelector('[name=chapter]').value,
        verseStartValue: document.querySelector('[name=verse_start]').value,
        activeElement: document.activeElement ? (document.activeElement.id || document.activeElement.tagName) : null,
      };
    }""")


def open_add(page):
    item = page.locator('.tatib__item').first
    item.hover()
    page.locator('[data-entry-open="scripture"]').first.click()
    page.wait_for_selector('dialog[open]')
    page.wait_for_selector('#entry-book-search')


def main():
    results = {}
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={'width': 1440, 'height': 900})
        page.goto(URL)
        page.wait_for_load_state('networkidle')

        open_add(page)
        page.wait_for_function(
            "!document.querySelector('#entry-book-menu').hidden")
        results['new'] = state(page)

        page.keyboard.press('Escape')
        page.wait_for_timeout(150)
        results['new_after_escape'] = state(page)
        page.locator('[data-editor-close]').click()
        page.wait_for_timeout(200)

        # choose a book from the open list, then cancel without saving
        open_add(page)
        page.wait_for_function(
            "!document.querySelector('#entry-book-menu').hidden")
        page.locator('#entry-book-menu [data-book]').first.click()
        page.wait_for_timeout(400)
        results['chosen'] = state(page)
        page.locator('[data-editor-close]').click()
        page.wait_for_timeout(200)
        if page.locator('#editorLeaveDialog[open]').count():
            page.locator('#editorLeaveDialog [data-leave-accept]').click()
            page.wait_for_timeout(200)

        # edit an existing passage: menu must stay closed
        edit = page.locator(f'[data-entry-edit="{EDIT_PK}"]')
        edit.hover()
        edit.click()
        page.wait_for_selector('dialog[open]')
        page.wait_for_timeout(400)
        results['edit'] = state(page)

        browser.close()
    print(json.dumps(results, indent=2))


if __name__ == '__main__':
    main()
    sys.exit(0)