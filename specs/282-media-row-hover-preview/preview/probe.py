"""Live-preview measurements for spec 282 (Media Library file rows).

Runs against a Django dev server (DJANGO_DEVELOPMENT_MODE=true) with the
companion mocked at the Playwright route layer, mirroring
tests/e2e/test_media_library.py's companion patterns. Prints one JSON object
per measurement set. Run before (shipped layout) and after (candidate rules
in the worktree) and record both in spec.md's UI/UX section.

Usage:
  DJANGO_DEVELOPMENT_MODE=true <venv>/python manage.py runserver 127.0.0.1:8767 --noreload
  <venv>/python specs/282-media-row-hover-preview/preview/probe.py [base_url] [after|before]
"""
import base64
import json
import sys
from datetime import datetime, timedelta, timezone

from playwright.sync_api import sync_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8767"
LABEL = sys.argv[2] if len(sys.argv) > 2 else "run"

PDF_SHA = "a" * 64
IMG_SHA = "b" * 64
AUD_SHA = "c" * 64
FILES = [
    {"sha256": PDF_SHA, "name": "notes.pdf", "family": "pdf", "size": 2048,
     "uploaded_at": "2026-10-17T12:00:00+00:00", "unused_since": None, "delete_at": None},
    {"sha256": IMG_SHA, "name": "photo.jpg", "family": "image", "size": 4096,
     "uploaded_at": "2026-10-17T12:00:00+00:00", "unused_since": None, "delete_at": None},
    {"sha256": AUD_SHA, "name": "hymn.mp3", "family": "audio", "size": 8192,
     "uploaded_at": "2026-10-17T12:00:00+00:00", "unused_since": None, "delete_at": None},
]
PNG_1PX = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII="
)


def mock_companion(page):
    def companion(route):
        url = route.request.url
        origin = BASE
        if url.endswith("/status"):
            payload = {"connection": "connected", "file_count": len(FILES),
                       "total_size": 14336, "retention": "30", "write_token": "test-token"}
            route.fulfill(status=200, content_type="application/json",
                          body=json.dumps(payload),
                          headers={"Access-Control-Allow-Origin": origin})
        elif url.endswith("/files") or url.endswith("/references"):
            route.fulfill(status=200, content_type="application/json",
                          body=json.dumps({"files": FILES}),
                          headers={"Access-Control-Allow-Origin": origin})
        elif "/files/" + IMG_SHA in url:
            route.fulfill(status=200, content_type="image/png", body=PNG_1PX,
                          headers={"Access-Control-Allow-Origin": origin})
        elif "/files/" in url:
            route.fulfill(status=404, content_type="application/json",
                          body=json.dumps({"error": "Not found"}),
                          headers={"Access-Control-Allow-Origin": origin})
        else:
            route.fulfill(status=404, content_type="application/json",
                          body=json.dumps({"error": "Not found"}),
                          headers={"Access-Control-Allow-Origin": origin})

    def references(route):
        route.fulfill(status=200, content_type="application/json", body=json.dumps({
            "uses": {IMG_SHA: [{"service": "Ibadah Minggu", "date": "2026-10-18",
                                 "title": "Photo", "url": "/editor/tatib/1/"}]},
            "protected": [PDF_SHA],
        }))

    page.route("http://127.0.0.1:63174/**", companion)
    page.route("**/media-library/references/**", references)
    page.on("dialog", lambda d: d.dismiss())


