"""Build the spec-266 gate-1 preview: button families and states only.

Uses real markup fragments and frozen base CSS from 5c8163af. Every specimen
is a real product class; preview-only data-state attributes force the states.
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

FILES = ('tokens.css', 'components.css', 'generate.css', 'obs-dock.css', 'projector.css')
for name in FILES:
    (ASSETS / name).write_bytes(subprocess.check_output(
        ['git', '-C', str(WT), 'show', f'{BASE}:static/styles/design/{name}']))

CAPTURE = """(sels) => {
  const out = {};
  for (const [key, sel] of Object.entries(sels)) {
    const el = document.querySelector(sel);
    out[key] = el ? el.outerHTML : '';
  }
  return out;
}"""
SELS = {
 'search': '.search-home__submit',
 'rail': '.rail__btn',
 'project': '.read__project-btn--primary',
 'add': '.entry__add-btn',
 'danger': '.entry__ctrl--danger',
 'media_icon': '.media-library__icon-btn',
 'chip': '.media-library__chips button',
 'sort': '.media-library__sort > button',
 'dock_icon': '.iconbtn',
 'blank': '#blankBtn',
 'nav': '.navbtn',
 'trans': '.transchip',
 'keys_close': '.keysheet__close',
 'row_edit': '.row-edit',
 'row_delete': '.row-delete',
 'mode': '.screen-mode button',
 'confirm': '.preview__confirm-actions button',
 'audio': '.audio-player__play',
 'video': '.preview__video-play',
 'cue': '.cue-service',
 'cue_bait': '.cue-bait',
 'keys': '.keys',
}

with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    page = b.new_page(viewport={'width':1440,'height':900}, color_scheme='dark')
    cap = {}
    for route in ('/', '/bible/1/1/', '/tatib/328/', '/media-library/', '/obs/dock',
                  '/projector?service=312'):
        page.goto(ORIGIN + route, wait_until='domcontentloaded', timeout=15000)
        page.wait_for_timeout(350)
        for key, value in page.evaluate(CAPTURE, SELS).items():
            if value and not cap.get(key):
                cap[key] = value
    b.close()

base_css = '\n'.join((ASSETS / n).read_text() for n in FILES)
# Projector rules are body-scoped; scope to a specimen wrapper instead.
base_css = base_css.replace('body.projector', '.display-scope')

PROPOSED = """
.after {
  --u-btn-h:38px; --u-btn-r:9px; --u-btn-font:600 13.5px/1.35 var(--font-sans);
  --u-press-wash:var(--icon-hover-bg); --u-focus-w:2px; --u-focus-offset:2px;
  --u-danger-wash:color-mix(in srgb, var(--danger) 10%, transparent);
  --u-primary-hover:color-mix(in srgb, var(--active-bg) 94%, var(--ink));
}
.after button { font-family: var(--font-sans); }

/* Primary / secondary / danger / confirm action families share one contract. */
.after .search-home__submit, .after .read__project-btn--primary,
.after .editor__save, .after .generate__next, .after .g-action,
.after .choose__pick, .after .media-library__dialog-actions button:last-child,
.after .editor__cancel, .after .entry__add-btn, .after .verse-add__btn,
.after .media-library__sort > button, .after .editor__copy-btn,
.after .editor__danger, .after .entry__ctrl--danger,
.after #mediaConfirmRemove, .after .preview__confirm-actions button {
  min-height: var(--u-btn-h); border-radius: var(--u-btn-r);
  font: var(--u-btn-font); border: 1px solid var(--divider);
  padding: 0 16px; transition: background var(--ease), border-color var(--ease), color var(--ease);
}
.after .search-home__submit, .after .read__project-btn--primary,
.after .editor__save, .after .generate__next, .after .g-action,
.after .choose__pick, .after .media-library__dialog-actions button:last-child,
.after .preview__confirm-actions [data-confirm-accept] {
  background: var(--active-bg); border-color: var(--active-bg); color: var(--active-ink);
}
.after .editor__danger, .after .entry__ctrl--danger, .after #mediaConfirmRemove {
  background: transparent; border-color: var(--danger); color: var(--danger);
}
.after [data-state="hover"] { background: var(--icon-hover-bg); border-color: var(--focus); }
.after [data-face="primary"][data-state="hover"] { background: var(--u-primary-hover); border-color: var(--u-primary-hover); }
.after [data-face="danger"][data-state="hover"] { background: var(--u-danger-wash); border-color: var(--danger); }
.after [data-state="pressed"] {
  background-image: linear-gradient(var(--u-press-wash), var(--u-press-wash));
}
.after [data-state="released"] { outline: var(--u-focus-w) solid var(--focus); outline-offset: var(--u-focus-offset); }
.after [data-state="disabled"] { opacity: .45; cursor: not-allowed; }

