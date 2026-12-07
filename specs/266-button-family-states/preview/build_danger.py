from pathlib import Path

HERE = Path(__file__).resolve().parent
ASSETS = HERE / 'assets'
base_css = '\n'.join((ASSETS / n).read_text() for n in ('tokens.css', 'components.css'))

PROPOSED = """
.card .slot button {
  font-weight:600!important; transform:none!important; scale:none!important;
  -webkit-text-stroke:0; transition:background var(--ease),color var(--ease),box-shadow var(--ease);
}
.card .slot svg { stroke-width:1.8px!important; display:block; }
.card:has(input[data-state="hover"]:checked) .slot svg,
.card .slot button:hover svg { stroke-width:2px!important; }
.card:has(input[data-state="pressed"]:checked) .slot svg,
.card .slot button:active svg { stroke-width:1.8px!important; }
.card[data-face="filled"] button {
  height:38px; padding:0 18px; border:0!important; border-radius:9px!important;
  background:var(--danger-fill)!important; color:var(--danger-ink)!important; box-shadow:none!important;
}
.card[data-face="outline"] button {
  background:transparent!important; color:var(--danger)!important;
  border:1px solid var(--divider)!important; box-shadow:none!important;
}
.card[data-face="filled"]:has(input[data-state="hover"]:checked) button,
.card[data-face="filled"] button:hover {
  background:var(--danger-hover)!important; color:var(--danger-ink)!important;
  -webkit-text-stroke:.2px currentColor!important;
}
.card[data-face="filled"]:has(input[data-state="pressed"]:checked) button,
.card[data-face="filled"] button:active {
  background:var(--danger-press)!important; color:var(--danger-ink)!important;
  -webkit-text-stroke:0!important;
}
.card[data-face="outline"]:has(input[data-state="hover"]:checked) button,
.card[data-face="outline"] button:hover {
  background:var(--danger-wash)!important; border-color:var(--danger)!important;
  color:var(--danger)!important; -webkit-text-stroke:.2px currentColor!important;
}
.card[data-face="outline"]:has(input[data-state="pressed"]:checked) button,
.card[data-face="outline"] button:active {
  background:var(--danger-press-wash)!important; border-color:var(--danger)!important;
  color:var(--danger)!important; -webkit-text-stroke:0!important;
}
.card:has(input[data-state="disabled"]:checked) .slot button {
  background:var(--danger-fill)!important; color:var(--danger-ink)!important;
  opacity:.45!important; -webkit-text-stroke:0!important; pointer-events:none;
}
.card[data-face="outline"]:has(input[data-state="disabled"]:checked) button {
  background:transparent!important; border-color:var(--divider)!important; color:var(--danger)!important;
}
.card[data-key="delete-verse"]:has(input[data-state="disabled"]:checked) .slot button {
  background:var(--rail-bg)!important; border-color:var(--divider)!important;
  color:var(--head-ink)!important; opacity:1!important;
}
.card .slot li { position:relative; min-height:28px; display:flex; align-items:center; }
.card .slot .row-delete { position:absolute; right:6px; top:50%; transform:translateY(-50%); opacity:1!important; pointer-events:auto!important; }
.card .slot .media-library__file { width:100%; display:flex; justify-content:flex-start; }
.card .slot .media-library__remove { flex:none; }
.card .slot .row-delete svg, .card .slot .entry__ctrl svg { width:13px!important; height:13px!important; }
.card .slot .media-library__remove svg { width:20px!important; height:20px!important; }
.card[data-key^="row-"] .slot li::after { content:""; position:absolute; right:3px; top:50%; transform:translateY(-50%); width:66px; height:34px; border:1px solid var(--divider); border-radius:9px; background:var(--canvas); z-index:0; }
.card[data-key^="row-"] .slot button { position:relative; z-index:1; background:transparent!important; }
.card .slot .entry__ctrl { padding:5px 6px!important; gap:0!important; place-items:center; }
.card[data-key="entry-delete-wide"] .slot .entry__ctrl,
.card[data-key="old-delete-wide"] .slot .entry__ctrl { padding:5px 10px!important; gap:6px!important; }
.card[data-key="entry-delete-wide"] .slot .entry__ctrl-label,
.card[data-key="old-delete-wide"] .slot .entry__ctrl-label {
  position:static!important; width:auto!important; height:auto!important; margin:0!important;
  padding:0!important; overflow:visible!important; clip-path:none!important; white-space:normal!important;
}
.card .slot .editor__actions, .card .slot .entry__acts, .card .slot .media-library__dialog-actions {
  display:flex; align-items:center; justify-content:center; width:100%;
}
"""

