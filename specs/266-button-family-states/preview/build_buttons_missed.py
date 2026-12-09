"""Build the review sheet for the remaining hover-only button-likes.

Every control the audit found with a :hover rule and no matching :active is
shown three ways: Rest, Press · now (the current page: no response), and
Press · wash (the proposed shared press wash over the hover face). The sheet
uses the frozen app CSS so the controls wear their real faces.

The wash is paint-only: an inset shadow, no box, type or scale change.
"""

from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ASSETS = HERE / "assets"
OUT = HERE / "buttons_missed.html"

BASE_CSS = "\n".join((ASSETS / n).read_text() for n in
                    ("tokens.css", "components.css", "generate.css"))

REVIEW_CSS = """
/* ---- review sheet shell ------------------------------------------------- */
:root { --review-wash: rgba(255,255,255,.10); }
html[data-theme="dark"] { --review-wash: rgba(255,255,255,.10); }
body {
  display: block !important; margin: 0 !important; padding: 26px 22px 60px !important;
  background: var(--canvas) !important; color: var(--ink) !important;
  font: 13px/1.45 var(--font-sans, ui-sans-serif, system-ui, sans-serif) !important;
}
.sheet { max-width: 1240px; margin: 0 auto; }
.sheet h1 { font-size: 22px; margin: 0 0 6px; letter-spacing: -.01em; }
.sheet .lede { margin: 0 0 6px; max-width: 1000px; color: var(--head-ink); font-size: 12.5px; }
.sheet .lede code { background: var(--rail-bg); padding: 1px 4px; border-radius: 4px; }
.sheet .legend { display: flex; flex-wrap: wrap; gap: 8px 18px; margin: 12px 0 20px;
  padding: 10px 12px; border: 1px solid var(--divider); border-radius: 9px; background: var(--rail-bg);
  color: var(--head-ink); font-size: 11.5px; }
.sheet .legend b { color: var(--ink); font-weight: 600; }
.swatch { display: inline-block; width: 22px; height: 14px; border: 1px solid var(--divider);
  border-radius: 4px; vertical-align: -2px; background: var(--canvas); }
.swatch.wash { box-shadow: inset 0 0 0 999px var(--review-wash); }
.section { margin: 26px 0 8px; padding-bottom: 5px; border-bottom: 1px solid var(--divider); }
.section h2 { font-size: 15px; margin: 0; }
.section p { margin: 3px 0 0; color: var(--head-ink); font-size: 11.5px; }
.grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; }
.card { min-width: 0; padding: 13px 14px 12px; border: 1px solid var(--divider);
  border-radius: 11px; background: var(--canvas); }
.card h3 { font-size: 13px; margin: 0 0 2px; color: var(--ink); }
.card .meta { margin: 0 0 10px; color: var(--head-ink); font-size: 11px;
  line-height: 1.35; overflow-wrap: anywhere; }
.card .meta code { font: 10.5px/1.3 ui-monospace, SFMono-Regular, Menlo, monospace;
  background: var(--rail-bg); padding: 1px 3px; border-radius: 3px; }
.specs { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 7px; }
.spec { min-width: 0; padding: 7px 7px 6px; border: 1px dashed var(--divider);
  border-radius: 8px; background: var(--rail-bg); }
.spec .cap { margin: 0 0 5px; color: var(--head-ink); font-size: 9px;
  letter-spacing: .04em; text-transform: uppercase; white-space: nowrap;
  overflow: hidden; text-overflow: ellipsis; }
.spec .body { display: flex; align-items: center; justify-content: center;
  min-width: 0; min-height: 34px; }
.spec .body > * { max-width: 100%; }
.spec .body a, .spec .body button, .spec .body label { pointer-events: none; }
.note { margin: 8px 0 0; color: var(--head-ink); font-size: 10.5px; line-height: 1.35; }

/* the proposed press, on the target control itself */
.wash-target { box-shadow: inset 0 0 0 999px var(--review-wash) !important; }
.press-face { border-color: var(--focus) !important; background: var(--icon-hover-bg) !important;
  color: var(--ink) !important; }
.press-face.row-face { background: var(--icon-hover-bg) !important; }
.press-face.link-face { text-decoration: underline !important; text-underline-offset: 3px !important; }

/* ---- fit the app's own controls into the chips --------------------------- */
.spec .editor__kinds { grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 4px; }
.spec .editor__kind { min-height: 32px; font-size: 11.5px; }
.spec .editor__field { min-width: 0; }
.spec .editor__picker-trigger { width: 100%; }
.spec .editor__picker-trigger > span { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.spec .editor__picker-options, .spec .editor__picker-menu { position: static !important;
  display: block !important; width: auto !important; max-width: none !important;
  border: 0 !important; background: transparent !important; box-shadow: none !important;
  padding: 0 !important; }
.spec .editor__picker-option, .spec .editor__songoption { width: 100%; }
.spec .editor__picker-option { padding: 6px 8px; }
.spec .editor__verses { display: flex; flex-wrap: wrap; gap: 3px; justify-content: center; }
.spec .editor__verses label { width: 26px; height: 26px; display: grid; place-items: center;
  border: 1px solid var(--divider); border-radius: 6px; background: var(--canvas);
  color: var(--ink); font-size: 11px; cursor: pointer; }
.spec .editor__verses input { position: absolute; opacity: 0; width: 0; height: 0; }
.spec .editor__verse-actions { position: static; display: inline-flex; gap: 4px; }
.spec .editor__verse-actions button { font-size: 10.5px; height: 24px; }
.spec .choose__item { width: 100%; }
.spec .choose__item > div { min-width: 0; }
.spec .choose__item strong { display: block; font-size: 11.5px; }
.spec .choose__item small { display: block; color: var(--head-ink); font-size: 10px; }
.spec .choose__preview { font-size: 10.5px; height: 26px; }
.spec .preview__tabs { display: flex; gap: 2px; }
.spec .preview__tab { min-width: 24px; height: 24px; font-size: 11px; }
.spec .preview__pdf-controls { min-height: 0; gap: 6px; }
.spec .preview__pdf-controls button { height: 26px; min-width: 26px; font-size: 14px; }
.spec .preview__pdf-controls span { font-size: 10px; }
.spec .screen-mode { width: 100%; }
.spec .screen-mode button { height: 30px; font-size: 10.5px; }
.spec .screen-mode__custom { width: 26px; height: 30px; }
.spec .result-row { padding: 8px 0; }
.spec .result-row__title { font-size: 12.5px; }
.spec .result-row__meta, .spec .result-row__excerpt { font-size: 10.5px; }
.spec .result-more { font-size: 11px; }
.spec .media-entry__tabs { width: 100%; margin: 0; }
.spec .media-entry__tabs button { min-height: 30px; font-size: 11px; }
.spec .media-entry__panel--library { max-height: 96px; overflow: hidden; border: 0; }
.spec .media-entry__panel--library button { padding: 7px 6px; font-size: 10.5px; }
.spec .edit-toast { display: flex; align-items: center; gap: 8px; width: 100%;
  padding: 6px 6px 6px 10px; border: 1px solid var(--divider); border-radius: 8px;
  background: var(--rail-bg); color: var(--ink); font-size: 11px; }
.spec .edit-toast__dismiss { width: 24px; height: 24px; flex: none; }
.spec .entry__jump { font-size: 12.5px; }
.spec .ch__ind, .spec .panel__ind { width: 34px; height: 34px; }
.spec .scroll-pair { display: flex; gap: 4px; }
.spec .editor__date-trigger, .spec .editor__date-clear { font-size: 11px; }
.spec .editor__date-clear { margin-top: 0; }
.spec .editor__date-nav { width: 100%; }
.spec .editor__date-nav h3 { font-size: 11.5px; }
.spec .editor__date-nav button { width: 26px; height: 26px; font-size: 15px; }
.spec .editor__date-day { font-size: 10.5px; }
.spec .editor__date-grid { gap: 2px; }
.spec .editor__date-weekdays { font-size: 9px; margin: 5px 0 2px; }
@media (max-width: 900px) {
  .grid { grid-template-columns: minmax(0, 1fr); }
  .specs { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
"""


