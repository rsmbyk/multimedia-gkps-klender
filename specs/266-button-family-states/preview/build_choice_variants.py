from pathlib import Path

WT = Path('/home/rsmbyk/.hermes/worktrees/multimedia-gkps-klender/multimedia-gkps-klender-266')
HERE = WT / 'specs/266-button-family-states/preview'
BASE_CSS = '\n'.join((WT / 'static/styles/design' / n).read_text() for n in ('tokens.css', 'components.css', 'generate.css'))

PLUS = ('<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" '
        'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">'
        '<rect x="2.6" y="2.6" width="14.8" height="14.8" rx="3.6" stroke-dasharray="2.8 2.4"/>'
        '<path d="M10 6.8v6.4M6.8 10h6.4"/></svg>')
TARGET = ('<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" '
          'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">'
          '<rect x="2.6" y="2.6" width="14.8" height="14.8" rx="3.6" stroke-dasharray="2.8 2.4"/>'
          '<circle cx="10" cy="10" r="3.6"/><circle cx="10" cy="10" r="1.5" fill="currentColor" stroke="none"/></svg>')
PENCIL = ('<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.7" '
          'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">'
          '<path d="M12.9 3.6l3.5 3.5L7 16.5H3.5V13z"/><path d="M11.4 5.1l3.5 3.5"/></svg>')
CHEVRON = ('<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.7" '
           'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">'
           '<path d="M6 8l4 4 4-4"/></svg>')

