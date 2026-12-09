from pathlib import Path
import json
import re

HERE = Path(__file__).resolve().parent
ASSETS = HERE / 'assets'
# The Now column is the live checkout (the base this P4 work lands on); the After
# column is the P4 proposal in PROPOSED below.
BASE = Path('/home/rsmbyk/Projects/multimedia-gkps-klender')
CSS = '\n'.join(
    (BASE / 'static/styles/design' / name).read_text()
    for name in ('tokens.css', 'components.css', 'generate.css')
)
F = json.loads((ASSETS / 'modal_fragments.json').read_text())
C = json.loads((ASSETS / 'modal_captures.json').read_text())


def clean(value):
    value = re.sub(r'\sid="[^"]*"', '', value or '')
    value = re.sub(r'\s(?:for|aria-labelledby|aria-describedby|aria-controls|data-preview-for)="[^"]*"', '', value)
    value = re.sub(r'<script\b[^>]*>.*?</script>', '', value, flags=re.S)
    value = re.sub(r'<img\b[^>]*>', '', value)
    return value.strip()


def sheet(value):
    value = clean(value)
    value = re.sub(r'<dialog\b', '<div data-dialog', value)
    value = re.sub(r'</dialog>', '</div>', value)
    value = re.sub(r'\sopen(?:\s|=|>)', ' ', value)
    return value


def scaled(kind, html, factor):
    key = kind.replace('-', '_')
    return (
        f'<div class="scaled scaled-{key}" style="--scale:{factor}">'
        f'<div class="scaled-inner">{html}</div></div>'
    )


def actions(html, modifier='', kind=''):
    return f'<div class="action-strip {kind} {modifier}">{clean(html)}</div>'


def pair(now, proposed, note):
    return (
        '<div class="pair">'
        f'<div class="side now stage"><span class="side-tag">Now</span>{now}</div>'
        f'<div class="side after stage"><span class="side-tag">Proposed</span>{proposed}</div>'
        f'</div><p class="nums">{note}</p>'
    )


def card(title, body, wide=False, sub=''):
    cls = 'card wide' if wide else 'card'
    return (
        f'<article class="{cls}"><h3>{title}</h3>'
        + (f'<p class="sub">{sub}</p>' if sub else '')
        + body + '</article>'
    )


compact = C['editorModal_open']
generate = C['generateModal']
preview = C['previewModal_open']
settings = C['mediaSettingsDialog']
error = C['mediaErrorDialog']

frame_cards = [
    card('Compact editor', pair(
        scaled('compact', sheet(compact), .72),
        '<div class="after-inner">' + scaled('compact', sheet(compact), .72) + '</div>',
        '480px · radius 14→14 · hairline inset shadow already matches · no header/footer rules (form modal) · action order Save→Cancel becomes Cancel→Save.'
    ), sub='Top-level sheet, 480px source width; shown at 72% to fit the comparison.'),
    card('Preview', pair(
        scaled('preview', sheet(preview), .6),
        '<div class="after-inner">' + scaled('preview', sheet(preview), .6) + '</div>',
        '704×439 · top-level sheet: 14px radius, 1px inset hairline + --shadow-dialog, 1px header/footer rules.'
    ), sub='Top-level sheet, 704×439 source; shown at 60% to fit the comparison.'),
    card('Large / Generate', pair(
        scaled('large', sheet(generate), .5),
        '<div class="after-inner">' + scaled('large', sheet(generate), .5) + '</div>',
        '840px · radius 14→14 · 1px header and footer rules already match · action order already Back/Cancel → Next/Create.'
    ), wide=True, sub='Top-level sheet, 840px source width; shown at 50%.'),
    card('Media settings', pair(
        scaled('media', sheet(settings), .7),
        '<div class="after-inner">' + scaled('media', sheet(settings), .7) + '</div>',
        '490px · radius 12→14 · 1px border → 1px inset hairline + --shadow-dialog · no title or action-row rule (form, not a sheet).'
    )),
    card('Media error', pair(
        scaled('error', sheet(error), .82),
        '<div class="after-inner">' + scaled('error', sheet(error), .82) + '</div>',
        '410px · radius 12→14 · border → inset hairline · single OK stays right as the only action.'
    )),
]

editor_delete_actions = (
    '<div class="editor__actions">'
    '<button class="editor__danger editor__danger--confirm" type="submit">Delete service</button>'
    '<button class="editor__cancel" type="button">Cancel</button>'
    '</div>'
)

