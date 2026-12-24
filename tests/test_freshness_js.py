"""Deterministic Node.js VM tests for client freshness, shell sync, and reorder scripts."""

import json
import shutil
import subprocess
import unittest
from pathlib import Path

from django.test import SimpleTestCase

REPO_ROOT = Path(__file__).resolve().parent.parent
NODE_BIN = shutil.which('node')

HARNESS_JS = r"""
const fs = require('fs');
const vm = require('vm');

function camelToKebab(str) {
  return String(str).replace(/[A-Z]/g, (m) => '-' + m.toLowerCase());
}

function kebabToCamel(str) {
  return String(str).replace(/-([a-z])/g, (_, ch) => ch.toUpperCase());
}

function makeClassList(el) {
  function classes() {
    const raw = (el.getAttribute('class') || '').trim();
    return raw ? raw.split(/\s+/) : [];
  }
  function save(list) {
    if (list.length) el.setAttribute('class', list.join(' '));
    else el.removeAttribute('class');
  }
  return {
    add(...tokens) {
      const list = classes();
      for (const t of tokens) if (t && !list.includes(t)) list.push(t);
      save(list);
    },
    remove(...tokens) {
      save(classes().filter((c) => !tokens.includes(c)));
    },
    toggle(token, force) {
      const has = this.contains(token);
      const next = force !== undefined ? !!force : !has;
      if (next) this.add(token);
      else this.remove(token);
      return next;
    },
    contains(token) {
      return classes().includes(token);
    },
    [Symbol.iterator]() {
      return classes()[Symbol.iterator]();
    }
  };
}

function parseSingleSelector(sel) {
  const s = sel.trim();
  if (!s) return null;
  let tag = null;
  let id = null;
  const classes = [];
  const attrs = [];
  const nots = [];
  let rest = s.replace(/:not\(([^)]+)\)/g, (_, inner) => {
    nots.push(inner.trim());
    return '';
  });
  rest = rest.replace(/\[([^\]=]+)(?:=(?:"([^"]*)"|'([^']*)'|([^\]]*)))?\]/g, (_, name, v1, v2, v3) => {
    const val = v1 !== undefined ? v1 : v2 !== undefined ? v2 : v3 !== undefined ? v3 : null;
    attrs.push({ name: name.trim(), value: val });
    return '';
  });
  let openOnly = false;
  rest = rest.replace(/:open\b/g, () => { openOnly = true; return ''; });
  const m = rest.match(/^[a-zA-Z0-9_-]+/);
  if (m) {
    tag = m[0].toUpperCase();
    rest = rest.slice(m[0].length);
  }
  for (const part of rest.matchAll(/([#.])([a-zA-Z0-9_-]+)/g)) {
    if (part[1] === '#') id = part[2];
    else classes.push(part[2]);
  }
  return { tag, id, classes, attrs, nots, openOnly };
}

function matchesSingle(el, sel) {
  if (!el || el.nodeType !== 1) return false;
  const spec = typeof sel === 'string' ? parseSingleSelector(sel) : sel;
  if (!spec) return false;
  if (spec.tag && el.tagName !== spec.tag) return false;
  if (spec.id && el.id !== spec.id) return false;
  for (const cls of spec.classes) if (!el.classList.contains(cls)) return false;
  for (const a of spec.attrs) {
    if (!el.hasAttribute(a.name)) return false;
    if (a.value !== null && el.getAttribute(a.name) !== a.value) return false;
  }
  if (spec.openOnly && !el.open) return false;
  for (const n of spec.nots) if (matchesSingle(el, n)) return false;
  return true;
}

function splitSelectorGroup(selector) {
  return selector.split(',').map((s) => s.trim()).filter(Boolean);
}

function matchesComplex(el, selector) {
  for (const branch of splitSelectorGroup(selector)) {
    const tokens = [];
    let current = '';
    let bracketDepth = 0;
    let parenDepth = 0;
    for (let i = 0; i < branch.length; i++) {
      const ch = branch[i];
      if (ch === '[') bracketDepth++;
      else if (ch === ']') bracketDepth = Math.max(0, bracketDepth - 1);
      else if (ch === '(') parenDepth++;
      else if (ch === ')') parenDepth = Math.max(0, parenDepth - 1);
      if (bracketDepth === 0 && parenDepth === 0 && (ch === ' ' || ch === '>')) {
        if (current) { tokens.push(current); current = ''; }
        if (ch === '>') tokens.push('>');
      } else {
        current += ch;
      }
    }
    if (current) tokens.push(current);
    if (!tokens.length) continue;
    let idx = tokens.length - 1;
    if (!matchesSingle(el, tokens[idx])) continue;
    idx--;
    let cur = el;
    let matched = true;
    while (idx >= 0) {
      const tok = tokens[idx];
      if (tok === '>') {
        idx--;
        cur = cur.parentNode;
        if (!cur || !matchesSingle(cur, tokens[idx])) { matched = false; break; }
        idx--;
      } else {
        let p = cur.parentNode;
        while (p && !matchesSingle(p, tok)) p = p.parentNode;
        if (!p) { matched = false; break; }
        cur = p;
        idx--;
      }
    }
    if (matched) return true;
  }
  return false;
}

function collectElements(root, selector) {
  const out = [];
  function walk(node) {
    for (const child of node.childNodes) {
      if (child.nodeType === 1) {
        if (matchesComplex(child, selector)) out.push(child);
        walk(child);
      }
    }
  }
  walk(root);
  return out;
}

function decodeHtmlEntities(str) {
  return String(str)
    .replace(/&amp;/g, '&')
    .replace(/&lt;/g, '<')
    .replace(/&gt;/g, '>')
    .replace(/&quot;/g, '"')
    .replace(/&#39;/g, "'");
}

function makeEmitter() {
  const map = new Map();
  return {
    addEventListener(type, fn, opts) {
      if (typeof fn !== 'function') return;
      if (!map.has(type)) map.set(type, []);
      map.get(type).push({ fn, once: !!(opts && opts.once) });
    },
    removeEventListener(type, fn) {
      if (!map.has(type)) return;
      map.set(type, map.get(type).filter((entry) => entry.fn !== fn));
    },
    dispatchEvent(event) {
      const entries = (map.get(event.type) || []).slice();
      for (const entry of entries) {
        if (entry.once) this.removeEventListener(event.type, entry.fn);
        entry.fn.call(this, event);
      }
      return !event.defaultPrevented;
    }
  };
}

class TextNode {
  constructor(ownerDocument, value) {
    this.ownerDocument = ownerDocument;
    this.nodeType = 3;
    this.nodeValue = String(value);
    this.parentNode = null;
    this.childNodes = [];
  }
  get textContent() { return this.nodeValue; }
  set textContent(v) { this.nodeValue = String(v); }
  get nextSibling() {
    if (!this.parentNode) return null;
    const list = this.parentNode.childNodes;
    const i = list.indexOf(this);
    return i >= 0 && i + 1 < list.length ? list[i + 1] : null;
  }
  get isConnected() {
    let cur = this;
    while (cur.parentNode) cur = cur.parentNode;
    return cur === this.ownerDocument || cur === this.ownerDocument.documentElement;
  }
  cloneNode() { return new TextNode(this.ownerDocument, this.nodeValue); }
  isEqualNode(other) { return !!other && other.nodeType === 3 && other.nodeValue === this.nodeValue; }
}

class FragmentNode {
  constructor(ownerDocument) {
    this.ownerDocument = ownerDocument;
    this.nodeType = 11;
    this.parentNode = null;
    this.childNodes = [];
  }
  get children() { return this.childNodes.filter((n) => n.nodeType === 1); }
  get firstChild() { return this.childNodes[0] || null; }
  appendChild(node) { return this.insertBefore(node, null); }
  insertBefore(node, ref) {
    if (node.nodeType === 11) {
      for (const c of node.childNodes.slice()) this.insertBefore(c, ref);
      return node;
    }
    if (node.parentNode) node.parentNode.removeChild(node);
    const idx = ref ? this.childNodes.indexOf(ref) : -1;
    if (idx >= 0) this.childNodes.splice(idx, 0, node);
    else this.childNodes.push(node);
    node.parentNode = this;
    node.ownerDocument = this.ownerDocument;
    return node;
  }
  removeChild(node) {
    const idx = this.childNodes.indexOf(node);
    if (idx >= 0) { this.childNodes.splice(idx, 1); node.parentNode = null; }
    return node;
  }
}

class ElementNode {
  constructor(ownerDocument, tagName) {
    this.ownerDocument = ownerDocument;
    this.nodeType = 1;
    this.tagName = String(tagName).toUpperCase();
    this.parentNode = null;
    this.childNodes = [];
    this._attrs = new Map();
    this._emitter = makeEmitter();
    this._style = new Map();
    this._value = '';
    this._scrollTop = 0;
    this._forceDisconnected = false;
    this.inert = false;
    this.classList = makeClassList(this);
    const self = this;
    this.style = {
      setProperty(k, v) { self._style.set(k, String(v)); },
      getPropertyValue(k) { return self._style.get(k) || ''; },
      getPropertyPriority() { return ''; },
      removeProperty(k) { self._style.delete(k); }
    };
    this.dataset = new Proxy({}, {
      get(_, prop) {
        if (typeof prop !== 'string') return undefined;
        const attr = 'data-' + camelToKebab(prop);
        return self._attrs.has(attr) ? self._attrs.get(attr) : undefined;
      },
      set(_, prop, value) {
        self.setAttribute('data-' + camelToKebab(prop), String(value));
        return true;
      },
      deleteProperty(_, prop) {
        self.removeAttribute('data-' + camelToKebab(prop));
        return true;
      },
      ownKeys() {
        return Array.from(self._attrs.keys())
          .filter((k) => k.startsWith('data-'))
          .map((k) => kebabToCamel(k.slice(5)));
      },
      getOwnPropertyDescriptor(_, prop) {
        const attr = 'data-' + camelToKebab(prop);
        if (!self._attrs.has(attr)) return undefined;
        return { configurable: true, enumerable: true, value: self._attrs.get(attr) };
      }
    });
  }
  get children() { return this.childNodes.filter((n) => n.nodeType === 1); }
  get firstChild() { return this.childNodes[0] || null; }
  get nextSibling() {
    if (!this.parentNode) return null;
    const list = this.parentNode.childNodes;
    const i = list.indexOf(this);
    return i >= 0 && i + 1 < list.length ? list[i + 1] : null;
  }
  get nextElementSibling() {
    let n = this.nextSibling;
    while (n && n.nodeType !== 1) n = n.nextSibling;
    return n || null;
  }
  get parentElement() {
    return this.parentNode && this.parentNode.nodeType === 1 ? this.parentNode : null;
  }
  get previousElementSibling() {
    if (!this.parentNode) return null;
    const list = this.parentNode.childNodes;
    for (let i = list.indexOf(this) - 1; i >= 0; i--) {
      if (list[i].nodeType === 1) return list[i];
    }
    return null;
  }
  get attributes() {
    return Array.from(this._attrs.entries()).map(([name, value]) => ({ name, value }));
  }
  get id() { return this.getAttribute('id') || ''; }
  set id(v) { this.setAttribute('id', String(v)); }
  get className() { return this.getAttribute('class') || ''; }
  set className(v) { this.setAttribute('class', String(v)); }
  get hidden() { return this.hasAttribute('hidden'); }
  set hidden(v) { if (v) this.setAttribute('hidden', ''); else this.removeAttribute('hidden'); }
  get disabled() { return this.hasAttribute('disabled'); }
  set disabled(v) { if (v) this.setAttribute('disabled', ''); else this.removeAttribute('disabled'); }
  get open() { return this.hasAttribute('open'); }
  set open(v) { if (v) this.setAttribute('open', ''); else this.removeAttribute('open'); }
  get value() { return this.hasAttribute('value') ? (this._value || this.getAttribute('value')) : this._value; }
  set value(v) { this._value = String(v); }
  get scrollTop() { return this._scrollTop; }
  set scrollTop(v) { this._scrollTop = Number(v) || 0; }
  get scrollHeight() { return 0; }
  get clientHeight() { return 0; }
  get scrollWidth() { return 0; }
  get clientWidth() { return 0; }
  get offsetHeight() { return 0; }
  get offsetWidth() { return 0; }
  get isConnected() {
    if (this._forceDisconnected) return false;
    let cur = this;
    while (cur.parentNode) cur = cur.parentNode;
    return cur === this.ownerDocument || cur === this.ownerDocument.documentElement;
  }
  get textContent() {
    return this.childNodes.map((c) => c.textContent).join('');
  }
  set textContent(v) {
    this.childNodes.slice().forEach((c) => this.removeChild(c));
    if (v !== '' && v !== null && v !== undefined) {
      this.appendChild(new TextNode(this.ownerDocument, String(v)));
    }
  }
  get innerHTML() {
    return this.childNodes.map((c) => {
      if (c.nodeType === 3) return c.nodeValue;
      const attrs = Array.from(c._attrs.entries())
        .map(([k, v]) => v === '' ? k : `${k}="${v}"`)
        .join(' ');
      const openTag = attrs ? `<${c.tagName.toLowerCase()} ${attrs}>` : `<${c.tagName.toLowerCase()}>`;
      return `${openTag}${c.innerHTML}</${c.tagName.toLowerCase()}>`;
    }).join('');
  }
  set innerHTML(html) {
    this.childNodes.slice().forEach((c) => this.removeChild(c));
    const parsed = parseHtmlNodes(this.ownerDocument, String(html));
    for (const node of parsed) this.appendChild(node);
  }
  get outerHTML() {
    const attrs = Array.from(this._attrs.entries())
      .map(([k, v]) => v === '' ? k : `${k}="${v}"`)
      .join(' ');
    const openTag = attrs ? `<${this.tagName.toLowerCase()} ${attrs}>` : `<${this.tagName.toLowerCase()}>`;
    return `${openTag}${this.innerHTML}</${this.tagName.toLowerCase()}>`;
  }
  hasAttribute(name) { return this._attrs.has(String(name).toLowerCase()); }
  getAttribute(name) {
    const k = String(name).toLowerCase();
    return this._attrs.has(k) ? this._attrs.get(k) : null;
  }
  setAttribute(name, value) { this._attrs.set(String(name).toLowerCase(), String(value)); }
  removeAttribute(name) { this._attrs.delete(String(name).toLowerCase()); }
  appendChild(node) { return this.insertBefore(node, null); }
  insertBefore(node, ref) {
    if (node.nodeType === 11) {
      for (const c of node.childNodes.slice()) this.insertBefore(c, ref);
      return node;
    }
    if (node.parentNode) node.parentNode.removeChild(node);
    const idx = ref ? this.childNodes.indexOf(ref) : -1;
    if (idx >= 0) this.childNodes.splice(idx, 0, node);
    else this.childNodes.push(node);
    node.parentNode = this;
    node.ownerDocument = this.ownerDocument;
    return node;
  }
  removeChild(node) {
    const idx = this.childNodes.indexOf(node);
    if (idx >= 0) { this.childNodes.splice(idx, 1); node.parentNode = null; }
    return node;
  }
  remove() { if (this.parentNode) this.parentNode.removeChild(this); }
  replaceWith(other) {
    if (!this.parentNode) return;
    this.parentNode.insertBefore(other, this);
    this.parentNode.removeChild(this);
  }
  replaceChild(newNode, oldNode) {
    this.insertBefore(newNode, oldNode);
    this.removeChild(oldNode);
    return oldNode;
  }
  contains(node) {
    let cur = node;
    while (cur) {
      if (cur === this) return true;
      cur = cur.parentNode;
    }
    return false;
  }
  cloneNode(deep) {
    const clone = new ElementNode(this.ownerDocument, this.tagName);
    for (const [k, v] of this._attrs.entries()) clone._attrs.set(k, v);
    if (deep) for (const c of this.childNodes) clone.appendChild(c.cloneNode(true));
    return clone;
  }
  isEqualNode(other) {
    if (!other || other.nodeType !== 1 || other.tagName !== this.tagName) return false;
    if (this._attrs.size !== other._attrs.size) return false;
    for (const [k, v] of this._attrs.entries()) {
      if (!other._attrs.has(k) || other._attrs.get(k) !== v) return false;
    }
    if (this.childNodes.length !== other.childNodes.length) return false;
    return this.childNodes.every((c, i) => c.isEqualNode(other.childNodes[i]));
  }
  matches(sel) { return matchesComplex(this, sel); }
  closest(sel) {
    let cur = this;
    while (cur && cur.nodeType === 1) {
      if (matchesComplex(cur, sel)) return cur;
      cur = cur.parentNode;
    }
    return null;
  }
  querySelector(sel) { return collectElements(this, sel)[0] || null; }
  querySelectorAll(sel) { return collectElements(this, sel); }
  addEventListener(type, fn, opts) { this._emitter.addEventListener(type, fn, opts); }
  removeEventListener(type, fn) { this._emitter.removeEventListener(type, fn); }
  dispatchEvent(ev) { return this._emitter.dispatchEvent(ev); }
  focus() { this.ownerDocument.activeElement = this; }
  click() { this.dispatchEvent({ type: 'click', target: this, preventDefault() {}, stopPropagation() {} }); }
  close() { this.open = false; }
  getBoundingClientRect() { return { top: 0, left: 0, width: 100, height: 24, bottom: 24, right: 100 }; }
  setPointerCapture() {}
  releasePointerCapture() {}
  hasPointerCapture() { return false; }
  scrollIntoView() {}
}

function parseAttributes(attrStr, el) {
  const re = /([a-zA-Z0-9_:-]+)(?:\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+)))?/g;
  let m;
  while ((m = re.exec(attrStr))) {
    const val = m[2] !== undefined ? m[2] : m[3] !== undefined ? m[3] : m[4] !== undefined ? m[4] : '';
    el.setAttribute(m[1], decodeHtmlEntities(val));
  }
}

function parseHtmlNodes(doc, html) {
  const root = new FragmentNode(doc);
  const stack = [root];
  const voidTags = new Set(['meta', 'link', 'input', 'br', 'hr', 'img', 'source', 'path']);
  const tokenRe = /(<\/?[^>]+>)/g;
  let lastIdx = 0;
  let m;
  while ((m = tokenRe.exec(html))) {
    if (m.index > lastIdx) {
      const txt = decodeHtmlEntities(html.slice(lastIdx, m.index));
      if (txt) stack[stack.length - 1].appendChild(new TextNode(doc, txt));
    }
    lastIdx = tokenRe.lastIndex;
    const tagTok = m[1];
    if (tagTok.startsWith('<!--') || tagTok.startsWith('<!')) continue;
    if (tagTok.startsWith('</')) {
      const closeTag = tagTok.slice(2, -1).trim().toUpperCase();
      for (let i = stack.length - 1; i > 0; i--) {
        if (stack[i].tagName === closeTag) { stack.length = i; break; }
      }
    } else {
      const selfClose = tagTok.endsWith('/>');
      const inner = tagTok.slice(1, selfClose ? -2 : -1).trim();
      const spaceIdx = inner.search(/\s/);
      const tagName = (spaceIdx >= 0 ? inner.slice(0, spaceIdx) : inner).toLowerCase();
      const attrStr = spaceIdx >= 0 ? inner.slice(spaceIdx + 1) : '';
      const el = new ElementNode(doc, tagName);
      parseAttributes(attrStr, el);
      stack[stack.length - 1].appendChild(el);
      if (!selfClose && !voidTags.has(tagName)) stack.push(el);
    }
  }
  if (lastIdx < html.length) {
    const tail = decodeHtmlEntities(html.slice(lastIdx));
    if (tail) stack[stack.length - 1].appendChild(new TextNode(doc, tail));
  }
  return root.childNodes;
}

function parseHtmlDocument(html) {
  const doc = createDocumentFromHtml(html);
  const titleEl = doc.querySelector('title');
  doc.title = titleEl ? titleEl.textContent : '';
  return doc;
}

function createDocumentFromHtml(html) {
  const doc = {
    _emitter: makeEmitter(),
    visibilityState: 'visible',
    cookie: 'csrftoken=testtoken',
    activeElement: null,
    title: '',
    documentElement: null,
    body: null,
    createElement(tag) { return new ElementNode(doc, tag); },
    createDocumentFragment() { return new FragmentNode(doc); },
    importNode(node, deep) {
      const copy = node.cloneNode(deep);
      function rebind(n) { n.ownerDocument = doc; if (n.childNodes) n.childNodes.forEach(rebind); }
      rebind(copy);
      return copy;
    },
    getElementById(id) {
      return collectElements(doc.documentElement, '#' + id)[0] || null;
    },
    querySelector(sel) {
      if (doc.documentElement.matches(sel)) return doc.documentElement;
      return collectElements(doc.documentElement, sel)[0] || null;
    },
    querySelectorAll(sel) {
      const out = doc.documentElement.matches(sel) ? [doc.documentElement] : [];
      return out.concat(collectElements(doc.documentElement, sel));
    },
    contains(node) { return doc.documentElement.contains(node); },
    addEventListener(type, fn, opts) { doc._emitter.addEventListener(type, fn, opts); },
    removeEventListener(type, fn) { doc._emitter.removeEventListener(type, fn); },
    dispatchEvent(ev) { return doc._emitter.dispatchEvent(ev); }
  };
  const htmlEl = new ElementNode(doc, 'html');
  doc.documentElement = htmlEl;
  const nodes = parseHtmlNodes(doc, html);
  const parsedHtml = nodes.find((n) => n.nodeType === 1 && n.tagName === 'HTML');
  if (parsedHtml) {
    for (const [k, v] of parsedHtml._attrs.entries()) htmlEl._attrs.set(k, v);
    for (const child of parsedHtml.childNodes.slice()) htmlEl.appendChild(child);
  } else {
    const body = new ElementNode(doc, 'body');
    htmlEl.appendChild(body);
    for (const child of nodes.slice()) body.appendChild(child);
  }
  doc.body = collectElements(htmlEl, 'body')[0] || htmlEl;
  const titleEl = doc.querySelector('title');
  if (titleEl) doc.title = titleEl.textContent;
  return doc;
}

function createHarness(options) {
  const opts = options || {};
  const doc = createDocumentFromHtml(opts.html || '<html><body><article id="read"></article></body></html>');
  const intervals = [];
  const timeouts = [];
  let nextTimerId = 1;
  const winEmitter = makeEmitter();
  const fetchCalls = [];
  const fetchQueue = [];
  let fetchHandler = opts.fetchHandler || null;

  class MockCustomEvent {
    constructor(type, init) {
      this.type = type;
      this.detail = (init && init.detail !== undefined) ? init.detail : null;
      this.defaultPrevented = false;
    }
    preventDefault() { this.defaultPrevented = true; }
    stopPropagation() {}
  }

  class MockEvent {
    constructor(type, init) {
      this.type = type;
      Object.assign(this, init || {});
      this.defaultPrevented = false;
    }
    preventDefault() { this.defaultPrevented = true; }
    stopPropagation() {}
  }

  const locationUrl = new URL(opts.url || 'http://testserver/tatib/1/');
  const storageMap = () => {
    const m = new Map();
    return {
      getItem: (k) => (m.has(String(k)) ? m.get(String(k)) : null),
      setItem: (k, v) => m.set(String(k), String(v)),
      removeItem: (k) => m.delete(String(k))
    };
  };
  const windowObj = {
    location: {
      get href() { return locationUrl.href; },
      set href(v) { Object.assign(locationUrl, new URL(v, locationUrl.origin)); },
      get pathname() { return locationUrl.pathname; },
      get search() { return locationUrl.search; },
      get hash() { return locationUrl.hash; },
      reloadCallCount: 0,
      reload() { this.reloadCallCount += 1; }
    },
    history: {
      state: null,
      replaceState(s, _, u) {
        this.state = s;
        if (u) Object.assign(locationUrl, new URL(u, locationUrl.origin));
      },
      pushState(s, _, u) {
        this.state = s;
        if (u) Object.assign(locationUrl, new URL(u, locationUrl.origin));
      }
    },
    navigator: { onLine: true },
    sessionStorage: storageMap(),
    localStorage: storageMap(),
    getComputedStyle() {
      return {
        transitionDuration: '0s',
        animationDuration: '0s',
        getPropertyValue() { return '0s'; }
      };
    },
    URL,
    URLSearchParams,
    CustomEvent: MockCustomEvent,
    Event: MockEvent,
    DOMParser: class { parseFromString(html) { return parseHtmlDocument(html); } },
    AbortController: global.AbortController || class { constructor() { this.signal = {}; } abort() {} },
    document: doc,
    GKPS_FRESHNESS_INTERVAL: opts.interval || 10000,
    scrollY: 0,
    innerHeight: 900,
    scrollTo() {},
    scrollBy() {},
    matchMedia() { return { matches: false, addEventListener() {} }; },
    requestAnimationFrame(fn) { return this.setTimeout(() => fn(Date.now()), 0); },
    setInterval(fn, ms) {
      const id = nextTimerId++;
      intervals.push({ id, fn, ms, active: true });
      return id;
    },
    clearInterval(id) {
      const t = intervals.find((x) => x.id === id);
      if (t) t.active = false;
    },
    setTimeout(fn, ms) {
      const id = nextTimerId++;
      timeouts.push({ id, fn, ms, active: true });
      return id;
    },
    clearTimeout(id) {
      const t = timeouts.find((x) => x.id === id);
      if (t) t.active = false;
    },
    addEventListener(type, fn, o) { winEmitter.addEventListener(type, fn, o); },
    removeEventListener(type, fn) { winEmitter.removeEventListener(type, fn); },
    dispatchEvent(ev) { return winEmitter.dispatchEvent(ev); },
    RegExp,
    Error,
    WeakMap,
    Set,
    Map,
    Promise,
    console,
    Number,
    String,
    Array,
    Object,
    Math,
    JSON,
    encodeURIComponent,
    decodeURIComponent
  };
  windowObj.window = windowObj;
  windowObj.fetch = function (url, init) {
    const entry = { url: String(url), init: init || {}, resolve: null, reject: null };
    fetchCalls.push(entry);
    if (fetchHandler) return Promise.resolve(fetchHandler(url, init || {}, entry));
    return new Promise((resolve, reject) => {
      entry.resolve = (payload) => resolve({
        ok: payload.ok !== undefined ? payload.ok : true,
        status: payload.status !== undefined ? payload.status : 200,
        json: () => Promise.resolve(payload.json),
        text: () => Promise.resolve(payload.text !== undefined ? payload.text : '')
      });
      entry.reject = reject;
      fetchQueue.push(entry);
    });
  };
  Object.assign(windowObj, {
    location: windowObj.location,
    history: windowObj.history,
    fetch: windowObj.fetch,
    setInterval: windowObj.setInterval.bind(windowObj),
    clearInterval: windowObj.clearInterval.bind(windowObj),
    setTimeout: windowObj.setTimeout.bind(windowObj),
    clearTimeout: windowObj.clearTimeout.bind(windowObj),
    requestAnimationFrame: windowObj.requestAnimationFrame.bind(windowObj)
  });

  const ctx = vm.createContext(windowObj);
  return {
    ctx,
    window: windowObj,
    document: doc,
    intervals,
    timeouts,
    fetchCalls,
    fetchQueue,
    setFetchHandler(fn) { fetchHandler = fn; },
    loadScript(relPath) {
      const code = fs.readFileSync(relPath, 'utf8');
      vm.runInContext(code, ctx, { filename: relPath });
    },
    tickIntervals() {
      for (const item of intervals.slice()) if (item.active) item.fn();
    },
    runTimeouts() {
      for (const item of timeouts.slice()) {
        if (item.active) { item.active = false; item.fn(); }
      }
    },
    async flushMicrotasks() {
      for (let i = 0; i < 12; i++) await Promise.resolve();
    }
  };
}
"""