CHROME = """
:root {
  --danger-fill:#FF9E9A; --danger-ink:#0D1838; --danger-hover:#FFC1BF; --danger-press:#C77B78;
  --danger-wash:color-mix(in srgb, var(--danger) 14%, transparent);
  --danger-press-wash:color-mix(in srgb, var(--danger) 24%, transparent);
}
html{font-size:16px}
:root:has(dialog[open]){overflow:auto!important}
body{display:block;margin:0;padding:8px;background:var(--canvas);color:var(--ink);font:13px/1.45 var(--font-sans)}
h1{font-size:18px;margin:0 0 2px}.queue{color:var(--danger);font-size:9px;margin:0 0 2px}
.lede{color:var(--head-ink);margin:0 0 4px;max-width:920px;font-size:10px}
.theme-picker{display:flex;gap:6px;margin:0 0 4px}.theme-picker input{position:absolute;opacity:0;width:0;height:0;pointer-events:none}
.theme-picker label{border:1px solid var(--divider);border-radius:999px;padding:2px 9px;color:var(--head-ink);font-size:9px;cursor:pointer}
.theme-picker input:checked + label{border-color:var(--danger);color:var(--danger);background:color-mix(in srgb,var(--danger) 10%,transparent)}
.summary{display:flex;gap:5px;flex-wrap:wrap;margin:0 0 5px}.summary span{border:1px solid var(--divider);border-radius:999px;padding:2px 7px;font-size:9px;color:var(--head-ink)}.summary b{color:var(--danger)}
.grid{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:5px;align-items:start}
.group{grid-column:1/-1;display:flex;align-items:baseline;gap:8px;padding:1px 0 0;border-bottom:1px solid var(--divider)}
.group b{font-size:10px;color:var(--ink)}.group code{font:8px/1.2 ui-monospace,monospace;color:var(--head-ink);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.group span{margin-left:auto;font-size:8px;color:var(--head-ink);white-space:nowrap}
.card{border:1px solid var(--divider);border-radius:7px;background:var(--canvas);padding:6px;min-width:0}
.card h2{font-size:10px;line-height:1.15;margin:0 0 1px;color:var(--ink)}
.card .where{font-size:8px;line-height:1.2;color:var(--head-ink);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.card .placement{font-size:8px;line-height:1.2;margin-top:1px;color:var(--danger);font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.slot{display:flex;align-items:center;justify-content:center;min-height:42px;gap:6px;flex-wrap:wrap;padding:3px 0;overflow:hidden}
.slot > *{max-width:100%}
.state-picker{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:3px;margin-top:7px}
.state-picker label{display:block;text-align:center;border:1px solid var(--divider);border-radius:5px;padding:2px 1px;color:var(--head-ink);font-size:8px;cursor:pointer;white-space:nowrap;overflow:hidden}
.state-picker input{position:absolute;opacity:0;width:0;height:0;pointer-events:none}
.state-picker input:checked + label{border-color:var(--danger);color:var(--danger);background:color-mix(in srgb,var(--danger) 10%,transparent)}
.note{font:8px/1.2 ui-monospace,monospace;color:var(--head-ink);margin:3px 0 0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.foot{margin-top:6px;color:var(--head-ink);font-size:9px}.foot b{color:var(--ink)}
"""

LIGHT_CSS = """
:root:has(#theme-light:checked) {
  --canvas:#F7F5F1; --rail-bg:#EDEAE3; --ink:#1F1F1D; --divider:#D9D6CD; --head-ink:#646357;
  --danger:#B3261E; --danger-fill:#B3261E; --danger-ink:#FFFFFF;
  --danger-hover:#BB463E; --danger-press:#8E1D18;
  --danger-wash:color-mix(in srgb, var(--danger) 12%, transparent);
  --danger-press-wash:color-mix(in srgb, var(--danger) 20%, transparent);
}
html:has(#theme-light:checked) body{background:var(--canvas);color:var(--ink)}
"""