def add_target(html: str, selector: str = "button") -> str:
    """Add wash-target/press-face to the first element matching a simple tag or tag.class."""
    tag_part, _, cls_part = selector.partition(".")
    pat = re.compile(rf"<{tag_part}\b([^>]*)>", re.I)

    def repl(m):
        attrs = m.group(1)
        if cls_part:
            cm = re.search(r'class="([^"]*)"', attrs)
            if not cm or cls_part not in cm.group(1).split():
                return m.group(0)
        if 'class="' in attrs:
            attrs = re.sub(r'class="([^"]*)"', r'class="\1 wash-target press-face"', attrs, count=1)
        else:
            attrs += ' class="wash-target press-face"'
        return f"<{tag_part}{attrs}>"

    return pat.sub(repl, html, count=1)


def card(title, meta, rest, wash, note, width="100%"):
    return f"""
    <article class="card" style="max-width:{width}">
      <h3>{title}</h3>
      <p class="meta">{meta}</p>
      <div class="specs">
        <div class="spec"><p class="cap">Rest</p><div class="body">{rest}</div></div>
        <div class="spec"><p class="cap">Press · now</p><div class="body">{rest}</div></div>
        <div class="spec"><p class="cap">Press · wash</p><div class="body">{wash}</div></div>
      </div>
      <p class="note">{note}</p>
    </article>"""


