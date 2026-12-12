"""Build the expanded spec-266 primary-filled preview.

Uses the frozen base CSS plus captured/template-real markup for every
non-legacy filled-primary action. No product code is changed.
"""
from pathlib import Path
import json

WT = Path('/home/rsmbyk/.hermes/worktrees/multimedia-gkps-klender/multimedia-gkps-klender-266')
HERE = WT / 'specs/266-button-family-states/preview'
ASSETS = HERE / 'assets'
BASE = '5c8163af'
caps = json.loads((ASSETS / 'captures.json').read_text())

base_css = '\n'.join((ASSETS / n).read_text() for n in
                     ('tokens.css', 'components.css', 'generate.css'))

PROPOSED = """
.card .slot button {
  font-weight: 600 !important;
  background: var(--active-bg); color: var(--active-ink);
  box-shadow: inset 0 0 0 1px var(--active-bg);
  transform: none !important; scale: none !important;
  -webkit-text-stroke: 0;
  transition: background var(--ease), color var(--ease), box-shadow var(--ease);
}
.card .slot button[hidden] { display: inline-flex !important; }
.card .slot .search-home__submit { position: static !important; right: auto !important; top: auto !important; }
.card .slot .freshness-badge { position: static; display: inline-flex; left: auto; top: auto; transform: none; z-index: auto; padding: 0; border: 0; background: transparent; box-shadow: none; }
.card .slot dialog.media-error-dialog { position: static; display: block; width: 100%; max-width: 100%; padding: 0; border: 0; background: transparent; box-shadow: none; overflow: visible; }
.card:has(input[data-state="hover"]:checked) .slot button,
.card .slot button:hover {
  background: var(--p-hover) !important;
  box-shadow: inset 0 0 0 1px var(--p-hover) !important;
  color: var(--active-ink) !important;
  filter: none !important;
  -webkit-text-stroke: .2px currentColor !important;
}
.card:has(input[data-state="pressed"]:checked) .slot button,
.card .slot button:active {
  background: var(--p-press) !important;
  box-shadow: inset 0 0 0 1px var(--p-press) !important;
  color: var(--active-ink) !important;
  filter: none !important;
  transform: none !important; scale: none !important;
  -webkit-text-stroke: 0 !important;
}
.card:has(input[data-state="disabled"]:checked) .slot button {
  background: var(--active-bg) !important;
  box-shadow: inset 0 0 0 1px var(--active-bg) !important;
  color: var(--active-ink) !important;
  opacity: .45 !important; cursor: not-allowed;
  filter: none !important; pointer-events: none;
  -webkit-text-stroke: 0 !important;
}
.card .slot svg { stroke-width: 1.8px !important; }
.card:has(input[data-state="hover"]:checked) .slot svg,
.card .slot button:hover svg { stroke-width: 2px !important; }
.card:has(input[data-state="pressed"]:checked) .slot svg,
.card .slot button:active svg { stroke-width: 1.8px !important; }
.card .slot .freshness-badge .utility-iconbtn {
  width: 30px; height: 30px; padding: 0 !important; display: grid !important; place-items: center;
  flex: none;
}
.card .slot .freshness-badge .utility-iconbtn svg { width: 16px; height: 16px; display: block; }
.card .slot .g-action, .card .slot .choose__pick {
  height: 38px; padding: 0 18px; border: 0 !important; border-radius: 9px !important;
  font: 600 13.5px/1 ui-sans-serif, system-ui, sans-serif !important;
}
.card .slot .preview__confirm-actions .editor__save { padding: 0 18px !important; border: 0 !important; border-radius: 9px !important; font: 600 13.5px/1 ui-sans-serif, system-ui, sans-serif !important; }
.card .slot #mediaErrorClose { letter-spacing: .3px !important; }
.card .slot #mediaSaveSettings { letter-spacing: -.59px !important; }
.card .slot [data-transfer-close] { letter-spacing: -.25px !important; }
.state-picker{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:3px;margin-top:7px}
.state-picker label{display:block;text-align:center;border:1px solid var(--divider);border-radius:5px;padding:2px 1px;color:var(--head-ink);font-size:8px;cursor:pointer;white-space:nowrap;overflow:hidden}
.state-picker input{position:absolute;opacity:0;width:0;height:0;pointer-events:none}
.state-picker input:checked + label{border-color:var(--active-bg);color:var(--active-bg);background:var(--active-flash)}
"""

