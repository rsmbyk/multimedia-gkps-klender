import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import net from 'node:net';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const PREVIEW_URL = pathToFileURL(path.join(__dirname, 'index.html')).href;
const CHROME_PATH = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';

function getFreePort() {
  return new Promise((resolve, reject) => {
    const srv = net.createServer();
    srv.unref();
    srv.on('error', reject);
    srv.listen(0, '127.0.0.1', () => {
      const { port } = srv.address();
      srv.close(() => resolve(port));
    });
  });
}

async function waitForWsUrl(port) {
  const deadline = Date.now() + 10000;
  while (Date.now() < deadline) {
    try {
      const res = await fetch(`http://127.0.0.1:${port}/json/list`);
      if (res.ok) {
        const targets = await res.json();
        const pageTarget = targets.find((t) => t.type === 'page' && t.webSocketDebuggerUrl);
        if (pageTarget) return pageTarget.webSocketDebuggerUrl;
      }
    } catch {
      // Chrome still booting
    }
    await new Promise((r) => setTimeout(r, 100));
  }
  throw new Error('Timed out waiting for Chrome DevTools target');
}

class CdpClient {
  constructor(ws) {
    this.ws = ws;
    this.nextId = 1;
    this.pending = new Map();
    this.events = new Map();
    ws.addEventListener('message', (ev) => {
      const msg = JSON.parse(ev.data);
      if (msg.id) {
        const entry = this.pending.get(msg.id);
        if (!entry) return;
        this.pending.delete(msg.id);
        if (msg.error) entry.reject(new Error(`${entry.method}: ${msg.error.message}`));
        else entry.resolve(msg.result);
      } else if (msg.method) {
        const listeners = this.events.get(msg.method);
        if (listeners) {
          for (const fn of listeners) fn(msg.params || {});
        }
      }
    });
  }

  send(method, params = {}) {
    const id = this.nextId++;
    return new Promise((resolve, reject) => {
      this.pending.set(id, { resolve, reject, method });
      this.ws.send(JSON.stringify({ id, method, params }));
    });
  }

  once(method, timeoutMs = 10000) {
    return new Promise((resolve, reject) => {
      const timer = setTimeout(() => reject(new Error(`Timeout waiting for ${method}`)), timeoutMs);
      const handler = (params) => {
        clearTimeout(timer);
        const set = this.events.get(method);
        if (set) set.delete(handler);
        resolve(params);
      };
      if (!this.events.has(method)) this.events.set(method, new Set());
      this.events.get(method).add(handler);
    });
  }

  async eval(expr) {
    const res = await this.send('Runtime.evaluate', {
      expression: expr,
      returnByValue: true,
      awaitPromise: true,
    });
    if (res.exceptionDetails) {
      throw new Error(`Runtime exception: ${JSON.stringify(res.exceptionDetails)}`);
    }
    return res.result ? res.result.value : undefined;
  }

  close() {
    this.ws.close();
  }
}

async function connectCdp(wsUrl) {
  const ws = new WebSocket(wsUrl);
  await new Promise((resolve, reject) => {
    ws.addEventListener('open', resolve, { once: true });
    ws.addEventListener('error', (e) => reject(e.error || new Error('WebSocket error')), { once: true });
  });
  return new CdpClient(ws);
}

const r = (n) => (typeof n === 'number' ? Math.round(n * 100) / 100 : n);