TRASH = """<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 7h16M10 4h4m-8 3 1 14h10l1-14M10 11v6m4-6v6"/></svg>"""
DELETE_ICON = """<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3.6 5.4h12.8"/><path d="M8.2 5.4V3.8h3.6v1.6"/><path d="M5.4 5.4l.8 10.4h7.6l.8-10.4"/><path d="M8.6 8.6v4.4M11.4 8.6v4.4"/></svg>"""
MEDIA_TRASH = TRASH

CONTROLS = [
 ('delete-songbook','Delete songbook','Shared editor delete confirm','<div class="editor__actions"><button class="editor__danger" type="submit" data-enter-delete>Delete songbook</button></div>','38px · destructive confirmation','Modal destructive action','filled'),
 ('delete-song','Delete song','Shared editor delete confirm','<div class="editor__actions"><button class="editor__danger" type="submit" data-enter-delete>Delete song</button></div>','38px · destructive confirmation','Modal destructive action','filled'),
 ('delete-tatib','Delete tata ibadah','Shared editor delete confirm','<div class="editor__actions"><button class="editor__danger" type="submit" data-enter-delete>Delete tata ibadah</button></div>','38px · destructive confirmation','Modal destructive action','filled'),
 ('delete-item','Delete item','Shared editor delete confirm','<div class="editor__actions"><button class="editor__danger" type="submit" data-enter-delete>Delete item</button></div>','38px · destructive confirmation','Modal destructive action','filled'),
 ('delete-old','Delete old item','Shared editor delete confirm','<div class="editor__actions"><button class="editor__danger" type="submit" data-enter-delete>Delete old item</button></div>','38px · destructive confirmation','Modal destructive action','filled'),
 ('delete-verse','Delete verse','Verse editor form','<div class="editor__actions"><button class="editor__danger editor__delete" type="button" data-verse-delete>Delete verse</button></div>','pinned neutral disabled for referenced verse','Editor form action','outline'),
 ('delete-verse-confirm','Delete verse','Generated verse delete confirmation','<div class="editor__actions"><button class="editor__danger" type="button" data-confirm-delete data-enter-delete data-verse-row="1">Delete verse</button></div>','38px · final confirmation','Delete confirmation','filled'),
 ('entry-delete','Delete entry','Tata Ibadah entry controls',f'<span class="entry__acts"><button type="button" class="entry__ctrl entry__ctrl--danger" data-entry-delete="1" aria-label="Delete entry">{TRASH}<span class="entry__ctrl-label">Delete</span></button></span>','30px · icon-only row · shared glyph','Icon-only row button','outline'),
 ('old-delete','Delete old item','Tata Ibadah legacy row',f'<span class="entry__acts"><button type="button" class="entry__ctrl entry__ctrl--danger" data-old-item-delete="1" aria-label="Delete old item">{TRASH}<span class="entry__ctrl-label">Delete</span></button></span>','27×25px below 700px · icon-only row · shared glyph','Icon-only row button','outline'),
 ('entry-delete-wide','Delete entry (wide pane)','Tata Ibadah entry controls ≥700px',f'<span class="entry__acts"><button type="button" class="entry__ctrl entry__ctrl--danger" data-entry-delete="1" aria-label="Delete entry">{TRASH}<span class="entry__ctrl-label">Delete</span></button></span>','labelled · sibling padding · shared glyph','Icon-only row button','outline'),
 ('old-delete-wide','Delete old item (wide pane)','Tata Ibadah legacy row ≥700px',f'<span class="entry__acts"><button type="button" class="entry__ctrl entry__ctrl--danger" data-old-item-delete="1" aria-label="Delete old item">{TRASH}<span class="entry__ctrl-label">Delete</span></button></span>','labelled · sibling padding · shared glyph','Icon-only row button','outline'),
 ('row-songbook','Delete songbook','Songbook sidebar row',f'<li data-editor-kind="songbook"><span class="book__n">BE</span>{TRASH.replace("row-delete", "row-delete")}</li>'.replace(TRASH, f'<button class="row-delete" type="button" data-editor-delete="songbook" aria-label="Delete songbook">{TRASH}</button>'),'26px · hidden until row hover','Sidebar row action','outline'),
 ('row-song','Delete song','Song sidebar row',f'<li data-editor-kind="song"><span class="book__n">KJ</span><button class="row-delete" type="button" data-editor-delete="song" aria-label="Delete song">{TRASH}</button></li>','26px · hidden until row hover','Sidebar row action','outline'),
 ('row-tatib','Delete tata ibadah','Tata Ibadah sidebar row',f'<li data-editor-kind="tatib"><span class="book__n">03</span><button class="row-delete" type="button" data-editor-delete="tatib" aria-label="Delete tata ibadah">{TRASH}</button></li>','26px · hidden until row hover','Sidebar row action','outline'),
 ('media-remove','Remove file','Media Library file row',f'<div class="media-library__file"><button type="button" class="media-library__remove" data-media-remove aria-label="Remove file" title="Remove file">{MEDIA_TRASH}</button></div>','36px · icon-only · disabled when protected','File row action','outline'),
 ('media-confirm-remove','Remove file','Media Library remove confirmation','<div class="media-library__dialog-actions"><button type="button" id="mediaConfirmRemove" data-enter-delete>Remove file</button></div>','38px · destructive confirmation','Modal destructive action','filled'),
]

