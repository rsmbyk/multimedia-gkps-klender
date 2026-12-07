"""Build the narrow spec-266 preview: primary filled actions only.

Four real controls from the live app, frozen base CSS, Now/Proposed columns.
No product code is changed by this builder.
"""
from pathlib import Path
import subprocess

from playwright.sync_api import sync_playwright

WT = Path('/home/rsmbyk/.hermes/worktrees/multimedia-gkps-klender/multimedia-gkps-klender-266')
HERE = WT / 'specs/266-button-family-states/preview'
ASSETS = HERE / 'assets'
ASSETS.mkdir(parents=True, exist_ok=True)
BASE = '5c8163af'
ORIGIN = 'http://127.0.0.1:8796'

for name in ('tokens.css', 'components.css', 'generate.css'):
    (ASSETS / name).write_bytes(subprocess.check_output(
        ['git', '-C', str(WT), 'show', f'{BASE}:static/styles/design/{name}']))

SELECTORS = {
    'search': '.search-home__submit',
    'project': '.read__project-btn--primary',
    'save': '.editor__save',
    'next': '.generate__next',
}
HOVER_TEXT_KEYS = ('project', 'save', 'next')
HOVER_STROKE = {'search': '2.3px', 'project': '1.9px'}
HOVER_TEXT_STROKE = '.2px'

CAP = """(sel) => { const e=document.querySelector(sel); return e ? e.outerHTML : ''; }"""


def capture_live():
    with sync_playwright() as p:
        b = p.chromium.launch(headless=True)
        page = b.new_page(viewport={'width':1440,'height':900}, color_scheme='dark')
        cap = {}
        page.goto(ORIGIN+'/', wait_until='domcontentloaded', timeout=10000); page.wait_for_timeout(350)
        cap['search'] = page.evaluate(CAP, SELECTORS['search'])
        page.goto(ORIGIN+'/tatib/324/', wait_until='domcontentloaded', timeout=10000); page.wait_for_timeout(450)
        cap['project'] = page.evaluate(CAP, SELECTORS['project'])
        cap['next'] = page.evaluate(CAP, SELECTORS['next'])
        if page.locator('.row-edit[data-editor-open="tatib"]').count():
            page.locator('.row-edit[data-editor-open="tatib"]').first.evaluate('e=>e.click()')
            page.wait_for_timeout(650)
        cap['save'] = page.evaluate(CAP, '#editorModal .editor__save')
        b.close()
    return cap


def capture_from_preview():
    """Recover the previously captured real markup when the live server is down."""
    old = HERE / 'index.html'
    if not old.exists():
        raise RuntimeError('live capture failed and no existing preview markup to reuse')
    with sync_playwright() as p:
        b = p.chromium.launch(headless=True)
        page = b.new_page()
        page.goto(old.as_uri(), wait_until='domcontentloaded')
        cap = {}
        for key, sel in SELECTORS.items():
            cell = page.locator('.cell:not(.after)').filter(has=page.locator(sel))
            cap[key] = cell.locator(sel).first.evaluate('e=>e.outerHTML')
        b.close()
    return cap


try:
    cap = capture_live()
    print('captured markup from live app')
except Exception as exc:
    cap = capture_from_preview()
    print('live capture unavailable:', type(exc).__name__, '- reused existing preview markup')

# Keep the captured Next exactly as-is: its live disabled attribute is part of
# the Now state. The Proposed cell uses one button whose states are driven by CSS.

base_css = '\n'.join((ASSETS / n).read_text() for n in
                     ('tokens.css', 'components.css', 'generate.css'))

PROPOSED = """
.after { --p-face:var(--active-bg); --p-h:38px; --p-r:9px;
  --p-font:600 13.5px/1.35 var(--font-sans);
  --p-hover:color-mix(in srgb, var(--active-bg) 70%, var(--ink));
  --p-press:color-mix(in srgb, var(--active-bg) 85%, var(--canvas)); }
.after button { font-family: var(--font-sans); }
.after .search-home__submit, .after .read__project-btn--primary,
.after .editor__save, .after .generate__next {
  display: inline-flex; align-items: center; justify-content: center;
  border: 1px solid var(--p-face); border-radius: var(--p-r);
  background: var(--p-face); color: var(--active-ink); cursor: pointer;
  transition: background var(--ease), border-color var(--ease), color var(--ease);
}
/* Context-sized: the box follows its slot, not a family-wide number. */
.after .search-home__submit { position:static; right:auto; top:auto; width:44px; height:44px; min-height:44px; padding:0; }
.after .search-home__submit svg { width:20px; height:20px; }
.after .read__project-btn--primary { height:34px; min-height:34px; padding:0 14px; gap:6px; font:600 13px/1 var(--font-sans); }
.after .read__project-btn--primary svg { width:15px; height:15px; }
.after .editor__save, .after .generate__next { height:var(--p-h); min-height:var(--p-h); padding:0 16px; font:var(--p-font); }
.after button:active { transform: none !important; translate: none !important; }
.final-slot .strip{min-height:44px}
.state-picker{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:4px;margin-top:8px}
.state-picker label{display:block;text-align:center;border:1px solid var(--divider);border-radius:6px;padding:3px 2px;color:var(--head-ink);font-size:9px;cursor:pointer}
.state-picker input{position:absolute;opacity:0;width:0;height:0;pointer-events:none}
.state-picker input:checked + label{border-color:var(--active-bg);color:var(--active-bg);background:var(--active-flash)}
"""

