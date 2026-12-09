from pathlib import Path

WT = Path('/home/rsmbyk/.hermes/worktrees/multimedia-gkps-klender/multimedia-gkps-klender-266')
HERE = WT / 'specs/266-button-family-states/preview'
BASE = '\n'.join((WT / 'static/styles/design' / n).read_text()
                 for n in ('tokens.css', 'components.css', 'generate.css'))

CLOCK = ('<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="8.3"></circle>'
         '<path d="M12 7v5l3.2 2"></path></svg>')
SLIDERS = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h16M4 17h16M9 4v6M15 14v6"></path></svg>')
DOT = '<span class="media-library__dot"></span>'
SORT_ICON = ('<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.7" '
             'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
             '<path d="M5.5 3.5v13m0-13-2.5 2.5m2.5-2.5L8 6m6.5 10.5v-13m0 13-2.5-2.5'
             'm2.5 2.5L17 14"/></svg>')

TOOLBAR = (
    '<div class="media-library__head-actions">'
    f'<button type="button" class="media-library__icon-btn" aria-label="Transfers" title="Transfers">{CLOCK}</button>'
    f'<button type="button" class="media-library__icon-btn" aria-label="Settings" title="Settings" disabled>{SLIDERS}</button>'
    f'<button type="button" class="media-library__icon-btn" aria-label="Status" title="Status">{DOT}</button>'
    '<div class="media-library__sort"><button type="button" aria-label="Sort files">'
    f'{SORT_ICON}<span>Upload date · newest</span></button></div>'
    '</div>'
)

CHIPS = (
    '<div class="media-library__chips" role="group" aria-label="File type filters">'
    '<button type="button" aria-pressed="false">Images</button>'
    '<button type="button" aria-pressed="true">Audio</button>'
    '<button type="button" aria-pressed="false">Video</button>'
    '<button type="button" aria-pressed="false">PDF</button>'
    '<button type="button" aria-pressed="false">Slides</button>'
    '<span aria-hidden="true">·</span>'
    '<button type="button" aria-pressed="false">Unused</button>'
    '</div>'
)

CHROME = """
html{font-size:16px}
body{display:block;margin:0;padding:16px;background:var(--canvas);color:var(--ink);font:13px/1.45 var(--font-sans)}
h1{font-size:18px;margin:0 0 3px}
.lede{color:var(--head-ink);margin:0 0 12px;max-width:920px;font-size:12px}
.theme-picker{display:flex;gap:6px;margin:0 0 12px}
.theme-picker input{position:absolute;opacity:0;width:0;height:0;pointer-events:none}
.theme-picker label{border:1px solid var(--divider);border-radius:999px;padding:3px 11px;color:var(--head-ink);font-size:11px;cursor:pointer}
.theme-picker input:checked+label{border-color:var(--active-bg);color:var(--active-bg);background:var(--active-flash)}
.pv266-variants{display:grid;gap:12px;max-width:1000px}
.pv266-variant{border:1px solid var(--divider);border-radius:10px;padding:10px 12px 12px}
.pv266-variant h2{font-size:13px;margin:0 0 1px}
.pv266-variant > .pv266-tag{font:10px/1 ui-monospace,monospace;color:var(--active-bg)}
.pv266-variant > .pv266-note{font-size:11px;color:var(--head-ink);margin:3px 0 9px}
.pv266-frame{display:block;border:1px dashed var(--divider);border-radius:8px;padding:10px 12px;margin:0 0 8px}
.pv266-frame > .pv266-cap{display:block;font:9px/1.4 ui-monospace,monospace;color:var(--head-ink);margin-bottom:8px;white-space:nowrap}
.media-library__head-actions{display:flex;align-items:center;gap:8px}
.media-library__sort{position:relative}
.media-library__sort > button{display:inline-flex;align-items:center;gap:7px;padding:8px 12px;min-height:36px;border:1px solid var(--divider);border-radius:8px;background:transparent;color:var(--ink);font-weight:600;font-family:var(--font-sans);cursor:pointer}
.media-library__sort > button svg{width:17px;height:17px;flex:none;color:var(--head-ink)}
"""