def run_node_scenario(script_body):
    if not NODE_BIN:
        raise unittest.SkipTest('node is not installed')
    full_js = f"""
{HARNESS_JS}
(async () => {{
{script_body}
}})().then(
  (out) => {{ console.log(JSON.stringify({{ ok: true, result: out }})); }},
  (err) => {{ console.error(err && err.stack ? err.stack : String(err)); process.exit(1); }}
);
"""
    proc = subprocess.run(
        [NODE_BIN, '-'],
        input=full_js,
        text=True,
        capture_output=True,
        cwd=str(REPO_ROOT),
        timeout=15,
    )
    if proc.returncode != 0:
        raise AssertionError(f'Node harness failed (exit {proc.returncode}):\n{proc.stderr}\n{proc.stdout}')
    data = json.loads(proc.stdout.strip().splitlines()[-1])
    return data['result']


class FreshnessLiveTrackingJsTests(SimpleTestCase):
    def test_boots_timer_on_unversioned_home_and_tracks_live_connected_read(self):
        out = run_node_scenario("""
          const h = createHarness({
            html: '<html><body><div id="freshnessBadge" hidden><button data-freshness-reload>Reload</button></div><article id="read" data-page-kind="" data-page-id="" data-page-version=""></article><dialog id="d" open></dialog></body></html>',
            url: 'http://testserver/'
          });
          h.loadScript('static/web/freshness.js');
          h.tickIntervals();
          const callsAtHome = h.fetchCalls.length;

          const oldRead = h.document.getElementById('read');
          const parent = oldRead.parentNode;
          const nextRead = h.document.createElement('article');
          nextRead.id = 'read';
          nextRead.setAttribute('data-page-kind', 'service');
          nextRead.setAttribute('data-page-id', '12');
          nextRead.setAttribute('data-page-version', '4');
          const btn = h.document.createElement('button');
          btn.id = 'editBtn';
          nextRead.appendChild(btn);
          const lockedBtn = h.document.createElement('button');
          lockedBtn.id = 'permBtn';
          lockedBtn.disabled = true;
          nextRead.appendChild(lockedBtn);
          parent.replaceChild(nextRead, oldRead);
          h.document.dispatchEvent(new h.window.CustomEvent('shell:page', {
            detail: { url: '/tatib/12/', kind: 'service' }
          }));

          h.tickIntervals();
          const urlAfterNav = h.fetchCalls[0] ? h.fetchCalls[0].url : null;
          h.fetchQueue[0].resolve({ ok: true, status: 200, json: { version: 5 } });
          await h.flushMicrotasks();

          const staleAfterExternalEdit = h.document.documentElement.dataset.pageStale === 'true';
          const badgeVisible = !h.document.getElementById('freshnessBadge').hidden;
          const dialogOpen = h.document.getElementById('d').open;
          const editBtnDisabled = btn.disabled;

          h.window.gkpsNavigate = (url, opts) => {
            nextRead.setAttribute('data-page-version', '5');
            h.document.dispatchEvent(new h.window.CustomEvent('shell:page', {
              detail: { url, kind: opts.kind }
            }));
            return Promise.resolve(true);
          };
          h.document.querySelector('[data-freshness-reload]').click();
          await h.flushMicrotasks();

          const editBtnRestored = !btn.disabled;
          const lockedBtnStayedDisabled = lockedBtn.disabled;
          h.tickIntervals();
          h.fetchQueue[1].resolve({ ok: true, status: 200, json: { version: 5 } });
          await h.flushMicrotasks();

          return {
            callsAtHome,
            urlAfterNav,
            staleAfterExternalEdit,
            badgeVisible,
            dialogOpen,
            editBtnDisabled,
            staleAfterReload: h.document.documentElement.dataset.pageStale || null,
            badgeHiddenAfterReload: h.document.getElementById('freshnessBadge').hidden,
            editBtnRestored,
            lockedBtnStayedDisabled,
            pollCountAfterReload: h.fetchCalls.length,
          };
        """)
        self.assertEqual(out['callsAtHome'], 0)
        self.assertEqual(out['urlAfterNav'], '/freshness/page/?kind=service&id=12')
        self.assertTrue(out['staleAfterExternalEdit'])
        self.assertTrue(out['badgeVisible'])
        self.assertFalse(out['dialogOpen'])
        self.assertTrue(out['editBtnDisabled'])
        self.assertIsNone(out['staleAfterReload'])
        self.assertTrue(out['badgeHiddenAfterReload'])
        self.assertTrue(out['editBtnRestored'])
        self.assertTrue(out['lockedBtnStayedDisabled'])
        self.assertEqual(out['pollCountAfterReload'], 2)

    def test_polls_template_song_and_ignores_bible_or_media_library(self):
        out = run_node_scenario("""
          const h = createHarness({
            html: '<html><body><div id="freshnessBadge" hidden><button data-freshness-reload>Reload</button></div><article id="read" data-page-kind="template" data-page-id="7" data-page-version="2"></article></body></html>'
          });
          h.loadScript('static/web/freshness.js');
          h.tickIntervals();
          if (h.fetchQueue[0]) { h.fetchQueue[0].resolve({ ok: true, status: 200, json: { version: 2 } }); await h.flushMicrotasks(); }
          const read = h.document.getElementById('read');
          read.setAttribute('data-page-kind', 'tatib');
          read.setAttribute('data-page-id', '8');
          h.tickIntervals();
          if (h.fetchQueue[1]) { h.fetchQueue[1].resolve({ ok: true, status: 200, json: { version: 2 } }); await h.flushMicrotasks(); }
          read.setAttribute('data-page-kind', 'song');
          read.setAttribute('data-page-id', '9');
          h.tickIntervals();
          if (h.fetchQueue[2]) { h.fetchQueue[2].resolve({ ok: true, status: 200, json: { version: 2 } }); await h.flushMicrotasks(); }
          read.setAttribute('data-page-kind', 'bible');
          read.setAttribute('data-page-id', '1');
          h.tickIntervals();
          read.setAttribute('data-page-kind', 'media-library');
          h.tickIntervals();
          return h.fetchCalls.map(c => c.url);
        """)
        self.assertEqual(out, [
            '/freshness/page/?kind=template&id=7',
            '/freshness/page/?kind=service&id=8',
            '/freshness/page/?kind=song&id=9',
        ])

    def test_stage_swaps_clear_stale_while_list_swaps_preserve_stale(self):
        out = run_node_scenario("""
          const h = createHarness({
            html: '<html><body><div id="freshnessBadge" hidden><button data-freshness-reload>Reload</button></div><article id="read" data-page-kind="service" data-page-id="5" data-page-version="1"><button id="b"></button></article></body></html>'
          });
          h.loadScript('static/web/freshness.js');
          const stageKinds = ['refresh','service','song','chapter','result','more','search','results','media-library','tatib','template'];
          const listKinds = ['rail','mode','sync','bible-book','lists'];

          async function triggerStale(ver) {
            h.tickIntervals();
            const q = h.fetchQueue[h.fetchQueue.length - 1];
            q.resolve({ ok: true, status: 200, json: { version: ver } });
            await h.flushMicrotasks();
          }

          let nextVer = 2;
          await triggerStale(nextVer++);
          const listResults = [];
          for (const kind of listKinds) {
            h.document.dispatchEvent(new h.window.CustomEvent('shell:page', { detail: { kind } }));
            listResults.push({
              kind,
              stale: h.document.documentElement.dataset.pageStale === 'true',
              badgeShown: !h.document.getElementById('freshnessBadge').hidden
            });
          }

          const stageResults = [];
          for (const kind of stageKinds) {
            h.document.dispatchEvent(new h.window.CustomEvent('shell:page', { detail: { kind } }));
            stageResults.push({
              kind,
              staleCleared: !h.document.documentElement.dataset.pageStale,
              badgeHidden: h.document.getElementById('freshnessBadge').hidden,
              buttonEnabled: !h.document.getElementById('b').disabled
            });
            h.document.getElementById('read').setAttribute('data-page-version', String(nextVer - 1));
            await triggerStale(nextVer++);
          }
          return { listResults, stageResults };
        """)
        for row in out['listResults']:
            self.assertTrue(row['stale'], f"list kind {row['kind']} unexpectedly cleared stale")
            self.assertTrue(row['badgeShown'], f"list kind {row['kind']} hid badge")
        for row in out['stageResults']:
            self.assertTrue(row['staleCleared'], f"stage kind {row['kind']} left stale active")
            self.assertTrue(row['badgeHidden'], f"stage kind {row['kind']} kept badge visible")
            self.assertTrue(row['buttonEnabled'], f"stage kind {row['kind']} left button disabled")


