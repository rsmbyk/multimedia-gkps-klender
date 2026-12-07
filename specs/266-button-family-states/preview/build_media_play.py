"""Build the media-play-controls preview sheet.

The sheet uses the real component classes and the real declarations from
components.css / projector.css / generate.css. Each control is shown in its real
context, then four labelled state specimens (rest, hover, pressed, disabled).
"""

from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "media_play_family.html"

CSS = """
:root {
  --active-bg: #1C5C3C;
  --active-ink: #FFFFFF;
  --p-hover: #3D7357;
  --p-press: #1D412E;
  --ink: #1F1D19;
  --muted: #6B675E;
  --line: #D9D6CD;
  --canvas: #FFFFFF;
  --stage-light: #F7F6F2;
  --stage-dark: #171613;
}
* { box-sizing: border-box; }
body {
  margin: 0; padding: 22px;
  background: #F6F5F1; color: var(--ink);
  font: 13px/1.45 system-ui, -apple-system, "Segoe UI", sans-serif;
}
h1 { font-size: 19px; margin: 0 0 4px; letter-spacing: -.01em; }
.lede { margin: 0 0 18px; max-width: 78ch; color: #4A463E; }
.lede code { background: #ECEAE3; padding: 1px 4px; border-radius: 4px; font-size: 12px; }
.grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; }
.card {
  background: var(--canvas); border: 1px solid var(--line); border-radius: 10px;
  padding: 13px 14px 14px;
}
.card h2 { font-size: 14px; margin: 0 0 2px; }
.card .meta { margin: 0 0 10px; color: var(--muted); font-size: 12px; }
.stage {
  display: flex; align-items: center; justify-content: center;
  min-height: 132px; padding: 18px; border-radius: 8px;
  border: 1px solid #E5E2DA;
}
.stage.light { background: var(--stage-light); }
.stage.dark { background: var(--stage-dark); border-color: #2A2822; }
.stage .frame {
  position: relative; display: flex; align-items: center; justify-content: center;
  width: 100%; max-width: 420px; aspect-ratio: 16 / 9;
  background: #171613; border-radius: 6px; overflow: hidden;
}
.stage .frame::after {
  content: ""; position: absolute; inset: 0;
  background: repeating-linear-gradient(115deg, #0000 0 14px, #ffffff05 14px 15px);
  pointer-events: none;
}
.stage .bar { width: 100%; max-width: 420px; }
.stage .caption { font-size: 11px; color: var(--muted); margin-top: 8px; text-align: center; }
.stage.dark .caption { color: #8E887B; }

/* real component rules (declarations copied verbatim from the app CSS) */
.audio-player__play {
  position: relative; flex: 0 0 48px; width: 48px; height: 48px;
  border: 0; border-radius: 50%; background: var(--active-bg); color: var(--active-ink);
  cursor: pointer; transition: background 150ms ease;
}
.audio-player__play::before {
  content: ""; position: absolute; left: 20px; top: 16px;
  border-left: 12px solid currentColor; border-top: 8px solid transparent; border-bottom: 8px solid transparent;
}
.audio-player__play:hover { background: var(--p-hover); }
.audio-player__play:active:not(:disabled) { background: var(--p-press); }
.audio-player__play:disabled { opacity: .45; cursor: not-allowed; }

.preview__video-overlay-play, .preview__video-play {
  position: relative; flex: 0 0 auto; border: 0; border-radius: 50%;
  background: #514f48; color: #ddd8cd; cursor: pointer;
  transition: background 150ms ease;
}
.preview__video-overlay-play {
  position: absolute; left: 50%; top: 50%;
  width: 58px; height: 58px; transform: translate(-50%, -50%);
}
.preview__video-play { width: 34px; height: 34px; }
.preview__video-overlay-play:hover, .preview__video-play:hover { background: #68635b; }
.preview__video-overlay-play:active:not(:disabled), .preview__video-play:active:not(:disabled) { background: #45433d; }
.preview__video-overlay-play:disabled, .preview__video-play:disabled { opacity: .45; cursor: not-allowed; }
.preview__video-overlay-play::before, .preview__video-play::before {
  content: ""; position: absolute; left: 50%; top: 50%; transform: translate(-42%, -50%);
  border-left: 12px solid currentColor; border-top: 8px solid transparent; border-bottom: 8px solid transparent;
}
.preview__video-play::before { border-left-width: 9px; border-top-width: 6px; border-bottom-width: 6px; }

.screen__audio-play {
  position: relative; flex: 0 0 48px; width: 48px; height: 48px;
  border-radius: 50%; background: #514f48; color: #ddd8cd; cursor: pointer;
  transition: background 150ms ease;
}
.screen__audio-play::before {
  content: ""; position: absolute; left: 20px; top: 16px;
  border-left: 12px solid currentColor; border-top: 8px solid transparent; border-bottom: 8px solid transparent;
}
.screen__audio-play:hover { background: #68635b; }
.screen__audio-play:active:not(:disabled) { background: #45433d; }
.screen__audio-play:disabled { opacity: .45; cursor: not-allowed; }

.screen__video-play {
  position: relative; z-index: 1; flex: 0 0 58px; width: 58px; height: 58px;
  border-radius: 50%; background: #514f48; color: #ddd8cd; cursor: pointer;
  transition: background 150ms ease;
}
.screen__video-play::before {
  content: ""; position: absolute; left: 50%; top: 50%; transform: translate(-42%, -50%);
  border-left: 12px solid currentColor; border-top: 8px solid transparent; border-bottom: 8px solid transparent;
}
.screen__video-play:hover { background: #68635b; }
.screen__video-play:active:not(:disabled) { background: #45433d; }
.screen__video-play:disabled { opacity: .45; cursor: not-allowed; }

/* component chrome used by the stages */
.audio-player { display: flex; align-items: center; gap: 14px; width: 100%; }
.audio-player .timeline { flex: 1 1 auto; min-width: 0; }
.audio-player .filename {
  margin-bottom: 8px; font-size: 12px; font-weight: 600; white-space: nowrap;
  overflow: hidden; text-overflow: ellipsis;
}
.audio-player .seek { height: 6px; border-radius: 8px; background: #D9D6CD; }
.audio-player .seek span { display: block; width: 38%; height: 100%; border-radius: inherit; background: var(--active-bg); }
.audio-player .times { display: flex; justify-content: flex-end; gap: 5px; margin-top: 6px; font-size: 11px; color: var(--muted); }
.screen__audio-player { display: flex; flex-direction: column; align-items: center; gap: 10px; width: 100%; }
.screen__audio-player .track { width: 100%; }
.screen__audio-seek { height: 6px; border-radius: 8px; background: #34312B; }
.screen__audio-seek span { display: block; width: 38%; height: 100%; border-radius: inherit; background: #8E887B; }
.screen__audio-times { font-size: 12px; color: #8E887B; text-align: center; }

/* the four-state strip */
.strip {
  display: grid; grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 8px; margin-top: 12px; padding-top: 11px; border-top: 1px solid var(--line);
}
.state { text-align: center; min-width: 0; }
.state > span { display: block; font-size: 11px; color: var(--muted); margin-bottom: 7px; }
.state button { margin: 0 auto; }
.strip .preview__video-overlay-play,
.strip .screen__video-play { position: static; transform: none; }
.strip .preview__video-play, .strip .screen__audio-play { position: static; }

/* forced state handles, same declarations as the real rules */
.strip .audio-player__play[data-state="hover"] { background: var(--p-hover); }
.strip .audio-player__play[data-state="press"] { background: var(--p-press); }
.strip .preview__video-overlay-play[data-state="hover"],
.strip .preview__video-play[data-state="hover"],
.strip .screen__audio-play[data-state="hover"],
.strip .screen__video-play[data-state="hover"] { background: #68635b; }
.strip .preview__video-overlay-play[data-state="press"],
.strip .preview__video-play[data-state="press"],
.strip .screen__audio-play[data-state="press"],
.strip .screen__video-play[data-state="press"] { background: #45433d; }
.strip button[data-state="disabled"] { opacity: .45; cursor: not-allowed; }
.strip button { pointer-events: none; }
"""