action_cards = [
    card('Editor form', pair(
        actions(F['editor_actions'], kind='editor__actions'),
        '<div class="after-inner">' + actions(F['editor_actions'], kind='editor__actions') + '</div>',
        'Now Save · Cancel → Proposed Cancel · Save; hooks stay data-editor-close and submit.'
    )),
    card('Delete confirmation', pair(
        actions(editor_delete_actions, kind='editor__actions'),
        '<div class="after-inner">' + actions(editor_delete_actions, kind='editor__actions') + '</div>',
        'Now Delete service · Cancel → Proposed Cancel · Delete service; danger stays right.'
    )),
    card('Generate footer', pair(
        actions(F['generate_actions'], kind='generate__actions'),
        '<div class="after-inner">' + actions(F['generate_actions'], kind='generate__actions') + '</div>',
        'Back / Cancel left, Next / Create right — already correct; only hidden states are shown here.'
    )),
    card('Media actions', pair(
        actions(F['media_settings_actions'], kind='media-library__dialog-actions'),
        '<div class="after-inner">' + actions(F['media_settings_actions'], kind='media-library__dialog-actions') + '</div>',
        'Cancel left, Save setting right — already correct; no hook change.'
    )),
    card('Stacked confirmations', pair(
        actions(F['preview_card']),
        '<div class="after-inner">' + actions(F['preview_card']) + '</div>',
        'Keep custom left, Switch &amp; remove right; same for Cancel/Copy and Stay/Leave.'
    )),
]

rule_cards = [
    card('Media title / actions', pair(
        '<div class="media-strip"><h2>' + clean(F['media_settings_title']) + '</h2>'
        '<p>' + clean(F['media_settings_body'])[:110] + '…</p>' + actions(F['media_settings_actions'], kind='media-library__dialog-actions') + '</div>',
        '<div class="after-inner"><div class="media-strip"><h2>' + clean(F['media_settings_title']) + '</h2>'
        '<p>' + clean(F['media_settings_body'])[:110] + '…</p>' + actions(F['media_settings_actions'], kind='media-library__dialog-actions') + '</div></div>',
        'No title or action-row rule — the settings dialog is a form; 22px inset stays.'
    )),
]

def nested_layer(confirm):
    return ('<div class="nested-stack">'
            '<div class="nested-host">Edit template · form and actions stay underneath</div>'
            '<div class="nested-scrim"></div>'
            f'<div class="nested-card">{confirm}</div></div>')

nested_now = nested_layer(clean(F['copy_card']))
nested_after = '<div class="after-inner">' + nested_layer(clean(F['copy_card'])) + '</div>'

def stack_column(count):
    parts = ['<div class="stack-base"></div>']
    if count >= 1:
        parts.append('<div class="stack-sheet a">Editor</div>')
    if count >= 2:
        parts += ['<div class="stack-layer"></div>', '<div class="stack-sheet b">Media error</div>']
    if count >= 3:
        parts += ['<div class="stack-layer"></div>', '<div class="stack-sheet c">Confirm</div>']
    return (f'<div class="stack-col"><div class="stack-page">' + ''.join(parts) + '</div>'
            f'<div class="stack-label">{count} modal{"" if count == 1 else "s"}</div></div>')

stack_demo = '<div class="stack-demo">' + stack_column(1) + stack_column(2) + stack_column(3) + '</div>'

audit_table = (
    '<table class="audit"><thead><tr><th>Sheet</th><th>Now border</th><th>Now radius</th>'
    '<th>Now ring / shadow</th><th>Proposed border</th><th>Proposed radius</th>'
    '<th>Proposed ring / shadow</th></tr></thead><tbody>'
    '<tr><td>Editor 480</td><td>0px</td><td>14px</td><td>1px inset ring + drop shadow</td>'
    '<td>0px</td><td>14px</td><td>1px inset ring + drop shadow</td></tr>'
    '<tr><td>Preview 704×439</td><td>0px</td><td>14px</td><td>1px inset ring + drop shadow</td>'
    '<td>0px</td><td>14px</td><td>1px inset ring + drop shadow</td></tr>'
    '<tr><td>Large / Generate 840</td><td>0px</td><td>14px</td><td>1px inset ring + drop shadow</td>'
    '<td>0px</td><td>14px</td><td>1px inset ring + drop shadow</td></tr>'
    '<tr><td>Media settings 490</td><td>1px solid</td><td>12px</td><td>drop shadow only (no ring)</td>'
    '<td>0px</td><td>14px</td><td>1px inset ring + drop shadow</td></tr>'
    '<tr><td>Media error 410</td><td>1px solid</td><td>12px</td><td>drop shadow only (no ring)</td>'
    '<td>0px</td><td>14px</td><td>1px inset ring + drop shadow</td></tr>'
    '<tr><td>Nested confirm card</td><td>content block, 0px</td><td>12px tier</td>'
    '<td>drop shadow; layer scrim separate</td><td>0px</td><td>12px</td>'
    '<td>1px inset ring + drop shadow</td></tr>'
    '</tbody></table>'
)