class FreshnessRaceFenceJsTests(SimpleTestCase):
    def test_in_flight_poll_across_navigation_or_refresh_is_discarded(self):
        out = run_node_scenario("""
          const h = createHarness({
            html: '<html><body><div id="freshnessBadge" hidden><button data-freshness-reload>Reload</button></div><article id="read" data-page-kind="service" data-page-id="5" data-page-version="1"><button id="b"></button></article></body></html>'
          });
          h.loadScript('static/web/freshness.js');

          h.tickIntervals();
          const stalePoll = h.fetchQueue[0];

          const read = h.document.getElementById('read');
          read.setAttribute('data-page-version', '2');
          h.document.dispatchEvent(new h.window.CustomEvent('shell:page', { detail: { kind: 'refresh' } }));

          stalePoll.resolve({ ok: true, status: 200, json: { version: 99 } });
          await h.flushMicrotasks();
          const staleAfterSameIdRefresh = !!h.document.documentElement.dataset.pageStale;

          h.tickIntervals();
          const navPoll = h.fetchQueue[1];
          read.setAttribute('data-page-kind', 'song');
          read.setAttribute('data-page-id', '88');
          read.setAttribute('data-page-version', '1');
          h.document.dispatchEvent(new h.window.CustomEvent('shell:page', { detail: { kind: 'song' } }));
          navPoll.resolve({ ok: true, status: 200, json: { version: 77 } });
          await h.flushMicrotasks();

          return {
            staleAfterSameIdRefresh,
            staleAfterCrossNav: !!h.document.documentElement.dataset.pageStale,
            badgeHidden: h.document.getElementById('freshnessBadge').hidden
          };
        """)
        self.assertFalse(out['staleAfterSameIdRefresh'])
        self.assertFalse(out['staleAfterCrossNav'])
        self.assertTrue(out['badgeHidden'])

    def test_editor_saved_view_update_suppresses_polls_until_settled_and_fences_prior_polls(self):
        out = run_node_scenario("""
          const h = createHarness({
            html: '<html><body><div id="freshnessBadge" hidden><button data-freshness-reload>Reload</button></div><article id="read" data-page-kind="service" data-page-id="5" data-page-version="1"></article></body></html>'
          });
          h.loadScript('static/web/freshness.js');

          h.tickIntervals();
          const earlyPoll = h.fetchQueue[0];

          let resolveSave;
          const viewUpdate = new Promise((r) => { resolveSave = r; });
          h.document.dispatchEvent(new h.window.CustomEvent('editor:saved', {
            detail: { kind: 'entry', viewUpdate }
          }));

          h.tickIntervals();
          const pollsWhileSaving = h.fetchCalls.length;

          earlyPoll.resolve({ ok: true, status: 200, json: { version: 2 } });
          await h.flushMicrotasks();
          const staleDuringSave = !!h.document.documentElement.dataset.pageStale;

          h.document.getElementById('read').setAttribute('data-page-version', '2');
          resolveSave(true);
          await h.flushMicrotasks();

          h.tickIntervals();
          const pollsAfterSave = h.fetchCalls.length;
          h.fetchQueue[1].resolve({ ok: true, status: 200, json: { version: 2 } });
          await h.flushMicrotasks();

          return {
            pollsWhileSaving,
            staleDuringSave,
            pollsAfterSave,
            staleAfterMatchingPoll: !!h.document.documentElement.dataset.pageStale
          };
        """)
        self.assertEqual(out['pollsWhileSaving'], 1)
        self.assertFalse(out['staleDuringSave'])
        self.assertEqual(out['pollsAfterSave'], 2)
        self.assertFalse(out['staleAfterMatchingPoll'])

    def test_malformed_payloads_and_http_or_network_errors_never_invalidate_and_release_inflight_lock(self):
        out = run_node_scenario("""
          const h = createHarness({
            html: '<html><body><div id="freshnessBadge" hidden><button data-freshness-reload>Reload</button></div><article id="read" data-page-kind="service" data-page-id="5" data-page-version="3"></article></body></html>'
          });
          h.loadScript('static/web/freshness.js');

          h.tickIntervals();
          h.tickIntervals();
          const overlappingCount = h.fetchCalls.length;
          h.fetchQueue[0].reject(new Error('offline'));
          await h.flushMicrotasks();

          const badResponses = [
            { ok: false, status: 500, json: { version: 99 } },
            { ok: false, status: 404, json: {} },
            { ok: true, status: 200, json: {} },
            { ok: true, status: 200, json: { version: null } },
            { ok: true, status: 200, json: { version: '4' } },
            { ok: true, status: 200, json: { version: NaN } },
            { ok: true, status: 200, json: { version: Infinity } },
          ];
          for (const resp of badResponses) {
            h.tickIntervals();
            h.fetchQueue[h.fetchQueue.length - 1].resolve(resp);
            await h.flushMicrotasks();
          }

          return {
            overlappingCount,
            totalCalls: h.fetchCalls.length,
            stale: !!h.document.documentElement.dataset.pageStale,
            badgeHidden: h.document.getElementById('freshnessBadge').hidden
          };
        """)
        self.assertEqual(out['overlappingCount'], 1)
        self.assertEqual(out['totalCalls'], 8)
        self.assertFalse(out['stale'])
        self.assertTrue(out['badgeHidden'])