function measureScript(prefixSelector) {
  return `(() => {
    function box(sel) {
      const el = document.querySelector(sel);
      if (!el) return null;
      const cs = getComputedStyle(el);
      if (cs.display === 'none') {
        return { display: 'none', visibility: cs.visibility };
      }
      const rc = el.getBoundingClientRect();
      return {
        x: Math.round(rc.left * 100) / 100,
        y: Math.round(rc.top * 100) / 100,
        w: Math.round(rc.width * 100) / 100,
        h: Math.round(rc.height * 100) / 100,
        display: cs.display,
        visibility: cs.visibility,
        pointerEvents: cs.pointerEvents,
        opacity: cs.opacity,
        bg: cs.backgroundColor,
        color: cs.color,
        fontSize: cs.fontSize,
        fontWeight: cs.fontWeight,
        paddingTop: cs.paddingTop,
        paddingRight: cs.paddingRight,
        paddingBottom: cs.paddingBottom,
        paddingLeft: cs.paddingLeft
      };
    }
    const p = ${JSON.stringify(prefixSelector)};
    const doc = document.documentElement;
    const stageEl = document.getElementById('stage');
    const stageRc = stageEl.getBoundingClientRect();
    return {
      vw: window.innerWidth,
      vh: window.innerHeight,
      scrollW: doc.scrollWidth,
      stageX: Math.round(stageRc.left * 100) / 100,
      stageCw: stageEl.clientWidth,
      stageCh: stageEl.clientHeight,
      stageSh: stageEl.scrollHeight,
      busy: stageEl.getAttribute('aria-busy'),
      layout: box(p + ' .search-layout'),
      main: box(p + ' .search-main'),
      aside: box(p + ' .search-aside'),
      asideCard: box(p + ' .search-aside__card'),
      home: box(p + ' .search-home'),
      form: box(p + ' .search-home__form'),
      input: box(p + ' .search-home__input'),
      clear: box(p + ' .field-clear'),
      submit: box(p + ' .search-home__submit'),
      results: box(p + ' .search-results'),
      resultsBar: box(p + ' .search-results__bar'),
      intro: box(p + ' .search-results__intro'),
      filterTrigger: box(p + ' .search-filter__trigger'),
      groupHead: box(p + ' .result-group__head'),
      row1: box(p + ' .result-group:first-of-type .result-row'),
      row2: box(p + ' .result-group:nth-of-type(2) .result-row'),
      stagebar: box('.stage > .pv-stagebar'),
      inputValue: (document.querySelector(p + ' .search-home__input') || {}).value ?? null,
      logoVisible: (() => {
        const logo = document.querySelector(p + ' .search-home__logo');
        if (!logo) return false;
        const cs = getComputedStyle(logo);
        return cs.display !== 'none' && cs.visibility !== 'hidden';
      })()
    };
  })()`;
}