MEASURE_JS = """(name) => {
  const q = (s, r) => (r || document).querySelector(s);
  const sel = [...document.querySelectorAll('.media-library__file')]
    .find((r) => r.textContent.includes(name));
  const box = (el) => el ? (() => { const b = el.getBoundingClientRect();
    return {x: Math.round(b.x*100)/100, y: Math.round(b.y*100)/100,
            w: Math.round(b.width*100)/100, h: Math.round(b.height*100)/100}; })() : null;
  const cs = (el, p) => el ? getComputedStyle(el)[p] : null;
  const row = sel;
  if (!row) return {found: false};
  const acts = q('.media-library__acts', row);
  const cloudBtn = q('.media-library__cloud-button', row);
  const remove = q('.media-library__remove', row);
  const cloudAvail = q('.media-library__cloud-available', row);
  const icon = q('.media-library__file-icon', row);
  return {
    found: true,
    row: box(row), icon: box(icon), acts: box(acts),
    cloudButton: box(cloudBtn), remove: box(remove), cloudAvailable: box(cloudAvail),
    rowBg: cs(row, 'backgroundColor'),
    actsDisplay: cs(acts, 'display'),
    cloudOpacity: cs(cloudBtn, 'opacity'), cloudPointerEvents: cs(cloudBtn, 'pointerEvents'),
    removeOpacity: cs(remove, 'opacity'), removeVisibility: cs(remove, 'visibility'),
    removeDisabled: remove ? remove.disabled : null,
    gridCols: cs(row, 'gridTemplateColumns'),
    cursor: cs(row, 'cursor'),
  };
}"""