dismissal_demo = '''
<div class="dd-demo" id="dismissDemo">
  <div class="dd-header"><span>Dismissal, Enter and forms</span><div class="dd-header-actions"><button type="button" id="ddPrefill">Prefill</button><button type="button" id="ddReset">Reset</button></div></div>
  <div class="dd-layer dd-parent-layer">
    <div class="dd-scrim"></div>
    <div class="dd-sheet dd-parent" role="dialog" aria-modal="true">
      <div class="dd-head"><b>Parent</b><button type="button" data-close>Close</button></div>
      <label for="ddName">Name</label>
      <input id="ddName" type="text" value="">
      <div class="dd-row">
        <button type="button" id="ddChoose">Choose: <span id="ddChoice">None</span></button>
        <button type="button" id="ddSave" class="dd-primary" disabled>Save</button>
        <div class="dd-dropdown" id="ddDropdown" hidden>
          <button type="button" data-dd-option="One">One</button>
          <button type="button" data-dd-option="Two">Two</button>
          <button type="button" data-dd-option="Three">Three</button>
        </div>
      </div>
      <div class="dd-row">
        <button type="button" id="ddNested">Open nested</button>
        <button type="button" id="ddConfirm">Confirm</button>
      </div>
      <p class="dd-hint">Empty/unchanged: Save disabled. Type: enabled. Dirty Close/Escape/scrim: Leave/Stay. Choose closed + Enter → Save; Choose open + Enter → select.</p>
    </div>
  </div>
  <div class="dd-layer dd-child-layer" hidden>
    <div class="dd-scrim"></div>
    <div class="dd-sheet dd-child" role="dialog" aria-modal="true">
      <div class="dd-head"><b>Nested</b><button type="button" data-close>Close</button></div>
      <p>This modal sits above the parent; the parent and page are darker.</p>
      <label for="ddReason">Reason</label>
      <input id="ddReason" type="text" placeholder="Why?">
      <div class="dd-row">
        <button type="button" data-close>Cancel</button>
        <button type="button" id="ddChildOk" class="dd-primary" disabled>OK</button>
      </div>
    </div>
  </div>
  <div class="dd-layer dd-confirm-layer" hidden>
    <div class="dd-scrim"></div>
    <div class="dd-sheet dd-confirm" role="alertdialog" aria-modal="true">
      <div class="dd-head"><b>Confirm</b></div>
      <p>Delete this service? This is the destructive confirmation.</p>
      <div class="dd-row">
        <button type="button" data-close>Cancel</button>
        <button type="button" id="ddConfirmAccept" class="dd-danger">Delete service</button>
      </div>
    </div>
  </div>
  <div class="dd-layer dd-leave-layer" hidden>
    <div class="dd-scrim"></div>
    <div class="dd-sheet dd-leave" role="alertdialog" aria-modal="true">
      <div class="dd-head"><b>Leave form?</b><button type="button" data-close>Close</button></div>
      <p>You have unsaved changes. Leave without saving? This discards the edits.</p>
      <div class="dd-row">
        <button type="button" id="ddLeaveStay">Stay</button>
        <button type="button" id="ddLeaveAccept" class="dd-danger">Leave</button>
      </div>
    </div>
  </div>
  <div class="dd-log" id="ddLog" aria-live="polite">Parent open; empty form, no edits; Save disabled.</div>
</div>
'''