async function run() {
  const port = await getFreePort();
  const userDataDir = fs.mkdtempSync(path.join(os.tmpdir(), 'gkps-303-probe-'));
  const chrome = spawn(
    CHROME_PATH,
    [
      '--headless=new',
      '--disable-gpu',
      '--no-first-run',
      '--no-default-browser-check',
      `--remote-debugging-port=${port}`,
      `--user-data-dir=${userDataDir}`,
      'about:blank',
    ],
    { stdio: 'ignore' }
  );

  let cdp = null;
  let passed = 0;
  function check(name, fn) {
    fn();
    passed++;
    console.log(`PASS: ${name}`);
  }

  try {
    const wsUrl = await waitForWsUrl(port);
    cdp = await connectCdp(wsUrl);
    await cdp.send('Page.enable');
    await cdp.send('Runtime.enable');
    await cdp.send('Emulation.setDeviceMetricsOverride', {
      width: 1440,
      height: 900,
      deviceScaleFactor: 1,
      mobile: false,
    });

    const loadDone = cdp.once('Page.loadEventFired');
    await cdp.send('Page.navigate', { url: PREVIEW_URL });
    await loadDone;
    await cdp.eval(`window.__pv303.setCollapsed(true); window.__pv303.setTheme('dark');`);

    const report = { desktop: {}, phone: {}, tokens: {} };

    // Read resolved dark and light tokens
    for (const theme of ['dark', 'light']) {
      await cdp.eval(`window.__pv303.setTheme('${theme}'); window.__pv303.setState('loading');`);
      report.tokens[theme] = await cdp.eval(`(() => {
        const s = getComputedStyle(document.documentElement);
        const bar = document.querySelector('.pv-ph-bar');
        const bs = getComputedStyle(bar);
        const inp = document.querySelector('#pvPh-results .search-home__input');
        const is = getComputedStyle(inp);
        const sub = document.querySelector('#pvPh-results .search-home__submit');
        const ss = getComputedStyle(sub);
        const intro = document.querySelector('#pvPh-results .search-results__intro');
        const ins = getComputedStyle(intro);
        const asideActive = document.querySelector('#pvPh-results .search-aside__opt[aria-pressed="true"]');
        const aas = getComputedStyle(asideActive);
        return {
          canvas: s.getPropertyValue('--canvas').trim(),
          ink: s.getPropertyValue('--ink').trim(),
          headInk: s.getPropertyValue('--head-ink').trim(),
          divider: s.getPropertyValue('--divider').trim(),
          activeBg: s.getPropertyValue('--active-bg').trim(),
          activeInk: s.getPropertyValue('--active-ink').trim(),
          focus: s.getPropertyValue('--focus').trim(),
          sidebarSelectedBg: s.getPropertyValue('--sidebar-selected-bg').trim(),
          inputBg: is.backgroundColor,
          inputColor: is.color,
          inputBorder: is.borderTopColor,
          submitBg: ss.backgroundColor,
          submitColor: ss.color,
          introColor: ins.color,
          asideSelectedBg: aas.backgroundColor,
          barBg: bs.backgroundColor,
          barOpacity: bs.opacity
        };
      })()`);
    }
    await cdp.eval(`window.__pv303.setTheme('dark');`);

    for (const vp of [
      { key: 'desktop', width: 1440, height: 900, mobile: false },
      { key: 'phone', width: 390, height: 844, mobile: true },
    ]) {
      await cdp.send('Emulation.setDeviceMetricsOverride', {
        width: vp.width,
        height: vp.height,
        deviceScaleFactor: 1,
        mobile: vp.mobile,
      });
      await new Promise((res) => setTimeout(res, 100));

      await cdp.eval(`window.__pv303.setFilter('all'); window.__pv303.setQuery('kasih'); window.__pv303.setState('settled');`);
      const settled = await cdp.eval(measureScript('.stage > .search-region'));
      report[vp.key].settled = settled;

      check(`${vp.key}: no horizontal overflow in settled`, () => {
        assert.ok(settled.scrollW <= vp.width, `scrollW=${settled.scrollW} > ${vp.width}`);
      });

      if (vp.key === 'desktop') {
        check('desktop: settled search bar & results shift left and centre inside main column beside 240px right aside', () => {
          assert.equal(settled.aside.w, 240);
          assert.equal(settled.filterTrigger.display, 'none');
          const mainMid = settled.main.x + settled.main.w / 2;
          const inpMid = settled.input.x + settled.input.w / 2;
          const resMid = settled.results.x + settled.results.w / 2;
          const stageMid = settled.stageX + settled.stageCw / 2;
          assert.ok(Math.abs(inpMid - mainMid) <= 1, `inpMid=${inpMid} mainMid=${mainMid}`);
          assert.ok(Math.abs(resMid - mainMid) <= 1, `resMid=${resMid} mainMid=${mainMid}`);
          assert.ok(inpMid < stageMid - 50, `expected left shift: inpMid=${inpMid} stageMid=${stageMid}`);
          assert.ok(Math.abs(settled.input.y - 46) <= 1, `input.y=${settled.input.y}`);
          assert.ok(Math.abs(settled.results.y - 128) <= 1, `results.y=${settled.results.y}`);
        });
      } else {
        check('phone: right aside hides into Option 3 Filter button beside intro at full stage width while preserving R15 offsets', () => {
          assert.equal(settled.aside.display, 'none');
          assert.equal(settled.filterTrigger.display, 'flex');
          assert.ok(settled.main.w >= 340, `main.w=${settled.main.w} too narrow`);
          assert.equal(settled.results.w, settled.main.w);
          assert.equal(settled.input.w, settled.results.w);
          assert.ok(settled.intro.w >= 100, `intro.w=${settled.intro.w}`);
          assert.ok(settled.resultsBar.h <= 44, `resultsBar.h=${settled.resultsBar.h}`);
          assert.ok(Math.abs(settled.input.y - 82) <= 1, `input.y=${settled.input.y}`);
          assert.ok(Math.abs(settled.results.y - 164) <= 1, `results.y=${settled.results.y}`);
        });
      }

      report[vp.key].origins = {};
      for (const origin of ['landing', 'results', 'reading']) {
        await cdp.eval(`window.__pv303.setOrigin('${origin}'); window.__pv303.setState('loading');`);
        const ph = await cdp.eval(measureScript('#pvPh-results'));
        report[vp.key].origins[origin] = ph;

        check(`${vp.key} (${origin}): no horizontal overflow`, () => {
          assert.ok(ph.scrollW <= vp.width, `scrollW=${ph.scrollW} > ${vp.width}`);
        });
        check(`${vp.key} (${origin}): input matches settled within 1px (modulo 3px scrollbar center shift)`, () => {
          assert.equal(ph.logoVisible, false);
          assert.equal(ph.inputValue, 'kasih');
          assert.ok(ph.input && settled.input);
          const cwDiff = ph.stageCw - settled.stageCw;
          const sbDiff = Math.abs(cwDiff);
          assert.ok(sbDiff === 0 || sbDiff === 3, `unexpected scrollbar diff=${sbDiff}`);
          const expectedDx = vp.key === 'desktop' ? cwDiff / 2 : 0;
          assert.ok(Math.abs((ph.input.x - settled.input.x) - expectedDx) <= 1, `dx=${r(ph.input.x - settled.input.x)} expected=${expectedDx}`);
          assert.ok(Math.abs(ph.input.y - settled.input.y) <= 1, `dy=${r(ph.input.y - settled.input.y)}`);
          assert.ok(Math.abs((ph.input.w - settled.input.w) - (vp.key === 'desktop' ? 0 : cwDiff)) <= 1);
          assert.equal(ph.input.h, settled.input.h);
        });
        check(`${vp.key} (${origin}): results box matches settled within 1px (modulo 3px scrollbar center shift)`, () => {
          assert.ok(ph.results && settled.results);
          const cwDiff = ph.stageCw - settled.stageCw;
          const expectedDx = vp.key === 'desktop' ? cwDiff / 2 : 0;
          assert.ok(Math.abs((ph.results.x - settled.results.x) - expectedDx) <= 1, `dx=${r(ph.results.x - settled.results.x)} expected=${expectedDx}`);
          assert.ok(Math.abs(ph.results.y - settled.results.y) <= 1, `dy=${r(ph.results.y - settled.results.y)}`);
          assert.ok(Math.abs((ph.results.w - settled.results.w) - (vp.key === 'desktop' ? 0 : cwDiff)) <= 1);
        });
        if (vp.key === 'desktop') {
          check(`${vp.key} (${origin}): right aside matches settled within 1px and stays inert with skeleton counts`, () => {
            const cwDiff = ph.stageCw - settled.stageCw;
            assert.ok(Math.abs((ph.aside.x - settled.aside.x) - cwDiff) <= 1, `dx=${r(ph.aside.x - settled.aside.x)} cwDiff=${cwDiff}`);
            assert.ok(Math.abs(ph.aside.y - settled.aside.y) <= 1, `dy=${r(ph.aside.y - settled.aside.y)}`);
            assert.equal(ph.aside.w, settled.aside.w);
            assert.equal(ph.aside.pointerEvents, 'none');
          });
        } else {
          check(`${vp.key} (${origin}): narrow Filter trigger matches settled x/y within 1px`, () => {
            assert.equal(ph.aside.display, 'none');
            assert.equal(ph.filterTrigger.display, 'flex');
            assert.ok(Math.abs(ph.filterTrigger.y - settled.filterTrigger.y) <= 1);
            assert.ok(Math.abs(ph.filterTrigger.h - settled.filterTrigger.h) <= 1);
          });
        }
        check(`${vp.key} (${origin}): stagebar is 3px at top of stage`, () => {
          assert.ok(ph.stagebar && ph.stagebar.h === 3, `stagebar h=${ph.stagebar?.h}`);
        });
      }

      // Q1 + Q4 pure skeleton assertions
      const q14 = await cdp.eval(`(() => {
        const res = document.querySelector('#pvPh-results .search-results');
        const aside = document.querySelector('#pvPh-results .search-aside');
        const text = res.textContent;
        const asideOpts = Array.from(aside.querySelectorAll('.search-aside__opt')).map((b) => ({
          kind: b.dataset.corpusFilter,
          label: b.textContent.trim(),
          pressed: b.getAttribute('aria-pressed'),
          disabled: b.disabled,
          hasSkeletonBar: !!b.querySelector('.pv-ph-bar--aside-count')
        }));
        const bars = Array.from(res.querySelectorAll('.pv-ph-bar')).map((el) => {
          const rc = el.getBoundingClientRect();
          return { cls: el.className, w: Math.round(rc.width * 100) / 100, h: Math.round(rc.height * 100) / 100 };
        });
        return {
          intro: res.querySelector('.search-results__intro').textContent.trim(),
          text,
          groups: res.querySelectorAll('.result-group').length,
          rows: res.querySelectorAll('.result-row').length,
          excerpts: res.querySelectorAll('.result-row__excerpt').length,
          asideOpts,
          bars
        };
      })()`);
      report[vp.key].skeleton = { groups: q14.groups, rows: q14.rows, excerpts: q14.excerpts, barSample: q14.bars.slice(0, 6) };
      check(`${vp.key}: Q1 pure skeleton & Q4 filter card labels with skeleton count bars`, () => {
        assert.equal(q14.intro, 'Results for “kasih”');
        assert.equal(q14.groups, 2);
        assert.equal(q14.rows, 5);
        assert.equal(q14.excerpts, 3);
        for (const forbidden of ['Yohanes 3:16', 'Passage', 'Song', 'Show more', '3 results', '2 results']) {
          assert.ok(!q14.text.includes(forbidden), `unexpected text "${forbidden}" in results placeholder`);
        }
        assert.deepEqual(
          q14.asideOpts.map((o) => [o.kind, o.label, o.pressed, o.disabled, o.hasSkeletonBar]),
          [
            ['all', 'All', 'true', true, true],
            ['bible', 'Alkitab', 'false', true, true],
            ['songs', 'Kidung', 'false', true, true],
            ['tatib', 'Tata Ibadah', 'false', true, true],
          ]
        );
      });

      // R15 landing check
      await cdp.eval(`window.__pv303.setState('landing-ph');`);
      const landingPh = await cdp.eval(`(() => {
        const inp = document.querySelector('#pvPh-search-home .search-home__input');
        const rc = inp.getBoundingClientRect();
        return {
          centerY: Math.round((rc.top + rc.height / 2) * 100) / 100,
          midY: window.innerHeight / 2,
          asideDisplay: getComputedStyle(document.getElementById('searchAside')).display
        };
      })()`);
      report[vp.key].landingPh = landingPh;
      check(`${vp.key}: R15 #pvPh-search-home input stays vertically centred within 1px and hides aside`, () => {
        assert.ok(Math.abs(landingPh.centerY - landingPh.midY) <= 1, `centerY=${landingPh.centerY} vs midY=${landingPh.midY}`);
        assert.equal(landingPh.asideDisplay, 'none');
      });
    }

    // Desktop checks for filter interaction, Q2 mid-load search bar, Q3 Show more, XSS, long query, reduced motion
    await cdp.send('Emulation.setDeviceMetricsOverride', {
      width: 1440,
      height: 900,
      deviceScaleFactor: 1,
      mobile: false,
    });
    await new Promise((res) => setTimeout(res, 100));

    // Settled desktop filter click -> Alkitab
    await cdp.eval(`window.__pv303.setFilter('all'); window.__pv303.setState('settled');`);
    const bibleBtnPos = await cdp.eval(`(() => {
      const rc = document.querySelector('#searchAside [data-corpus-filter="bible"]').getBoundingClientRect();
      return { x: rc.left + rc.width / 2, y: rc.top + rc.height / 2 };
    })()`);
    await cdp.send('Input.dispatchMouseEvent', { type: 'mousePressed', x: bibleBtnPos.x, y: bibleBtnPos.y, button: 'left', clickCount: 1 });
    await cdp.send('Input.dispatchMouseEvent', { type: 'mouseReleased', x: bibleBtnPos.x, y: bibleBtnPos.y, button: 'left', clickCount: 1 });
    const midFilterLoad = await cdp.eval(`(() => ({
      busy: document.getElementById('stage').getAttribute('aria-busy'),
      pressedKind: document.querySelector('#pvPh-results .search-aside__opt[aria-pressed="true"]').dataset.corpusFilter,
      groupsInPh: document.querySelectorAll('#pvPh-results .result-group').length
    }))()`);
    check('Desktop filter click triggers #pvPh-results with active filter marked', () => {
      assert.equal(midFilterLoad.busy, 'true');
      assert.equal(midFilterLoad.pressedKind, 'bible');
      assert.equal(midFilterLoad.groupsInPh, 1);
    });

    // Q2: interactive search bar while stage[aria-busy="true"] & preserves active filter (bible)
    await cdp.eval(`window.__pv303.setOrigin('landing'); window.__pv303.setState('loading');`);
    const q2Pre = await cdp.eval(`(() => {
      const inp = document.getElementById('pvSearchQuery');
      const clr = document.querySelector('#pvPh-results .field-clear');
      const res = document.querySelector('#pvPh-results .search-results');
      const rc = inp.getBoundingClientRect();
      const crc = clr.getBoundingClientRect();
      const hit = document.elementFromPoint(rc.left + rc.width / 2, rc.top + rc.height / 2);
      return {
        inputPe: getComputedStyle(inp).pointerEvents,
        resultsPe: getComputedStyle(res).pointerEvents,
        hitId: hit ? hit.id : null,
        cx: crc.left + crc.width / 2,
        cy: crc.top + crc.height / 2,
      };
    })()`);
    check('Q2: input is pointer-interactive and results skeleton stays inert under aria-busy', () => {
      assert.equal(q2Pre.inputPe, 'auto');
      assert.equal(q2Pre.resultsPe, 'none');
      assert.equal(q2Pre.hitId, 'pvSearchQuery');
    });

    await cdp.send('Input.dispatchMouseEvent', { type: 'mousePressed', x: q2Pre.cx, y: q2Pre.cy, button: 'left', clickCount: 1 });
    await cdp.send('Input.dispatchMouseEvent', { type: 'mouseReleased', x: q2Pre.cx, y: q2Pre.cy, button: 'left', clickCount: 1 });
    await cdp.send('Input.insertText', { text: 'damai' });
    await cdp.send('Input.dispatchKeyEvent', { type: 'keyDown', key: 'Enter', code: 'Enter', windowsVirtualKeyCode: 13, text: '\r' });
    await cdp.send('Input.dispatchKeyEvent', { type: 'keyUp', key: 'Enter', code: 'Enter', windowsVirtualKeyCode: 13 });
    const afterSubmit = await cdp.eval(`(() => ({
      busy: document.getElementById('stage').getAttribute('aria-busy'),
      val: document.getElementById('pvSearchQuery').value,
      intro: document.querySelector('#pvPh-results .search-results__intro').textContent.trim(),
      pressedFilter: document.querySelector('#pvPh-results .search-aside__opt[aria-pressed="true"]').dataset.corpusFilter
    }))()`);
    check('Q2: mid-load resubmit supersedes query while preserving active corpus filter', () => {
      assert.equal(afterSubmit.busy, 'true');
      assert.equal(afterSubmit.val, 'damai');
      assert.equal(afterSubmit.intro, 'Results for “damai”');
      assert.equal(afterSubmit.pressedFilter, 'bible');
    });

    // Phone Option 3 sheet interaction check
    await cdp.send('Emulation.setDeviceMetricsOverride', {
      width: 390,
      height: 844,
      deviceScaleFactor: 1,
      mobile: true,
    });
    await new Promise((res) => setTimeout(res, 100));
    await cdp.eval(`window.__pv303.setFilter('all'); window.__pv303.setState('settled');`);
    const trigPos = await cdp.eval(`(() => {
      const rc = document.getElementById('searchFilterTrigger').getBoundingClientRect();
      return { x: rc.left + rc.width / 2, y: rc.top + rc.height / 2 };
    })()`);
    await cdp.send('Input.dispatchMouseEvent', { type: 'mousePressed', x: trigPos.x, y: trigPos.y, button: 'left', clickCount: 1 });
    await cdp.send('Input.dispatchMouseEvent', { type: 'mouseReleased', x: trigPos.x, y: trigPos.y, button: 'left', clickCount: 1 });
    const sheetCheck = await cdp.eval(`(() => {
      const sh = document.getElementById('searchFilterSheet');
      const opt = sh.querySelector('[data-corpus-filter="songs"]').getBoundingClientRect();
      return { open: sh.open, x: opt.left + opt.width / 2, y: opt.top + opt.height / 2 };
    })()`);
    check('Phone Option 3: tapping Filter trigger opens bottom sheet', () => {
      assert.equal(sheetCheck.open, true);
    });
    await cdp.send('Input.dispatchMouseEvent', { type: 'mousePressed', x: sheetCheck.x, y: sheetCheck.y, button: 'left', clickCount: 1 });
    await cdp.send('Input.dispatchMouseEvent', { type: 'mouseReleased', x: sheetCheck.x, y: sheetCheck.y, button: 'left', clickCount: 1 });
    const afterSheetPick = await cdp.eval(`(() => ({
      open: document.getElementById('searchFilterSheet').open,
      busy: document.getElementById('stage').getAttribute('aria-busy'),
      trigLabel: document.querySelector('#pvPh-results .search-filter__trigger').textContent.trim()
    }))()`);
    check('Phone Option 3: choosing Kidung in sheet closes sheet and updates loading trigger label', () => {
      assert.equal(afterSheetPick.open, false);
      assert.equal(afterSheetPick.busy, 'true');
      assert.equal(afterSheetPick.trigLabel, 'Filter: Kidung');
    });

    // Narrow-desktop container collapse check (960x900 -> stage content 769px <= 820px)
    await cdp.send('Emulation.setDeviceMetricsOverride', {
      width: 960,
      height: 900,
      deviceScaleFactor: 1,
      mobile: false,
    });
    await new Promise((res) => setTimeout(res, 100));
    await cdp.eval(`window.__pv303.setFilter('all'); window.__pv303.setState('settled');`);
    const narrowDesktop = await cdp.eval(`(() => {
      const reg = document.querySelector('.search-region');
      const aside = document.getElementById('searchAside');
      const trig = document.getElementById('searchFilterTrigger');
      const res = document.getElementById('searchResults');
      return {
        regionW: Math.round(reg.getBoundingClientRect().width * 100) / 100,
        asideDisplay: getComputedStyle(aside).display,
        trigDisplay: getComputedStyle(trig).display,
        resW: Math.round(res.getBoundingClientRect().width * 100) / 100
      };
    })()`);
    report.narrowDesktop = narrowDesktop;
    check('Narrow desktop (<=820px container): aside collapses to Filter trigger while results keep 690px measure', () => {
      assert.ok(narrowDesktop.regionW <= 820, `regionW=${narrowDesktop.regionW}`);
      assert.equal(narrowDesktop.asideDisplay, 'none');
      assert.equal(narrowDesktop.trigDisplay, 'flex');
      assert.equal(narrowDesktop.resW, 690);
    });

    // Sticky scroll-pinning checks (desktop + phone)
    await cdp.eval(`window.scrollTo(0, 120);`);
    const desktopScrolled = await cdp.eval(`(() => ({
      scrollY: window.scrollY,
      homeY: Math.round(document.querySelector('.stage .search-home').getBoundingClientRect().top * 100) / 100,
      inputY: Math.round(document.querySelector('.stage .search-home__input').getBoundingClientRect().top * 100) / 100,
      barY: Math.round(document.querySelector('.stage .search-results__bar').getBoundingClientRect().top * 100) / 100
    }))()`);
    report.desktopScrolled = desktopScrolled;
    check('Desktop scroll: .search-home and .search-results__bar stay pinned at top', () => {
      assert.ok(desktopScrolled.scrollY > 0, `scrollY=${desktopScrolled.scrollY}`);
      assert.ok(Math.abs(desktopScrolled.homeY - 0) <= 1, `homeY=${desktopScrolled.homeY}`);
      assert.ok(Math.abs(desktopScrolled.inputY - 6) <= 1, `inputY=${desktopScrolled.inputY}`);
      assert.ok(Math.abs(desktopScrolled.barY - 88) <= 1, `barY=${desktopScrolled.barY}`);
    });
    await cdp.eval(`window.scrollTo(0, 0);`);

    await cdp.send('Emulation.setDeviceMetricsOverride', {
      width: 390,
      height: 844,
      deviceScaleFactor: 1,
      mobile: true,
    });
    await new Promise((res) => setTimeout(res, 100));
    await cdp.eval(`window.__pv303.setFilter('all'); window.__pv303.setState('settled'); document.getElementById('stage').scrollTop = 200;`);
    const phoneScrolled = await cdp.eval(`(() => ({
      scrollTop: document.getElementById('stage').scrollTop,
      homeY: Math.round(document.querySelector('.stage .search-home').getBoundingClientRect().top * 100) / 100,
      inputY: Math.round(document.querySelector('.stage .search-home__input').getBoundingClientRect().top * 100) / 100,
      barY: Math.round(document.querySelector('.stage .search-results__bar').getBoundingClientRect().top * 100) / 100,
      trigY: Math.round(document.getElementById('searchFilterTrigger').getBoundingClientRect().top * 100) / 100
    }))()`);
    report.phoneScrolled = phoneScrolled;
    check('Phone scroll: .search-home, Results-for row, and Filter trigger stay pinned below topbar', () => {
      assert.ok(phoneScrolled.scrollTop >= 150, `scrollTop=${phoneScrolled.scrollTop}`);
      assert.ok(Math.abs(phoneScrolled.homeY - 76) <= 1, `homeY=${phoneScrolled.homeY}`);
      assert.ok(Math.abs(phoneScrolled.inputY - 82) <= 1, `inputY=${phoneScrolled.inputY}`);
      assert.ok(Math.abs(phoneScrolled.barY - 164) <= 1, `barY=${phoneScrolled.barY}`);
      assert.ok(Math.abs(phoneScrolled.trigY - 164) <= 1, `trigY=${phoneScrolled.trigY}`);
    });
    await cdp.eval(`document.getElementById('stage').scrollTop = 0;`);

    // Return to desktop for Q3 Show more, XSS, long query, reduced motion
    await cdp.send('Emulation.setDeviceMetricsOverride', {
      width: 1440,
      height: 900,
      deviceScaleFactor: 1,
      mobile: false,
    });
    await new Promise((res) => setTimeout(res, 100));

    await cdp.eval(`window.__pv303.setFilter('all'); window.__pv303.setQuery('kasih'); window.__pv303.setState('show-more');`);
    const q3 = await cdp.eval(`(() => {
      const more = document.getElementById('settledMore');
      const mcs = getComputedStyle(more);
      const res = document.getElementById('searchResults');
      const aside = document.getElementById('searchAside');
      const bar = document.querySelector('.stage > .pv-stagebar');
      return {
        hasPhResults: !!document.getElementById('pvPh-results'),
        hasPhBible: !!document.getElementById('pvPh-bible'),
        resultsHidden: res.hidden,
        asideVisible: getComputedStyle(aside).display !== 'none',
        barHeight: bar ? Math.round(bar.getBoundingClientRect().height * 100) / 100 : null,
        ariaDisabled: more.getAttribute('aria-disabled'),
        hasPendingClass: more.classList.contains('gkps-pending-item'),
        opacity: parseFloat(mcs.opacity),
        pointerEvents: mcs.pointerEvents
      };
    })()`);
    report.showMore = q3;
    check('Q3: Show more keeps results and aside visible, shows 3px bar, locks & dims .result-more', () => {
      assert.equal(q3.hasPhResults, false);
      assert.equal(q3.hasPhBible, false);
      assert.equal(q3.resultsHidden, false);
      assert.equal(q3.asideVisible, true);
      assert.equal(q3.barHeight, 3);
      assert.equal(q3.ariaDisabled, 'true');
      assert.equal(q3.hasPendingClass, true);
      assert.ok(Math.abs(q3.opacity - 0.58) <= 0.02, `opacity=${q3.opacity}`);
      assert.equal(q3.pointerEvents, 'none');
    });

    const rawXss = 'Allah "Kasih" <script>alert(1)</script>';
    await cdp.eval(`window.__pv303.setQuery(${JSON.stringify(rawXss)}); window.__pv303.setState('loading');`);
    const xssCheck = await cdp.eval(`(() => {
      const ph = document.getElementById('pvPh-results');
      return {
        scripts: ph.querySelectorAll('script').length,
        inputVal: document.getElementById('pvSearchQuery').value,
        queryText: ph.querySelector('.pv-ph-query').textContent
      };
    })()`);
    check('HTML special characters are never parsed as HTML', () => {
      assert.equal(xssCheck.scripts, 0);
      assert.equal(xssCheck.inputVal, rawXss);
      assert.equal(xssCheck.queryText, rawXss);
    });

    const longQ = 'kasih karunia Tuhan Yesus Kristus dan kasih Allah dan persekutuan Roh Kudus menyertai kamu sekalian hari ini sampai selama-lamanya';
    await cdp.eval(`window.__pv303.setQuery(${JSON.stringify(longQ)}); window.__pv303.setState('loading');`);
    const longCheck = await cdp.eval(`(() => {
      const form = document.querySelector('#pvPh-results .search-home__form').getBoundingClientRect();
      const inp = document.getElementById('pvSearchQuery').getBoundingClientRect();
      const clr = document.querySelector('#pvPh-results .field-clear').getBoundingClientRect();
      const sub = document.querySelector('#pvPh-results .search-home__submit').getBoundingClientRect();
      return {
        scrollW: document.documentElement.scrollWidth,
        vw: window.innerWidth,
        inpH: inp.height,
        clrInside: clr.left >= form.left && clr.right <= sub.left,
        subInside: sub.right <= form.right + 0.5
      };
    })()`);
    check('120-char query stays within padded input box without wrapping or colliding with controls', () => {
      assert.ok(longCheck.scrollW <= longCheck.vw);
      assert.equal(longCheck.inpH, 56);
      assert.equal(longCheck.clrInside, true);
      assert.equal(longCheck.subInside, true);
    });

    await cdp.eval(`window.__pv303.setReducedMotion(true);`);
    const rmCheck = await cdp.eval(`(() => {
      const bar = document.querySelector('.stage > .pv-stagebar');
      return getComputedStyle(bar, '::before').animationName;
    })()`);
    check('Reduced motion stops .pv-stagebar::before animation', () => {
      assert.equal(rmCheck, 'none');
    });

    console.log('\nMEASUREMENTS_JSON_START');
    console.log(JSON.stringify(report, null, 2));
    console.log('MEASUREMENTS_JSON_END');
    console.log(`\n${passed}/${passed} checks passed`);
  } finally {
    if (cdp) cdp.close();
    try { chrome.kill('SIGKILL'); } catch { /* ignore */ }
    await new Promise((r) => setTimeout(r, 300));
    try { fs.rmSync(userDataDir, { recursive: true, force: true }); } catch { /* ignore */ }
  }
}

run().catch((err) => {
  console.error(err);
  process.exit(1);
});