class ReorderBaselineSyncJsTests(SimpleTestCase):
    def test_entry_reorder_fences_polls_and_syncs_baseline_including_queued_and_failed_writes(self):
        out = run_node_scenario("""
          const h = createHarness({
            html: '<html><body>'
              + '<div id="freshnessBadge" hidden><button data-freshness-reload>Reload</button></div>'
              + '<div class="ch__reorder" data-reorder-group="1" data-reorder-for="5" data-reorder-endpoint="/editor/entry/reorder/"></div>'
              + '<ul id="chList">'
              + '  <li data-move-row="1"><a data-i="10" data-num="1"><span class="songrow__c">1</span></a><button id="g10" data-move-grip="10"></button></li>'
              + '  <li data-move-row="1"><a data-i="11" data-num="2"><span class="songrow__c">2</span></a><button id="g11" data-move-grip="11"></button></li>'
              + '</ul>'
              + '<article id="read" data-page-kind="service" data-page-id="5" data-page-version="3">'
              + '  <div id="readBody"><section data-entry-pk="10"></section><section data-entry-pk="11"></section></div>'
              + '</article>'
              + '</body></html>'
          });
          const events = [];
          h.document.addEventListener('freshness:write', (e) => events.push(['write', e.detail]));
          h.document.addEventListener('freshness:baseline', (e) => events.push(['baseline', e.detail]));

          h.loadScript('static/web/freshness.js');
          h.loadScript('static/web/reorder.js');

          const g10 = h.document.getElementById('g10');
          h.document.dispatchEvent(new h.window.Event('keydown', { key: 'ArrowDown', target: g10 }));
          h.runTimeouts();

          const urlsWhileFirstInFlight = h.fetchCalls.map(c => c.url);
          h.tickIntervals();
          const pollSuppressedDuringWrite1 = h.fetchCalls.length === 1;

          // Queue a second move while first reorder POST is still open
          h.document.dispatchEvent(new h.window.Event('keydown', { key: 'ArrowUp', target: g10 }));
          h.runTimeouts();
          h.fetchQueue[0].resolve({
            ok: true, status: 200,
            json: { ok: true, entries: [{ entry: 11, order_number: 1 }, { entry: 10, order_number: 2 }], version: 4 }
          });
          await h.flushMicrotasks();

          const versionAfterFirst = h.document.getElementById('read').dataset.pageVersion;
          const twoPostsSent = h.fetchCalls.filter(c => c.url === '/editor/entry/reorder/').length === 2;
          h.tickIntervals();
          const pollSuppressedDuringQueued = h.fetchCalls.length === 2;

          h.fetchQueue[1].resolve({
            ok: true, status: 200,
            json: { ok: true, entries: [{ entry: 10, order_number: 1 }, { entry: 11, order_number: 2 }], version: 5 }
          });
          await h.flushMicrotasks();
          const versionAfterSecond = h.document.getElementById('read').dataset.pageVersion;

          // Poll now sees version 5 (matches new baseline)
          h.tickIntervals();
          const pollUrlAfterWrites = h.fetchCalls[2] ? h.fetchCalls[2].url : null;
          if (h.fetchQueue[2]) {
            h.fetchQueue[2].resolve({ ok: true, status: 200, json: { version: 5 } });
            await h.flushMicrotasks();
          }

          // Simulate a failing reorder and ensure write fence releases
          h.document.dispatchEvent(new h.window.Event('keydown', { key: 'ArrowDown', target: g10 }));
          h.runTimeouts();
          if (h.fetchQueue[3]) {
            h.fetchQueue[3].resolve({ ok: false, status: 500, json: {} });
            await h.flushMicrotasks();
          }
          h.tickIntervals();
          const recoveredPollCount = h.fetchCalls.filter(c => c.url.startsWith('/freshness/page/')).length;

          return {
            urlsWhileFirstInFlight,
            pollSuppressedDuringWrite1,
            pollSuppressedDuringQueued,
            twoPostsSent,
            versionAfterFirst,
            versionAfterSecond,
            pollUrlAfterWrites,
            recoveredPollCount,
            stale: !!h.document.documentElement.dataset.pageStale,
            events
          };
        """)
        self.assertEqual(out['urlsWhileFirstInFlight'], ['/editor/entry/reorder/'])
        self.assertTrue(out['pollSuppressedDuringWrite1'])
        self.assertTrue(out['pollSuppressedDuringQueued'])
        self.assertTrue(out['twoPostsSent'])
        self.assertEqual(out['versionAfterFirst'], '4')
        self.assertEqual(out['versionAfterSecond'], '5')
        self.assertEqual(out['pollUrlAfterWrites'], '/freshness/page/?kind=service&id=5')
        self.assertEqual(out['recoveredPollCount'], 2)
        self.assertFalse(out['stale'])

    def test_verse_reorder_fences_polls_and_syncs_baseline(self):
        out = run_node_scenario("""
          const h = createHarness({
            html: '<html><body>'
              + '<div id="freshnessBadge" hidden><button data-freshness-reload>Reload</button></div>'
              + '<article id="read" data-page-kind="song" data-page-id="9" data-page-version="7">'
              + '  <button data-add-verse="1" data-song="9"></button>'
              + '  <div id="readBody">'
              + '    <div class="v" data-verse="101"><span class="v__n">1</span><button id="vg1" class="v__grip"></button></div>'
              + '    <div class="v" data-verse="102"><span class="v__n">2</span><button id="vg2" class="v__grip"></button></div>'
              + '  </div>'
              + '</article>'
              + '</body></html>'
          });
          h.loadScript('static/web/freshness.js');
          h.loadScript('static/web/songs_verse.js');

          const vg1 = h.document.getElementById('vg1');
          h.document.dispatchEvent(new h.window.Event('keydown', { key: 'ArrowDown', target: vg1 }));

          const urlsWhileInFlight = h.fetchCalls.map(c => c.url);
          h.tickIntervals();
          const pollSuppressedDuringWrite = h.fetchCalls.length === 1;

          h.fetchQueue[0].resolve({
            ok: true, status: 200,
            json: { ok: true, order: [102, 101], version: 8 }
          });
          await h.flushMicrotasks();
          const versionAfterReorder = h.document.getElementById('read').dataset.pageVersion;

          h.tickIntervals();
          const pollUrl = h.fetchCalls[1] ? h.fetchCalls[1].url : null;
          if (h.fetchQueue[1]) {
            h.fetchQueue[1].resolve({ ok: true, status: 200, json: { version: 8 } });
            await h.flushMicrotasks();
          }

          // Failure branch must release write fence too
          h.document.dispatchEvent(new h.window.Event('keydown', { key: 'ArrowUp', target: vg1 }));
          if (h.fetchQueue[2]) {
            h.fetchQueue[2].resolve({ ok: false, status: 500, json: {} });
            await h.flushMicrotasks();
          }
          h.tickIntervals();
          const pollsAfterFailure = h.fetchCalls.filter(c => c.url.startsWith('/freshness/page/')).length;

          return {
            urlsWhileInFlight,
            pollSuppressedDuringWrite,
            versionAfterReorder,
            pollUrl,
            pollsAfterFailure,
            stale: !!h.document.documentElement.dataset.pageStale
          };
        """)
        self.assertEqual(out['urlsWhileInFlight'], ['/editor/verse/reorder/'])
        self.assertTrue(out['pollSuppressedDuringWrite'])
        self.assertEqual(out['versionAfterReorder'], '8')
        self.assertEqual(out['pollUrl'], '/freshness/page/?kind=song&id=9')
        self.assertEqual(out['pollsAfterFailure'], 2)
        self.assertFalse(out['stale'])