def measure(browser, scheme, viewport, touch=False, label=""):
    ctx = browser.new_context(
        viewport=viewport, color_scheme=scheme,
        has_touch=touch, is_mobile=touch,
    )
    page = ctx.new_page()
    mock_companion(page)
    page.goto(BASE + "/media-library/")
    page.wait_for_selector(".media-library__file", timeout=15000)
    # the design tokens key off :root[data-theme] (theme.js); set it explicitly so the
    # light/dark measurements are the themes they claim to be
    page.evaluate("(t) => { document.documentElement.dataset.theme = t; }", scheme)
    page.wait_for_timeout(150)
    # cloud-available state for the image row, as the status poll would deliver it
    deadline = (datetime.now(timezone.utc) + timedelta(days=3)).isoformat()
    page.evaluate(
        """(iso) => document.dispatchEvent(new CustomEvent('media:status',
            {detail: {online: {[iso.sha]: iso.when}, transfers: []}}))""",
        {"sha": IMG_SHA, "when": deadline},
    )
    page.wait_for_timeout(400)
    out = {"label": label, "scheme": scheme, "viewport": viewport, "touch": touch,
           "data_theme": page.evaluate("() => document.documentElement.dataset.theme")}
    out["pdf_rest"] = page.evaluate(MEASURE_JS, "notes.pdf")
    out["img_rest"] = page.evaluate(MEASURE_JS, "photo.jpg")
    # hover the image row, then the pdf row (protected + unused) in its own right
    page.locator(".media-library__file:has-text('photo.jpg')").hover()
    page.wait_for_timeout(300)
    out["img_hover"] = page.evaluate(MEASURE_JS, "photo.jpg")
    page.locator(".media-library__file:has-text('notes.pdf')").hover()
    page.wait_for_timeout(300)
    out["pdf_hover"] = page.evaluate(MEASURE_JS, "notes.pdf")
    # focus-within in isolation: pointer away, then focus the image row's remove button
    page.mouse.move(5, 5)
    page.wait_for_timeout(300)
    out["img_rest_after_away"] = page.evaluate(MEASURE_JS, "photo.jpg")
    page.evaluate("() => [...document.querySelectorAll('.media-library__file')].find(r => r.textContent.includes('photo.jpg')).querySelector('.media-library__remove').focus()")
    page.wait_for_timeout(300)
    out["img_focus"] = page.evaluate(MEASURE_JS, "photo.jpg")
    # click tests (candidate behaviour; nulls on the shipped page are the before state)
    page.locator(".media-library__file:has-text('photo.jpg') .media-library__filename").click()
    try:
        page.wait_for_function(
            "() => { const i = document.querySelector('#previewModal .preview__image img'); return i && !i.hidden && i.naturalWidth > 0; }",
            timeout=6000)
        img_loaded = True
    except Exception:
        img_loaded = False
    out["click_row"] = page.evaluate("""() => {
      const m = document.querySelector('#previewModal');
      const host = m && m.querySelector('[data-preview-image],[data-preview-pdf],[data-preview-audio],[data-preview-video],[data-preview-slides]');
      const img = m && m.querySelector('.preview__image img');
      const unavail = m && m.querySelector('.preview__image-unavailable');
      return {open: !!(m && m.open), classes: m ? m.className : null,
              host: host ? host.dataset.previewImage || host.dataset.previewPdf || host.dataset.previewAudio || null : null,
              imgVisible: img ? !img.hidden && img.naturalWidth > 0 : null,
              unavailableShown: unavail ? !unavail.hidden : null};
    }""")
    out["click_row"]["imgLoadedWithin6s"] = img_loaded
    page.keyboard.press("Escape")
    page.wait_for_timeout(300)
    out["after_escape_open"] = page.evaluate("() => document.querySelector('#previewModal').open")
    # keyboard path (spec 282 Clarify): one list stop, arrows between rows, Enter opens,
    # Tab enters the focused row's actions, arrows walk inside them
    page.mouse.move(5, 5)
    page.evaluate("() => [...document.querySelectorAll('.media-library__file')].find(r => r.textContent.includes('notes.pdf')).focus()")
    page.wait_for_timeout(150)
    kb = {"onPdfRow": page.evaluate("() => document.activeElement && document.activeElement.textContent.includes('notes.pdf')"),
          "rowTabIndexes": page.evaluate("() => [...document.querySelectorAll('#mediaFileList .media-library__file')].map(r => r.tabIndex)")}
    page.keyboard.press("ArrowDown")
    page.wait_for_timeout(150)
    kb["afterDownOnImgRow"] = page.evaluate("() => document.activeElement && document.activeElement.textContent.includes('photo.jpg')")
    page.keyboard.press("Enter")
    page.wait_for_timeout(600)
    kb["enterOpensPreview"] = page.evaluate("() => document.querySelector('#previewModal').open")
    page.keyboard.press("Escape")
    page.wait_for_timeout(300)
    # Tab from the (still focused) row into its actions, then walk them on the audio row
    page.evaluate("() => [...document.querySelectorAll('.media-library__file')].find(r => r.textContent.includes('hymn.mp3')).focus()")
    page.wait_for_timeout(150)
    page.keyboard.press("Tab")
    page.wait_for_timeout(150)
    kb["tabIntoActionsCls"] = page.evaluate("() => document.activeElement && document.activeElement.className")
    page.keyboard.press("ArrowRight")
    page.wait_for_timeout(150)
    kb["arrowRightCls"] = page.evaluate("() => document.activeElement && document.activeElement.className")
    page.keyboard.press("ArrowLeft")
    page.wait_for_timeout(150)
    kb["arrowLeftBackCls"] = page.evaluate("() => document.activeElement && document.activeElement.className")
    out["keyboard"] = kb
    # button click must not open preview: click the pdf row's share button, hovering
    # the row first as a pointer user would (at rest it takes no pointer events)
    page.locator(".media-library__file:has-text('notes.pdf')").hover()
    page.wait_for_timeout(400)  # let the reveal transition land
    page.locator(".media-library__file:has-text('notes.pdf') .media-library__cloud-button").click()
    page.wait_for_timeout(400)
    out["click_share_preview_open"] = page.evaluate("() => document.querySelector('#previewModal').open")
    page.keyboard.press("Escape")
    ctx.close()
    return out


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        results = [
            measure(browser, "light", {"width": 1440, "height": 900}, label="light-1440"),
            measure(browser, "dark", {"width": 1440, "height": 900}, label="dark-1440"),
            measure(browser, "light", {"width": 390, "height": 844}, label="light-390"),
            measure(browser, "light", {"width": 390, "height": 844}, touch=True, label="touch-390"),
        ]
        browser.close()
    for r in results:
        print(json.dumps({"run": LABEL, **r}, indent=1, default=str))


if __name__ == "__main__":
    main()
