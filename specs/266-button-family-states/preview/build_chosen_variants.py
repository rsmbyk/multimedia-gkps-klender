from pathlib import Path
import json
import re

WT = Path('/home/rsmbyk/.hermes/worktrees/multimedia-gkps-klender/multimedia-gkps-klender-266')
HERE = WT / 'specs/266-button-family-states/preview'
DATA = json.loads((HERE / 'assets/generate_capture.json').read_text())
BASE = '\n'.join((WT / 'static/styles/design' / n).read_text()
                 for n in ('tokens.css', 'components.css', 'generate.css'))

chooser = DATA['chooser']


def state(markup, pick, chosen, selected):
    tag = re.search(r'<div class="choose__item"[^>]*data-choose-pick="%s"[^>]*>' % pick, markup)
    forced = tag.group(0).replace('data-chosen="true"', 'data-chosen="false"').replace(
        'data-selected="true"', 'data-selected="false"')
    forced = forced.replace('data-chosen="false"', 'data-chosen="%s"' % chosen).replace(
        'data-selected="false"', 'data-selected="%s"' % selected)
    return markup.replace(tag.group(0), forced, 1)


def two_states(markup):
    return state(state(markup, 1951, 'true', 'false'), 1952, 'false', 'true')


CHROME = """
html{font-size:16px}
body{display:block;margin:0;padding:16px;background:var(--canvas);color:var(--ink);font:13px/1.45 var(--font-sans)}
h1{font-size:18px;margin:0 0 3px}
.lede{color:var(--head-ink);margin:0 0 12px;max-width:920px;font-size:12px}
.theme-picker{display:flex;gap:6px;margin:0 0 12px}
.theme-picker input{position:absolute;opacity:0;width:0;height:0;pointer-events:none}
.theme-picker label{border:1px solid var(--divider);border-radius:999px;padding:3px 11px;color:var(--head-ink);font-size:11px;cursor:pointer}
.theme-picker input:checked+label{border-color:var(--active-bg);color:var(--active-bg);background:var(--active-flash)}
.variants{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;max-width:1080px;align-items:start}
.variant{border:1px solid var(--divider);border-radius:10px;padding:10px 12px 12px;min-width:0}
.variant h2{font-size:13px;margin:0 0 1px}
.variant .tag{font:10px/1 ui-monospace,monospace;color:var(--active-bg)}
.variant .note{font-size:11px;color:var(--head-ink);margin:3px 0 8px;min-height:30px}
.vm .choose{width:100%;max-height:none;box-shadow:none;border:1px solid var(--divider)}
.vm .choose__list{padding:8px}
/* the live bar rule ships with the product CSS; every variant starts from no marker */
.vm .choose__item{overflow:visible}
.vm .choose__item::before{opacity:0!important;border-radius:0!important}
.vm .choose__item[data-chosen="true"] .choose__ref{color:var(--ink)!important;font-weight:620!important}
/* show each variant at rest: the live sheet paints a hover wash, which needs a pointer */
.vm .choose__item:hover{background:transparent!important;border-color:var(--divider)!important}

/* A — left accent bar */
.vm[data-v="bar"] .choose__item{position:relative;overflow:hidden}
.vm[data-v="bar"] .choose__item[data-chosen="true"]::before{
  content:"";position:absolute;left:0;top:0;bottom:0;width:3px;
  background:var(--active-bg);opacity:1!important;
}
/* B — the chosen name itself carries the accent */
.vm[data-v="ink"] .choose__item[data-chosen="true"] .choose__ref{color:var(--active-bg);font-weight:700}
/* C — a persistent surface tint, the selection ring doing the pending state */
.vm[data-v="tint"] .choose__item[data-chosen="true"]{background:var(--active-flash)}
.vm[data-v="tint"] .choose__item[data-chosen="true"] .choose__ref{font-weight:650}
.vm[data-v="tint"] .choose__item[data-selected="true"]{background:var(--rail-bg)}
/* D — a trailing dot, out of the way of the action */
.vm[data-v="dot"] .choose__item{position:relative}
.vm[data-v="dot"] .choose__item[data-chosen="true"]::after{
  content:"";position:absolute;right:8px;top:50%;transform:translateY(-50%);
  width:5px;height:5px;border-radius:50%;background:var(--active-bg);
}
.vm[data-v="dot"] .choose__preview{margin-right:10px}
/* E — the accent underline sits under the option's name */
.vm[data-v="rule"] .choose__item[data-chosen="true"] .choose__main{
  box-shadow:inset 0 -2px 0 0 var(--active-bg);padding-bottom:6px;
}
/* F — bar plus the name in the accent ink */
.vm[data-v="barink"] .choose__item{position:relative;overflow:hidden}
.vm[data-v="barink"] .choose__item[data-chosen="true"]::before{
  content:"";position:absolute;left:0;top:0;bottom:0;width:3px;
  background:var(--active-bg);opacity:1!important;
}
.vm[data-v="barink"] .choose__item[data-chosen="true"] .choose__ref{color:var(--active-bg)!important;font-weight:700!important}
"""