OPTIONS = """
/* ---- Option A: the icon buttons join the outline family (Sort's face) ---- */
.pv266-v[data-pv266-v="a"] .media-library__icon-btn{
  background:transparent!important; color:var(--ink)!important;
  font-weight:600!important; font-family:var(--font-sans)!important;
}
.pv266-v[data-pv266-v="a"] .media-library__icon-btn:hover:not(:disabled){
  background:var(--icon-hover-bg)!important; border-color:var(--focus)!important;
}
.pv266-v[data-pv266-v="a"] .media-library__icon-btn:active:not(:disabled){
  background:color-mix(in srgb, var(--ink) 12%, transparent)!important;
  border-color:var(--focus)!important;
}
.pv266-v[data-pv266-v="a"] .media-library__icon-btn:disabled{ opacity:.45; cursor:not-allowed; }
.pv266-v[data-pv266-v="a"] .media-library__chips button{
  font-weight:600!important; font-family:var(--font-sans)!important;
}
.pv266-v[data-pv266-v="a"] .media-library__chips button:not([aria-pressed="true"]):active{
  background:color-mix(in srgb, var(--ink) 12%, transparent)!important;
  border-color:var(--focus)!important;
}
.pv266-v[data-pv266-v="a"] .media-library__chips button:disabled{ opacity:.45; cursor:not-allowed; }

/* ---- Option B: icon buttons keep their fill; only weight and states are added ---- */
.pv266-v[data-pv266-v="b"] .media-library__icon-btn{
  font-weight:600!important; font-family:var(--font-sans)!important;
}
.pv266-v[data-pv266-v="b"] .media-library__icon-btn:active:not(:disabled){
  background:color-mix(in srgb, var(--ink) 12%, var(--canvas))!important;
  border-color:var(--focus)!important;
}
.pv266-v[data-pv266-v="b"] .media-library__icon-btn:disabled{ opacity:.45; cursor:not-allowed; }
.pv266-v[data-pv266-v="b"] .media-library__chips button{
  font-weight:600!important; font-family:var(--font-sans)!important;
}
.pv266-v[data-pv266-v="b"] .media-library__chips button:not([aria-pressed="true"]):active{
  background:color-mix(in srgb, var(--ink) 12%, transparent)!important;
  border-color:var(--focus)!important;
}

/* ---- Option C: pills become part of the outline family's sizing/weight only ---- */
.pv266-v[data-pv266-v="c"] .media-library__icon-btn{
  background:transparent!important; font-weight:600!important; font-family:var(--font-sans)!important;
}
.pv266-v[data-pv266-v="c"] .media-library__icon-btn:active:not(:disabled){
  background:color-mix(in srgb, var(--ink) 12%, transparent)!important;
}
.pv266-v[data-pv266-v="c"] .media-library__chips button{
  font-weight:600!important; font-family:var(--font-sans)!important;
}
"""

LIGHT = """
:root:has(#theme-light:checked){
  --canvas:#F7F5F1;--rail-bg:#EDEAE3;--ink:#1F1F1D;--icon:#222220;
  --icon-hover-bg:rgba(31,31,29,.08);--active-bg:#1C5C3C;--active-ink:#FFFFFF;
  --divider:#D9D6CD;--head-ink:#646357;--focus:#1C5C3C;--active-flash:rgba(28,92,60,.16);
}
html:has(#theme-light:checked) body{background:var(--canvas);color:var(--ink)}
"""

VARIANTS = [
    ('now', 'Today', 'Two families, four gaps',
     'The three icon squares are 42px r9 filled on --canvas, the Sort button beside them is an '
     'outline at 600 — one toolbar, two families. Both the squares and the pills still wear the '
     'browser Arial at weight 400, and neither declares a press or disabled state.'),
    ('a', 'A', 'Icon buttons join the outline family',
     'The squares drop their fill and take Sort’s face: transparent, 1px --divider, 600, the sans '
     'face, an ink press wash and .45 disabled. The toolbar then reads as one family. Pills keep '
     'their shape and chosen fill, but gain 600 and the missing states.'),
    ('b', 'B', 'Keep the filled squares, add the states',
     'The squares stay filled on --canvas — a toolbar may want its tools to sit on a surface — but '
     'take 600, the sans face, a press wash and .45 disabled. Pills gain the same.'),
    ('c', 'C', 'Outline squares, pills untouched',
     'Only the geometry mismatch is fixed: the squares become outlines at 600 so they match Sort; '
     'the pills keep their current weight and states.'),
]

blocks = []
for v, tag, title, note in VARIANTS:
    blocks.append(
        f'<section class="pv266-variant"><h2>{title}</h2><div class="pv266-tag">{tag}</div>'
        f'<p class="pv266-note">{note}</p>'
        f'<div class="pv266-v" data-pv266-v="{v}">'
        f'<div class="pv266-frame"><span class="pv266-cap">media library toolbar</span>{TOOLBAR}</div>'
        f'<div class="pv266-frame"><span class="pv266-cap">file-type filters (Audio is chosen)</span>{CHIPS}</div>'
        f'</div></section>'
    )

html = ('<!doctype html><html lang="en" data-theme="dark"><head><meta charset="utf-8">'
        '<title>Spec 266 — the media library toolbar</title>'
        '<style>' + BASE + CHROME + OPTIONS + LIGHT + '</style></head><body>'
        '<h1>The media library toolbar — two families, four gaps</h1>'
        '<p class="lede">Every card is the product’s own markup. The three icon squares sit beside the '
        'Sort button in the same header; the filter pills are a toggle group, so they keep their pill '
        'shape and chosen fill in every option. Hover and press any control to compare.</p>'
        '<div class="theme-picker"><input type="radio" name="theme" id="theme-dark" checked>'
        '<label for="theme-dark">dark</label><input type="radio" name="theme" id="theme-light">'
        '<label for="theme-light">light</label></div>'
        '<div class="pv266-variants">' + ''.join(blocks) + '</div>'
        '</body></html>')
(HERE / 'media-variants.html').write_text(html)
print(f'wrote {HERE / "media-variants.html"} {len(html)} chars')