CHROME = """
:root { --p-hover:color-mix(in srgb, var(--active-bg) 70%, var(--ink));
        --p-press:color-mix(in srgb, var(--active-bg) 85%, var(--canvas)); }
html{font-size:16px}
/* Captured specimens include an open dialog; the product's modal scroll lock must not
   freeze this static preview, or the page renders tall but cannot be scrolled. */
:root:has(dialog[open]){overflow:auto!important}
body{display:block;margin:0;padding:8px;background:var(--canvas);color:var(--ink);font:13px/1.45 var(--font-sans)}
h1{font-size:18px;margin:0 0 2px}.queue{color:var(--active-bg);font-size:9px;margin:0 0 2px}
.lede{color:var(--head-ink);margin:0 0 4px;max-width:920px;font-size:10px}
.theme-picker{display:flex;gap:6px;margin:0 0 4px}.theme-picker input{position:absolute;opacity:0;width:0;height:0;pointer-events:none}
.theme-picker label{border:1px solid var(--divider);border-radius:999px;padding:2px 9px;color:var(--head-ink);font-size:9px;cursor:pointer}
.theme-picker input:checked + label{border-color:var(--active-bg);color:var(--active-bg);background:var(--active-flash)}
.summary{display:flex;gap:5px;flex-wrap:wrap;margin:0 0 5px}.summary span{border:1px solid var(--divider);border-radius:999px;padding:2px 7px;font-size:9px;color:var(--head-ink)}.summary b{color:var(--active-bg)}
.grid{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:5px;align-items:start}
.group{grid-column:1/-1;display:flex;align-items:baseline;gap:8px;padding:1px 0 0;border-bottom:1px solid var(--divider)}
.group b{font-size:10px;color:var(--ink)}
.group code{font:8px/1.2 ui-monospace,monospace;color:var(--head-ink);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.group span{margin-left:auto;font-size:8px;color:var(--head-ink);white-space:nowrap}
.card{border:1px solid var(--divider);border-radius:7px;background:var(--canvas);padding:6px;min-width:0}
.card h2{font-size:10px;line-height:1.15;margin:0 0 1px;color:var(--ink)}
.card .where{font-size:8px;line-height:1.2;color:var(--head-ink);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.card .placement{font-size:8px;line-height:1.2;margin-top:1px;color:var(--active-bg);font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.slot{display:flex;align-items:center;justify-content:center;min-height:38px;gap:6px;flex-wrap:wrap;padding:3px 0;overflow:hidden}
.slot > *{max-width:100%}
.note{font:8px/1.2 ui-monospace,monospace;color:var(--head-ink);margin:3px 0 0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.foot{margin-top:6px;color:var(--head-ink);font-size:9px}.foot b{color:var(--ink)}
"""

LIGHT_CSS = """
:root:has(#theme-light:checked) {
  --canvas:#F7F5F1; --rail-bg:#EDEAE3; --ink:#1F1F1D; --icon:#222220;
  --icon-hover-bg:rgba(31,31,29,.08); --active-bg:#1C5C3C; --active-ink:#FFFFFF;
  --divider:#D9D6CD; --head-ink:#646357; --focus:#1C5C3C;
  --active-flash:rgba(28,92,60,.16); --danger:#B3261E; --link:#1C5C3C;
}
:root:has(#theme-light:checked) { --p-hover:color-mix(in srgb, var(--active-bg) 85%, var(--canvas));
  --p-press:color-mix(in srgb, var(--active-bg) 55%, var(--ink)); }
html:has(#theme-light:checked) body{background:var(--canvas);color:var(--ink)}
"""

STATEMENTS = (
    ('rest', 'rest'), ('hover', 'hover'), ('pressed', 'pressed'), ('disabled', 'disabled')
)

SAVE = caps['save']
NEXT = caps['next'].replace(' disabled=""', '').replace(' disabled', '')
NEXT = NEXT.replace('class="generate__next"', 'class="generate__next editor__save"')
SEARCH = caps['search']
PROJECT = caps['project']

