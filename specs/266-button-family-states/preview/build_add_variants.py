from pathlib import Path
import json

WT = Path('/home/rsmbyk/.hermes/worktrees/multimedia-gkps-klender/multimedia-gkps-klender-266')
HERE = WT / 'specs/266-button-family-states/preview'
BASE = '\n'.join((WT / 'static/styles/design' / n).read_text()
                 for n in ('tokens.css', 'components.css', 'generate.css'))

ROW = [
    ('+ Text', ''), ('+ Song', ''), ('+ Passage', ''), ('+ Media', ''),
]
SLOT = [('+ Fill-in', ' entry__add-btn--slot'), ('+ Choice', ' entry__add-btn--slot')]
OPTION = ('+ Add option', ' entry__add-btn--slot')

VERSE_SVG = ('<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.9" '
             'stroke-linecap="round" aria-hidden="true"><path d="M10 4.5v11M4.5 10h11"/></svg>')


def add_verse(head=True):
    cls = 'verse-add__btn verse-add__btn--head' if head else 'verse-add__btn'
    where = 'song page header' if head else 'empty-song invitation'
    host_open = '<span class="read__project">' if head else '<span>'
    return f'<div class="pv266-frame pv266-frame--verse pv266-frame--{where.replace(" ", "-")}">' \
           f'<span class="pv266-cap">{where}</span> {host_open}' \
           f'<button type="button" class="{cls}">{VERSE_SVG}<span>Add verse</span></button></span></div>'


def add_row(option=''):
    plain = ''.join(f'<button type="button" class="entry__add-btn">{t}</button>' for t, _ in ROW)
    slots = ''.join(f'<button type="button" class="entry__add-btn{c}">{t}</button>' for t, c in SLOT)
    return (f'<div class="entry__add" role="group" aria-label="Add after this item"><span class="entry__add-inner">{plain}'
            f'<span class="entry__add-sep" aria-hidden="true"></span>{slots}</span></div>')


def option_row():
    t, c = OPTION
    return f'<p class="slot__add-row"><button type="button" class="entry__add-btn{c}">{t}</button></p>'


