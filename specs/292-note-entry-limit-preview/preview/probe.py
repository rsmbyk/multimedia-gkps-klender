"""Live probe for spec 292: note modal cap, no preview control, stage note untruncated.

Run from the 292 worktree against the dev server on 127.0.0.1:8771.
Prints one JSON object; exits non-zero if an expectation fails.
"""
import json
import sys

from playwright.sync_api import sync_playwright

URL = "http://127.0.0.1:8771/tatib/1/"
SHOT_DIR = "/home/rsmbyk/.hermes/cache/scratch/gkps292-shots"

LONG_NOTE_TEXT = ('Paragraph one.\n\nParagraph two.\n\nParagraph three.\n\n'
                  'Paragraph four is the unique tail.')
LONG_SINGLE_TEXT = ('Display KJ 255 after the prayer ends, wait for the amen '
                   'before pressing anything, then check the screen and return '
                   'to the operator cue with a long single-paragraph value')
LONG_TEXT = ('Text paragraph one.\n\nText paragraph two.\n\n'
             'Text paragraph three.\n\nText paragraph four is the text tail.')


def click_js(page, locator) -> None:
    """Click a control without the pointer intercept: the same handler, no real click."""
    locator.evaluate("(el) => el.click()")
    page.wait_for_timeout(150)


def main() -> int:
    import os

    os.makedirs(SHOT_DIR, exist_ok=True)
    result = {}
    failures = []

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        page.goto(URL, wait_until="networkidle")

        stage = page.locator('[data-entry-pk="6"]')
        stage_text = stage.inner_text()
        result["stage_note"] = {
            "pk": 6,
            "text_length": len(stage_text),
            "full_text": "Paragraph four is the unique tail" in stage_text,
            "preview_button": bool(stage.locator("[data-preview-open]").count()),
            "edit_button": bool(stage.locator("[data-entry-edit]").count()),
            "delete_button": bool(stage.locator("[data-entry-delete]").count()),
        }
        if not result["stage_note"]["full_text"]:
            failures.append("stage note does not carry the full long text")
        if result["stage_note"]["preview_button"]:
            failures.append("stage note carries a preview button")

        # A text entry keeps its clamp and its Preview control.
        text = page.locator('[data-entry-pk="4"]')
        result["text_entry"] = {
            "pk": 4,
            "preview_button": bool(text.locator("[data-preview-open]").count()),
            "still_clamped": "Text paragraph four is the text tail"
            not in text.inner_text(),
        }
        if not result["text_entry"]["preview_button"]:
            failures.append("text entry lost its preview button")
        if not result["text_entry"]["still_clamped"]:
            failures.append("text entry lost its clamp")

        # New-note modal.
        click_js(page, page.locator('.entry__add-btn[data-entry-open="note"]').first)
        page.wait_for_selector('#editorContent form[data-entry-form="note"]')
        page.wait_for_timeout(300)
        new_form = page.locator('#editorContent form[data-entry-form="note"]')
        result["new_note_modal"] = {
            "maxlength": new_form.locator('input[name="text"]').get_attribute("maxlength"),
            "preview_controls": new_form.locator("[data-entry-preview]").count(),
            "action_buttons": new_form.locator(".editor__actions button").evaluate_all(
                "els => els.map(el => ({text: el.innerText.trim(), disabled: el.disabled}))"
            ),
            "save_disabled": new_form.locator(".editor__save").is_disabled(),
        }
        if result["new_note_modal"]["maxlength"] != "64":
            failures.append("new note input maxlength is not 64")
        if result["new_note_modal"]["preview_controls"] != 0:
            failures.append("new note modal still has a preview control")

        # The browser cap: typing 65 characters must leave 64 in the box.
        new_form.locator('input[name="text"]').focus()
        page.keyboard.type("x" * 65)
        result["new_note_modal"]["typed_value_length"] = len(
            new_form.locator('input[name="text"]').input_value()
        )
        if result["new_note_modal"]["typed_value_length"] != 64:
            failures.append("browser input did not cap at 64")

        # Close the new-note modal (the dirty form asks first), then reopen the
        # existing long note for edit.
        page.locator("#editorModal button[data-editor-close]").click()
        page.wait_for_selector("#editorLeaveDialog[open]")
        page.locator("#editorLeaveDialog button[data-leave-accept]").click()
        page.wait_for_selector("#editorModal:not([open])", state="attached", timeout=5000)
        page.wait_for_timeout(200)
        page.locator('[data-entry-pk="5"]').hover()
        page.wait_for_timeout(200)
        page.locator('[data-entry-pk="5"]').screenshot(path=f"{SHOT_DIR}/note-row.png")
        page.locator('[data-entry-pk="5"] [data-entry-edit]').first.evaluate("(el) => el.click()")
        page.wait_for_timeout(150)
        page.wait_for_selector('#editorContent form[data-entry-form="note"]')
        page.wait_for_timeout(300)
        edit_form = page.locator('#editorContent form[data-entry-form="note"]')
        result["edit_note_modal"] = {
            "maxlength": edit_form.locator('input[name="text"]').get_attribute("maxlength"),
            "preview_controls": edit_form.locator("[data-entry-preview]").count(),
            "typed_value_length": len(edit_form.locator('input[name="text"]').input_value()),
            "value_matches": edit_form.locator('input[name="text"]').input_value()
            == LONG_SINGLE_TEXT,
        }
        if result["edit_note_modal"]["maxlength"] != "64":
            failures.append("edit note input maxlength is not 64")
        if result["edit_note_modal"]["preview_controls"] != 0:
            failures.append("edit note modal still has a preview control")
        if not result["edit_note_modal"]["value_matches"]:
            failures.append("edit note modal did not load the full stored text")

        page.locator("#editorModal button[data-editor-close]").click()
        page.wait_for_timeout(200)
        page.locator('[data-entry-pk="5"]').hover()
        page.wait_for_timeout(200)
        page.locator('[data-entry-pk="5"]').screenshot(path=f"{SHOT_DIR}/note-row.png")

        browser.close()

    result["failures"] = failures
    print(json.dumps(result, indent=2))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())