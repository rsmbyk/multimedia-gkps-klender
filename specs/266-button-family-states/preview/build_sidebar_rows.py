"""Build the sidebar-rows family preview sheet.

The reading panel's list rows (book/service, song, chapter) and the projector's
service-entry list all hover but have no pressed-down response. This sheet shows
each row type at its real box in rest, hover, press and selected+pressed, with
the proposed press wash layered over whatever face the row already has.
"""

from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "sidebar_rows_preview.html"

CSS = """
:root {
  --ink: #1F1F1D; --head-ink: #3A3731; --muted: #6B6860; --line: #DED9CE;
  --canvas: #F4F1EA; --panel: #FFFFFF; --wash: rgba(31,31,29,.08);
  --press: rgba(31,31,29,.12); --selected: #B9D7C9;
  --dark: #161512; --dark-wash: #26231F; --dark-press: rgba(255,255,255,.07);
  --on: #E8E4DC; --quiet: #9A9488;
}
* { box-sizing: border-box; }
body { margin: 0; padding: 22px; background: #0F0E0C; color: var(--on);
  font: 13px/1.45 system-ui, -apple-system, "Segoe UI", sans-serif; }
h1 { font-size: 19px; margin: 0 0 4px; letter-spacing: -.01em; }
.lede { margin: 0 0 18px; max-width: 82ch; color: #B9B3A6; }
.lede code { background: #241F1A; padding: 1px 4px; border-radius: 4px; font-size: 12px; }
.grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; }
.card { background: var(--panel); color: var(--ink); border-radius: 10px; padding: 13px 14px 15px; }
.card h2 { font-size: 14px; margin: 0 0 2px; }
.card .meta { margin: 0 0 11px; color: var(--muted); font-size: 12px; }
.card.dark { background: var(--dark); color: var(--on); }
.card.dark .meta { color: var(--quiet); }
.stack { display: grid; gap: 7px; width: 395px; }
.state-label { font-size: 10.5px; letter-spacing: .04em; text-transform: uppercase;
  color: var(--muted); margin: 0 0 -3px 2px; }
.card.dark .state-label { color: var(--quiet); }

/* the real row faces, copied from the app's components.css / projector.css */
.book, .songrow {
  display: flex; align-items: baseline; justify-content: space-between; gap: 12px;
  min-height: 38px; padding: 7px 10px; border-radius: 9px;
  color: var(--ink); font-size: 14.5px; text-decoration: none;
  background: transparent; transition: background 140ms ease;
}
.book__n { min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.book__s { flex: none; color: var(--muted); font-size: 12.5px; }
.songrow { justify-content: flex-start; }
.songrow__c { flex: none; min-width: 3.4rem; font: 560 13px/1.4 ui-sans-serif, system-ui, sans-serif;
  font-variant-numeric: tabular-nums; }
.songrow__t { min-width: 0; }

.ch-num {
  width: 44px; height: 44px; display: grid; place-items: center; padding: 0;
  border: 0; border-radius: 8px; background: none; color: var(--head-ink);
  font: 590 13px/1 ui-sans-serif, system-ui, sans-serif;
  font-variant-numeric: tabular-nums; text-decoration: none;
}

.entry-list__item {
  display: grid; grid-template-columns: 26px 1fr; gap: 8px; width: 100%;
  min-height: 37px; align-items: center; padding: 7px 16px; border: 0;
  background: none; color: var(--on); text-align: left; font: inherit;
  cursor: pointer;
}
.entry-list__number { color: var(--quiet); font-variant-numeric: tabular-nums; }
.entry-list__meta { display: block; margin-top: 2px; color: var(--quiet); font-size: 10px; }

/* the proposed pressed response: a paint-only overlay, never a box change */
.book[data-state="press"], .songrow[data-state="press"], .ch-num[data-state="press"] {
  box-shadow: inset 0 0 0 999px var(--press);
}
.entry-list__item[data-state="press"] { box-shadow: inset 0 0 0 999px var(--dark-press); }
.entry-list__item[aria-current="true"] { box-shadow: inset 2px 0 var(--quiet); }
.entry-list__item[aria-current="true"][data-state="press"] {
  box-shadow: inset 2px 0 var(--quiet), inset 0 0 0 999px var(--dark-press);
}

/* forced states for the static sheet (the real :hover/:active live in the app) */
.book[data-state="hover"], .songrow[data-state="hover"], .ch-num[data-state="hover"] {
  background: var(--wash);
}
.entry-list__item[data-state="hover"] { background: var(--dark-wash); }
.book[aria-current="true"], .songrow[aria-current="true"], .ch-num[aria-current="true"] {
  background: var(--selected); color: var(--ink);
}
.card.dark .book[aria-current="true"], .card.dark .songrow[aria-current="true"],
.card.dark .ch-num[aria-current="true"] { background: var(--selected); color: var(--ink); }

.row { pointer-events: none; }
"""