CHROME = """
html{font-size:16px}
body{display:block;margin:0;padding:16px;background:var(--canvas);color:var(--ink);font:13px/1.45 var(--font-sans)}
h1{font-size:18px;margin:0 0 3px}
.lede{color:var(--head-ink);margin:0 0 12px;max-width:920px;font-size:12px}
.theme-picker{display:flex;gap:6px;margin:0 0 12px}
.theme-picker input{position:absolute;opacity:0;width:0;height:0;pointer-events:none}
.theme-picker label{border:1px solid var(--divider);border-radius:999px;padding:3px 11px;color:var(--head-ink);font-size:11px;cursor:pointer}
.theme-picker input:checked+label{border-color:var(--active-bg);color:var(--active-bg);background:var(--active-flash)}
.pv266-variants{display:grid;gap:12px;max-width:980px}
.pv266-variant{border:1px solid var(--divider);border-radius:10px;padding:10px 12px 12px}
.pv266-variant h2{font-size:13px;margin:0 0 1px}
.pv266-variant > .pv266-tag{font:10px/1 ui-monospace,monospace;color:var(--active-bg)}
.pv266-variant > .pv266-note{font-size:11px;color:var(--head-ink);margin:3px 0 9px}
.pv266-frame{border:1px dashed var(--divider);border-radius:8px;padding:8px 10px;margin:0 0 8px}
.pv266-frame{display:block}
.pv266-frame > .pv266-cap{font:9px/1.4 ui-monospace,monospace;color:var(--head-ink);margin-bottom:6px;display:block;width:auto;max-width:none;white-space:nowrap;overflow:visible}
.entry__add-inner{display:inline-flex;align-items:center;gap:6px;flex-wrap:wrap}
/* the sep only exists on the real row; keep it visible for review */
.entry__add-sep{width:1px;height:18px;background:var(--divider);display:inline-block}
/* The product's insert row is a 20px seam whose bar is hidden until the entry above is
   hovered. A static preview has to hold it open, or it collapses to nothing. */
.pv266-frame .entry__add{
  height:auto!important; padding:10px 0; position:relative;
}
.pv266-frame .entry__add-inner{
  position:static!important; transform:none!important; opacity:1!important;
  pointer-events:auto!important; justify-content:flex-start;
}
.pv266-frame .entry__add::before{ display:none!important; }
.pv266-frame .entry__add-inner{ height:auto; }
/* Add verse keeps its own two placements; each option below decides whether its face changes. */
.pv266-frame--verse .verse-add__btn{ display:inline-flex }
/* The invitation is a centred flex row on the page; hold it open here. */
.pv266-frame--empty .entry__empty-actions{ margin:0; width:auto; justify-content:flex-start }

/* ---- Option A: one face, weight 600, tint stays the only differentiator ---- */
.pv266-v[data-pv266-v="a"] .entry__add-btn{font-weight:600!important}
.pv266-v[data-pv266-v="a"] .slot__add-row .entry__add-btn--slot{
  border-color:color-mix(in srgb, var(--focus) 42%, var(--divider))!important;
  color:var(--focus)!important; font-weight:600!important; font-size:13px!important;
  padding:5px 10px!important; height:auto!important;
}
/* ---- the empty invitation's tiles join the family in every option ---- */
/* A: dashed, --focus tint on the slot tiles only, matching the insert row */
.pv266-v[data-pv266-v="a"] .entry__empty-btn{
  border-style:dashed!important; background:transparent!important;
}
.pv266-v[data-pv266-v="a"] .entry__empty-btn--slot{
  border-color:color-mix(in srgb, var(--focus) 42%, var(--divider))!important;
}
.pv266-v[data-pv266-v="a"] .entry__empty-btn--slot svg{ color:var(--focus)!important; }
/* Add verse already wears option A's face (dashed --focus, 600); A leaves it untouched. */
/* ---- Option B: one face, tint dropped, weight 600 ---- */
.pv266-v[data-pv266-v="b"] .entry__add-btn{font-weight:600!important}
.pv266-v[data-pv266-v="b"] .entry__add-btn--slot{
  border-color:var(--divider)!important; color:var(--head-ink)!important;
}
/* B: dashed everywhere, tint removed to match the rest of the family */
.pv266-v[data-pv266-v="b"] .entry__empty-btn{
  border-style:dashed!important; border-color:var(--divider)!important;
  background:transparent!important;
}
.pv266-v[data-pv266-v="b"] .entry__empty-btn svg{ color:var(--head-ink)!important; }
.pv266-v[data-pv266-v="b"] .entry__empty-btn--slot{ color:var(--ink)!important; }
.pv266-v[data-pv266-v="b"] .verse-add__btn{
  border-color:var(--divider)!important; border-style:dashed!important;
  color:var(--head-ink)!important;
}
.pv266-v[data-pv266-v="b"] .slot__add-row .entry__add-btn--slot{
  border-color:var(--divider)!important; color:var(--head-ink)!important;
  font-weight:600!important; font-size:13px!important; padding:5px 10px!important; height:auto!important;
}
/* ---- Option C: keep three variants, only unify weight + border ---- */
.pv266-v[data-pv266-v="c"] .entry__add-btn{font-weight:600!important}
/* C: the tint stays, and the tiles take the dashed border but keep their own face */
.pv266-v[data-pv266-v="c"] .entry__empty-btn{ border-style:dashed!important; }
/* C keeps Add verse's tint; only its box and weight are already shared. */
.pv266-v[data-pv266-v="c"] .slot__add-row .entry__add-btn--slot{
  font-weight:600!important; font-size:13px!important; padding:5px 10px!important; height:auto!important;
  border-style:dashed!important;
}
"""

LIGHT = """
:root:has(#theme-light:checked){
  --canvas:#F7F5F1;--rail-bg:#EDEAE3;--ink:#1F1F1D;--icon:#222220;
  --icon-hover-bg:rgba(31,31,29,.08);--active-bg:#1C5C3C;--active-ink:#FFFFFF;
  --divider:#D9D6CD;--head-ink:#646357;--focus:#1C5C3C;
}
html:has(#theme-light:checked) body{background:var(--canvas);color:var(--ink)}
"""

VARIANTS = [
    ('now', 'Today', 'Three faces in one family',
     'The four kinds use a dashed --divider border at weight 500; the two slot kinds tint the dashes and '
     'the text with --focus. + Add option drops the dashes entirely (560 / 12.5px). Add verse matches the '
     'slot kinds. The invitation tiles are solid, canvas-filled, and untinted — a fourth look for the same six kinds.'),
    ('a', 'A', 'One face, the tint is the only difference',
     'All eight dashed, weight 600. + Fill-in and + Choice keep their --focus dashes and ink, '
     'and + Add option joins them — same box, same weight.'),
    ('b', 'B', 'One face, tint removed',
     'All eight identical: dashed --divider border, --head-ink, weight 600. The kind is read from the '
     'row the button belongs to, not from the button’s colour.'),
    ('c', 'C', 'Keep the tint, only unify box and weight',
     'Dashes and the --focus tint stay everywhere; + Add option stops being the odd one out by taking '
     'the same weight and box, keeping its plain --divider dashes. Add verse is already correct.'),
]


