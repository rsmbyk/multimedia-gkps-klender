from playwright.sync_api import sync_playwright
BASE = "http://127.0.0.1:8792"
HOLD = 2500

def hold(page):
    page.evaluate("""(ms) => {
      const orig = window.fetch;
      window.fetch = function () { return orig.apply(this, arguments).then(r => new Promise(res => setTimeout(() => res(r), ms))); };
    }""", HOLD)

def sample(page, scope):
    return page.evaluate("""(scope) => {
      const li = document.querySelector(scope.list).querySelector(scope.row);
      if (!li) return {error: 'no row'};
      const q = s => li.querySelector(s);
      const cs = el => el ? getComputedStyle(el) : null;
      const o = {pending: li.classList.contains('gkps-pending-row'), url: location.pathname};
      ['row-edit','row-delete'].forEach(c => { const el = q('.'+c); o[c] = el ? [cs(el).opacity, cs(el).pointerEvents] : null; });
      ['book__today','book__s','book__n','songrow__c','songrow__t'].forEach(c => { const el = q('.'+c); o[c] = el ? cs(el).display : null; });
      return o;
    }""", scope)

def hidden(o, key):
    return o.get(key) is not None and o[key][0] == "0" and o[key][1] == "none"

with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    page = b.new_page(viewport={"width": 1440, "height": 900})

    # A. Tata Ibadah service row (first level)
    page.goto(BASE + "/tatib/", wait_until="load")
    page.wait_for_selector('#panelBody li[data-editor-kind="tatib"] a.book')
    hold(page)
    scope = {"list": "#panelBody", "row": 'li[data-editor-kind="tatib"]'}
    a_rest = sample(page, scope)
    page.locator('#panelBody li[data-editor-kind="tatib"] a.book').first.evaluate("el => el.click()")
    page.mouse.move(1300, 800); page.wait_for_timeout(250)
    a_pending = sample(page, scope)
    page.screenshot(path="/home/rsmbyk/.hermes/worktrees/multimedia-gkps-klender/multimedia-gkps-klender-262/specs/262-pending-row-date-overlap/preview-after.png")
    page.wait_for_timeout(HOLD + 600)
    a_settled = sample(page, scope)

    # B. Non-hymn songbook row (first level), then C. its song row (second level)
    page.goto(BASE + "/songs/", wait_until="load")
    page.wait_for_selector('#panelBody li a.book')
    hold(page)
    bs = {"list": "#panelBody", "row": 'li:has(> .row-edit)'}
    b_rest = sample(page, bs)
    page.locator('#panelBody li:has(> .row-edit) a.book').first.evaluate("el => el.click()")
    page.mouse.move(1300, 800); page.wait_for_timeout(250)
    b_pending = sample(page, bs)
    page.wait_for_timeout(HOLD + 600)

    page.goto(BASE + "/songs/book/32/", wait_until="load")
    page.wait_for_selector('#chList li a.songrow', timeout=10000)
    hold(page)
    cs = {"list": "#chList", "row": "li"}
    c_rest = sample(page, cs)
    page.locator('#chList li a.songrow').first.evaluate("el => el.click()")
    page.mouse.move(1300, 800); page.wait_for_timeout(250)
    c_pending = sample(page, cs)
    page.wait_for_timeout(HOLD + 600)
    c_settled = sample(page, cs)

    for label, o in [("A rest", a_rest), ("A pending", a_pending), ("A settled", a_settled),
                     ("B rest", b_rest), ("B pending", b_pending),
                     ("C rest", c_rest), ("C pending", c_pending), ("C settled", c_settled)]:
        print(label, o)

    ok = (
        hidden(a_pending, "row-edit") and hidden(a_pending, "row-delete")
        and a_pending["book__today"] == "block" and a_pending["book__s"] == "block"
        and a_rest["book__today"] == "block" and a_settled["book__today"] == "block"
        and hidden(b_pending, "row-edit") and hidden(b_pending, "row-delete")
        and hidden(c_pending, "row-edit") and hidden(c_pending, "row-delete")
        and c_pending["songrow__t"] not in (None, "none")
        and c_settled["row-edit"][0] == "0"
    )
    print("PASS" if ok else "FAIL")
    b.close()