SVG_UP = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
          'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 19V5"/>'
          '<path d="m5 12 7-7 7 7"/></svg>')
SVG_DOWN = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
           'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 5v14"/>'
           '<path d="m19 12-7 7-7-7"/></svg>')
SVG_X = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
         'stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"/></svg>')


def scroll_pair(cls, label):
    return (f'<div class="scroll-pair">'
            f'<button class="{cls}" type="button" aria-label="Scroll up">{SVG_UP}</button>'
            f'<button class="{cls}" type="button" aria-label="Scroll down">{SVG_DOWN}</button>'
            f'</div>')


CARDS = [
    ("Reading rail", "Scroll buttons that hover but have no :active.",
     [
      ("Chapter scroll up/down", "`.ch__ind` · 44×44 · r8 · chapter-list edge",
       scroll_pair("ch__ind", "Chapter scroll"),
       add_target(scroll_pair("ch__ind", "Chapter scroll"), "button"),
       "Both buttons are one component; each presses on its own. The wash is 10% white in dark, 12% ink in light."),
      ("Panel scroll up/down", "`.panel__ind` · 44×44 · r8 · books panel edge",
       scroll_pair("panel__ind", "Panel scroll"),
       add_target(scroll_pair("panel__ind", "Panel scroll"), "button"),
       "Same treatment as the chapter edge; it sits on the panel, not the rail."),
      ("Entry jump link", "`.entry__jump` · inline link · a section title that opens its target",
       '<p><a class="entry__jump" href="#">Ibadah Minggu</a></p>',
       add_target('<p><a class="entry__jump" href="#">Ibadah Minggu</a></p>', "a"),
       "Only appears when a section title has a target; the link is the control, not the row."),
     ]),
    ("Editor", "The entry/slot editor controls that hover but do not press.",
     [
      ("Date trigger and Clear date", "`.editor__date-trigger`, `.editor__date-clear` · 44px field / 12px link · date picker",
       '<div class="editor__field"><button class="editor__date-trigger" type="button">Hari ini</button>'
       '<button class="editor__date-clear" type="button">Clear date</button></div>',
       add_target('<div class="editor__field"><button class="editor__date-trigger" type="button">Hari ini</button>'
                  '<button class="editor__date-clear" type="button">Clear date</button></div>', "button"),
       "The trigger and Clear date share the gap; the specimen washes the trigger. Clear date is a small text button."),
      ("Calendar day", "`.editor__date-day` · 40×40 · date grid",
       '<div class="editor__date-grid">'
       '<button class="editor__date-day" type="button">12</button>'
       '<button class="editor__date-day" type="button">13</button>'
       '<button class="editor__date-day" type="button">14</button>'
       '<button class="editor__date-day" type="button">15</button></div>',
       add_target('<div class="editor__date-grid">'
                  '<button class="editor__date-day" type="button">12</button>'
                  '<button class="editor__date-day" type="button">13</button>'
                  '<button class="editor__date-day" type="button">14</button>'
                  '<button class="editor__date-day" type="button">15</button></div>', "button"),
       "The day is JS-rendered with this class; each day is a separate press target."),
      ("Calendar month/year nav", "`.editor__date-nav button` · 32×32 · date header",
       '<div class="editor__date-nav"><h3>Desember 2026</h3>'
       '<button type="button" aria-label="Previous month">‹</button>'
       '<button type="button" aria-label="Next month">›</button></div>',
       add_target('<div class="editor__date-nav"><h3>Desember 2026</h3>'
                  '<button type="button" aria-label="Previous month">‹</button>'
                  '<button type="button" aria-label="Next month">›</button></div>', "button"),
       "The container is `.editor__date-nav`; the buttons inside are the controls and need the wash."),
      ("Kind chips", "`.editor__kind` · segmented 4-up · Text / Song / Scripture / Media",
       '<div class="editor__kinds">'
       '<button class="editor__kind" type="button" aria-pressed="false">Text</button>'
       '<button class="editor__kind" type="button" aria-pressed="false">Song</button>'
       '<button class="editor__kind" type="button" aria-pressed="false">Scripture</button>'
       '<button class="editor__kind" type="button" aria-pressed="false">Media</button></div>',
       add_target('<div class="editor__kinds">'
                  '<button class="editor__kind" type="button" aria-pressed="false">Text</button>'
                  '<button class="editor__kind" type="button" aria-pressed="false">Song</button>'
                  '<button class="editor__kind" type="button" aria-pressed="false">Scripture</button>'
                  '<button class="editor__kind" type="button" aria-pressed="false">Media</button></div>', "button"),
       "The active chip already gets its selected fill; the press wash sits over whichever chip is pressed."),
      ("Picker trigger", "`.editor__picker-trigger` · 44px · book / chapter / from / to",
       '<div class="editor__row" style="display:flex;gap:8px;align-items:flex-start">'
       '<div class="editor__field" style="flex:1"><label>Chapter</label>'
       '<button class="editor__picker-trigger" type="button"><span>Choose a chapter</span></button></div>'
       '<div class="editor__field" style="flex:1"><label>From verse</label>'
       '<button class="editor__picker-trigger" type="button"><span>Choose a verse</span></button></div></div>',
       add_target('<div class="editor__row" style="display:flex;gap:8px;align-items:flex-start">'
                  '<div class="editor__field" style="flex:1"><label>Chapter</label>'
                  '<button class="editor__picker-trigger" type="button"><span>Choose a chapter</span></button></div>'
                  '<div class="editor__field" style="flex:1"><label>From verse</label>'
                  '<button class="editor__picker-trigger" type="button"><span>Choose a verse</span></button></div></div>', "button"),
       "The book control is a search field, not this trigger; chapter/from/to use the trigger."),
      ("Picker option", "`.editor__picker-option` · listbox row · chapter / verse results",
       '<div class="editor__picker-options" role="listbox" aria-label="Chapters">'
       '<button class="editor__picker-option" type="button" role="option">1</button>'
       '<button class="editor__picker-option" type="button" role="option">2</button>'
       '<button class="editor__picker-option" type="button" role="option">3</button></div>',
       add_target('<div class="editor__picker-options" role="listbox" aria-label="Chapters">'
                  '<button class="editor__picker-option" type="button" role="option">1</button>'
                  '<button class="editor__picker-option" type="button" role="option">2</button>'
                  '<button class="editor__picker-option" type="button" role="option">3</button></div>', "button"),
       "The book results use `.editor__songoption`; both are option rows with the same missing press."),
      ("Song option", "`.editor__songoption` · book row · book picker result",
       '<button class="editor__songoption" type="button">'
       '<span class="book__n">Perempuan</span><span class="book__s">Pegawai ...</span></button>',
       add_target('<button class="editor__songoption" type="button">'
                  '<span class="book__n">Perempuan</span><span class="book__s">Pegawai ...</span></button>', "button"),
       "The book option carries the book name and the alternate translation; press is on the row."),
      ("Verse tiles", "`.editor__verses label` · 26×26 tile · song verse picker",
       '<div class="editor__verses">'
       '<label><input type="checkbox" checked><span>1</span></label>'
       '<label><input type="checkbox"><span>2</span></label>'
       '<label><input type="checkbox"><span>3</span></label>'
       '<label><input type="checkbox"><span>4</span></label></div>',
       add_target('<div class="editor__verses">'
                  '<label><input type="checkbox" checked><span>1</span></label>'
                  '<label><input type="checkbox"><span>2</span></label>'
                  '<label><input type="checkbox"><span>3</span></label>'
                  '<label><input type="checkbox"><span>4</span></label></div>', "label"),
       "The label is the tile; the checkbox is visually hidden. The press sits on the tile, not the input."),
      ("All / Clear", "`.editor__verse-actions button` · small row buttons · verse picker footer",
       '<span class="editor__verse-actions"><button type="button">All</button>'
       '<button type="button">Clear</button></span>',
       add_target('<span class="editor__verse-actions"><button type="button">All</button>'
                  '<button type="button">Clear</button></span>', "button"),
       "The buttons have no class; the real selector is `.editor__verse-actions button`."),
     ]),
    ("Choose", "The Generate chooser's item card and preview button.",
     [
      ("Choose item card", "`.choose__item` · card row · Generate chooser",
       '<div class="choose__item" role="button" tabindex="0" aria-pressed="false">'
       '<div><strong>Ucapan syukur</strong><span>1:1–1:5 · 5 verses</span></div>'
       '<button class="choose__preview" type="button">Preview</button></div>',
       add_target('<div class="choose__item" role="button" tabindex="0" aria-pressed="false">'
                  '<div><strong>Ucapan syukur</strong><span>1:1–1:5 · 5 verses</span></div>'
                  '<button class="choose__preview" type="button">Preview</button></div>', "div.choose__item"),
       "The card is the control; the preview button inside is a separate control and is shown below."),
      ("Preview button", "`.choose__preview` · 30px tall · chooser card footer",
       '<button class="choose__preview" type="button">Preview</button>',
       add_target('<button class="choose__preview" type="button">Preview</button>', "button"),
       "Ghost/outline: hover turns the border to focus and the text to ink. Press needs the wash."),
     ]),
    ("Preview", "The preview dialog's tabs, page controls and screen-mode switch.",
     [
      ("Song verse tabs", "`.preview__tab` · tab strip · preview song",
       '<div class="preview__tabs" role="tablist">'
       '<button class="preview__tab" role="tab" aria-selected="true">1</button>'
       '<button class="preview__tab" role="tab" aria-selected="false">2</button>'
       '<button class="preview__tab" role="tab" aria-selected="false">3</button></div>',
       add_target('<div class="preview__tabs" role="tablist">'
                  '<button class="preview__tab" role="tab" aria-selected="true">1</button>'
                  '<button class="preview__tab" role="tab" aria-selected="false">2</button>'
                  '<button class="preview__tab" role="tab" aria-selected="false">3</button></div>', "button"),
       "The selected tab keeps its selected fill; the wash sits over whichever tab is pressed."),
      ("PDF / slide page controls", "`.preview__pdf-controls button` · 32×32 · prev/next page",
       '<div class="preview__pdf-controls"><button type="button" aria-label="Previous page">←</button>'
       '<span>1 / 10</span><button type="button" aria-label="Next page">→</button></div>',
       add_target('<div class="preview__pdf-controls"><button type="button" aria-label="Previous page">←</button>'
                  '<span>1 / 10</span><button type="button" aria-label="Next page">→</button></div>', "button"),
       "The buttons have no class; the real selector is `.preview__pdf-controls button`."),
      ("Screen-mode switch", "`.screen-mode button` · multi-line / single-screen · preview footer",
       '<div class="screen-mode preview__screen-mode" role="group" aria-label="Screen mode">'
       '<span class="screen-mode__thumb" aria-hidden="true"></span>'
       '<button type="button" data-preview-mode="multi_line" aria-pressed="true">Multi-line</button>'
       '<span class="screen-mode__custom" data-preview-custom tabindex="0" role="status" aria-label="Custom breaks">▦</span>'
       '<button type="button" data-preview-mode="single_screen" aria-pressed="false">Single-screen</button></div>',
       add_target('<div class="screen-mode preview__screen-mode" role="group" aria-label="Screen mode">'
                  '<span class="screen-mode__thumb" aria-hidden="true"></span>'
                  '<button type="button" data-preview-mode="multi_line" aria-pressed="true">Multi-line</button>'
                  '<span class="screen-mode__custom" data-preview-custom tabindex="0" role="status" aria-label="Custom breaks">▦</span>'
                  '<button type="button" data-preview-mode="single_screen" aria-pressed="false">Single-screen</button></div>', "button"),
       "The mode buttons have no class; the real selector is `.screen-mode button`."),
     ]),
    ("Search", "The search result list and its Show-more link.",
     [
      ("Result row", "`.result-row` · full-width row · search result",
       '<a class="result-row" href="#"><span class="result-row__title">Mazmur 23:1</span>'
       '<span class="result-row__meta">TB · 1:1</span>'
       '<span class="result-row__excerpt">SENGAJA TUHAN adalah gembalaku...</span></a>',
       add_target('<a class="result-row" href="#"><span class="result-row__title">Mazmur 23:1</span>'
                  '<span class="result-row__meta">TB · 1:1</span>'
                  '<span class="result-row__excerpt">SENGAJA TUHAN adalah gembalaku...</span></a>', "a"),
       "The current hover underlines the title; the row itself has no press. The wash sits on the row."),
      ("Show more", "`.result-more` · inline link · search results footer",
       '<a class="result-more" href="#">Show more</a>',
       add_target('<a class="result-more" href="#">Show more</a>', "a"),
       "An inline link, not a button; the press is the same wash on the link box."),
     ]),
    ("Media entry", "The media tab switch and the library list rows.",
     [
      ("Media entry tabs", "`.media-entry__tabs button` · 36px tab switch · Upload / Media Library",
       '<div class="media-entry__tabs" role="tablist" aria-label="Choose media source">'
       '<button type="button" role="tab" aria-selected="true">Upload</button>'
       '<button type="button" role="tab" aria-selected="false">Media Library</button></div>',
       add_target('<div class="media-entry__tabs" role="tablist" aria-label="Choose media source">'
                  '<button type="button" role="tab" aria-selected="true">Upload</button>'
                  '<button type="button" role="tab" aria-selected="false">Media Library</button></div>', "button"),
       "The thumb already moves; the non-selected tab gets the icon wash on hover. Press needs the wash."),
      ("Media library list", "`.media-entry__panel--library button` · full-width row · library results",
       '<div class="media-entry__panel--library"><button type="button">Pujian 1</button>'
       '<button type="button">Pujian 2</button></div>',
       add_target('<div class="media-entry__panel--library"><button type="button">Pujian 1</button>'
                  '<button type="button">Pujian 2</button></div>', "button"),
       "The list is JS-rendered; the real selector is the panel's button compound."),
     ]),
    ("Toast", "The editor toast's dismiss icon.",
     [
      ("Toast dismiss", "`.edit-toast__dismiss` · 30×30 · toast header",
       '<div class="edit-toast"><div><strong>Entry saved</strong><span>just now</span></div>'
       f'<button class="edit-toast__dismiss" type="button" aria-label="Dismiss">{SVG_X}</button></div>',
       add_target('<div class="edit-toast"><div><strong>Entry saved</strong><span>just now</span></div>'
                  f'<button class="edit-toast__dismiss" type="button" aria-label="Dismiss">{SVG_X}</button></div>', "button"),
       "The toast is JS-rendered; the dismiss is a 30×30 icon with a hover wash already, no press."),
     ]),
]


