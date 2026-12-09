from pathlib import Path

WT = Path('/home/rsmbyk/.hermes/worktrees/multimedia-gkps-klender/multimedia-gkps-klender-266')
HERE = WT / 'specs/266-button-family-states/preview'
BASE_CSS = '\n'.join((WT / 'static/styles/design' / n).read_text() for n in ('tokens.css', 'components.css', 'generate.css'))

PROPOSED = """
.card .slot button {
  font-weight:600!important; white-space:nowrap!important; background-color:transparent!important; background-image:none!important; color:var(--ink)!important;
  border:1px solid var(--divider)!important; box-shadow:none!important;
  transform:none!important; scale:none!important; -webkit-text-stroke:0;
  transition:background var(--ease), border-color var(--ease), color var(--ease);
}
.card .slot button[hidden] { display:inline-flex!important; }
.card:has(input[data-state="hover"]:checked) .slot button,
.card .slot button:hover {
  background-color:rgba(255,255,255,.09)!important; border-color:#7C9CF0!important;
  color:var(--ink)!important; -webkit-text-stroke:.2px currentColor!important; filter:none!important;
}
.card:has(input[data-state="pressed"]:checked) .slot button,
.card .slot button:active {
  background-color:rgba(245,243,238,.12)!important; border-color:#7C9CF0!important;
  color:var(--ink)!important; -webkit-text-stroke:0!important; filter:none!important;
  transform:none!important; scale:none!important;
}
.card:has(input[data-state="disabled"]:checked) .slot button {
  background-color:transparent!important; border-color:var(--divider)!important; color:var(--ink)!important;
  opacity:.45!important; cursor:not-allowed; pointer-events:none; -webkit-text-stroke:0!important;
}
/* An owed action disables to a faded outline of its own colour, never to the neutral face:
   the product paints the same rule, and a neutral disabled Set would read as a third family. */
.card[data-key="set-btn"]:has(input[data-state="disabled"]:checked) .slot button,
.card[data-key="choice-choose"]:has(input[data-state="disabled"]:checked) .slot button {
  border-color:var(--active-bg)!important; color:var(--active-bg)!important; opacity:.45!important;
}
:root:has(#theme-light:checked) .card:has(input[data-state="hover"]:checked) .slot button,
:root:has(#theme-light:checked) .card .slot button:hover { background-color:rgba(31,31,29,.08)!important; border-color:#1C5C3C!important; }
:root:has(#theme-light:checked) .card:has(input[data-state="pressed"]:checked) .slot button,
:root:has(#theme-light:checked) .card .slot button:active { background-color:rgba(31,31,29,.12)!important; border-color:#1C5C3C!important; }
.card .slot svg { stroke-width:1.8px!important; display:block; }
.card:has(input[data-state="hover"]:checked) .slot svg,
.card .slot button:hover svg { stroke-width:2px!important; }
.card:has(input[data-state="pressed"]:checked) .slot svg,
.card .slot button:active svg { stroke-width:1.8px!important; }
.card .slot { overflow:hidden; }
/* tracking pins the Arial buttons to their shipped widths after 400 → 600 */
.card[data-key="choose-cancel"] .slot button { letter-spacing:-.18px!important; }
.card[data-key="media-cancel"] .slot button { letter-spacing:-.28px!important; }
.card[data-key="media-sort"] .slot button { letter-spacing:-.1px!important; }
.state-picker{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:3px;margin-top:7px}
.state-picker label{display:block;text-align:center;border:1px solid var(--divider);border-radius:5px;padding:2px 1px;color:var(--head-ink);font-size:8px;cursor:pointer;white-space:nowrap;overflow:hidden}
.state-picker input{position:absolute;opacity:0;width:0;height:0;pointer-events:none}
.state-picker input:checked + label{border-color:var(--active-bg);color:var(--active-bg);background:var(--active-flash)}
/* Choose is the work still owed: primary-coloured outline, transparent fill. */
.card[data-key="choice-choose"] .slot button,
.card[data-key="set-btn"] .slot button {
  color:var(--active-bg)!important; border-color:var(--active-bg)!important; background-color:transparent!important;
}
.card[data-key="choice-choose"]:has(input[data-state="hover"]:checked) .slot button,
.card[data-key="choice-choose"] .slot button:hover,
.card[data-key="set-btn"]:has(input[data-state="hover"]:checked) .slot button,
.card[data-key="set-btn"] .slot button:hover {
  background-color:color-mix(in srgb,var(--active-bg) 12%,transparent)!important;
  color:var(--active-bg)!important; border-color:var(--active-bg)!important;
}
.card[data-key="choice-choose"]:has(input[data-state="pressed"]:checked) .slot button,
.card[data-key="choice-choose"] .slot button:active,
.card[data-key="set-btn"]:has(input[data-state="pressed"]:checked) .slot button,
.card[data-key="set-btn"] .slot button:active {
  background-color:color-mix(in srgb,var(--active-bg) 22%,transparent)!important;
  color:var(--active-bg)!important; border-color:var(--active-bg)!important;
}
/* Change is a settled value: neutral outline plus a pencil glyph. */
.card[data-key="settled-change"] .slot button::before,
.card[data-key="choice-change"] .slot button::before {
  content:""; width:11px; height:11px; flex:none; margin-right:5px; display:inline-block;
  vertical-align:-1px; background-color:currentColor;
  -webkit-mask:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 20 20' fill='none' stroke='black' stroke-width='1.7' stroke-linecap='round' stroke-linejoin='round'><path d='M12.9 3.6l3.5 3.5L7 16.5H3.5V13z'/><path d='M11.4 5.1l3.5 3.5'/></svg>") center/contain no-repeat;
  mask:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 20 20' fill='none' stroke='black' stroke-width='1.7' stroke-linecap='round' stroke-linejoin='round'><path d='M12.9 3.6l3.5 3.5L7 16.5H3.5V13z'/><path d='M11.4 5.1l3.5 3.5'/></svg>") center/contain no-repeat;
}
.card[data-key="settled-change"] .slot button,
.card[data-key="choice-change"] .slot button { display:inline-flex; align-items:center; }
"""