DEMO_JS = r'''
(function () {
  var demo = document.getElementById('dismissDemo');
  if (!demo) return;
  var parentLayer = demo.querySelector('.dd-parent-layer');
  var childLayer = demo.querySelector('.dd-child-layer');
  var confirmLayer = demo.querySelector('.dd-confirm-layer');
  var leaveLayer = demo.querySelector('.dd-leave-layer');
  var dropdown = document.getElementById('ddDropdown');
  var choose = document.getElementById('ddChoose');
  var choice = document.getElementById('ddChoice');
  var nameInput = document.getElementById('ddName');
  var reasonInput = document.getElementById('ddReason');
  var saveButton = document.getElementById('ddSave');
  var childOk = document.getElementById('ddChildOk');
  var log = document.getElementById('ddLog');
  var options = [].slice.call(dropdown.querySelectorAll('[data-dd-option]'));
  var openLayer = 'parent';
  var leaveFrom = null;
  var parentDirty = false;
  var childDirty = false;
  var dropdownOpen = false;
  var dropdownIndex = 0;
  function setLog(message) { log.textContent = message; }
  function closeDropdown() {
    dropdownOpen = false;
    dropdown.hidden = true;
  }
  function updateSave() { saveButton.disabled = !parentDirty; }
  function updateChildOk() { childOk.disabled = !childDirty; }
  function closeLeave() {
    leaveLayer.hidden = true;
    openLayer = leaveFrom || 'parent';
    setLog('Stayed; the form is still open.');
  }
  function acceptLeave() {
    if (leaveFrom === 'parent') {
      parentLayer.hidden = true;
      parentDirty = false;
      updateSave();
    } else if (leaveFrom === 'child') {
      childLayer.hidden = true;
      childDirty = false;
      updateChildOk();
    }
    leaveLayer.hidden = true;
    openLayer = leaveFrom === 'child' ? 'parent' : null;
    setLog(leaveFrom === 'child'
      ? 'Left the nested form; changes discarded; parent remains.'
      : 'Left the form; changes discarded.');
  }
  function closeTop() {
    if (openLayer === 'leave') { closeLeave(); return; }
    if (openLayer === 'confirm') {
      confirmLayer.hidden = true;
      openLayer = childLayer.hidden ? 'parent' : 'child';
      setLog('Confirm closed; the layers beneath remain.');
      return;
    }
    if (openLayer === 'child') {
      childLayer.hidden = true;
      openLayer = 'parent';
      setLog('Nested closed; the parent remains.');
      return;
    }
    if (openLayer === 'parent') {
      parentLayer.hidden = true;
      closeDropdown();
      openLayer = null;
      setLog('Parent closed; page clear.');
    }
  }
  function requestClose() {
    if (openLayer === 'leave') { closeLeave(); return; }
    if ((openLayer === 'parent' && parentDirty) || (openLayer === 'child' && childDirty)) {
      leaveFrom = openLayer;
      leaveLayer.hidden = false;
      openLayer = 'leave';
      setLog('Unsaved changes — confirm leaving the form.');
      return;
    }
    if (openLayer) closeTop();
  }
  demo.querySelectorAll('[data-close]').forEach(function (button) {
    button.addEventListener('click', function () { if (openLayer) requestClose(); });
  });
  demo.querySelectorAll('.dd-scrim').forEach(function (scrim) {
    scrim.addEventListener('click', function () {
      if (dropdownOpen) {
        closeDropdown();
        setLog('Scrim click closed the dropdown; the parent remains.');
        return;
      }
      if (openLayer) requestClose();
    });
  });
  choose.addEventListener('click', function () {
    dropdownOpen = !dropdownOpen;
    dropdown.hidden = !dropdownOpen;
    if (dropdownOpen) {
      dropdownIndex = 0;
      options[0].focus();
      setLog('Dropdown open; Enter selects an option, Escape closes it, scrim closes it without closing the parent.');
    } else {
      setLog('Dropdown closed; the parent remains.');
    }
  });
  options.forEach(function (button) {
    button.addEventListener('click', function () {
      choice.textContent = button.getAttribute('data-dd-option');
      closeDropdown();
      setLog('Selected ' + button.getAttribute('data-dd-option') + '; the parent remains.');
    });
  });
  saveButton.addEventListener('click', function () {
    if (!parentDirty) { setLog('Nothing to save — the form is empty or unchanged.'); return; }
    parentDirty = false;
    updateSave();
    parentLayer.hidden = true;
    openLayer = null;
    setLog('Parent saved (demo); form clean.');
  });
  document.getElementById('ddNested').addEventListener('click', function () {
    childLayer.hidden = false;
    openLayer = 'child';
    setLog('Nested modal open; the parent and page are darkened by one 30% layer.');
  });
  document.getElementById('ddConfirm').addEventListener('click', function () {
    confirmLayer.hidden = false;
    openLayer = 'confirm';
    setLog('Confirm layer open; the parent, child and page are darkened by another 30% layer.');
  });
  document.getElementById('ddConfirmAccept').addEventListener('click', function () {
    confirmLayer.hidden = true;
    openLayer = childLayer.hidden ? 'parent' : 'child';
    setLog('Confirmed Delete service (destructive); the layers beneath remain.');
  });
  childOk.addEventListener('click', function () {
    if (!childDirty) { setLog('Nothing to save — the form is empty or unchanged.'); return; }
    childDirty = false;
    updateChildOk();
    childLayer.hidden = true;
    openLayer = 'parent';
    setLog('Nested saved (demo); parent remains.');
  });
  document.getElementById('ddLeaveAccept').addEventListener('click', acceptLeave);
  document.getElementById('ddLeaveStay').addEventListener('click', function () { requestClose(); });
  nameInput.addEventListener('input', function () {
    parentDirty = true;
    updateSave();
    setLog('Form edited — Save enabled.');
  });
  reasonInput.addEventListener('input', function () {
    childDirty = true;
    updateChildOk();
    setLog('Nested form edited — OK enabled.');
  });
  document.getElementById('ddPrefill').addEventListener('click', function () {
    nameInput.value = 'Ronald';
    parentDirty = false;
    updateSave();
    setLog('Prefilled but untouched — Save still disabled.');
  });
  document.getElementById('ddReset').addEventListener('click', function () {
    parentLayer.hidden = false;
    childLayer.hidden = true;
    confirmLayer.hidden = true;
    leaveLayer.hidden = true;
    closeDropdown();
    nameInput.value = '';
    reasonInput.value = '';
    choice.textContent = 'None';
    parentDirty = false;
    childDirty = false;
    updateSave();
    updateChildOk();
    openLayer = 'parent';
    leaveFrom = null;
    setLog('Reset: parent empty, no edits; Save disabled.');
  });
  updateSave();
  updateChildOk();
  demo.addEventListener('keydown', function (event) {
    if (event.key !== 'Enter' && event.key !== 'Escape') return;
    var active = document.activeElement;
    if (event.key === 'Enter') {
      if (openLayer === 'confirm') {
        event.preventDefault();
        document.getElementById('ddConfirmAccept').click();
        return;
      }
      if (openLayer === 'leave') {
        event.preventDefault();
        acceptLeave();
        return;
      }
      if (dropdownOpen) {
        event.preventDefault();
        var option = options[dropdownIndex] || options[0];
        if (option) option.click();
        return;
      }
      if (active && (active.tagName === 'INPUT' || active.tagName === 'TEXTAREA' || active.isContentEditable)) {
        event.preventDefault();
        if (openLayer === 'parent') saveButton.click();
        else if (openLayer === 'child') childOk.click();
        return;
      }
      if (active === choose) {
        event.preventDefault();
        if (openLayer === 'parent') saveButton.click();
        return;
      }
      return;
    }
    if (event.key === 'Escape') {
      if (dropdownOpen) {
        event.preventDefault();
        closeDropdown();
        setLog('Escape closed the dropdown; the parent remains.');
        return;
      }
      if (openLayer) { event.preventDefault(); requestClose(); }
    }
  });
})();
'''