CHROME = """
html{font-size:16px}
body{display:block;margin:0;padding:18px;background:var(--canvas);color:var(--ink);font:14px/1.5 var(--font-sans)}
h1{font-size:22px;margin:0 0 4px}.queue{color:var(--active-bg);font-size:11px;margin:0 0 6px}.lede{color:var(--head-ink);margin:0 0 14px;max-width:900px}
.theme-picker{display:flex;gap:6px;margin:0 0 12px}.theme-picker input{position:absolute;opacity:0;width:0;height:0;pointer-events:none}
.theme-picker label{border:1px solid var(--divider);border-radius:999px;padding:3px 10px;color:var(--head-ink);font-size:11px;cursor:pointer}
.theme-picker input:checked + label{border-color:var(--active-bg);color:var(--active-bg);background:var(--active-flash)}
.summary{display:flex;gap:7px;flex-wrap:wrap;margin:0 0 16px}.summary span{border:1px solid var(--divider);border-radius:999px;padding:3px 9px;font-size:11px;color:var(--head-ink)}.summary b{color:var(--active-bg)}
.grid{display:grid;grid-template-columns:140px 1fr 1fr;gap:8px;align-items:start}
.head{font-size:11px;letter-spacing:.12em;text-transform:uppercase;color:var(--head-ink);padding:5px 8px;border-bottom:1px solid var(--divider)}.head.after{color:var(--active-bg);border-bottom-color:var(--active-bg)}
.row{display:contents}.label{border:1px solid var(--divider);border-radius:8px;background:var(--canvas);padding:9px}.label b{display:block;color:var(--ink)}.label small{display:block;color:var(--head-ink);font-size:10px;margin-top:3px;line-height:1.4}
.cell{border:1px solid var(--divider);border-radius:8px;background:var(--canvas);padding:10px;min-height:84px}.cell.after{border-color:var(--active-bg)}.strip{display:flex;align-items:center;gap:8px;flex-wrap:wrap;min-height:38px}
.strip .search-home__submit{position:static!important;right:auto!important;top:auto!important}
.def-state{display:none}
.readout{font:11px/1.45 ui-monospace,monospace;color:var(--head-ink);margin:9px 0 0}.readout b{color:var(--ink)}.after .readout b{color:var(--active-bg)}
.foot{margin-top:14px;color:var(--head-ink);font-size:11px}.foot b{color:var(--ink)}
"""

LIGHT_CSS = """
:root:has(#theme-light:checked) {
  --canvas:#F7F5F1; --rail-bg:#EDEAE3; --ink:#1F1F1D; --icon:#222220;
  --icon-hover-bg:rgba(31,31,29,.08); --active-bg:#1C5C3C; --active-ink:#FFFFFF;
  --sidebar-selected-bg:#B9D7C9; --divider:#D9D6CD; --head-ink:#646357;
  --focus:#1C5C3C; --active-flash:rgba(28,92,60,.16); --danger:#B3261E; --link:#1C5C3C;
}
:root:has(#theme-light:checked) .after {
  --p-hover:color-mix(in srgb, var(--active-bg) 85%, var(--canvas));
  --p-press:color-mix(in srgb, var(--active-bg) 55%, var(--ink));
}
html:has(#theme-light:checked) body{background:var(--canvas);color:var(--ink)}
"""

ROWS = [
 ('Search', 'home search field', 'search', '44×44 · r9 · no border · Arial · glyph 20', '44×44 kept · r9 · 1px face · glyph 20 kept'),
 ('Project', 'Tata Ibadah template header', 'project', '34px high · r9 · border · 13px/600 · glyph 15', '34px/13px/15px kept · r9 · 1px face'),
 ('Save', 'editor action row', 'save', '38px high · r9 · no border · 13.5px/600', '38px kept · r9 · 1px face · 13.5px sans'),
 ('Next', 'Generate dialog footer', 'next', '38px high · r9 · no border · disabled rail-bg fill', '38px kept · r9 · 1px face · disabled keeps face at 0.45'),
]