SHELL_HTML_JS = r"""
function buildShellHtml(opts) {
  const o = opts || {};
  const section = o.section || 'tatib';
  const pageKind = o.pageKind !== undefined ? o.pageKind : 'service';
  const readKind = o.readKind !== undefined ? o.readKind : 'tatib';
  const pageId = o.pageId !== undefined ? o.pageId : '5';
  const pageVersion = o.pageVersion !== undefined ? o.pageVersion : '3';
  const stageBody = o.stageBody !== undefined ? o.stageBody : '<p id="stageLyric">Old Lyric</p>';
  const panelItems = o.panelItems !== undefined ? o.panelItems
    : '<a class="book" href="/songs/book/1/" aria-current="true"><span class="book__n">Kidung</span></a>';
  const chItems = o.chItems !== undefined ? o.chItems
    : '<li><a class="songrow" data-i="10" href="/songs/10/"><span class="songrow__t">Old Song</span></a></li>';
  return `<html data-section="${section}" data-nav="open" data-ch="open" data-read="on" data-home="reading">
    <head><title>${o.title || 'Service 5'}</title></head>
    <body>
      <div id="freshnessBadge" hidden><button data-freshness-reload>Reload</button></div>
      <div id="live" aria-live="polite"></div>
      <button id="drawerControl"></button><div id="drawerBackdrop" hidden></div>
      <aside class="rail">
        <a id="railSearch" href="/">Search</a>
        <a data-panel="alkitab" href="/bible/">Alkitab</a>
        <a data-panel="kidung" href="/songs/">Kidung</a>
        <a data-panel="tatib" href="/tatib/">Tata Ibadah</a>
        <a id="railMediaLibrary" href="/media/">Media</a>
      </aside>
      <aside id="panel">
        <h2 id="panelTitle">Panel</h2>
        <div class="panel__filter">
          <div class="filter-box"><label for="bookFilter">Filter</label><input id="bookFilter"><button class="field-clear" hidden></button></div>
          <button id="panelCollapse"></button>
        </div>
        <button id="panelExpand"></button>
        <button id="indUp"></button><div id="panelBody">${panelItems}</div><button id="indDown"></button>
        <div id="panelEmpty" hidden><p class="listempty__title"></p><p class="listempty__hint"></p></div>
      </aside>
      <aside id="chapters">
        <h2 id="chTitle">Chapters</h2>
        <div class="ch__top">
          <div class="ch__search"><div class="filter-box"><label for="songFilter">Filter songs</label><input id="songFilter"><button class="field-clear" hidden></button></div><button id="songSort"></button></div>
          <button id="chCollapse"></button>
        </div>
        <button id="chUp"></button><div id="chBody" data-book-id="1"><ul id="chList">${chItems}</ul></div><button id="chDown"></button>
        <div id="chEmpty" hidden><p class="listempty__title"></p><p class="listempty__hint"></p></div>
      </aside>
      <main class="stage">
        <section id="searchHome"></section>
        <section id="searchResults" hidden></section>
        <article class="read" id="read" data-page-kind="${pageKind}" data-page-id="${pageId}" data-page-version="${pageVersion}" data-kind="${readKind}">
          <div id="readBody">${stageBody}</div>
          <a id="langTb" href="?ed=tb">TB</a><a id="langSim" href="?ed=sim">SIM</a>
          <form id="globalSearch"><input id="searchQuery"></form>
        </article>
      </main>
    </body></html>`;
}
"""