ADD_ICON = """<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" aria-hidden="true"><path d="M10 4.5v11M4.5 10h11"/></svg>"""
RELOAD_ICON = """<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M16.2 8.3A6.5 6.5 0 1 0 16.4 12"/><path d="M16.4 3.7v4.6h-4.6"/></svg>"""
PROJECT_ICON = """<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="2.4" y="5.2" width="8.6" height="9" rx="1.6"/><circle cx="6.7" cy="9.7" r="1.7"/><path d="M12.4 7.6l4.4-2.1M12.4 9.7h5M12.4 11.8l4.4 2.1"/></svg>"""

CONTROLS = [
    ('search', 'Search', 'Home search field', SEARCH, '44×44 · r9 · 20px glyph', '2px'),
    ('project-primary', 'Use template', 'Tata Ibadah template header', PROJECT, '34px · r9 · 15px glyph', '1.7px'),
    ('save-editor', 'Save', 'Sidebar editor', SAVE, '38px · no border at rest', None),
    ('save-entry', 'Save', 'Entry editor', SAVE, '38px · disabled until valid', None),
    ('save-old', 'Save', 'Old item editor', SAVE, '38px · editor action row', None),
    ('save-slot-choice', 'Add choice', 'Slot editor', '<button class="editor__save" type="submit">Add choice</button>', '38px · slot editor', None),
    ('save-slot-fill', 'Add fill-in', 'Slot editor', '<button class="editor__save" type="submit">Add fill-in</button>', '38px · slot editor', None),
    ('save-copy', 'Copy as template', 'Copy confirmation', '<button type="button" class="editor__save" data-copy-accept>Copy as template</button>', '38px · confirm action', None),
    ('save-generate-create', 'Create', 'Generate footer, final step', '<button class="editor__save" type="button" data-generate-create hidden>Create</button>', '38px · hidden until final step', None),
    ('save-generate-accept', 'Create', 'Generate create confirmation', '<button type="button" class="editor__save" data-generate-accept>Create</button>', '38px · confirm action', None),
    ('save-leave-accept', 'Leave', 'Generate leave confirmation', '<button type="button" class="editor__save" data-leave-accept>Leave</button>', '38px · confirm action', None),
    ('next', 'Next', 'Generate footer', NEXT, '38px · disabled until a slot is set', None),
    ('g-action-choose', 'Choose', 'Generate row, choice slot', '<button class="g-action" type="button" data-choice-open>Choose</button>', '38px · normal filled button · r9', None),
    ('g-action-set', 'Set', 'Generate row, fill-in slot', '<button class="g-action" type="button" data-slot-action>Set</button>', '38px · normal filled button · r9', None),
    ('choose-pick', 'Choose', 'Generate chooser', '<button class="choose__pick" type="button" data-choose-pick="1">Choose</button>', '38px · normal filled button · r9', None),
    ('editor-add-panel', 'Add songbook', 'Sidebar add control', f'<button class="editor-add" type="button" id="panelAdd" data-editor-open="songbook" data-editor-label="Add songbook">{ADD_ICON}<span class="editor-add__label">Add songbook</span></button>', '38px · label swaps by section', '1.9px'),
    ('editor-add-song', 'Add song', 'Song-list add control', f'<button class="editor-add" type="button" id="songAdd" data-editor-open="song" data-editor-book="1" data-editor-label="Add song">{ADD_ICON}<span class="editor-add__label">Add song</span></button>', '38px · disabled until a songbook opens', '1.9px'),
    ('media-upload', 'Choose file to upload', 'Entry editor, media upload', '<button type="button" class="media-entry__upload-btn" data-media-choose>Choose file to upload</button>', 'padding 9px 15px · r9', None),
    ('media-upload-another', 'Choose another file', 'Entry editor, selected media', '<button type="button" class="media-entry__upload-btn" data-media-choose>Choose another file</button>', 'padding 9px 15px · r9', None),
    ('media-error-ok', 'OK', 'Unsupported-file dialog', '<dialog class="media-error-dialog" open><button type="button" class="editor__save" id="mediaErrorClose">OK</button></dialog>', '38px · editor__save face, #mediaErrorClose hook', None),
    ('media-settings-save', 'Save setting', 'Media Library settings', '<div class="media-library__dialog-actions"><button type="submit" class="editor__save" id="mediaSaveSettings">Save setting</button></div>', '38px · editor__save face, #mediaSaveSettings hook', None),
    ('service-media-close', 'Close', 'Tata Ibadah media files dialog', '<div class="media-library__dialog-actions"><button type="button" class="editor__save" data-transfer-close>Close</button></div>', '38px · editor__save face, [data-transfer-close] hook', None),
    ('freshness-reload', 'Reload', 'Freshness badge', f'<div class="freshness-badge"><button type="button" class="utility-iconbtn" data-freshness-reload aria-label="Reload" title="Reload">{RELOAD_ICON}</button></div>', '30×30 · r8 · icon-only filled primary', '1.8px'),
    ('preview-confirm', 'Switch &amp; remove', 'Preview mode confirmation', '<div class="preview__confirm-actions"><button type="button" class="editor__save" data-confirm-accept>Switch &amp; remove</button></div>', '38px · editor__save face, data-confirm-accept hook', None),
    ('audio-play', 'Play audio', 'Audio preview', '<button type="button" class="audio-player__play" data-audio-play aria-label="Play audio"></button>', '48px circle · round play control', None),
    ('project-open', 'Project', 'Tata Ibadah service header', f'<div class="read__project" data-displaying="false"><button type="button" class="read__project-btn" data-project-open data-projector-url="/projector?service=324" data-project-service="324" data-label-project="Project" data-label-stop="Stop projecting" aria-label="Project" title="Project">{PROJECT_ICON}<span data-project-label>Project</span></button></div>', 'filled while not displaying', '1.6px'),
]