CHROME = """
:root{--s-hover:rgba(255,255,255,.09);--s-focus:#7C9CF0;--s-press:rgba(245,243,238,.12)}
html{font-size:16px}
body{display:block;margin:0;padding:16px;background:var(--canvas);color:var(--ink);font:13px/1.45 var(--font-sans)}
h1{font-size:18px;margin:0 0 3px}
.lede{color:var(--head-ink);margin:0 0 10px;max-width:900px;font-size:12px}
.theme-picker{display:flex;gap:6px;margin:0 0 12px}
.theme-picker input{position:absolute;opacity:0;width:0;height:0;pointer-events:none}
.theme-picker label{border:1px solid var(--divider);border-radius:999px;padding:3px 11px;color:var(--head-ink);font-size:11px;cursor:pointer}
.theme-picker input:checked+label{border-color:var(--active-bg);color:var(--active-bg);background:var(--active-flash)}
.variants{display:grid;gap:12px;max-width:900px}
.variant{border:1px solid var(--divider);border-radius:10px;padding:10px 12px 12px}
.variant h2{font-size:13px;margin:0 0 1px}
.variant .tag{font:10px/1 ui-monospace,monospace;color:var(--active-bg)}
.variant .note{font-size:11px;color:var(--head-ink);margin:3px 0 8px}
.vm{border:1px solid var(--divider);border-radius:8px;overflow:hidden}
.vm .g-row{margin-inline:0;padding-inline:12px}
.vm .g-row--slot{position:relative;padding-left:12px;padding-right:12px;display:grid;grid-template-columns:32px minmax(0,1fr) auto;column-gap:0;align-items:center}
.vm .g-row--slot>.slot__mark{position:relative;top:0;left:0;transform:none;grid-column:1;width:20px;height:20px;display:grid;place-items:center;pointer-events:none;color:color-mix(in srgb,var(--focus) 78%,var(--head-ink))}
.vm .g-row--slot>.g-main{grid-column:2}
.vm .g-row--slot>.g-action{grid-column:3;margin-left:12px}
.vm .g-row--slot>.slot__mark>svg{width:100%;height:100%}
/* the preview compares faces, so the real unsettled-row wash is not shown */
.vm .g-row--slot[data-set="false"]{background:transparent!important}
.legend{display:flex;gap:14px;flex-wrap:wrap;margin:0 0 12px;font-size:11px;color:var(--head-ink)}
.legend span{display:inline-flex;align-items:center;gap:6px}
.legend i{width:12px;height:12px;border-radius:4px;display:inline-block}
.legend .fill{background:var(--active-bg)}
.legend .poutline{border:1.5px solid var(--active-bg);background:transparent}
.legend .line{border:1px solid var(--divider)}
/* --- Option A / D: fill encodes row state --- */
.vm[data-v="fill"] .g-row--slot:not([data-set="true"]) .g-action--outline,
.vm[data-v="fillchev"] .g-row--slot:not([data-set="true"]) .g-action--outline{
  background:var(--active-bg)!important;color:var(--active-ink)!important;
  border-color:var(--active-bg)!important;box-shadow:inset 0 0 0 1px var(--active-bg)!important;
}
.vm[data-v="fill"] .g-row--slot:not([data-set="true"]) .g-action--outline:hover:not(:disabled),
.vm[data-v="fillchev"] .g-row--slot:not([data-set="true"]) .g-action--outline:hover:not(:disabled){
  background:var(--p-hover)!important;color:var(--active-ink)!important;
  border-color:var(--p-hover)!important;box-shadow:inset 0 0 0 1px var(--p-hover)!important;
}
.vm[data-v="fill"] .g-row--slot:not([data-set="true"]) .g-action--outline:active:not(:disabled),
.vm[data-v="fillchev"] .g-row--slot:not([data-set="true"]) .g-action--outline:active:not(:disabled){
  background:var(--p-press)!important;color:var(--active-ink)!important;
  border-color:var(--p-press)!important;box-shadow:inset 0 0 0 1px var(--p-press)!important;
}
/* --- Option B: Change is a quiet text action --- */
.vm[data-v="link"] .g-row--slot[data-set="true"] .g-action{
  background:none!important;border-color:transparent!important;color:var(--focus)!important;
  padding-inline:4px!important;text-decoration:underline;text-underline-offset:3px;
}
/* the product paints a pencil on every settled row; this page draws its own per-option
   icon instead, so neutralise that rule here */
.vm .g-row--slot[data-set="true"] .g-action::before{content:none!important}
/* --- Option E: primary-coloured outline Choose, neutral outline + pencil Edit --- */
.vm[data-v="e"] .g-action{display:inline-flex;align-items:center;justify-content:center;gap:5px}
.vm[data-v="e"] .g-row--slot:not([data-set="true"]) .g-action--outline{
  background:transparent!important;color:var(--active-bg)!important;
  border-color:var(--active-bg)!important;box-shadow:none!important;
}
.vm[data-v="e"] .g-row--slot:not([data-set="true"]) .g-action--outline:hover:not(:disabled){
  background:color-mix(in srgb,var(--active-bg) 12%,transparent)!important;
  color:var(--active-bg)!important;border-color:var(--active-bg)!important;
  filter:none!important;-webkit-text-stroke:.2px currentColor!important;
}
.vm[data-v="e"] .g-row--slot:not([data-set="true"]) .g-action--outline:active:not(:disabled){
  background:color-mix(in srgb,var(--active-bg) 22%,transparent)!important;
  color:var(--active-bg)!important;border-color:var(--active-bg)!important;
  filter:none!important;-webkit-text-stroke:0!important;
}
/* --- icon-bearing buttons --- */
.vm[data-v="icons"] .g-action,.vm[data-v="fillchev"] .g-action{
  display:inline-flex;align-items:center;justify-content:center;gap:5px;
}
.vm .g-action svg{width:12px;height:12px;flex:none;stroke-width:1.8px}
.vm .g-action:hover svg{stroke-width:2px}
"""

LIGHT = """
:root:has(#theme-light:checked){
  --canvas:#F7F5F1;--rail-bg:#EDEAE3;--ink:#1F1F1D;--icon:#222220;
  --icon-hover-bg:rgba(31,31,29,.08);--active-bg:#1C5C3C;--active-ink:#FFFFFF;
  --divider:#D9D6CD;--head-ink:#646357;--focus:#1C5C3C;
  --active-flash:rgba(28,92,60,.16);--danger:#B3261E;--link:#1C5C3C;
  --s-hover:rgba(31,31,29,.08);--s-focus:#1C5C3C;--s-press:rgba(31,31,29,.12);
}
html:has(#theme-light:checked) body{background:var(--canvas);color:var(--ink)}
"""


