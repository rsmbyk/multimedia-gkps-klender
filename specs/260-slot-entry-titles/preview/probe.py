"""Measure the Title field on each entry-modal path, on base and slice (spec 260).

Usage:
  export DATABASE_URL=$(python preview/db_url.py)
  python preview/seed.py                     # template 324, once
  python preview/probe.py                    # both servers must be up

Emits one compact JSON object per line. The servers are plain runserver processes
serving the two real worktrees; nothing is injected into either page.
"""
import json

from playwright.sync_api import sync_playwright

TEMPLATE = 324
BASE = 'http://127.0.0.1:8781'
SLICE = 'http://127.0.0.1:8780'

VALIDATE = """async (args) => {
  const csrf = (document.cookie.split('; ').find(x => x.startsWith('csrftoken=')) || '').split('=')[1] || '';
  const fd = new FormData();
  fd.append('entry', String(args.slot)); fd.append('kind', '4');
  fd.append('title', 'HACKED'); fd.append('media', ''); fd.append('media_filename', '');
  const res = await fetch('/editor/entry/validate/?entry=' + args.slot, {
    method: 'POST', headers: {'X-CSRFToken': csrf}, body: fd, credentials: 'same-origin'});
  const doc = new DOMParser().parseFromString(await res.text(), 'text/html');
  const i = doc.querySelector('#id_title');
  return {status: res.status, value: i ? i.value : null, readOnly: i ? i.readOnly : null};
}"""

OTHER_FORMS = """async (args) => {
  const urls = {
    addText: '/editor/entry/new/?kind=text&tatib=' + args.tatib,
    addMedia: '/editor/entry/new/?kind=media&tatib=' + args.tatib,
    addOption: '/editor/entry/new/?kind=text&tatib=' + args.tatib + '&parent=' + args.choice
  };
  const out = {};
  for (const [name, url] of Object.entries(urls)) {
    const res = await fetch(url, {credentials: 'same-origin'});
    const doc = new DOMParser().parseFromString(await res.text(), 'text/html');
    const i = doc.querySelector('#id_title');
    out[name] = {status: res.status, value: i ? i.value : null, readOnly: i ? i.readOnly : null};
  }
  return out;
}"""


def measure(page, label, origin):
    page.goto(f'{origin}/tatib/{TEMPLATE}/')
    page.get_by_role('button', name='Use template').click()
    page.wait_for_selector('#generateModal[open]')
    rows = page.locator('.g-row--slot')
    result = {'side': label, 'origin': origin}
    for index, kind in enumerate(('text', 'media')):
        row = rows.nth(index)
        result[f'{kind}Slot'] = row.get_attribute('data-slot-row')
        row.locator('[data-slot-action]').click()
        page.wait_for_selector('#editorContent #id_title')
        field = page.locator('#editorContent #id_title')
        before = field.input_value()
        read_only = field.evaluate('(e) => e.readOnly')
        disabled = field.evaluate('(e) => e.disabled')
        field.focus()
        page.keyboard.insert_text('TYPED')
        result[kind] = {'value': before, 'readOnly': read_only, 'disabled': disabled,
                        'afterTyping': field.input_value()}
        page.locator('#editorContent [data-editor-close]').click()
        page.wait_for_timeout(200)
    result['validation'] = page.evaluate(VALIDATE, {'slot': result['mediaSlot']})
    result['otherForms'] = page.evaluate(OTHER_FORMS, {
        'tatib': TEMPLATE, 'choice': rows.nth(2).get_attribute('data-slot-row')})
    return result


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for label, origin in (('base', BASE), ('slice', SLICE)):
            page = browser.new_page(viewport={'width': 1440, 'height': 900},
                                    device_scale_factor=1)
            print(json.dumps(measure(page, label, origin), ensure_ascii=False,
                             separators=(',', ':')))
            page.close()
        browser.close()


if __name__ == '__main__':
    main()