PLACEMENT_MODAL = 'Modal/dialog main action'
PLACEMENT_PAGE = "Page's main action"
PLACEMENT_ADD = 'Sidebar add'
PLACEMENT_UPLOAD = 'File upload'
PLACEMENT_ICON = 'Icon-only utility'

PLACEMENTS = {
    'search': PLACEMENT_PAGE,
    'project-primary': PLACEMENT_PAGE,
    'project-open': PLACEMENT_PAGE,
    'save-editor': PLACEMENT_MODAL, 'save-entry': PLACEMENT_MODAL, 'save-old': PLACEMENT_MODAL,
    'save-slot-choice': PLACEMENT_MODAL, 'save-slot-fill': PLACEMENT_MODAL,
    'save-copy': PLACEMENT_MODAL, 'save-generate-create': PLACEMENT_MODAL,
    'save-generate-accept': PLACEMENT_MODAL, 'save-leave-accept': PLACEMENT_MODAL,
    'next': PLACEMENT_MODAL,
    'g-action-choose': PLACEMENT_MODAL, 'g-action-set': PLACEMENT_MODAL,
    'choose-pick': PLACEMENT_MODAL,
    'media-error-ok': PLACEMENT_MODAL, 'media-settings-save': PLACEMENT_MODAL,
    'service-media-close': PLACEMENT_MODAL, 'preview-confirm': PLACEMENT_MODAL,
    'editor-add-panel': PLACEMENT_ADD, 'editor-add-song': PLACEMENT_ADD,
    'media-upload': PLACEMENT_UPLOAD, 'media-upload-another': PLACEMENT_UPLOAD,
    'freshness-reload': PLACEMENT_ICON, 'audio-play': PLACEMENT_ICON,
}
assert set(PLACEMENTS) == {c[0] for c in CONTROLS}


GROUPS = [
    ('Editor save', '.editor__save (Next and modal actions keep their JS hooks)', [
        'save-editor', 'save-entry', 'save-old', 'save-slot-choice', 'save-slot-fill',
        'save-copy', 'save-generate-create', 'save-generate-accept', 'save-leave-accept', 'next',
        'media-error-ok', 'media-settings-save', 'service-media-close', 'preview-confirm',
    ]),
    ('Project actions', '.read__project-btn, .read__project-btn--primary', [
        'project-primary', 'project-open',
    ]),
    ('Generate actions', '.g-action, .choose__pick', [
        'g-action-choose', 'g-action-set', 'choose-pick',
    ]),
    ('Add actions', '.editor-add', ['editor-add-panel', 'editor-add-song']),
    ('Media actions', '.media-entry__upload-btn', [
        'media-upload', 'media-upload-another',
    ]),
    ('Utility actions', '.search-home__submit, .freshness-badge .utility-iconbtn, .audio-player__play', [
        'search', 'freshness-reload', 'audio-play',
    ]),
]