def row_block(label, html, state="", current=False):
    attrs = f' data-state="{state}"' if state else ""
    if current:
        attrs += ' aria-current="true"'
    if attrs:
        html = html.replace(">", " " + attrs + ">", 1)
    return f'<p class="state-label">{label}</p><div class="row">{html}</div>' 


def card(title, meta, rows, dark=False):
    body = "".join(row_block(label, html, state, current) for label, html, state, current in rows)
    cls = "card dark" if dark else "card"
    return f'<article class="{cls}"><h2>{title}</h2><p class="meta">{meta}</p><div class="stack">{body}</div></article>'


BOOK = '<a class="book" href="#"><span class="book__n">{text}</span><span class="book__s">6 Des 2026</span></a>'
SONG = ('<a class="songrow" href="#"><span class="songrow__c">1</span>'
        '<span class="songrow__t">{text}</span></a>')
ENTRY = ('<button class="entry-list__item" type="button"><span class="entry-list__number">1</span>'
         '<span>{label}<small class="entry-list__meta">Bait 1, 2</small></span></button>')


def cards():
    return [
        card("Service row", "`.book` · 395 × 38 · r9 · sidebar list", [
            ("Rest", BOOK.format(text="Ibadah Minggu"), "", False),
            ("Hover", BOOK.format(text="Ibadah Minggu"), "hover", False),
            ("Pressed", BOOK.format(text="Ibadah Minggu"), "press", False),
            ("Selected · pressed", BOOK.format(text="Ibadah Minggu"), "press", True),
        ]),
        card("Song row", "`.songrow` · 395 × 38 · r9 · inside the service", [
            ("Rest", SONG.format(text="O Yehowa"), "", False),
            ("Hover", SONG.format(text="O Yehowa"), "hover", False),
            ("Pressed", SONG.format(text="O Yehowa"), "press", False),
            ("Selected · pressed", SONG.format(text="O Yehowa"), "press", True),
        ]),
        card("Chapter chip", "`.ch-num` · 44 × 44 · r8 · Bible list", [
            ("Rest", '<a class="ch-num" href="#">1</a>', "", False),
            ("Hover", '<a class="ch-num" href="#" data-state="hover">1</a>', "", False),
            ("Pressed", '<a class="ch-num" href="#" data-state="press">1</a>', "", False),
            ("Selected · pressed", '<a class="ch-num" href="#" aria-current="true" data-state="press">1</a>', "", False),
        ]),
        card("Service entry", "`.entry-list__item` · 37 min-height · projector cue list", [
            ("Rest", ENTRY.format(label="Pujian"), "", False),
            ("Hover", ENTRY.format(label="Pujian"), "hover", False),
            ("Pressed", ENTRY.format(label="Pujian"), "press", False),
            ("Selected · pressed", ENTRY.format(label="Pujian"), "press", False),
        ], dark=True),
    ]


HTML = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Sidebar rows — pressed family</title>
<style>{CSS}</style>
</head>
<body>
<h1>Sidebar rows</h1>
<p class="lede">These rows answer the pointer on hover but not on press. The proposal is one
paint-only pressed wash on every row — 12% ink on the light rows, 7% white on the projector's dark
list — layered over whatever face the row already has (rest, hover, or the selected green). No scale,
no box or type change; the selected row keeps its selected colour and the press sits on top of it.</p>
<div class="grid">
{''.join(cards())}
</div>
</body>
</html>
"""

OUT.write_text(HTML)
print(f"wrote {OUT} ({OUT.stat().st_size} bytes), {len(cards())} row types")