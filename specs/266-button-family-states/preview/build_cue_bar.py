"""Build the projector cue-bar preview sheet.

Five controls in the corner cue: two 24px icon buttons (service entries, search),
a 22px translation chip, the wide next-entry label and the 34px shortcuts button.
Shows rest / hover / pressed for each, with the icon buttons sharing the same
background wash and the label/text controls sharing the same colour steps.
"""

from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "cue_bar_preview.html"

CSS = """
:root {
  --on: #E8E4DC; --quiet: #514D47; --hover: #817D74; --wash: #2A2722;
  --ink: #1F1D19; --muted: #8E887B; --line: #3A362F; --canvas: #171613;
}
* { box-sizing: border-box; }
body { margin: 0; padding: 22px; background: #100F0D; color: var(--on);
  font: 13px/1.45 system-ui, -apple-system, "Segoe UI", sans-serif; }
h1 { font-size: 19px; margin: 0 0 4px; letter-spacing: -.01em; }
.lede { margin: 0 0 18px; max-width: 80ch; color: #B9B3A6; }
.lede code { background: #241F1A; padding: 1px 4px; border-radius: 4px; font-size: 12px; }
.grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; }
.card { background: #1B1916; border: 1px solid var(--line); border-radius: 10px; padding: 13px 14px 14px; }
.card h2 { font-size: 14px; margin: 0 0 2px; }
.card .meta { margin: 0 0 10px; color: var(--muted); font-size: 12px; }
.stage { display: flex; align-items: center; justify-content: center; min-height: 96px;
  padding: 16px; border-radius: 8px; background: var(--canvas); border: 1px solid #241F1A; }
.stage.wide { justify-content: flex-start; }
.stage .cue { display: inline-flex; align-items: center; gap: 10px; }
.stage .cue.wide { width: 100%; justify-content: flex-start; }

/* the real component rules, with the two gaps closed for the proposal */
.cue-service, .cue-find, .keys {
  appearance: none; display: inline-flex; align-items: center; justify-content: center;
  flex: 0 0 24px; width: 24px; height: 24px; margin: 0; padding: 0;
  border: 0; border-radius: 5px; background: none; color: inherit; cursor: pointer;
  transition: color 120ms ease, background-color 120ms ease;
}
.keys { flex: 0 0 34px; width: 34px; }
.cue-translation {
  appearance: none; display: inline-flex; align-items: center; justify-content: center;
  width: 22px; height: 24px; margin: 0; padding: 0; border: 0; border-radius: 5px;
  background: none; color: inherit; font: inherit; font-size: 11px; cursor: pointer;
  transition: color 140ms ease;
}
.cue-service svg, .cue-find svg, .keys svg { display: block; width: 19px; height: 19px; }
.cue-service:hover, .cue-find:hover, .keys:hover { color: var(--hover); background: var(--wash); }
.cue-service:active, .cue-find:active, .keys:active { color: var(--on); background: var(--wash); }
.cue-service:focus-visible, .cue-find:focus-visible, .keys:focus-visible {
  outline: 1px solid var(--on); outline-offset: 3px;
}
.cue-translation:hover, .cue-next:hover { color: var(--hover); }
.cue-translation:active, .cue-next:active { color: var(--on); }
.cue-translation:focus-visible, .cue-next:focus-visible { outline: 1px solid var(--on); outline-offset: 3px; }

.cue-next {
  appearance: none; border: 0; margin: 0; padding: 0; background: transparent;
  color: inherit; font: inherit; line-height: inherit; cursor: pointer;
  transition: color 140ms ease, background-color 140ms ease;
}
.cue-next:hover { color: var(--hover); background: var(--wash); }
.cue-next:active { color: var(--on); background: var(--wash); }

.cue-next { display: inline-flex; align-items: center; gap: .18em; margin-left: .26em; white-space: nowrap; }
.cue-next .arrow { display: inline-flex; }

/* the three-state strip */
.strip { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 8px;
  margin-top: 12px; padding-top: 11px; border-top: 1px solid var(--line); }
.state { text-align: center; min-width: 0; }
.state > span { display: block; font-size: 11px; color: var(--muted); margin-bottom: 7px; }
.state button { margin: 0 auto; }
.strip button { pointer-events: none; }

.strip .cue-service, .strip .cue-find, .strip .keys { background: transparent; color: var(--quiet); }
.strip .cue-service[data-state="hover"], .strip .cue-find[data-state="hover"],
.strip .keys[data-state="hover"] { background: var(--wash); color: var(--hover); }
.strip .cue-service[data-state="press"], .strip .cue-find[data-state="press"],
.strip .keys[data-state="press"] { background: var(--wash); color: var(--on); }
.strip .cue-translation[data-state="hover"] { background: transparent; color: var(--hover); }
.strip .cue-translation[data-state="press"] { background: transparent; color: var(--on); }
.strip .cue-translation[data-state="rest"] { background: transparent; color: var(--quiet); }
.strip .cue-next[data-state="hover"] { background: var(--wash); color: var(--hover); }
.strip .cue-next[data-state="press"] { background: var(--wash); color: var(--on); }
.strip .cue-next[data-state="rest"] { background: transparent; color: var(--quiet); }
"""