def state_picker(key):
    out = []
    for label, state in STATEMENTS:
        checked = ' checked' if state == 'rest' else ''
        out.append(f'<input type="radio" name="state-{key}" data-state="{state}" id="state-{key}-{state}"{checked}>')
        out.append(f'<label for="state-{key}-{state}">{label}</label>')
    return ''.join(out)


def card(key, label, where, markup, note, icon_stroke):
    style = f' style="--icon-stroke:{icon_stroke}"' if icon_stroke else ''
    placement = PLACEMENTS[key]
    return (f'<article class="card" data-key="{key}" data-placement="{placement}"{style}>'
            f'<h2>{label}</h2><div class="where">{where}</div>'
            f'<div class="placement">{placement}</div>'
            f'<div class="slot">{markup}</div>'
            f'<div class="state-picker">{state_picker(key)}</div>'
            f'<p class="note">Now · {note}</p></article>')


control_map = {c[0]: c for c in CONTROLS}
cards = []
for title, selector, keys in GROUPS:
    cards.append(f'<div class="group"><b>{title}</b><code>{selector}</code><span>{len(keys)}</span></div>')
    for key in keys:
        cards.append(card(*control_map[key]))
assert sorted(k for _, _, keys in GROUPS for k in keys) == sorted(control_map)
cards = ''.join(cards)

placement_counts = {p: sum(1 for v in PLACEMENTS.values() if v == p) for p in
                    (PLACEMENT_MODAL, PLACEMENT_PAGE, PLACEMENT_ADD, PLACEMENT_UPLOAD, PLACEMENT_ICON)}
placement_summary = ''.join(
    f'<span><b>{n}</b> {p}</span>' for p, n in placement_counts.items())

html = ("""<!doctype html><html lang="en" data-theme="dark"><head><meta charset="utf-8">
<title>Spec 266 — all primary-filled actions</title><style>""" + base_css + PROPOSED + CHROME + LIGHT_CSS + """</style></head><body>
<h1>Preview 1 — Primary filled actions (all non-legacy occurrences)</h1>
<p class="queue">Umbrella spec 266 · one card per real control occurrence · approving this preview approves only P1.</p>
<div class="theme-picker"><input type="radio" name="theme" id="theme-dark" checked><label for="theme-dark">dark</label><input type="radio" name="theme" id="theme-light"><label for="theme-light">light</label></div>
<p class="lede">Cards are grouped by CSS class/type; each is one real button from the product markup.
  Choose rest, hover, pressed or disabled under it to apply that state to that same button. Hover adds
  a subtle text-stroke and icon stroke with no box-size change; pressed returns weight to normal and
  drops the face below rest. Toggle dark/light above. The coloured line on each card is its allowed
  placement; the five permitted placements are the only ones eligible for the filled-primary face.</p>
<div class="summary"><span><b>6</b> type groups</span><span><b>5</b> allowed placements</span><span><b>26</b> non-legacy filled-primary occurrences</span><span><b>4</b> states per control</span><span><b>theme-derived</b> hover/press</span><span><b>0</b> movement</span><span><b>0</b> pressed-up states</span></div>
<div class="summary">""" + placement_summary + """</div>
<div class="grid">""" + cards + """</div>
<p class="foot"><b>Excluded:</b> Fomantic <code>.ui.primary.button</code> legacy controls, and active-state fills (rail current, chips, tabs, selected dates). <b>Context sizes kept:</b> each button keeps its existing slot geometry. Switch &amp; remove carries the proposed <code>.editor__save</code> face; Reload is an icon-only filled primary.</p>
</body></html>""")

(HERE / 'index.html').write_text(html)
print('wrote', HERE / 'index.html', len(html), 'bytes;', len(CONTROLS), 'controls')