LIGHT = """
:root:has(#theme-light:checked){
  --canvas:#F7F5F1;--rail-bg:#EDEAE3;--ink:#1F1F1D;--icon:#222220;
  --icon-hover-bg:rgba(31,31,29,.08);--active-bg:#1C5C3C;--active-ink:#FFFFFF;
  --divider:#D9D6CD;--head-ink:#646357;--focus:#1C5C3C;
  --active-flash:rgba(28,92,60,.16);--danger:#B3261E;--link:#1C5C3C;
}
html:has(#theme-light:checked) body{background:var(--canvas);color:var(--ink)}
"""

VARIANTS = [
    ('none', 'Baseline', 'No marker',
     'Neither option is marked; only the tinted row shows the pending selection.'),
    ('bar', 'A', 'Left accent bar',
     'A 3px bar on the row edge, full inner height, clipped by the row\'s corner. Sits inside the border and adds no column.'),
    ('ink', 'B', 'Name in the accent',
     'The chosen option’s own name takes the primary colour and a heavier weight. Nothing is added to the row.'),
    ('tint', 'C', 'Persistent tint',
     'The chosen row keeps a soft accent wash; the pending selection swaps to the rail tint plus its ring.'),
    ('dot', 'D', 'Trailing dot',
     'A small filled dot at the row’s right edge, clear of the Preview button.'),
    ('rule', 'E', 'Underline under the name',
     'A 2px accent rule under the option’s text only, so it binds to the words rather than the row.'),
    ('barink', 'F — chosen', 'Bar + accent name',
     'The bar runs the row\'s full inner height inside the border, clipped by the corner; the name takes the accent ink. This is the implemented marker.'),
]

sections = []
for v, tag, title, note in VARIANTS:
    sections.append(
        f'<section class="variant"><h2>{title}</h2><div class="tag">{tag}</div>'
        f'<p class="note">{note}</p>'
        f'<div class="vm" data-v="{v}">{two_states(chooser)}</div></section>'
    )

html = (
    '<!doctype html><html lang="en" data-theme="dark"><head><meta charset="utf-8">'
    '<title>Spec 266 — marking the chosen option</title>'
    '<style>' + BASE + CHROME + LIGHT + '</style></head><body>'
    '<h1>Marking the chosen option — six ways without a badge or a tick box</h1>'
    '<p class="lede">Every card is the real chooser with two options: <b>Ops A is chosen</b> and '
    '<b>Ops B is the pending selection</b> (its tint and ring stay the same in every card). '
    'Only the chosen marker changes. The row is still the control, so the pointer is a hand anywhere on it.</p>'
    '<div class="theme-picker"><input type="radio" name="theme" id="theme-dark" checked><label for="theme-dark">dark</label>'
    '<input type="radio" name="theme" id="theme-light"><label for="theme-light">light</label></div>'
    '<div class="variants">' + ''.join(sections) + '</div>'
    '</body></html>'
)
(HERE / 'chosen-variants.html').write_text(html)
print(f'wrote {HERE / "chosen-variants.html"} {len(html)} chars')
