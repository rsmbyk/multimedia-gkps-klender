from pathlib import Path
import json
import re

WT = Path('/home/rsmbyk/.hermes/worktrees/multimedia-gkps-klender/multimedia-gkps-klender-266')
HERE = WT / 'specs/266-button-family-states/preview'
DATA = json.loads((HERE / 'assets/generate_capture.json').read_text())
BASE = '\n'.join((WT / 'static/styles/design' / n).read_text() for n in ('tokens.css', 'components.css', 'generate.css'))


def clean(v):
    v = re.sub(r'\sid="[^"]*"', '', v or '')
    v = re.sub(r'\s(?:for|aria-labelledby|aria-describedby|aria-controls|data-preview-for)="[^"]*"', '', v)
    return v.strip()


chooser = clean(DATA['chooser'])
modal = clean(DATA['modal'])

fill_now = '''<div class="g-row g-row--slot" data-set="false">
  <div class="g-main"><p class="g-label">Penutup</p><p class="g-value">No options yet</p></div>
  <button class="g-action" type="button" data-choice-open>Choose</button>
</div>'''
fill_proposed = '''<div class="g-row g-row--slot" data-set="false">
  <div class="g-main"><p class="g-label">Penutup</p><p class="g-value">No options yet</p></div>
  <button class="g-action g-action--outline" type="button" data-choice-open>Choose</button>
</div>'''
fill_set = '''<div class="g-row g-row--slot" data-set="false">
  <div class="g-main"><p class="g-label"> song</p><p class="g-value">Not set</p></div>
  <button class="g-action g-action--outline" type="button" data-slot-action>Set</button>
</div>'''
edit_now = '''<div class="g-row g-row--slot" data-set="true">
  <div class="g-main"><p class="g-label">FILL-IN · TEXT</p><p class="g-value">Tuhan, dengarkanlah kami.</p></div>
  <button class="g-action" type="button" data-slot-action>Change</button>
</div>'''
edit_after = '''<div class="g-row g-row--slot" data-set="true">
  <div class="g-main"><p class="g-label">FILL-IN · TEXT</p><p class="g-value">Tuhan, dengarkanlah kami.</p></div>
  <button class="g-action" type="button" data-slot-action>Edit</button>
</div>'''

chooser_now = chooser
# The chooser already carries the shared tick box and the footer Confirm; the preview
# only forces the two states so both are visible on one page: Ops A chosen, Ops B the
# pending selection.
def choose_state(markup, pick, chosen, selected):
    """Force one option's chosen/selected flags, so the preview shows both at once."""
    tag = re.search(r'<div class="choose__item"[^>]*data-choose-pick="%s"[^>]*>' % pick, markup)
    assert tag, 'option %s not in the capture' % pick
    forced = (tag.group(0)
              .replace('data-chosen="true"', 'data-chosen="false"')
              .replace('data-selected="true"', 'data-selected="false"'))
    forced = (forced.replace('data-chosen="false"', 'data-chosen="%s"' % chosen)
                    .replace('data-selected="false"', 'data-selected="%s"' % selected))
    return markup.replace(tag.group(0), forced, 1)

chooser_proposed = choose_state(chooser, 1951, 'true', 'false')
chooser_proposed = choose_state(chooser_proposed, 1952, 'false', 'true')