CONTROLS = [
    {
        "title": "Reading preview · audio play",
        "meta": "48 × 48 · filled-primary #1C5C3C · press #1D412E",
        "stage": """
<div class="audio-player">
  <button type="button" class="audio-player__play" aria-label="Play audio"></button>
  <div class="timeline">
    <div class="filename">Sermon 01 · 00:00</div>
    <div class="seek"><span></span></div>
    <div class="times"><span>0:00</span><span>/</span><span>0:00</span></div>
  </div>
</div>""",
        "states": [("rest", "Rest", "audio-player__play", ""), ("hover", "Hover", "audio-player__play", "hover"),
                   ("press", "Pressed", "audio-player__play", "press"), ("disabled", "Disabled", "audio-player__play", "disabled")],
    },
    {
        "title": "Reading preview · video overlay",
        "meta": "58 × 58 · grey #514F48 · hover #68635B · press #45433D",
        "stage": """
<div class="frame">
  <button type="button" class="preview__video-overlay-play" aria-label="Play video"></button>
</div>""",
        "states": [("rest", "Rest", "preview__video-overlay-play", ""), ("hover", "Hover", "preview__video-overlay-play", "hover"),
                   ("press", "Pressed", "preview__video-overlay-play", "press"), ("disabled", "Disabled", "preview__video-overlay-play", "disabled")],
    },
    {
        "title": "Reading preview · video control",
        "meta": "34 × 34 · grey #514F48 · hover #68635B · press #45433D",
        "stage": """
<div class="bar" style="display:flex;align-items:center;gap:12px">
  <button type="button" class="preview__video-play" aria-label="Play video"></button>
  <div style="flex:1;height:18px;display:flex;align-items:center">
    <div style="flex:1;height:6px;border-radius:8px;background:#D9D6CD"><span style="display:block;width:38%;height:100%;border-radius:inherit;background:#1C5C3C"></span></div>
  </div>
  <span style="font-size:11px;color:#6B675E">0:00 / 0:00</span>
</div>""",
        "states": [("rest", "Rest", "preview__video-play", ""), ("hover", "Hover", "preview__video-play", "hover"),
                   ("press", "Pressed", "preview__video-play", "press"), ("disabled", "Disabled", "preview__video-play", "disabled")],
    },
    {
        "title": "Projector · audio play",
        "meta": "48 × 48 · grey #514F48 · hover #68635B · press #45433D",
        "stage": """
<div class="screen__audio-player">
  <span class="screen__audio-play" aria-label="Play audio"></span>
  <div class="track"><div class="screen__audio-seek"><span></span></div></div>
  <div class="screen__audio-times">0:00 / 0:00</div>
</div>""",
        "dark": True,
        "states": [("rest", "Rest", "screen__audio-play", ""), ("hover", "Hover", "screen__audio-play", "hover"),
                   ("press", "Pressed", "screen__audio-play", "press"), ("disabled", "Disabled", "screen__audio-play", "disabled")],
    },
    {
        "title": "Projector · video play",
        "meta": "58 × 58 · grey #514F48 · hover #68635B · press #45433D",
        "stage": """
<div class="frame">
  <span class="screen__video-play" aria-label="Play video"></span>
</div>""",
        "dark": True,
        "states": [("rest", "Rest", "screen__video-play", ""), ("hover", "Hover", "screen__video-play", "hover"),
                   ("press", "Pressed", "screen__video-play", "press"), ("disabled", "Disabled", "screen__video-play", "disabled")],
    },
    {
        "title": "Projector · video control bar (not a button)",
        "meta": "seek + time only · display:none in the projector, so there is no sixth play",
        "stage": """
<div class="bar" style="display:flex;align-items:center;gap:12px">
  <div style="flex:1;height:6px;border-radius:8px;background:#34312B"><span style="display:block;width:38%;height:100%;border-radius:inherit;background:#8E887B"></span></div>
  <span style="font-size:11px;color:#8E887B">0:00 / 0:00</span>
</div>""",
        "dark": True,
        "states": [],
    },
]