CONTROLS = [
    {"title": "Service entries", "cls": "cue-service", "meta": "24 × 24 · r5 · icon button",
     "inner": '<svg aria-hidden="true"><use href="#service-list-icon"></use></svg>', "label": "Service entries"},
    {"title": "Passage or song search", "cls": "cue-find", "meta": "24 × 24 · r5 · icon button",
     "inner": '<svg aria-hidden="true"><use href="#search-icon"></use></svg>', "label": "Passage or song search"},
    {"title": "Flip passage translation", "cls": "cue-translation", "meta": "22 × 24 · text chip",
     "inner": '<span>TB</span>', "label": "Flip passage translation"},
    {"title": "Go to next entry", "cls": "cue-next", "meta": "wide label · arrow + entry name",
     "inner": '<span class="arrow" aria-hidden="true">→</span><span>Entry name</span>', "label": "Go to next entry", "wide": True},
    {"title": "Shortcuts", "cls": "keys", "meta": "34 × 24 · icon button",
     "inner": '<svg aria-hidden="true"><use href="#kbd"></use></svg>', "label": "Shortcuts"},
]

def state_html(c):
    out = []
    for key, label in (("rest", "Rest"), ("hover", "Hover"), ("press", "Pressed")):
        out.append(f'<div class="state"><span>{label}</span>'
                   f'<button type="button" class="{c["cls"]}" data-state="{key}" '
                   f'aria-label="{label} state">{c["inner"]}</button></div>')
    return "".join(out)

def card(c):
    stage_cls = "stage wide" if c.get("wide") else "stage"
    return f"""
<article class="card">
  <h2>{c['title']}</h2>
  <p class="meta">{c['meta']}</p>
  <div class="{stage_cls}"><span class="cue"><button type="button" class="{c['cls']}" aria-label="{c['label']}">{c['inner']}</button></span></div>
  <div class="strip">{state_html(c)}</div>
</article>"""


HTML = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Projector cue bar — five controls</title>
<style>{CSS}</style>
</head>
<body>
<svg width="0" height="0" style="position:absolute" aria-hidden="true">
  <symbol id="kbd" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">
    <rect x="2" y="5" width="20" height="14" rx="2"/>
    <path d="M6 9h.01M10 9h.01M14 9h.01M18 9h.01M8 12h.01M12 12h.01M16 12h.01M7 15h10" stroke-width="2.4"/>
  </symbol>
  <symbol id="service-list-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round">
    <path d="M9 6h11M9 12h11M9 18h11"/>
    <path d="M4 6h.01M4 12h.01M4 18h.01" stroke-width="2.4"/>
  </symbol>
  <symbol id="search-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">
    <circle cx="10.5" cy="10.5" r="6.2"/><path d="m15.2 15.2 4.6 4.6"/>
  </symbol>
</svg>
<h1>Projector cue bar</h1>
<p class="lede">The five controls in the corner cue. The two 24px icon buttons already share the
<code>#2A2722</code> wash and the <code>#817D74</code> hover; the 34px shortcuts button had no hover or press
at all, and the translation chip neither. The label and the chip stay colour-only by design — an icon gets
the wash, a word gets the colour. Press is the same wash with <code>var(--on)</code> ink; no scale, no box change.</p>
<div class="grid">
{''.join(card(c) for c in CONTROLS)}
</div>
</body>
</html>
"""

OUT.write_text(HTML)
print(f"wrote {OUT} ({OUT.stat().st_size} bytes), {len(CONTROLS)} controls")