PROPOSED = """
/* Revised Generate interaction — preview only. */
.after .g-row--slot[data-set="false"] { background:var(--danger-wash)!important; }
/* the comparison shows each row at rest; the live sheet's hover needs a pointer */
.side .g-row--slot:hover { background:inherit!important; }
.side.after .g-action--outline {
  background:transparent!important; color:var(--active-bg)!important; border-color:var(--active-bg)!important;
}
.side.after .g-action--outline:hover:not(:disabled) { background:color-mix(in srgb,var(--active-bg) 12%,transparent)!important; border-color:var(--active-bg)!important; color:var(--active-bg)!important; }
.side.after .g-action--outline:active:not(:disabled) { background:color-mix(in srgb,var(--active-bg) 22%,transparent)!important; border-color:var(--active-bg)!important; color:var(--active-bg)!important; }
.side.after .g-row--slot[data-set="true"] .g-action::before {
  content:""; width:11px; height:11px; display:inline-block; margin-right:5px; vertical-align:-1px;
  background-color:currentColor;
  -webkit-mask:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 20 20' fill='none' stroke='black' stroke-width='1.7' stroke-linecap='round' stroke-linejoin='round'><path d='M12.9 3.6l3.5 3.5L7 16.5H3.5V13z'/><path d='M11.4 5.1l3.5 3.5'/></svg>") center/contain no-repeat;
  mask:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 20 20' fill='none' stroke='black' stroke-width='1.7' stroke-linecap='round' stroke-linejoin='round'><path d='M12.9 3.6l3.5 3.5L7 16.5H3.5V13z'/><path d='M11.4 5.1l3.5 3.5'/></svg>") center/contain no-repeat;
}
.after .choose__item { cursor:pointer; }
.after .choose__item:hover { background:var(--icon-hover-bg)!important; border-color:var(--focus)!important; }
.after .choose__item.is-chosen {
  border-color:var(--divider)!important; background:transparent!important;
}
.after .choose__item.is-selected {
  border-color:var(--active-bg)!important; background:var(--active-flash)!important;
}
.after .choose__confirm { height:36px; padding:0 14px; border-radius:8px; }
.after .choose__foot { justify-content:flex-end; gap:8px; }
.state-picker{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:3px;margin-top:7px}
.state-picker label{display:block;text-align:center;border:1px solid var(--divider);border-radius:5px;padding:2px 1px;color:var(--head-ink);font-size:8px;cursor:pointer;white-space:nowrap;overflow:hidden}
.state-picker input{position:absolute;opacity:0;width:0;height:0;pointer-events:none}
.state-picker input:checked + label{border-color:var(--active-bg);color:var(--active-bg);background:var(--active-flash)}
"""

CHROME = """
html{font-size:16px}
body{display:block;margin:0;padding:10px;background:var(--canvas);color:var(--ink);font:13px/1.45 var(--font-sans)}
h1{font-size:18px;margin:0 0 2px}.queue{color:var(--active-bg);font-size:9px;margin:0 0 2px}
.lede{color:var(--head-ink);max-width:920px;font-size:10px;margin:0 0 6px}
.theme-picker{display:flex;gap:6px;margin:0 0 6px}.theme-picker input{position:absolute;opacity:0;width:0;height:0}
.theme-picker label{border:1px solid var(--divider);border-radius:999px;padding:2px 9px;color:var(--head-ink);font-size:9px;cursor:pointer}
.theme-picker input:checked + label{border-color:var(--active-bg);color:var(--active-bg);background:var(--active-flash)}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:7px;align-items:start}
.card{border:1px solid var(--divider);border-radius:8px;background:var(--canvas);padding:8px;min-width:0}
.card.wide{grid-column:1/-1}.card h2{font-size:11px;margin:0 0 5px}
.pair{display:grid;grid-template-columns:1fr 1fr;gap:6px}
.side{border:1px solid var(--divider);border-radius:7px;padding:7px;min-width:0;background:var(--rail-bg)}
.side-tag{display:block;font:600 8px/1 ui-monospace,monospace;color:var(--head-ink);margin-bottom:5px}
.side.after{background:var(--canvas)}
.banner{border:1px solid var(--divider);border-radius:9px;padding:9px;background:var(--canvas)}
.banner.pair{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.g-row--slot{-webkit-text-stroke:0!important}
.choose-layer{position:relative!important;inset:auto!important;display:block!important;padding:0!important;background:transparent!important;min-height:0!important}
.choose{width:100%!important;max-height:none!important;overflow:visible!important}
.choose__item{position:relative}
.state-tag{display:inline-block;margin-left:auto;padding:2px 7px;border:1px solid var(--active-bg);border-radius:999px;color:var(--active-bg);font:600 8px/1 ui-sans-serif,system-ui,sans-serif}
.chosen-tag{background:transparent}
.selected-tag{background:var(--active-bg);color:var(--active-ink)}
.note{font:8px/1.35 ui-monospace,monospace;color:var(--head-ink);margin:6px 0 0}
.foot{margin-top:8px;color:var(--head-ink);font-size:9px}.foot b{color:var(--ink)}
"""