CHROME = """
:root { --s-hover:rgba(255,255,255,.09); --s-focus:#7C9CF0; --s-press:rgba(245,243,238,.12); }
html{font-size:16px}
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
.slot{display:flex;align-items:center;justify-content:center;min-height:42px;gap:6px;flex-wrap:wrap;padding:3px 0;overflow:hidden}
.slot > *{max-width:100%}
.note{font:8px/1.2 ui-monospace,monospace;color:var(--head-ink);margin:3px 0 0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.foot{margin-top:6px;color:var(--head-ink);font-size:9px}.foot b{color:var(--ink)}
"""

LIGHT = """
:root:has(#theme-light:checked) {
  --canvas:#F7F5F1; --rail-bg:#EDEAE3; --ink:#1F1F1D; --icon:#222220;
  --icon-hover-bg:rgba(31,31,29,.08); --active-bg:#1C5C3C; --active-ink:#FFFFFF;
  --divider:#D9D6CD; --head-ink:#646357; --focus:#1C5C3C;
  --active-flash:rgba(28,92,60,.16); --danger:#B3261E; --link:#1C5C3C;
  --s-hover:rgba(31,31,29,.08); --s-focus:#1C5C3C; --s-press:rgba(31,31,29,.12);
}
html:has(#theme-light:checked) body{background:var(--canvas);color:var(--ink)}
"""

SORT_SVG = '<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5.5 3.5v13m0-13-2.5 2.5m2.5-2.5L8 6m6.5 10.5v-13m0 13-2.5-2.5m2.5 2.5L17 14"/></svg>'

CONTROLS = [
 ('editor-cancel','Cancel','Editor form / dialog secondary','<div class="editor__actions"><button type="button" class="editor__cancel" data-editor-close>Cancel</button></div>','10 editor__cancel templates · 38px · r9','Modal secondary action'),
 ('copy-btn','Copy as template','Editor header','<button type="button" class="editor__copy-btn" data-copy-open>Copy as template</button>','34px · r8 · 13px/560 pinned by spec 195','Header secondary action'),
 ('read-project','Media files','Tata Ibadah header','<button type="button" class="read__project-btn">Media files</button>','34px · r9 · 13px/600','Page secondary action'),
 ('set-btn','Set','Generate fill-in row','<button class="g-action g-action--outline" type="button" data-slot-action>Set</button>','32px · r8 · 12.5px/600 · primary outline','Owed action'),
 ('choice-choose','Choose','Generate choice row','<button class="g-action g-action--outline" type="button" data-choice-open>Choose</button>','32px · r8 · 12.5px/600 · primary outline','Owed action'),
 ('settled-change','Edit','Generate settled fill-in','<div class="g-row--slot" data-set="true"><button class="g-action" type="button" data-slot-action>Edit</button></div>','32px · r8 · 12.5px/600 · neutral outline + pencil','Revision action'),
 ('choice-change','Change','Generate settled choice','<div class="g-row--slot" data-set="true" data-choice-row="1" data-choice-count="2"><button class="g-action g-action--outline" type="button" data-choice-open>Change</button></div>','32px · r8 · 12.5px/600 · neutral outline + pencil','Revision action'),
 ('choose-cancel','Cancel','Generate chooser footer','<div class="choose__foot"><button type="button" data-choose-close>Cancel</button></div>','36px · r8 · Arial 13.33/400 → 600','Chooser secondary action'),
 ('preview-keep','Keep custom','Preview mode confirmation','<div class="preview__confirm-actions"><button type="button" data-confirm-cancel>Keep custom</button></div>','38px · r8 · 13px/560 · rest wash removed','Confirm secondary answer'),
 ('media-cancel','Cancel','Media Library dialogs','<div class="media-library__dialog-actions"><button type="button" data-media-close>Cancel</button></div>','37px · r9 · Arial 13.33/400 → 600','Dialog secondary action'),
 ('media-sort','Sort','Media Library toolbar','<div class="media-library__sort"><button type="button" id="mediaSortButton" aria-label="Sort files: Upload date, newest" aria-expanded="false" aria-controls="mediaSortMenu">'+SORT_SVG+'<span id="mediaSortLabel">Upload date · newest</span></button></div>','36px · r8 · Arial 13.33/400 → 600','Toolbar outline action'),
]