GROUPS = [
 ('Delete confirmation dialog button', ['delete-songbook','delete-song','delete-tatib','delete-item','delete-old','delete-verse-confirm','media-confirm-remove']),
 ('Icon-only row button', ['row-songbook','row-song','row-tatib','media-remove','entry-delete','old-delete','entry-delete-wide','old-delete-wide']),
 ('Regular text delete button', ['delete-verse']),
]

STATES = (('rest','rest'),('hover','hover'),('pressed','pressed'),('disabled','disabled'))
control_map = {c[0]: c for c in CONTROLS}
assert sorted(k for _, keys in GROUPS for k in keys) == sorted(control_map)

def picker(key):
    return ''.join(
        f'<input type="radio" name="state-{key}" data-state="{state}" id="state-{key}-{state}"{" checked" if state=="rest" else ""}>'
        f'<label for="state-{key}-{state}">{label}</label>' for label,state in STATES)

def card(key):
    _,label,where,markup,note,placement,face = control_map[key]
    return (f'<article class="card" data-key="{key}" data-face="{face}">'
            f'<h2>{label}</h2><div class="where">{where}</div><div class="placement">{placement}</div>'
            f'<div class="slot">{markup}</div><div class="state-picker">{picker(key)}</div>'
            f'<p class="note">Now · {note}</p></article>')

cards = []
for selector, keys in GROUPS:
    cards.append(f'<div class="group"><b>{selector}</b><code>approved category</code><span>{len(keys)}</span></div>')
    cards.extend(card(k) for k in keys)
cards = ''.join(cards)

html = ("""<!doctype html><html lang="en" data-theme="dark"><head><meta charset="utf-8">
<title>Spec 266 — danger buttons</title><style>""" + base_css + PROPOSED + CHROME + LIGHT_CSS + """</style></head><body>
<h1>Preview 2 — Danger buttons</h1>
<p class="queue">Umbrella spec 266 · preview 2 of the sequential queue · approving this preview approves only the danger family.</p>
<div class="theme-picker"><input type="radio" name="theme" id="theme-dark" checked><label for="theme-dark">dark</label><input type="radio" name="theme" id="theme-light"><label for="theme-light">light</label></div>
<p class="lede">Cards are grouped by the three danger categories; each is one real product control or the generated final confirmation from the product JS. Choose rest, hover,
  pressed or disabled under it to apply that state to that same button. All final confirmations are danger-filled; icon-only row deletes share one outlined face and the
  Media Library remove-file glyph; regular text deletes that open confirmation are outlined danger. Press is a wash with no scale or movement.</p>
<div class="summary"><span><b>3</b> categories</span><span><b>16</b> specimens for 14 non-legacy danger controls</span><span><b>4</b> states per control</span><span><b>theme-derived</b> hover/press</span><span><b>0</b> movement</span><span><b>0</b> pressed-up states</span></div>
<div class="grid">""" + cards + """</div>
<p class="foot"><b>Excluded:</b> Fomantic <code>.ui.red.button</code> legacy delete modals in the old songs/tatib
  editors, danger-coloured text/dots/status icons that are not buttons. <b>Pinned:</b> referenced verse delete
  keeps its neutral disabled face (spec 232); row delete keeps its reveal mechanism (spec 190).</p>
</body></html>""")

(HERE / 'danger.html').write_text(html)
print(f'wrote {HERE / "danger.html"} {len(html)} bytes; {len(CONTROLS)} controls')