LIGHT = """
:root:has(#theme-light:checked) {
  --canvas:#F7F5F1; --rail-bg:#EDEAE3; --ink:#1F1F1D; --divider:#D9D6CD; --head-ink:#646357;
  --active-bg:#1C5C3C; --active-ink:#FFFFFF; --focus:#1C5C3C; --active-flash:rgba(28,92,60,.16);
  --icon-hover-bg:rgba(31,31,29,.08); --danger:#B3261E; --danger-wash:color-mix(in srgb, var(--danger) 12%, transparent);
}
html:has(#theme-light:checked) body{background:var(--canvas);color:var(--ink)}
"""

def picker():
    return '<div class="state-picker"><label>rest</label><label>hover</label><label>press</label><label>disabled</label></div>'

def card(title, body, note, wide=False):
    return (f'<article class="card{" wide" if wide else ""}"><h2>{title}</h2>{body}'
            f'<p class="note">{note}</p></article>')

fill_pair = '<div class="pair"><div class="side now"><span class="side-tag">Now</span>' + fill_now + '</div>' \
            '<div class="side after"><span class="side-tag">Proposed</span>' + fill_proposed + '</div></div>'
set_pair = '<div class="pair"><div class="side now"><span class="side-tag">Now</span>' + fill_set + '</div>' \
           '<div class="side after"><span class="side-tag">Proposed — danger tint</span>' + fill_set + '</div></div>'
edit_pair = '<div class="pair"><div class="side now"><span class="side-tag">Now</span>' + edit_now + '</div>' \
            '<div class="side after"><span class="side-tag">Proposed — Edit + pencil</span>' + edit_after + '</div></div>'
chooser_pair = '<div class="pair"><div class="side now"><span class="side-tag">Now</span>' + chooser_now + '</div>' \
               '<div class="side after"><span class="side-tag">Proposed — row selectable + Confirm</span>' + chooser_proposed + '</div></div>'

html = ('<!doctype html><html lang="en" data-theme="dark"><head><meta charset="utf-8">'
        '<title>Spec 266 — Generate revision</title><style>'+BASE+CHROME+PROPOSED+LIGHT+'</style></head><body>'
        '<h1>Preview 3 revision — Generate actions and chooser</h1>'
        '<p class="queue">Supersedes the filled Choose action in P1; still inside the one spec-266 umbrella.</p>'
        '<p class="lede">Current markup is on the left; the proposed face and interaction are on the right. The chooser markup keeps its real data hooks, with the per-row Choose buttons removed and a footer Confirm added.</p>'
        '<div class="theme-picker"><input type="radio" name="theme" id="theme-dark" checked><label for="theme-dark">dark</label><input type="radio" name="theme" id="theme-light"><label for="theme-light">light</label></div>'
        '<div class="grid">'
        + card('Fill-in choice action', fill_pair, 'Choose and Set both take a primary-coloured outline. The unsettled row gets a danger wash.')
        + card('Unsettled fill-in row', set_pair, 'Set takes the same primary outline as Choose; every data-set="false" row gets the danger wash.')
        + card('Settled fill-in action', edit_pair, 'A settled fill-in reads Edit on the neutral outline, with a pencil; it is no longer called Change.')
        + card('Chooser rows and footer', chooser_pair, 'The whole row is the control: a hand cursor anywhere on it, and a hover wash with the focus border. Ops A is marked chosen by the accent bar and its name in the accent ink; Ops B is the pending selection with the accent tint. No chooser row carries a danger tint. Footer is Cancel then Confirm.', wide=True)
        + '</div>'
        '<p class="foot"><b>Kept:</b> the chooser Cancel hook, Preview buttons, slot keys and label data. <b>Changed:</b> selection moves from a row button to the whole option row; confirmation moves to a single footer button.</p>'
        '</body></html>')
(HERE/'generate.html').write_text(html)
print(f'wrote {HERE / "generate.html"} {len(html)} bytes')