STATE_CSS = '\n'.join(
    f'.after:has(#{key}-hover:checked) {sel}'
    '{background:var(--p-hover)!important;border-color:var(--p-hover)!important;color:var(--active-ink)!important;filter:none!important}'
    f'.after:has(#{key}-pressed:checked) {sel}'
    '{background:var(--p-press)!important;border-color:var(--p-press)!important;color:var(--active-ink)!important;filter:none!important}'
    f'.after:has(#{key}-disabled:checked) {sel}'
    '{background:var(--active-bg)!important;border-color:var(--active-bg)!important;color:var(--active-ink)!important;opacity:.45!important;cursor:not-allowed;pointer-events:none!important}'
    f'{sel}:hover'
    '{background:var(--p-hover)!important;border-color:var(--p-hover)!important;color:var(--active-ink)!important;filter:none!important}'
    f'{sel}:active'
    '{background:var(--p-press)!important;border-color:var(--p-press)!important;color:var(--active-ink)!important;filter:none!important;transform:none!important;translate:none!important}'
    f'{sel}:disabled'
    '{background:var(--active-bg)!important;border-color:var(--active-bg)!important;color:var(--active-ink)!important;opacity:.45!important;cursor:not-allowed}'
    for key, sel in SELECTORS.items()
)
HOVER_CSS = '\n'.join(
    f'.after:has(#{key}-hover:checked) {SELECTORS[key]}, {SELECTORS[key]}:hover'
    f'{{ -webkit-text-stroke:{HOVER_TEXT_STROKE} currentColor!important;filter:none!important }}'
    for key in HOVER_TEXT_KEYS
) + '\n' + '\n'.join(
    f'.after:has(#{key}-hover:checked) {SELECTORS[key]} svg, {SELECTORS[key]}:hover svg'
    f'{{stroke-width:{width}!important}}'
    for key, width in HOVER_STROKE.items()
) + '\n' + '\n'.join(
    f'.after:has(#{key}-pressed:checked) {SELECTORS[key]}, {SELECTORS[key]}:active'
    '{-webkit-text-stroke:0!important}'
    for key in HOVER_TEXT_KEYS
) + '\n' + '\n'.join(
    f'.after:has(#{key}-pressed:checked) {SELECTORS[key]} svg, {SELECTORS[key]}:active svg'
    f'{{stroke-width:{"2px" if key == "search" else "1.7px"}!important}}'
    for key in HOVER_STROKE
)


def live_markup(markup):
    """Strip the captured disabled attribute: the single final button is controlled by CSS."""
    return markup.replace(' disabled=""', '').replace(' disabled', '')


def cell(key, now, after=False):
    cls = 'cell after' if after else 'cell'
    if not after:
        return (f'<div class="{cls}"><div class="strip">{cap[key]}</div>'
                f'<p class="readout">{now}</p></div>')
    picker = ''.join(
        f'<input type="radio" name="state-{key}" id="{key}-{state}"'
        + (' checked' if state == 'rest' else '') + f'>'
        f'<label for="{key}-{state}">{label}</label>'
        for label, state in (('rest', 'rest'), ('hover', 'hover'),
                             ('pressed', 'pressed'), ('disabled', 'disabled'))
    )
    return (f'<div class="{cls}"><div class="final"><div class="final-slot">'
            f'<div class="strip">{live_markup(cap[key])}</div></div>'
            f'<div class="state-picker">{picker}</div></div>'
            f'<p class="readout">{now}</p></div>')

rows = ''
for name, where, key, now_read, after_read in ROWS:
    rows += ('<div class="row"><div class="label"><b>'+name+'</b><small>'+where+'</small></div>'
             + cell(key, now_read) + cell(key, after_read, True) + '</div>')

html = ("""<!doctype html><html lang="en" data-theme="dark"><head><meta charset="utf-8">
<title>Spec 266 — primary filled actions</title><style>""" + base_css + PROPOSED + STATE_CSS + HOVER_CSS + CHROME + LIGHT_CSS + """</style></head><body>
<h1>Preview 1 — Primary filled actions</h1>
<p class="queue">Umbrella spec 266 · preview 1 of a sequential queue · approving this preview approves only this family.</p>
<div class="theme-picker"><input type="radio" name="theme" id="theme-dark" checked><label for="theme-dark">dark</label><input type="radio" name="theme" id="theme-light"><label for="theme-light">light</label></div>
<p class="lede">Left: base CSS frozen at __BASE__ with the four real controls. Right: one final button per control, using that same real markup. Choose rest, hover, pressed or disabled under the button to apply that state to the single button. Hover is theme-derived: 70/30 active-bg/ink in dark, 85/15 active-bg/canvas in light. Hover adds a subtle 0.2px text-stroke and icon stroke 2→2.3 / 1.7→1.9; pressed returns both strokes to normal with no box size change. Toggle dark/light above to see the token differences.</p>
<div class="summary"><span><b>context sizes kept</b></span><span><b>9px</b> radius</span><span><b>1px</b> active-bg face</span><span><b>theme-derived</b> hover mix</span><span><b>rest · hover · pressed · disabled</b></span><span><b>0</b> movement on press</span><span><b>0</b> pressed-up states</span></div>
<div class="grid"><div class="head">Control / where</div><div class="head">Now</div><div class="head after">Proposed</div>""" + rows + """</div>
<p class="foot"><b>Context sizes kept:</b> Search 44×44 in the 56px field; Project 34px/13px/15px in the header; Save and Next 38px in their action rows. No colour literal, no scaling, no movement.</p>
</body></html>""").replace('__BASE__', BASE)
(HERE / 'index.html').write_text(html)
print('wrote', HERE / 'index.html', len(html), 'bytes; captured', list(k for k,v in cap.items() if v))