/* Compact icon controls: one box, but rail and row controls stay pinned. */
.after .iconbtn, .after .media-library__icon-btn, .after .keysheet__close {
  width: 38px; height: 38px; min-height: 38px; border-radius: 9px;
  border: 1px solid var(--divider); background: transparent;
}
.after .iconbtn svg, .after .media-library__icon-btn svg { width: 18px; height: 18px; }
.after .rail__btn { width:44px; height:44px; min-height:44px; border-radius:8px; border:0; }
.after .row-edit, .after .row-delete { width:26px; height:26px; min-height:26px; border-radius:7px; }
.after .row-edit svg, .after .row-delete svg { width:13px; height:13px; }

/* Chips and segmented controls keep their role geometry, share the states. */
.after .media-library__chips button { min-height:30px; border-radius:999px; }
.after .screen-mode button, .after .media-entry__tabs button { min-height:42px; border-radius:9px; }
.after .navbtn { width:38px; height:38px; min-height:38px; border-radius:9px; }
.after .transchip { min-height:38px; border-radius:9px; }
.after #blankBtn { width:38px; height:38px; min-height:38px; border-radius:9px; }

/* Round play and projector HUD keep their role geometry and local palette. */
.after .audio-player__play { width:48px; height:48px; min-height:48px; border-radius:50%; }
.after .preview__video-play { width:34px; height:34px; min-height:34px; border-radius:50%; }
.after .preview__video-overlay-play { position:relative !important; left:auto !important; top:auto !important; transform:none !important; width:58px; height:58px; min-height:58px; border-radius:50%; }
.display-scope .after .cue-service, .display-scope .after .cue-bait,
.display-scope .after .cue-next, .display-scope .after .keys,
.display-scope .after .cue-running { font: 550 13px/1.35 var(--font-sans); }
"""

CHROME = """
html{font-size:16px}
body{display:block;margin:0;padding:18px;background:#100f0c;color:#f5f3ee;font:14px/1.5 ui-sans-serif,system-ui,sans-serif}
h1{font-size:22px;margin:0 0 4px}.lede{color:#9c9a91;margin:0 0 14px;max-width:920px}
.legend{display:flex;gap:7px;flex-wrap:wrap;margin:0 0 16px}.legend span{border:1px solid #3a362f;border-radius:999px;padding:3px 9px;font-size:11px;color:#9c9a91}.legend b{color:#7c9cf0}
.grid{display:grid;grid-template-columns:170px 1fr 1fr;gap:8px;align-items:start}
.head{font-size:11px;letter-spacing:.12em;text-transform:uppercase;color:#9c9a91;padding:5px 8px;border-bottom:1px solid #3a362f}.head.after{color:#7c9cf0;border-bottom-color:#7c9cf0}
.row{display:contents}.label{border:1px solid #3a362f;border-radius:8px;background:#14130f;padding:8px 9px}.label b{display:block;font-size:12px}.label small{display:block;color:#9c9a91;font-size:10px;line-height:1.35;margin-top:3px}
.cell{border:1px solid #3a362f;border-radius:8px;background:#14130f;padding:9px;min-height:58px}.cell.after{border-color:#3c4d74}
.strip{display:flex;align-items:center;gap:6px;flex-wrap:wrap;min-height:38px}.strip button{font-size:12px}.strip svg{width:18px;height:18px;max-width:18px;max-height:18px}.strip .rail__btn svg{width:24px;height:24px;max-width:24px;max-height:24px}.strip .row-edit svg,.strip .row-delete svg{width:13px;height:13px;max-width:13px;max-height:13px}
.states{display:flex;gap:4px;flex-wrap:wrap;margin-top:7px}.states button{min-height:24px!important;padding:0 8px!important;border-radius:999px!important;font-size:10px!important}
.note{color:#9c9a91;font-size:10px;margin-top:5px}.foot{margin-top:14px;color:#9c9a91;font-size:11px}.foot b{color:#f5f3ee}
.strip .search-home__submit{position:static!important;right:auto!important;top:auto!important}
.strip .row-edit,.strip .row-delete{opacity:1!important;pointer-events:auto!important;position:static!important;transform:none!important}
.strip .keysheet__close{margin-left:0!important}
.display-scope button.cue-service,.display-scope button.cue-bait,.display-scope button.keys{width:auto!important;min-width:26px;overflow:visible!important;text-align:center}
.display-scope .cue{position:static;display:flex;height:auto;padding:6px}.display-scope .keys{padding:0 8px}
.after [data-state="pressed"]{box-shadow:none}
.after button:active{transform:none!important;translate:none!important}
"""

def fallback(text, cls='', face='secondary'):
    return f'<button type="button" class="{cls}" data-face="{face}">{text}</button>'

ROWS = [
 ('Primary filled', 'search · project · save · next',
  [cap.get('search', fallback('Search','search-home__submit','primary')),
   cap.get('project', fallback('Project','read__project-btn--primary','primary'))]),
 ('Secondary / outline', 'sort · cancel · add row · copy',
  [cap.get('sort', fallback('Sort','media-library__sort','secondary')),
   cap.get('add', fallback('+ Passage','entry__add-btn','secondary'))]),
 ('Danger / destructive', 'delete entry · remove file',
  [cap.get('danger', fallback('Delete','entry__ctrl--danger','danger')),
   fallback('Remove','media-library__dialog-actions','danger')]),
 ('Compact utility icon', 'dock · media library · keysheet',
  [cap.get('media_icon', fallback('I','media-library__icon-btn','ghost')),
   cap.get('blank', fallback('B','iconbtn','ghost')),
   cap.get('keys_close', fallback('×','keysheet__close','ghost'))]),
 ('Rail navigation', 'left shell rail — pinned role',
  [cap.get('rail', fallback('S','rail__btn','ghost'))]),
 ('Sidebar row controls', 'edit/delete on songbook, song, service rows — pinned role',
  [cap.get('row_edit', fallback('E','row-edit','ghost')),
   cap.get('row_delete', fallback('D','row-delete','danger'))]),
 ('Segmented / mode', 'screen mode · verse tabs · language',
  [cap.get('mode', fallback('Multi-line','screen-mode','secondary')),
   fallback('TB','read__lang','secondary')]),
 ('Chips / toggles', 'media filters · dock transport chips',
  [cap.get('chip', fallback('Images','media-library__chips','secondary')),
   cap.get('nav', fallback('‹','navbtn','secondary')),
   cap.get('trans', fallback('Transfer','transchip','secondary'))]),
 ('Confirm actions', 'preview mode confirm · editor confirm',
  [cap.get('confirm', fallback('Keep custom','preview__confirm-actions','secondary')),
   fallback('Switch','preview__confirm-actions','primary')]),
 ('Round play', 'audio/video controls — pinned circle geometry',
  [cap.get('audio', fallback('▶','audio-player__play','primary')),
   cap.get('video', fallback('▶','preview__video-play','primary'))]),
 ('Projector HUD', 'cue buttons — display-local palette',
  [fallback('Service','cue-service','ghost'),
   fallback('Bait','cue-bait','ghost'),
   fallback('Keys','keys','ghost')]),
]

def cell(markup, after=False):
    states = ('<div class="states">'
              '<button data-state="hover">hover</button>'
              '<button data-state="pressed">press</button>'
              '<button data-state="released">released</button>'
              '<button data-state="disabled">disabled</button></div>') if after else ''
    return f'<div class="cell{" after" if after else ""}"><div class="strip">{"".join(markup)}</div>{states}</div>'

rows = ''
for i, (name, where, items) in enumerate(ROWS):
    display = items
    if i == 10:
        display = ['<div class="display-scope">' + x + '</div>' for x in items]
    rows += ('<div class="row"><div class="label"><b>' + name + '</b><small>' + where + '</small></div>'
             + cell(display) + cell(display, True) + '</div>')

html = ("""<!doctype html><html lang="en" data-theme="dark"><head><meta charset="utf-8">
<title>Spec 266 — button families</title><style>""" + base_css + PROPOSED + CHROME + """</style></head><body>
<h1>Button families — one state contract, no movement</h1>
<p class="lede">Left: base CSS frozen at __BASE__. Right: proposed contract. Specimens use real product classes; the small pills force hover, pressed-down, released and disabled states.</p>
<div class="legend"><span><b>Hover</b> — token face</span><span><b>Press</b> — highlight wash</span><span><b>Released</b> — 2px focus ring</span><span><b>Disabled</b> — opacity .45</span></div>
<div class="grid"><div class="head">Family / where</div><div class="head">Now</div><div class="head after">Proposed</div>""" + rows + """</div>
<p class="foot"><b>Preserved roles:</b> rail 44 × 44 / 8px / 24px; row edit/delete 26 × 26 / 7px / 13px; round play 48/58px circles; projector keeps its display-local palette. No colour literal, no scaling, no movement.</p>
</body></html>""").replace('__BASE__', BASE)
(HERE / 'index.html').write_text(html)
print('wrote', HERE / 'index.html', len(html), 'bytes; captured', len([v for v in cap.values() if v]))