EMPTY_ICONS = {
    'Text': '<path d="M4.5 6.5h15M4.5 12h15M4.5 17.5h9"/>',
    'Song': ('<path d="M9 17.4V5.6l10.2-2v11.6"/><circle cx="6.7" cy="17.4" r="2.4"/>'
             '<circle cx="16.9" cy="15.2" r="2.4"/>'),
    'Passage': ('<path d="M12 9.6c-1.6-1.3-3.8-1.9-6.9-1.7v10.4c3.1-.2 5.3.4 6.9 1.7 '
                '1.6-1.3 3.8-1.9 6.9-1.7V7.9c-3.1-.2-5.3.4-6.9 1.7z"/><path d="M12 9.6v10.4"/>'
                '<path d="M12 2.6v4.6M10.1 4.5h3.8"/>'),
    'Media': '<rect x="3.2" y="5.2" width="17.6" height="13.6" rx="2.4"/><path d="M10.4 9.2v5.6l4.6-2.8z"/>',
}
EMPTY_SLOT_ICONS = {
    'Fill-in': ('<rect x="3.4" y="3.4" width="17.2" height="17.2" rx="3" stroke-dasharray="3 2.4"/>'
                '<path d="M12 8.2v7.6M8.2 12h7.6"/>'),
    'Choice': ('<rect x="3.4" y="3.4" width="17.2" height="17.2" rx="3" stroke-dasharray="3 2.4"/>'
               '<circle cx="12" cy="12" r="3.4"/>'),
}


def empty_tile(label, path, slot=False):
    cls = 'entry__empty-btn' + (' entry__empty-btn--slot' if slot else '')
    return (f'<button type="button" class="{cls}" title="Add {label}">'
            f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{path}</svg>'
            f'<span class="sr">Add {label}</span></button>')


def empty_invitation():
    plain = ''.join(empty_tile(k, v) for k, v in EMPTY_ICONS.items())
    slots = ''.join(empty_tile(k, v, slot=True) for k, v in EMPTY_SLOT_ICONS.items())
    return ('<div class="pv266-frame pv266-frame--empty">'
            '<span class="pv266-cap">empty service / template invitation</span>'
            f'<div class="entry__empty-actions">{plain}{slots}</div></div>')


blocks = []
for v, tag, title, note in VARIANTS:
    blocks.append(
        f'<section class="pv266-variant"><h2>{title}</h2><div class="pv266-tag">{tag}</div>'
        f'<p class="pv266-note">{note}</p>'
        f'<div class="pv266-v" data-pv266-v="{v}">'
        f'<div class="pv266-frame"><span class="pv266-cap">the insert row, after an entry</span>{add_row()}</div>'
        f'<div class="pv266-frame"><span class="pv266-cap">inside a choice row</span>{option_row()}</div>'
        f'{add_verse(True)}{add_verse(False)}'
        f'{empty_invitation()}'
        f'</div></section>'
    )

html = ('<!doctype html><html lang="en" data-theme="dark"><head><meta charset="utf-8">'
        '<title>Spec 266 — the insert-here add buttons</title>'
        '<style>' + BASE + CHROME + LIGHT + '</style></head><body>'
        '<h1>The insert-here add family — eight controls plus the invitation tiles</h1>'
        '<p class="lede">Every card uses the product’s own markup. The <b>insert row</b> is what appears '
        'between entries; <b>+ Add option</b> is its sibling inside a choice row. Hover any of them to see '
        'the spec-142 opaque fill.</p>'
        '<div class="theme-picker"><input type="radio" name="theme" id="theme-dark" checked>'
        '<label for="theme-dark">dark</label><input type="radio" name="theme" id="theme-light">'
        '<label for="theme-light">light</label></div>'
        '<div class="pv266-variants">' + ''.join(blocks) + '</div>'
        '</body></html>')
(HERE / 'add-variants.html').write_text(html)
print(f'wrote {HERE / "add-variants.html"} {len(html)} chars')