motion = (
    '<div class="motion-controls">'
    '<input type="checkbox" id="motion-replay"><label for="motion-replay">Replay proposed open / close</label>'
    '</div>'
    '<div class="motion-grid">'
    '<div class="motion-card now"><div class="motion-sheet"><span>Now</span></div>'
    '<p>Open 190ms (media only) or none (editor) · close 150ms or none · mixed curves</p></div>'
    '<div class="motion-card after"><div class="motion-sheet"><span>Proposed</span></div>'
    '<p>Open 190ms · close 150ms · same curve · opacity 0→1→0, scale .97→1→.97</p></div>'
    '</div>'
)

PROPOSED = """
/* P3 proposal: one top-level tier, one nested-card tier, one motion recipe. */
.after-inner .editor, .after-inner .preview, .after-inner .media-library__dialog,
.after-inner .media-error-dialog, .after .media-library__dialog,
.after .media-error-dialog, .after .sheet {
  border-radius:14px !important;
  border:0 !important;
  box-shadow:0 0 0 1px var(--divider), var(--shadow-dialog) !important;
}
.after-inner .preview__head,
.after-inner .generate__head {
  border-bottom:1px solid var(--divider) !important;
}
.after-inner .generate__foot,
.after-inner .preview__foot {
  border-top:1px solid var(--divider) !important;
}
.after-inner .editor__actions:has(.editor__save):not(:has(.editor__danger)),
.after-inner .editor__actions:has(.editor__danger--confirm) {
  flex-direction:row-reverse !important;
}
/* Form modals carry no header or footer rule: the base still draws them, so the
   After has to clear them explicitly. */
.after-inner .media-library__dialog h2,
.after-inner .editor__head,
.after-inner .media-strip h2 { border-bottom:0 !important; }
.after-inner .editor__actions,
.after-inner .media-library__dialog-actions { border-top:0 !important; }
/* The media settings dialog is a form, not a sheet: no title or action-row rule. */
.after-inner .nested-scrim { background:rgba(20,20,18,.30); }
:root:has(#theme-light:checked) .after-inner .nested-scrim { background:rgba(20,20,18,.30); }
.after-inner .nested-stack { position:relative; min-height:210px; display:grid; place-items:center; border:1px solid var(--divider); border-radius:14px; padding:18px; background:var(--backdrop); }
.after-inner .nested-card { width:min(448px,100%); }
.after-inner .nested-card .editor__confirm,
.after-inner .nested-card .preview__confirm {
  border-radius:12px !important; border:0 !important;
  box-shadow:0 0 0 1px var(--divider), var(--shadow-dialog) !important;
  padding:20px 22px 18px !important;
}
.stack-demo{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px}
.stack-col{min-width:0}
.stack-page{position:relative;min-height:210px;background:var(--canvas);border:1px solid var(--divider);border-radius:10px;overflow:hidden}
.stack-base,.stack-layer{position:absolute;inset:0}
.stack-base{background:rgba(20,20,18,.52)}
.stack-layer{background:rgba(20,20,18,.30)}
.stack-sheet{position:absolute;left:18px;right:18px;top:12px;height:58px;background:var(--canvas);border:0;border-radius:12px;box-shadow:0 0 0 1px var(--divider),var(--shadow-dialog);display:grid;place-items:center;font:600 11px/1.2 ui-sans-serif,system-ui,sans-serif;color:var(--ink)}
.stack-sheet.b{top:62px;left:34px;right:34px;height:54px}
.stack-sheet.c{top:110px;left:50px;right:50px;height:48px}
.stack-label{margin-top:4px;color:var(--head-ink);font:600 9px/1.2 ui-monospace,monospace;text-align:center}
.dd-demo{position:relative;min-height:440px;border:1px solid var(--divider);border-radius:12px;background:var(--canvas);overflow:hidden}
.dd-header{position:relative;z-index:50;display:flex;justify-content:space-between;gap:8px;align-items:center;padding:6px 8px;border-bottom:1px solid var(--divider);background:var(--canvas);font:600 11px/1.3 ui-sans-serif,system-ui,sans-serif;color:var(--ink)}
.dd-header-actions{display:flex;gap:6px;align-items:center}
.dd-header button{min-height:26px;padding:0 8px;border:1px solid var(--divider);border-radius:7px;background:transparent;color:var(--ink);font:600 10px/1 ui-sans-serif,system-ui,sans-serif;cursor:pointer}
.dd-layer{position:absolute;left:0;right:0;top:30px;bottom:28px}
.dd-layer[hidden]{display:none}
.dd-parent-layer{z-index:10}.dd-child-layer{z-index:20}.dd-confirm-layer{z-index:30}.dd-leave-layer{z-index:40}
.dd-scrim{position:absolute;inset:0;background:rgba(20,20,18,.52)}
.dd-child-layer .dd-scrim,.dd-confirm-layer .dd-scrim,.dd-leave-layer .dd-scrim{background:rgba(20,20,18,.30)}
.dd-sheet{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);width:min(360px,calc(100% - 24px));background:var(--canvas);border:0;border-radius:14px;box-shadow:0 0 0 1px var(--divider),var(--shadow-dialog);padding:14px;z-index:2}
.dd-confirm,.dd-leave{border-radius:12px}
.dd-head{display:flex;justify-content:space-between;gap:8px;align-items:center;margin-bottom:8px}
.dd-head b{font:600 14px/1.2 ui-sans-serif,system-ui,sans-serif;color:var(--ink)}
.dd-head button{min-height:26px;padding:0 8px;border:1px solid var(--divider);border-radius:7px;background:transparent;color:var(--ink);font:600 10px/1 ui-sans-serif,system-ui,sans-serif;cursor:pointer}
.dd-sheet label{display:block;margin:8px 0 4px;color:var(--head-ink);font:600 10px/1.3 ui-sans-serif,system-ui,sans-serif}
.dd-sheet input{width:100%;min-height:32px;padding:0 8px;border:1px solid var(--divider);border-radius:7px;background:var(--canvas);color:var(--ink);font:12px/1.3 ui-sans-serif,system-ui,sans-serif}
.dd-row{position:relative;display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}
.dd-row button{min-height:30px;padding:0 10px;border:1px solid var(--divider);border-radius:8px;background:transparent;color:var(--ink);font:600 11px/1 ui-sans-serif,system-ui,sans-serif;cursor:pointer}
.dd-row button:disabled{opacity:.42;cursor:not-allowed}
.dd-primary{background:var(--active-bg);border-color:var(--active-bg);color:var(--active-ink)}
.dd-danger{background:var(--danger);border-color:var(--danger);color:#fff}
.dd-dropdown{position:absolute;top:calc(100% + 4px);left:0;z-index:5;display:grid;gap:2px;min-width:170px;background:var(--canvas);border:1px solid var(--divider);border-radius:8px;box-shadow:var(--shadow-dialog);padding:4px}
.dd-dropdown[hidden]{display:none}
.dd-dropdown button{text-align:left;min-height:28px;padding:0 8px;border:0;border-radius:6px;background:transparent;color:var(--ink);font:11px/1.3 ui-sans-serif,system-ui,sans-serif;cursor:pointer}
.dd-dropdown button:hover{background:var(--icon-hover-bg)}
.dd-hint{margin:8px 0 0;color:var(--head-ink);font:10px/1.35 ui-sans-serif,system-ui,sans-serif}
.dd-log{position:absolute;left:0;right:0;bottom:0;z-index:50;padding:6px 10px;border-top:1px solid var(--divider);background:var(--canvas);color:var(--head-ink);font:10px/1.3 ui-monospace,monospace}
"""