GROUPS = [
 ('Modal / dialog secondary action', ['editor-cancel','choose-cancel','preview-keep','media-cancel']),
 ('Page / header secondary action', ['copy-btn','read-project','media-sort']),
 ('Generate owed action — primary outline', ['set-btn','choice-choose']),
 ('Generate settled action — neutral outline + pencil', ['settled-change','choice-change']),
]

STATES = [('rest','rest'),('hover','hover'),('press','pressed'),('disabled','disabled')]
control_map = {row[0]: row for row in CONTROLS}

def picker(key):
    return ''.join(
        f'<input type="radio" name="state-{key}" data-state="{s}" id="s-{key}-{s}"{" checked" if s=="rest" else ""}>'
        f'<label for="s-{key}-{s}">{label}</label>' for label,s in STATES)

def card(key):
    _,label,where,markup,note,placement = control_map[key]
    return (f'<article class="card" data-key="{key}">'
            f'<h2>{label}</h2><div class="where">{where}</div><div class="placement">{placement}</div>'
            f'<div class="slot">{markup}</div><div class="state-picker">{picker(key)}</div>'
            f'<p class="note">{note}</p></article>')

cards=[]
for selector,keys in GROUPS:
    cards.append(f'<div class="group"><b>{selector}</b><code>approved category</code><span>{len(keys)}</span></div>')
    cards.extend(card(k) for k in keys)

html=('<!doctype html><html lang="en" data-theme="dark"><head><meta charset="utf-8">'
      '<title>Spec 266 — secondary outline buttons</title><style>'+BASE_CSS+CHROME+PROPOSED+LIGHT+'</style></head><body>'
      '<h1>Preview 3 — Secondary / outline buttons</h1>'
      '<p class="queue">Umbrella spec 266 · preview 3 · approving this preview approves only the neutral outlined family.</p>'
      '<p class="lede">Every card is one real product control. The state picker applies rest, hover, pressed or disabled to that same button. Boxes, radii and contextual type sizes stay as they are; the face, weight and states are shared.</p>'
      '<div class="theme-picker"><input type="radio" name="theme" id="theme-dark" checked><label for="theme-dark">dark</label><input type="radio" name="theme" id="theme-light"><label for="theme-light">light</label></div>'
      '<div class="summary"><span><b>' + str(len(CONTROLS)) + '</b> roles</span><span><b>600</b> text weight</span><span><b>1.8→2→1.8px</b> SVG</span><span><b>0</b> movement</span><span><b>4</b> states</span></div>'
      '<div class="grid">'+''.join(cards)+'</div>'
      '<p class="foot"><b>Two faces:</b> an owed action (Set, Choose) is a primary-coloured outline — transparent fill, <code>--active-bg</code> border and label; a settled action (Edit, Change) is the neutral outline with a pencil, <code>--divider</code> border and <code>--ink</code> label. <b>Excluded:</b> danger outline buttons (P2), filled primary buttons (P1), segmented mode switches, icon-only utilities, the removed chooser-option Choose and the unsettled entry-row wash. <b>Pinned:</b> spec 195 keeps the copy button’s 34px box and 13px type; widths are preserved with tracking after the weight change.</p>'
      '</body></html>')
(HERE/'secondary.html').write_text(html)
print(f'wrote {HERE / "secondary.html"} {len(html)} bytes')