def section_html(name, lede, cards):
    body = "\n".join(card(*c) for c in cards)
    return f'<div class="section"><h2>{name}</h2><p>{lede}</p><div class="grid">{body}</div></div>'


HTML = f"""<!doctype html>
<html lang="en" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Remaining hover-only buttons — all states</title>
<style>{BASE_CSS}
{REVIEW_CSS}
</style>
</head>
<body>
<main class="sheet">
  <h1>Remaining hover-only button-likes</h1>
  <p class="lede">This is the pre-change review sheet for the remaining hover-only controls from the audit.
  The app now carries the press wash in <code>components.css</code>/
  <code>generate.css</code>; the <b>Press · now</b> column records the gap the proposal closes.
  <b>Press · wash</b> is the implemented response: the hover face plus a
  paint-only inset wash, 10% white in dark (12% ink in light). No box, type, scale or movement.</p>
  <div class="legend">
    <span><span class="swatch"></span> <b>Rest</b> — as shipped.</span>
    <span><span class="swatch"></span> <b>Press · now</b> — the gap this closes: none.</span>
    <span><span class="swatch wash"></span> <b>Press · wash</b> — proposed response: hover face + inset wash.</span>
    <span><b>22</b> review cards across 7 groups.</span>
  </div>
  {section_html("Reading rail", "The chapter and panel scroll edges, and the entry jump link.", CARDS[0][2])}
  {section_html("Editor", "Date, kind, picker, song-option and verse controls.", CARDS[1][2])}
  {section_html("Choose", "The Generate chooser's card and preview button.", CARDS[2][2])}
  {section_html("Preview", "Song tabs, PDF/slide page controls and the screen-mode switch.", CARDS[3][2])}
  {section_html("Search", "Search result rows and the Show-more link.", CARDS[4][2])}
  {section_html("Media entry", "The media tab switch and the library list rows.", CARDS[5][2])}
  {section_html("Toast", "The editor toast dismiss icon.", CARDS[6][2])}
  <p class="lede" style="margin-top:22px">Excluded: the media upload button and the dock/projector
  controls, which already have their <code>:active</code> rules; the reading entry rows, which are
  containers rather than buttons, and the buttons inside them, which are covered. This sheet is a
  review artifact; the app now carries the press wash in
  <code>components.css</code>/<code>generate.css</code>; the chooser row uses a pressed class
  so it does not follow the Preview button.</p>
</main>
</body>
</html>
"""

OUT.write_text(HTML)
print(f"wrote {OUT} ({OUT.stat().st_size} bytes), "
      f"{sum(len(c[2]) for c in CARDS)} cards across {len(CARDS)} sections")