CHROME = """
html{font-size:16px}
:root:has(dialog[open]){overflow:auto!important}
body{display:block;margin:0;padding:14px;background:var(--canvas);color:var(--ink);font:13px/1.45 var(--font-sans)}
h1{font-size:19px;margin:0 0 2px}.queue{color:var(--danger);font-size:9px;margin:0 0 2px}
.lede{color:var(--head-ink);max-width:920px;font-size:10px;margin:0 0 6px}
.theme-picker{display:flex;gap:6px;margin:0 0 6px}
.theme-picker input{position:absolute;opacity:0;width:0;height:0}
.theme-picker label{border:1px solid var(--divider);border-radius:999px;padding:2px 9px;color:var(--head-ink);font-size:9px;cursor:pointer}
.theme-picker input:checked + label{border-color:var(--danger);color:var(--danger);background:color-mix(in srgb,var(--danger) 10%,transparent)}
.summary{display:flex;gap:5px;flex-wrap:wrap;margin:0 0 8px}.summary span{border:1px solid var(--divider);border-radius:999px;padding:2px 7px;font-size:9px;color:var(--head-ink)}.summary b{color:var(--ink)}
section{margin:0 0 10px}h2{font-size:13px;margin:0 0 5px;padding-bottom:4px;border-bottom:1px solid var(--divider)}
.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px}
.card{border:1px solid var(--divider);border-radius:7px;background:var(--canvas);padding:7px;min-width:0}
.card.wide{grid-column:1/-1}.card h3{font-size:10px;margin:0 0 2px}.card .sub{font-size:8px;color:var(--head-ink);margin:0 0 4px}
.pair{display:grid;grid-template-columns:1fr 1fr;gap:5px;align-items:start}
.side{border:1px solid var(--divider);border-radius:6px;padding:5px;min-width:0;background:var(--rail-bg)}
.side-tag{display:block;font:600 8px/1 ui-monospace,monospace;color:var(--head-ink);margin-bottom:4px}
.nums{font:8px/1.35 ui-monospace,monospace;color:var(--head-ink);margin:5px 0 0}
.scaled{height:calc(var(--h, 180px) * var(--scale));overflow:hidden}
.scaled-inner{transform:scale(var(--scale));transform-origin:top left;width:calc(100% / var(--scale))}
.scaled-compact{--h:245px}.scaled-large{--h:760px}.scaled-media{--h:600px}.scaled-error{--h:150px}.scaled-preview{--h:439px}
.stage .editor:not([open]),.stage .preview:not([open]){display:flex!important;position:relative!important;inset:auto!important;margin:0!important;max-height:none!important;overflow:visible!important;box-sizing:border-box!important}
.stage .media-library__dialog,.stage .media-error-dialog{position:relative!important;inset:auto!important;margin:0!important;max-height:none!important;box-sizing:border-box!important}
.stage .editor{width:min(480px,100%)!important}.stage .editor.generate{width:min(840px,100%)!important}
.stage .preview{width:min(704px,100%)!important}.stage .media-library__dialog{width:min(490px,100%)!important}
.stage .media-error-dialog{width:min(410px,100%)!important}
.stage .editor__content{padding:14px!important}.stage .media-error-dialog{padding:14px!important}
.stage .media-library__dialog{padding:14px!important}.stage .preview__body{padding:12px!important}
.action-strip{display:flex;justify-content:flex-end;gap:8px;align-items:center;flex-wrap:wrap}
.action-strip button{height:38px;padding:0 18px;border:0;border-radius:9px;background:var(--active-bg);color:var(--active-ink);font:600 13.5px/1 ui-sans-serif,system-ui,sans-serif}
.action-strip .editor__cancel,.action-strip [data-media-close],.action-strip [data-confirm-cancel]{background:var(--rail-bg);color:var(--ink)}
.action-strip .editor__danger{background:var(--danger);color:var(--danger-ink)}
.editor-head-strip,.editor-foot-strip,.media-strip{border:1px solid var(--divider);border-radius:8px;padding:8px;background:var(--canvas)}
.editor-head-strip{border-bottom-width:1px}.editor-foot-strip{border-top-width:1px;margin-top:5px}
.media-strip h2{font-size:14px;margin:0 0 6px}.media-strip p{font-size:9px;color:var(--head-ink);margin:0 0 6px}
.nested-stage{position:relative;min-height:210px;display:grid;place-items:center;border:1px solid var(--divider);border-radius:14px;padding:18px;background:var(--backdrop)}
.nested-stage .host{position:absolute;top:14px;left:14px;right:14px;height:120px;border:1px solid var(--divider);border-radius:10px;background:var(--canvas);color:var(--head-ink);font-size:9px;padding:10px}
.nested-stage .nested-card{position:relative;z-index:1;width:min(448px,100%);background:var(--canvas);border-radius:12px;box-shadow:var(--shadow);padding:14px}
.nested-card h3{font-size:14px;margin:0 0 6px}.nested-card p{font-size:9px;color:var(--head-ink);margin:0 0 8px}
.nested-card .editor__field,.nested-card .confirm__facts{display:none}
.nested-stack{position:relative;min-height:210px;display:grid;place-items:center;border:1px solid var(--divider);border-radius:14px;padding:18px;background:var(--backdrop)}
.nested-stack .nested-host{position:absolute;top:14px;left:14px;right:14px;height:120px;border:1px solid var(--divider);border-radius:10px;background:var(--canvas);color:var(--head-ink);font-size:9px;padding:10px}
.nested-stack .nested-scrim{position:absolute;inset:0;z-index:1;background:rgba(20,20,18,.26)}
.nested-stack .nested-card{position:relative;z-index:2;width:min(448px,100%);background:var(--canvas);border-radius:12px;box-shadow:var(--shadow);padding:14px}
.audit-wrap{margin-top:6px}.audit-wrap h4{font-size:10px;margin:0 0 3px}
table.audit{width:100%;border-collapse:collapse;font:9px/1.35 ui-monospace,monospace;color:var(--head-ink)}
table.audit th,table.audit td{border:1px solid var(--divider);padding:3px 4px;text-align:left;vertical-align:top}
table.audit th{color:var(--ink);font-weight:600}
table.audit td:nth-child(n+2){white-space:nowrap}
.motion-controls{display:flex;gap:6px;align-items:center;margin:0 0 6px}
.motion-controls input{position:absolute;opacity:0;width:0;height:0}
.motion-controls label{border:1px solid var(--danger);border-radius:999px;padding:2px 9px;color:var(--danger);font-size:9px;cursor:pointer}
.motion-grid{display:grid;grid-template-columns:1fr 1fr;gap:6px}
.motion-card{border:1px solid var(--divider);border-radius:7px;padding:8px;background:var(--canvas)}
.motion-sheet{height:70px;border:1px solid var(--divider);border-radius:14px;background:var(--canvas);box-shadow:var(--shadow-dialog);display:grid;place-items:center;font:600 11px ui-sans-serif,system-ui,sans-serif}
.motion-card p{font:8px/1.35 ui-monospace,monospace;color:var(--head-ink);margin:6px 0 0}
@keyframes modal-in{from{opacity:0;transform:scale(.97)}to{opacity:1;transform:scale(1)}}
@keyframes modal-out{from{opacity:1;transform:scale(1)}to{opacity:0;transform:scale(.97)}}
:root:has(#motion-replay:checked) .motion-card.after .motion-sheet{animation:modal-in 190ms cubic-bezier(.2,.8,.2,1) both, modal-out 150ms cubic-bezier(.2,.8,.2,1) 230ms both}
@media (prefers-reduced-motion:reduce){:root:has(#motion-replay:checked) .motion-card.after .motion-sheet{animation:none}}
.foot{margin-top:8px;color:var(--head-ink);font-size:9px}.foot b{color:var(--ink)}
"""