def row(kind, change_icon='', choose_icon='', settled_label='Change'):
    label = settled_label
    if kind == 'settled':
        return (
            '<div class="g-row g-row--slot" data-set="true">'
            f'<span class="slot__mark">{PLUS}</span>'
            '<div class="g-main"><p class="g-label">Fill-in · text</p>'
            '<p class="g-title">Doa Pembuka</p>'
            '<p class="g-value">Umat diminta berdiri</p></div>'
            f'<button class="g-action" type="button" data-slot-action>{change_icon}{label}</button>'
            '</div>'
        )
    return (
        '<div class="g-row g-row--slot" data-set="false" data-choice-row="1" data-choice-count="2">'
        f'<span class="slot__mark">{TARGET}</span>'
        '<div class="g-main"><p class="g-label">Choice · text</p>'
        '<p class="g-title">Penutup</p>'
        '<p class="g-value">2 options</p></div>'
        f'<button class="g-action g-action--outline" type="button" data-choice-open>{choose_icon}Choose</button>'
        '</div>'
    )


VARIANTS = [
    ('baseline', 'Baseline', 'Today', 'Both render with the same outlined face; only the word differs.',
     ('', '')),
    ('fill', 'Option A', 'Fill by row state',
     'Filled = still owed (Set / Choose); outline = settled, revise (Change). The two can never look alike.',
     ('', '')),
    ('link', 'Option B', 'Quiet Change',
     'Change becomes a borderless text action; Choose stays a bordered button.',
     ('', '')),
    ('icons', 'Option C', 'Distinguishing icons',
     'Both stay outlined, but a pencil marks Change and a chevron marks Choose.',
     (PENCIL, CHEVRON)),
    ('fillchev', 'Option D', 'Fill + chevron',
     'Option A, with a chevron on Choose to signal that it opens a chooser.',
     ('', CHEVRON)),
    ('e', 'Option E — chosen', 'Your proposal',
     'Choose keeps the outline shape but carries the primary colour on its border and label; the settled fill-in keeps the neutral outline with a pencil and reads Edit. Set takes the same primary outline as Choose.',
     (PENCIL, '')),
]

sections = []
for v, tag, title, note, (ci, chi) in VARIANTS:
    sections.append(
        f'<section class="variant"><h2>{title}</h2><div class="tag">{tag}</div>'
        f'<p class="note">{note}</p>'
        f'<div class="vm" data-v="{v}">{row("settled", ci, chi, "Edit" if v == "e" else "Change")}{row("choice", ci, chi)}</div>'
        '</section>'
    )

html = (
    '<!doctype html><html lang="en" data-theme="dark"><head><meta charset="utf-8"><title>Spec 266 — Change vs Choose</title>'
    '<style>' + BASE_CSS + CHROME + LIGHT + '</style></head><body>'
    '<h1>Change vs Choose — five ways to tell them apart</h1>'
    '<p class="lede">Each option shows the same two real Generate rows: a settled fill-in row (<b>Change</b>) '
    'and an unsettled choice row (<b>Choose</b>). Rows are drawn on a neutral background so the button faces are '
    'what you compare; the product tints unsettled rows with the danger wash.</p>'
    '<div class="theme-picker"><input type="radio" name="theme" id="theme-dark" checked><label for="theme-dark">dark</label>'
    '<input type="radio" name="theme" id="theme-light"><label for="theme-light">light</label></div>'
    '<div class="legend"><span><i class="fill"></i> filled — action still owed</span>'
    '<span><i class="poutline"></i> primary outline — action still owed</span>'
    '<span><i class="line"></i> neutral outline — settled / revision</span></div>'
    '<div class="variants">' + ''.join(sections) + '</div>'
    '</body></html>'
)
(HERE / 'choice-variants.html').write_text(html)
print(f'wrote {HERE / "choice-variants.html"} {len(html)} chars')