def state_html(entry, state, label, cls, kind):
    disabled = ' disabled' if kind == "disabled" else ""
    return (
        f'<div class="state"><span>{label}</span>'
        f'<button type="button" class="{cls}" data-state="{kind}"{disabled} aria-label="{label} state"></button>'
        f"</div>"
    )


def card(entry):
    stage_cls = "stage dark" if entry.get("dark") else "stage light"
    states = "".join(state_html(entry, k, l, c, k) for k, l, c, k in entry["states"])
    strip = f'<div class="strip">{states}</div>' if states else '<p class="meta" style="margin:12px 0 0">No state strip — this element has no play button.</p>'
    return f"""
<article class="card">
  <h2>{entry['title']}</h2>
  <p class="meta">{entry['meta']}</p>
  <div class="{stage_cls}">{entry['stage']}</div>
  {strip}
</article>"""


HTML = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Media play controls — reading preview and projector</title>
<style>{CSS}</style>
</head>
<body>
<h1>Media play controls</h1>
<p class="lede">The five distinct play buttons across the reading preview and the projector, each shown in its real context
then in four forced states: <strong>rest</strong>, <strong>hover</strong>, <strong>pressed down</strong> and <strong>disabled</strong>.
Pressed is a deeper fill, never a scale; the box is the same size in every state. The reading audio play keeps the
filled-primary face because its page is light; the four grey plays are the dark media stages.
The projector video has one play (the overlay); its control bar is <code>display: none</code> in the projector, so
there is no sixth button there.</p>
<div class="grid">
{''.join(card(c) for c in CONTROLS)}
</div>
</body>
</html>
"""

OUT.write_text(HTML)
print(f"wrote {OUT} ({OUT.stat().st_size} bytes), {len(CONTROLS)} controls")