LIGHT = """
:root:has(#theme-light:checked) {
  --canvas:#F7F5F1; --rail-bg:#EDEAE3; --ink:#1F1F1D; --head-ink:#646357; --divider:#D9D6CD;
  --active-bg:#1C5C3C; --active-ink:#FFFFFF; --danger:#B3261E; --danger-ink:#FFFFFF;
  --backdrop:rgba(20,20,18,.52); --shadow-dialog:0 18px 48px -20px rgba(20,20,18,.55),0 2px 8px -4px rgba(20,20,18,.3);
}
html:has(#theme-light:checked) body{background:var(--canvas);color:var(--ink)}
"""

html = (
    '<!doctype html><html lang="en" data-theme="dark"><head><meta charset="utf-8">'
    '<title>Spec 266 — modal grammar</title><style>' + CSS + CHROME + PROPOSED + LIGHT + '</style></head><body>'
    '<h1>P4 — Modal grammar</h1>'
    '<p class="queue">Umbrella spec 266 · preview 4 / P4 · approving this preview approves only the modal grammar.</p>'
    '<p class="lede">Each specimen is captured from the running product and uses the product classes. The left column is current; the right column applies the proposed rules. Widths and JS hooks stay as they are.</p>'
    '<div class="theme-picker"><input type="radio" name="theme" id="theme-dark" checked><label for="theme-dark">dark</label><input type="radio" name="theme" id="theme-light"><label for="theme-light">light</label></div>'
    '<div class="summary"><span><b>2</b> frame tiers</span><span><b>1px</b> divider hairline</span><span><b>14px</b> top-level radius</span><span><b>12px</b> nested radius</span><span><b>secondary → primary</b> action order</span><span><b>190 / 150ms</b> motion</span><span><b>30%</b> nested scrim</span></div>'
    '<section><h2>Frame tiers</h2><div class="grid">' + ''.join(frame_cards) + '</div>'
    + '<div class="audit-wrap"><h4>Frame audit — measured</h4>' + audit_table
    + '<p class="nums">Now = the live checkout’s computed values; Proposed = the P4 target. The media sheets are the only top-level sheets with a literal 1px border in the live checkout; the editor/preview/generate use a 1px inset ring drawn by box-shadow, which reads as a border but is not one. The P4 proposal gives every top-level sheet the same 0px border + 1px inset ring + shadow at 14px; the nested confirm card is the 12px nested tier with the same 0 + ring.</p></div>'
    + '</section>'
    '<section><h2>Action order</h2><div class="grid">' + ''.join(action_cards) + '</div></section>'
    '<section><h2>Header and footer rules</h2><div class="grid">' + ''.join(rule_cards) + '</div></section>'
    '<section><h2>Overlay and nesting</h2><div class="grid">'
    + card('Copy / confirm layer', pair(nested_now, nested_after,
        'Now: copy uses a 26% window scrim, generate/preview use the full dialog backdrop. Proposed: one fixed 30% window layer per open modal/confirm, stacked; one card, no second dialog; Escape and scrim dismiss only the top layer.'), wide=True)
    + card('Nested modal stack', stack_demo, wide=True,
        sub='Each open modal adds one 30% window layer over the whole page and every modal below; the page and each parent darken; the top sheet stays clear.')
    + card('Dismissal, Enter and forms', dismissal_demo, wide=True,
        sub='Escape / scrim close only the top layer; an open dropdown absorbs both. Enter activates the primary/confirm, except in an open dropdown. Form primaries are disabled when empty/unchanged; closing a dirty form asks Leave/Stay.')
    + '</div></section>'
    '<section><h2>Motion</h2>' + motion + '</section>'
    '<p class="foot"><b>Excluded:</b> projector HUD, OBS dock and display sheets keep their own geometry. <b>Pinned:</b> no width change, no button scale, no pressed-up state, reduced motion stays off. <b>Scrim:</b> one 30% window layer per open modal/confirm, stacked; the base dialog backdrop remains 52%.</p>'
    + '<script>' + DEMO_JS + '</script></body></html>'
)

(HERE / 'modals.html').write_text(html)
print(f'wrote {HERE / "modals.html"} {len(html)} bytes')