class FreshnessCacheBfcacheAndSyncJsTests(SimpleTestCase):
    def test_from_server_passes_no_store_cache_option(self):
        out = run_node_scenario(SHELL_HTML_JS + """
          const h = createHarness({
            html: buildShellHtml({ section: 'tatib', pageKind: 'service', pageId: '5', pageVersion: '3' }),
            url: 'http://testserver/tatib/5/'
          });
          h.loadScript('static/web/reading.js');
          const p = h.window.gkpsNavigate('/tatib/5/', { kind: 'refresh', forceServer: true });
          const navFetch = h.fetchCalls.find(c => c.url === '/tatib/5/');
          if (h.fetchQueue[0]) {
            h.fetchQueue[0].resolve({
              ok: true, status: 200,
              text: buildShellHtml({ section: 'tatib', pageKind: 'service', pageId: '5', pageVersion: '4', stageBody: '<p>Fresh</p>' })
            });
          }
          await p;
          return { cacheOption: navFetch ? (navFetch.init.cache || null) : null };
        """)
        self.assertEqual(out['cacheOption'], 'no-store')

    def test_pageshow_persisted_triggers_quiet_refresh_only_for_versioned_pages(self):
        out = run_node_scenario("""
          const h = createHarness({
            html: '<html><body><div id="freshnessBadge" hidden><button data-freshness-reload>Reload</button></div><article id="read" data-page-kind="service" data-page-id="5" data-page-version="3"></article></body></html>',
            url: 'http://testserver/tatib/5/?mode=service'
          });
          const calls = [];
          let resolveNav;
          h.window.gkpsNavigate = (url, opts) => {
            calls.push({ url, opts });
            return new Promise((r) => { resolveNav = r; });
          };
          h.document.documentElement.dataset.pageStale = 'true';
          h.document.getElementById('freshnessBadge').hidden = false;

          h.loadScript('static/web/freshness.js');

          // persisted=false must NOT navigate
          h.window.dispatchEvent(new h.window.Event('pageshow', { persisted: false }));
          const countAfterNonPersisted = calls.length;

          // persisted=true keeps stale visible if refresh fails (e.g. offline), and clears when refresh succeeds
          h.window.dispatchEvent(new h.window.Event('pageshow', { persisted: true }));
          const staleWhileRefreshing = !!h.document.documentElement.dataset.pageStale;
          h.tickIntervals();
          const pollCountWhileRefreshing = h.fetchCalls.filter(c => c.url.startsWith('/freshness/page/')).length;

          resolveNav(false);
          await h.flushMicrotasks();
          const staleAfterFailedRefresh = !!h.document.documentElement.dataset.pageStale;
          const badgeShownAfterFailedRefresh = !h.document.getElementById('freshnessBadge').hidden;

          h.window.dispatchEvent(new h.window.Event('pageshow', { persisted: true }));
          h.document.getElementById('read').setAttribute('data-page-version', '4');
          resolveNav(true);
          await h.flushMicrotasks();
          const staleAfterPersisted = !!h.document.documentElement.dataset.pageStale;
          const badgeHidden = h.document.getElementById('freshnessBadge').hidden;

          h.tickIntervals();
          const pollCountAfterSettled = h.fetchCalls.filter(c => c.url.startsWith('/freshness/page/')).length;

          // Non-versioned Bible page with persisted=true must NOT navigate
          const read = h.document.getElementById('read');
          read.setAttribute('data-page-kind', 'bible');
          read.setAttribute('data-page-id', '1');
          read.setAttribute('data-page-version', '');
          h.window.dispatchEvent(new h.window.Event('pageshow', { persisted: true }));

          return {
            countAfterNonPersisted,
            calls,
            staleWhileRefreshing,
            staleAfterFailedRefresh,
            badgeShownAfterFailedRefresh,
            staleAfterPersisted,
            badgeHidden,
            pollCountWhileRefreshing,
            pollCountAfterSettled
          };
        """)
        self.assertEqual(out['countAfterNonPersisted'], 0)
        self.assertEqual(len(out['calls']), 2)
        self.assertEqual(out['calls'][1]['url'], '/tatib/5/?mode=service')
        self.assertEqual(out['calls'][1]['opts'], {
            'kind': 'refresh', 'quiet': True, 'skipHistory': True, 'forceServer': True
        })
        self.assertTrue(out['staleWhileRefreshing'])
        self.assertTrue(out['staleAfterFailedRefresh'])
        self.assertTrue(out['badgeShownAfterFailedRefresh'])
        self.assertFalse(out['staleAfterPersisted'])
        self.assertTrue(out['badgeHidden'])
        self.assertEqual(out['pollCountWhileRefreshing'], 0)
        self.assertEqual(out['pollCountAfterSettled'], 1)

    def test_cross_section_song_edit_refreshes_open_service_stage_and_keeps_kidung_sidebar(self):
        out = run_node_scenario(SHELL_HTML_JS + """
          const h = createHarness({
            html: buildShellHtml({
              section: 'tatib', pageKind: 'service', pageId: '5', pageVersion: '3',
              stageBody: '<p id="stageLyric">Old Lyric</p>'
            }),
            url: 'http://testserver/tatib/5/'
          });
          h.loadScript('static/web/reading.js');
          h.loadScript('static/web/freshness.js');

          const shellEvents = [];
          h.document.addEventListener('shell:page', (e) => shellEvents.push(e.detail));

          // Switch rail to kidung and open a songbook while service 5 stays on stage
          h.window.gkpsNavigate('/songs/', { kind: 'rail', section: 'kidung' });
          const railCall = h.fetchQueue.find(c => c.url === '/songs/');
          railCall.resolve({
            ok: true, status: 200,
            text: buildShellHtml({
              section: 'kidung', pageKind: 'song', pageId: '10', pageVersion: '1',
              panelItems: '<a class="book" href="/songs/book/1/"><span class="book__n">Kidung</span></a>',
              chItems: ''
            })
          });
          await h.flushMicrotasks();

          h.window.gkpsNavigate('/songs/book/1/', { kind: 'lists' });
          const bookCall = h.fetchQueue.find(c => c.url === '/songs/book/1/');
          bookCall.resolve({
            ok: true, status: 200,
            text: buildShellHtml({
              section: 'kidung', pageKind: 'song', pageId: '10', pageVersion: '1',
              panelItems: '<a class="book" href="/songs/book/1/" aria-current="true"><span class="book__n">Kidung</span></a>',
              chItems: '<li><a class="songrow" data-i="10" href="/songs/10/"><span class="songrow__t">Old Song</span></a></li>'
            })
          });
          await h.flushMicrotasks();

          // Drop earlier queued freshness list poll requests so we isolate editor:saved fetches
          h.fetchQueue.length = 0;

          // Dispatch editor:saved with kind='song'
          const savedEvent = new h.window.CustomEvent('editor:saved', {
            detail: { kind: 'song', id: 10 }
          });
          h.document.dispatchEvent(savedEvent);

          // Polls must be suppressed until viewUpdate (list + stage refresh) settles
          h.tickIntervals();
          const pollCountDuringCrossSave = h.fetchCalls.filter(c => c.url.startsWith('/freshness/page/')).length;

          const pendingFetches = h.fetchQueue.splice(0, h.fetchQueue.length);
          for (const req of pendingFetches) {
            if (req.url === '/tatib/5/') {
              req.resolve({
                ok: true, status: 200,
                text: buildShellHtml({
                  section: 'tatib', pageKind: 'service', pageId: '5', pageVersion: '4',
                  stageBody: '<p id="stageLyric">Updated Lyric</p>'
                })
              });
            } else {
              req.resolve({
                ok: true, status: 200,
                text: buildShellHtml({
                  section: 'kidung', pageKind: 'song', pageId: '10', pageVersion: '2',
                  panelItems: '<a class="book" href="/songs/book/1/" aria-current="true"><span class="book__n">Kidung</span></a>',
                  chItems: '<li><a class="songrow" data-i="10" href="/songs/10/"><span class="songrow__t">Updated Song</span></a></li>'
                })
              });
            }
          }
          const updated = await savedEvent.detail.viewUpdate;
          await h.flushMicrotasks();

          // Next poll sees version 4 matching updated #read
          h.tickIntervals();
          const lastPoll = h.fetchQueue[h.fetchQueue.length - 1];
          if (lastPoll) {
            lastPoll.resolve({ ok: true, status: 200, json: { version: 4 } });
            await h.flushMicrotasks();
          }

          return {
            requestedUrls: pendingFetches.map(r => [r.url, r.init.cache || null]),
            pollCountDuringCrossSave,
            updated,
            activeSectionAttr: h.document.documentElement.dataset.section,
            chRowText: h.document.getElementById('chList').textContent.trim(),
            stageLyricText: h.document.getElementById('stageLyric').textContent,
            stageVersion: h.document.getElementById('read').dataset.pageVersion,
            stale: !!h.document.documentElement.dataset.pageStale,
            preserveEvent: shellEvents.find(d => d.preserveSidebar === true) || null
          };
        """)
        urls = dict(out['requestedUrls'])
        self.assertIn('/tatib/5/', urls)
        self.assertEqual(urls['/tatib/5/'], 'no-store')
        self.assertEqual(out['pollCountDuringCrossSave'], 0)
        self.assertTrue(out['updated'])
        self.assertEqual(out['activeSectionAttr'], 'kidung')
        self.assertIn('Updated Song', out['chRowText'])
        self.assertEqual(out['stageLyricText'], 'Updated Lyric')
        self.assertEqual(out['stageVersion'], '4')
        self.assertFalse(out['stale'])
        self.assertEqual(out['preserveEvent'], {
            'url': '/tatib/5/', 'kind': 'refresh', 'preserveSidebar': True
        })

    def test_cross_section_stage_refresh_discards_superseded_response_on_navigation(self):
        out = run_node_scenario(SHELL_HTML_JS + """
          const h = createHarness({
            html: buildShellHtml({
              section: 'tatib', pageKind: 'template', pageId: '7', pageVersion: '3',
              stageBody: '<p id="stageLyric">Template Lyric</p>'
            }),
            url: 'http://testserver/tatib/7/?mode=template'
          });
          h.loadScript('static/web/reading.js');
          h.loadScript('static/web/freshness.js');

          h.window.gkpsNavigate('/songs/', { kind: 'rail', section: 'kidung' });
          h.fetchQueue.find(c => c.url === '/songs/').resolve({
            ok: true, status: 200,
            text: buildShellHtml({
              section: 'kidung', pageKind: 'song', pageId: '10', pageVersion: '1',
              panelItems: '<a class="book" href="/songs/book/1/" aria-current="true"><span class="book__n">Kidung</span></a>',
              chItems: '<li><a class="songrow" data-i="10" href="/songs/10/"><span class="songrow__t">Song 10</span></a></li>'
            })
          });
          await h.flushMicrotasks();
          h.fetchQueue.length = 0;

          const savedEvent = new h.window.CustomEvent('editor:saved', {
            detail: { kind: 'song', id: 10 }
          });
          h.document.dispatchEvent(savedEvent);
          const staleStageReq = h.fetchQueue.find(c => c.url === '/tatib/7/?mode=template');
          const listReq = h.fetchQueue.find(c => c.url !== '/tatib/7/?mode=template');

          // User navigates to song 10 on stage before template refresh settles
          h.window.gkpsNavigate('/songs/10/', { kind: 'song' });
          h.fetchQueue.find(c => c.url === '/songs/10/').resolve({
            ok: true, status: 200,
            text: buildShellHtml({
              section: 'kidung', pageKind: 'song', pageId: '10', pageVersion: '9',
              readKind: 'song', stageBody: '<p id="stageLyric">Song 10 New Stage</p>'
            })
          });
          await h.flushMicrotasks();

          if (listReq) listReq.resolve({ ok: true, status: 200, text: buildShellHtml({ section: 'kidung' }) });
          staleStageReq.resolve({
            ok: true, status: 200,
            text: buildShellHtml({
              section: 'tatib', pageKind: 'template', pageId: '7', pageVersion: '4',
              stageBody: '<p id="stageLyric">Superseded Template</p>'
            })
          });
          const res = await savedEvent.detail.viewUpdate;
          return {
            res,
            stageLyricText: h.document.getElementById('stageLyric').textContent,
            stageKind: h.document.getElementById('read').dataset.pageKind
          };
        """)
        self.assertFalse(out['res'])
        self.assertEqual(out['stageLyricText'], 'Song 10 New Stage')
        self.assertEqual(out['stageKind'], 'song')

    def test_converge_race_and_epoch_hardening(self):
        out = run_node_scenario(SHELL_HTML_JS + """
          const h = createHarness({
            html: buildShellHtml({
              section: 'tatib', pageKind: 'service', pageId: '5', pageVersion: '4',
              stageBody: '<p id="stageLyric">V4</p>'
            })
              .replace('<div id="chBody"', '<div class="ch__reorder" data-reorder-group="1" data-reorder-for="5" data-reorder-endpoint="/editor/entry/reorder/"></div><div id="chBody"')
              .replace(
                '<li><a class="songrow" data-i="10" href="/songs/10/"><span class="songrow__t">Old Song</span></a></li>',
                '<li data-move-row="1"><a class="songrow" data-i="10" data-num="1" href="/songs/10/"><span class="songrow__c">1</span><span class="songrow__t">E1</span></a><button id="eg1" data-move-grip="10"></button></li>'
                + '<li data-move-row="1"><a class="songrow" data-i="11" data-num="2" href="/songs/11/"><span class="songrow__c">2</span><span class="songrow__t">E2</span></a><button id="eg2" data-move-grip="11"></button></li>'
              ),
            url: 'http://testserver/tatib/5/'
          });
          h.window.gkpsDisplay = { changed() { throw new Error('UI crash'); } };
          let failureToasts = 0;
          h.window.gkpsEditFeedback = {
            beginAction() { return { success() {}, failure() { failureToasts += 1; } }; }
          };

          h.loadScript('static/web/reading.js');
          h.loadScript('static/web/freshness.js');
          h.loadScript('static/web/reorder.js');

          // 1. Backward baseline regression is rejected (4 -> 3)
          h.document.dispatchEvent(new h.window.CustomEvent('freshness:baseline', {
            detail: { kind: 'service', id: '5', version: 3 }
          }));
          const versionAfterBackwardBaseline = h.document.getElementById('read').dataset.pageVersion;

          // 2. Post-success UI callback throw neither double-decrements pendingWrites nor triggers restore/failure toast
          const eg1 = h.document.getElementById('eg1');
          h.document.dispatchEvent(new h.window.Event('keydown', { key: 'ArrowDown', target: eg1 }));
          h.runTimeouts();
          const req1 = h.fetchQueue.find(c => c.url === '/editor/entry/reorder/');
          req1.resolve({ ok: true, status: 200, json: { ok: true, entries: [], version: 5 } });
          await h.flushMicrotasks();

          // If pendingWrites had double-decremented to -1, another write + false end wouldn't work or polls break;
          // test next entry reorder in-flight followed by shell:page resets epoch and unblocks poll immediately.
          h.document.dispatchEvent(new h.window.Event('keydown', { key: 'ArrowUp', target: eg1 }));
          h.runTimeouts();
          const oldReorderReq = h.fetchQueue.filter(c => c.url === '/editor/entry/reorder/').pop();

          h.document.getElementById('read').setAttribute('data-page-id', '6');
          h.document.getElementById('read').setAttribute('data-page-version', '10');
          h.document.dispatchEvent(new h.window.CustomEvent('shell:page', { detail: { kind: 'service' } }));

          // Immediately after shell:page (before oldReorderReq settles), polling service 6 works!
          h.fetchQueue.length = 0;
          h.tickIntervals();
          const immediateService6Poll = h.fetchCalls.some(c => c.url === '/freshness/page/?kind=service&id=6');
          if (h.fetchQueue.length) {
            h.fetchQueue[0].resolve({ ok: true, status: 200, json: { version: 10 } });
            await h.flushMicrotasks();
          }

          // Now oldReorderReq for service 5 arrives late; must NOT overwrite failureToasts or version 10!
          oldReorderReq.resolve({ ok: false, status: 500, json: {} });
          await h.flushMicrotasks();

          // 3. Rapid double cross-section refreshStageOnly keeps newer fetch even if older settles last
          h.document.getElementById('read').setAttribute('data-page-kind', 'service');
          h.document.getElementById('read').setAttribute('data-page-id', '5');
          h.document.getElementById('read').setAttribute('data-page-version', '5');
          h.window.gkpsNavigate('/songs/', { kind: 'rail', section: 'kidung' });
          h.fetchQueue.find(c => c.url === '/songs/').resolve({
            ok: true, status: 200,
            text: buildShellHtml({ section: 'kidung', chItems: '<li><a class="songrow" data-i="10" href="/songs/10/"><span class="songrow__t">S</span></a></li>' })
          });
          await h.flushMicrotasks();
          h.fetchQueue.length = 0;

          const evA = new h.window.CustomEvent('editor:saved', { detail: { kind: 'song', id: 10 } });
          h.document.dispatchEvent(evA);
          const stageFetchA = h.fetchQueue.find(c => c.url === '/tatib/5/');
          const listFetchA = h.fetchQueue.find(c => c.url !== '/tatib/5/');
          h.fetchQueue.length = 0;

          const evB = new h.window.CustomEvent('editor:saved', { detail: { kind: 'song', id: 10 } });
          h.document.dispatchEvent(evB);
          const stageFetchB = h.fetchQueue.find(c => c.url === '/tatib/5/');
          const listFetchB = h.fetchQueue.find(c => c.url !== '/tatib/5/');

          if (listFetchA) listFetchA.resolve({ ok: true, status: 200, text: buildShellHtml({ section: 'kidung' }) });
          if (listFetchB) listFetchB.resolve({ ok: true, status: 200, text: buildShellHtml({ section: 'kidung' }) });
          stageFetchB.resolve({
            ok: true, status: 200,
            text: buildShellHtml({ section: 'tatib', pageKind: 'service', pageId: '5', pageVersion: '7', stageBody: '<p id="stageLyric">V7</p>' })
          });
          await evB.detail.viewUpdate;
          stageFetchA.resolve({
            ok: true, status: 200,
            text: buildShellHtml({ section: 'tatib', pageKind: 'service', pageId: '5', pageVersion: '6', stageBody: '<p id="stageLyric">V6</p>' })
          });
          const resA = await evA.detail.viewUpdate;

          return {
            versionAfterBackwardBaseline,
            failureToasts,
            immediateService6Poll,
            versionAfterLateError: h.document.getElementById('read').dataset.pageVersion,
            finalLyricAfterDoubleRefresh: h.document.getElementById('stageLyric').textContent,
            resA
          };
        """)
        self.assertEqual(out['versionAfterBackwardBaseline'], '4')
        self.assertEqual(out['failureToasts'], 0)
        self.assertTrue(out['immediateService6Poll'])
        self.assertEqual(out['finalLyricAfterDoubleRefresh'], 'V7')
        self.assertEqual(out['versionAfterLateError'], '7')
        self.assertFalse(out['resA'])

    def test_serialized_verse_reorder_burst_never_regresses_baseline(self):
        out = run_node_scenario("""
          const h = createHarness({
            html: '<html><body>'
              + '<div id="freshnessBadge" hidden><button data-freshness-reload>Reload</button></div>'
              + '<article id="read" data-page-kind="song" data-page-id="9" data-page-version="7">'
              + '  <button data-add-verse="1" data-song="9"></button>'
              + '  <div id="readBody">'
              + '    <div class="v" data-verse="101"><span class="v__n">1</span><button id="vg1" class="v__grip"></button></div>'
              + '    <div class="v" data-verse="102"><span class="v__n">2</span><button id="vg2" class="v__grip"></button></div>'
              + '    <div class="v" data-verse="103"><span class="v__n">3</span><button id="vg3" class="v__grip"></button></div>'
              + '  </div>'
              + '</article>'
              + '</body></html>'
          });
          h.loadScript('static/web/freshness.js');
          h.loadScript('static/web/songs_verse.js');

          const vg1 = h.document.getElementById('vg1');
          h.document.dispatchEvent(new h.window.Event('keydown', { key: 'ArrowDown', target: vg1 }));
          h.document.dispatchEvent(new h.window.Event('keydown', { key: 'ArrowDown', target: vg1 }));

          const openDuringFirst = h.fetchCalls.filter(c => c.url === '/editor/verse/reorder/').length;
          h.fetchQueue[0].resolve({ ok: true, status: 200, json: { ok: true, order: [102, 101, 103], version: 8 } });
          await h.flushMicrotasks();

          const totalAfterSecondStarted = h.fetchCalls.filter(c => c.url === '/editor/verse/reorder/').length;
          h.fetchQueue[1].resolve({ ok: true, status: 200, json: { ok: true, order: [102, 103, 101], version: 9 } });
          await h.flushMicrotasks();

          return {
            openDuringFirst,
            totalAfterSecondStarted,
            finalVersion: h.document.getElementById('read').dataset.pageVersion
          };
        """)
        self.assertEqual(out['openDuringFirst'], 1)
        self.assertEqual(out['totalAfterSecondStarted'], 2)
        self.assertEqual(out['finalVersion'], '9')
