/* The operator dock (spec 119): pick a Tata Ibadah, browse its entries, and run it.
 *
 * Built to the approved mockup (v70): the picker is a month-grouped list of service
 * rows (name, "On screen" pill, short date); the runner is a numbered list of entries
 * (songs: reference + title with a "Bait …" line; untitled text in quiet italics; a
 * section break as a hairline), one inner row per projector screen, the current entry
 * pinned with the next one named under it, and a transport row at the foot.
 *
 * The dock is a WRITER of the browser-local display state (web/display.js). Its one
 * display control is the slashed-eye button in the runner head: "Display this service"
 * when the browsed service is not on screen, "Hide words" while it is. The projector
 * and the caption overlay are readers.
 *
 * Keyboard (the dock owns it; every control is tabindex="-1" and the panel takes the
 * focus back on pointerdown). The keys are listed where the operator reads them — the
 * `K` sheet in `obs_dock.html`, in the projector's wording — and one grammar spans both
 * surfaces (spec 187):
 *
 *     ↑ / ↓                                 move the pick (the picker only)
 *     Enter                                 open the marked service (the picker only)
 *     G                                     go to a passage or a song (both views)
 *     K                                     the shortcut sheet (both views)
 *     ArrowDown / ArrowRight / PageDown     next screen; in a go to, the next verse
 *     ArrowUp / ArrowLeft / PageUp          previous screen / verse
 *     Shift + the same                      next / previous bait, or chapter in a go to
 *     Ctrl/⌘ + the same                     next / previous entry, or book in a go to
 *     Home / End                            first / last of the unit on show
 *     Shift / Ctrl + Home / End             the unit's first / last bait, chapter or entry
 *     Space                                 display / hide what is on air
 *     T                                     show the other edition (passages)
 *     Escape (held 900 ms)                  back to the picker
 */
(function () {
  'use strict';

  var panel = document.getElementById('dockPanel');
  var viewPick = document.getElementById('viewPick');
  var viewRun = document.getElementById('viewRun');
  var pickBody = document.getElementById('pickBody');
  var entryList = document.getElementById('entryList');
  var runBody = document.getElementById('runBody');
  var runService = document.getElementById('runService');
  var runDate = document.getElementById('runDate');
  var runNote = document.getElementById('runNote');
  var blankBtn = document.getElementById('blankBtn');
  var prevBtn = document.getElementById('prevBtn');
  var centreBtn = document.getElementById('centreBtn');
  var nextBtn = document.getElementById('nextBtn');
  var transChip = document.getElementById('transChip');
  var baitStrip = document.getElementById('baitStrip');
  var baitChips = document.getElementById('baitChips');
  var switchBtn = document.getElementById('switchBtn');
  var reloadBtn = document.getElementById('reloadPickBtn');
  var findBtn = document.getElementById('findBtn');
  var bandSwap = document.getElementById('bandSwap');
  var transportRow = document.getElementById('transportRow');
  var findBand = document.getElementById('findBand');
  var findInput = document.getElementById('findInput');
  var findResult = document.getElementById('findResult');
  var findLabel = document.getElementById('findLabel');
  var findCount = document.getElementById('findCount');
  var findScrim = document.getElementById('findScrim');
  var offBlock = document.getElementById('offBlock');
  var offLabel = document.getElementById('offLabel');
  var offBack = document.getElementById('offBack');
  var offBody = document.getElementById('offBody');
  var themeBtn = document.getElementById('themeBtn');
  var root = document.documentElement;

  var cache = {};                 /* service id -> {entries, screens} */
  var knownVersions = {};          /* service id -> last observed version (spec 259) */
  /* The 10 s re-read must not rebuild an unchanged list under the operator's
     pointer — that drops hover and repaints the whole dock (spec 195). */
  var lastLoad = {id: null, json: null};

  /* Spec 200: whether advances keep the live row centred. Page memory only —
     the mode is this dock's relationship with its list, never display state. */
  var following = true;
  var centreOnOpen = false;       /* re-centre once, after an on-air service is painted */
  function setFollowing(value) {
    following = !!value;
    if (centreBtn) centreBtn.setAttribute('aria-pressed', following ? 'true' : 'false');
  }
  var lastNotice = null;          /* previous {service, screen, goto} */
  var IDLE_MS = 15000;
  var idleLastActivity = performance.now();
  var idleHolding = false;
  var bandHoldUntil = 0;          /* keep the band still until a centring has settled */

  var dock = {
    service: null, name: '', date: '',
    entries: [], screens: [], stops: [],
    pickIndex: -1,
    on: false, screen: 0, translation: null,
    lastEntry: null,
  };

  /* Which entry blocks stand open, apart from the live one: page memory only
     (FR-006). A header's toggle records here; nothing is ever stored, so a reload
     starts every block shut. The live entry never consults this — its block is
     open and locked. */
  var entryOverrides = new Map();

  function el(tag, cls, text) {
    var node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text != null) node.textContent = text;
    return node;
  }

  /* ---------- the service's data (the projector page's islands) -------------- */

  function fetchService(id) {
    if (cache[id]) return Promise.resolve(cache[id]);
    return fetch('/projector?service=' + encodeURIComponent(id),
                 {credentials: 'same-origin', cache: 'no-store'})
      .then(function (response) { return response.ok ? response.text() : ''; })
      .then(function (html) {
        if (!html) return null;
        var doc = new DOMParser().parseFromString(html, 'text/html');
        var entryIsland = doc.getElementById('projectorEntryData');
        var screenIsland = doc.getElementById('projectorScreenData');
        if (!entryIsland || !screenIsland) return null;
        var data = {entries: JSON.parse(entryIsland.textContent) || [],
                    screens: JSON.parse(screenIsland.textContent) || []};
        /* Seed the re-read's known version from the page just fetched (as the
           projector seeds its pageVersion): adopting whatever the first poll
           happens to see would silently swallow a change that lands while
           the service is opening, leaving the stale list on screen. */
        if (doc.body && doc.body.dataset.pageVersion) {
          knownVersions[id] = Number(doc.body.dataset.pageVersion);
        }
        cache[id] = data;
        return data;
      })
      .catch(function () { return null; });
  }

  /* ---------- reading the entry's own words ---------------------------------- */

  function entryLabel(entry) {
    var label = String(entry.label || '').trim();
    if (label) return label;
    if (entry.type === 'break') return 'Section break';
    if (entry.type === 'song') return 'Song';
    return 'Text';
  }

  function songParts(entry) {
    var label = String(entry.label || '').trim();
    /* "NKB 43 — Title", "NKB 43: Title", "NKB 43 Title" → reference + title. */
    var match = label.match(/^([A-Za-z]{2,6}\s*\d+[A-Za-z]?)\s*(?:[:—–-]\s*|\s+)(.+)$/);
    if (match) {
      return {reference: match[1].trim(), title: match[2].trim()};
    }
    return {reference: '', title: label};
  }

  function screenLines(screen) {
    var out = [];
    ((screen && screen.lines) || []).forEach(function (line) {
      var text = String(line.text || '').trim();
      if (text) out.push(text);
    });
    return out;
  }

  function quietLines(entry) {
    /* An untitled text entry is shown by its own first words (mockup: italic rows). */
    for (var i = entry.start; i <= entry.end; i++) {
      var screen = dock.screens[i];
      if (!screen || screen.blank) continue;
      var lines = screenLines(screen);
      if (lines.length) return lines.slice(0, 2);
    }
    return [];
  }

  /* ---------- the runner's list --------------------------------------------- */

  /* Spec 250: the dock's entry headers carry the product's own kind marks — the
     same glyphs the contents rows draw (spec 214), on their own 24-unit grid.
     The row already says the entry in words, so the mark is decorative only. */
  var ENTRY_KIND_MARKS = {
    passage: '<path d="M12 9.6c-1.6-1.3-3.8-1.9-6.9-1.7v10.4c3.1-.2 5.3.4 6.9 1.7 1.6-1.3 3.8-1.9 6.9-1.7V7.9c-3.1-.2-5.3.4-6.9 1.7z"/>' +
             '<path d="M12 9.6v10.4"/><path d="M12 2.6v4.6M10.1 4.5h3.8"/>',
    song:    '<path d="M9 17.4V5.6l10.2-2v11.6"/>' +
             '<circle cx="6.7" cy="17.4" r="2.4"/><circle cx="16.9" cy="15.2" r="2.4"/>',
    media:   '<rect x="3" y="4.5" width="18" height="15" rx="2.4"/><path d="M10 9v6l5-3z"/>',
    text:    '<path d="M3 4.5h14M3 8h14M3 11.5h9"/>',
    note:    '<path d="M5 3.5h10.5L19 7v13.5H5z"/><path d="M15.3 3.5V7H19"/><path d="M8.2 11h7.6M8.2 14.8h5.2"/>'
  };

  function entryKindIcon(entry) {
    var shape = ENTRY_KIND_MARKS[entry.type];
    if (!shape) return null;                       /* a break is a hairline */
    var icon = el('span', 'entryicon');
    icon.dataset.kind = entry.type;
    icon.setAttribute('aria-hidden', 'true');
    icon.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" ' +
      'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" ' +
      'aria-hidden="true" focusable="false">' + shape + '</svg>';
    return icon;
  }

  function entryRowContent(entry, index) {
    var row = el('button', 'entryrow');
    row.type = 'button';
    row.tabIndex = -1;
    row.dataset.index = String(index);
    row.setAttribute('aria-current', 'false');

    if (entry.type === 'break') {
      row.setAttribute('aria-label', 'Section break');
      var brk = el('span', 'entryrow__break');
      brk.appendChild(el('span'));
      row.appendChild(brk);
      return row;
    }

    row.appendChild(el('span', 'entryrow__c', String(index + 1)));

    if (entry.type === 'song') {
      var parts = songParts(entry);
      var t = el('span', 'entryrow__t entryrow__t--song');
      var head = el('span', 'entryrow__heading');
      if (parts.reference) head.appendChild(el('span', 'entryrow__reference', parts.reference));
      head.appendChild(el('span', 'entryrow__title', parts.title || 'Song'));
      t.appendChild(head);
      var baits = entry.baits || [];
      if (baits.length) {
        t.appendChild(el('span', 'entryrow__verses',
          'Bait ' + baits.map(function (bait) { return bait.number; }).join(', ')));
      }
      row.appendChild(t);
      return row;
    }

    var label = String(entry.label || '').trim();
    if (label) {
      row.appendChild(el('span', 'entryrow__t', label));
      if (entry.type === 'media') row.appendChild(markFor276(markState276(entry)));
      return row;
    }

    var linesWrap = el('span', 'entryrow__t entryrow__t--lines');
    var lines = quietLines(entry);
    if (!lines.length) {
      linesWrap.appendChild(el('span', 'entryrow__line--quiet', entryLabel(entry)));
    } else {
      lines.forEach(function (text) {
        linesWrap.appendChild(el('span', 'entryrow__line--quiet', text));
      });
    }
    row.appendChild(linesWrap);
    if (entry.type === 'media') row.appendChild(markFor276(markState276(entry)));
    return row;
  }

  /* Media screens carry no words, only a payload — they still get an inner row so
     navigation can land on (and centre) them like any other screen. */
  var MEDIA_KINDS = [
    ['image_sha256', 'Image'],
    ['video_sha256', 'Video'],
    ['audio_sha256', 'Audio'],
    ['pdf_sha256', 'PDF'],
    ['slides_sha256', 'Slides'],
  ];

  function mediaLabel(screen) {
    for (var i = 0; i < MEDIA_KINDS.length; i++) {
      if (screen[MEDIA_KINDS[i][0]]) return MEDIA_KINDS[i][1];
    }
    return '';
  }

  /* ---------- spec 323: the download-state mark on every media entry ---------- */

  /* One glyph per settled state; downloading is the ring span (obs-dock.css). */
  var DL_GLYPHS276 = {
    available: '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="8" cy="8" r="6.1"/><path d="M5.2 8.3l1.9 1.9 3.7-3.9"/></svg>',
    online:    '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4.6 11.6h6.9a2.4 2.4 0 0 0 .5-4.75 3.3 3.3 0 0 0-6.4-.7A2.7 2.7 0 0 0 4.6 11.6z"/></svg>',
    missing:   '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4.6 11.6h6.9a2.4 2.4 0 0 0 .5-4.75 3.3 3.3 0 0 0-6.4-.7A2.7 2.7 0 0 0 4.6 11.6z"/><path d="M2.6 2.6l10.8 10.8"/></svg>',
    failed:    '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 2.2l6 10.6H2z"/><path d="M8 6.4v3.2"/><circle cx="8" cy="11.2" r=".65" fill="currentColor" stroke="none"/></svg>',
    unknown:   '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="8" cy="8" r="6.1"/><path d="M6.2 6.3a1.9 1.9 0 1 1 2.7 1.75c-.6.3-.9.7-.9 1.3"/><circle cx="8" cy="11.2" r=".65" fill="currentColor" stroke="none"/></svg>'
  };

  function entryMedia276(entry) {
    for (var s = entry.start; s <= entry.end; s++) {
      var m = mediaFamilyOfScreen276(dock.screens[s]);
      if (m) return m;
    }
    return null;
  }

  function dlLabel276(state) {
    if (!state) return '';
    if (state.state === 'available') return 'Available on this computer';
    if (state.state === 'online') return 'Available online';
    if (state.state === 'missing') return 'Not available on this computer or online';
    if (state.state === 'failed') return 'Download failed' + (state.error ? ': ' + state.error : '');
    if (state.state === 'unknown') return 'Local library unavailable';
    if (state.state === 'downloading') {
      if (state.retrying) return 'Downloading (retrying)';
      if (state.progress === null || state.progress === undefined) return 'Downloading';
      return 'Downloading ' + Math.round(state.progress * 100) + '%';
    }
    return '';
  }

  /* The mark's state, by the precedence of spec 323 research D002. */
  function markState276(entry) {
    var m = entryMedia276(entry);
    if (!m) return null;
    var src = mediaComp276;
    if (!src.answered || !src.reachable || !src.manifestAnswered) return {state: 'unknown', sha: m.sha};
    if (src.files[m.sha]) return {state: 'available', sha: m.sha};
    var t = null;
    (src.transfers || []).forEach(function (row) {
      if (row.sha256 === m.sha && row.direction === 'download') {
        if (!t || Number(row.id) > Number(t.id)) t = row;
      }
    });
    if (t && t.status === 'active') {
      var size = Number(t.size) || 0;
      var progress = size > 0
        ? Math.max(0, Math.min(1, (Number(t.bytes_done) || 0) / size)) : null;
      return {state: 'downloading', sha: m.sha, progress: progress};
    }
    if ((src.retrying || []).some(function (row) { return row.sha256 === m.sha; })) {
      return {state: 'downloading', sha: m.sha, progress: null, retrying: true};
    }
    if (t && t.status === 'failed') return {state: 'failed', sha: m.sha, error: t.error || ''};
    if ((src.manifest || {})[m.sha]) return {state: 'online', sha: m.sha};
    return {state: 'missing', sha: m.sha};
  }

  function markFor276(state) {
    var mark = el('span', 'entrydl');
    applyMark276(mark, state);
    return mark;
  }

  /* Fill one mark node in place — a poll never replaces the node (spec 323 FR-003). */
  function applyMark276(mark, state) {
    if (!mark || !state) return;
    mark.dataset.state = state.state;
    mark.setAttribute('role', 'img');
    var label = dlLabel276(state);
    mark.setAttribute('aria-label', label);
    mark.title = label;
    mark.classList.toggle('entrydl--failed', state.state === 'failed');
    mark.classList.toggle('entrydl--downloading', state.state === 'downloading');
    if (state.state === 'downloading') {
      var indeterminate = state.progress === null || state.progress === undefined;
      mark.classList.toggle('is-indeterminate', indeterminate);
      mark.dataset.progress = indeterminate ? 'indeterminate' : Math.round(state.progress * 100) + '%';
      if (indeterminate) mark.style.removeProperty('--progress');
      else mark.style.setProperty('--progress', String(state.progress));
      if (!mark.querySelector('.entrydl__ring')) mark.replaceChildren(el('span', 'entrydl__ring'));
      mark.dataset.glyph = '';
    } else {
      mark.classList.remove('is-indeterminate');
      delete mark.dataset.progress;
      mark.style.removeProperty('--progress');
      if (mark.dataset.glyph !== state.state || !mark.querySelector('svg')) {
        mark.innerHTML = DL_GLYPHS276[state.state] || '';
      }
      mark.dataset.glyph = state.state;
    }
  }

  /* Repaint every media row's mark from the companion/manifest data, in place. */
  function paintMarks276() {
    if (!entryList) return;
    Array.prototype.forEach.call(entryList.querySelectorAll('.entryli'), function (li) {
      var entry = dock.entries[Number(li.dataset.index)];
      if (!entry || entry.type !== 'media') return;
      var mark = li.querySelector('.entryrow .entrydl');
      if (mark) applyMark276(mark, markState276(entry));
    });
  }

  function screenRow(index) {
    var screen = dock.screens[index];
    if (!screen) return null;
    var row = el('button');
    row.type = 'button';
    row.tabIndex = -1;
    row.dataset.screen = String(index);
    row.setAttribute('aria-current', 'false');

    if (screen.blank) {
      row.className = 'screenerow screenerow--rest';
      row.textContent = 'Rest';
      return row;
    }

    var lines = screenLines(screen);
    row.className = 'screenerow';
    var wrap = el('span', 'screenerow__t--lines');
    if (lines.length) {
      lines.forEach(function (text) { wrap.appendChild(el('span', 'screenerow__line', text)); });
    } else if (screen.header) {
      wrap.appendChild(el('span', 'screenerow__line', String(screen.header)));
    } else {
      var media = mediaLabel(screen);
      if (!media) return null;
      row.classList.add('screenerow--media');
      row.appendChild(el('span', 'screenerow__media', media));
      return row;
    }
    row.appendChild(wrap);
    return row;
  }

  function buildInner(entry, index) {
    if (isDivider(entry)) return null;             /* a hairline has nothing to open */
    var inner = el('div', 'entryinner');
    inner.id = 'entryinner-' + index;              /* aria-controls' referent (FR-008) */
    inner.setAttribute('aria-hidden', 'true');
    if ('inert' in inner) inner.inert = true;
    var clip = el('div', 'entryinner__clip');
    var body = el('div', 'entryinner__body');
    var baits = entry.baits || [];
    if (baits.length) {
      baits.forEach(function (bait) {
        body.appendChild(el('div', 'baithead', 'Bait ' + bait.number));
        for (var s = bait.start; s <= bait.end; s++) {
          var row = screenRow(s);
          if (row) body.appendChild(row);
        }
      });
    } else {
      for (var i = entry.start; i <= entry.end; i++) {
        var screen = screenRow(i);
        if (screen) body.appendChild(screen);
      }
    }
    if (!body.children.length) return null;
    clip.appendChild(body);
    inner.appendChild(clip);
    return inner;
  }

  /* The band is the live entry's last child: in flow (so it can never cover a row
     the way an overlay would) and sticky, so it pins over the list's foot while the
     block runs past the fold. One element, moved to whichever entry is live. */
  var nextBand = el('button', 'nextband');
  nextBand.type = 'button';
  nextBand.tabIndex = -1;
  nextBand.hidden = true;
  nextBand.appendChild(el('span', 'nextband__cap', 'Next'));
  var nextBandLabel = el('span', 'nextband__label', '');
  nextBand.appendChild(nextBandLabel);
  /* Spec 208: the NEXT band is a list-level slot like the bottom pin. Inside the
     live li it can only pin while that li straddles the view — the band is caged
     off-screen with its block when the block is wholly below, and the old yield
     rule hid it when the block's end was in view. The slot's containing block is
     the whole list, so it holds the bottom edge at every scroll position. */
  var nextBandSlot = el('li', 'nextband-slot');
  nextBandSlot.hidden = true;
  nextBandSlot.appendChild(nextBand);

  /* Spec 208 (US4): the live entry's bottom pin — the header itself pinned at
     the bottom, mirroring the top pin. The header cannot sticky-bottom-pin (it
     is its block's first child, and sticky never leaves its containing block),
     so the slot holds a faithful CLONE of the live header, shown only while the
     header is fully off below — never alongside a partly-visible one, so the
     live entry is never doubled. List-level on purpose: inside the live li it
     would share the band's cage and could not pin while the whole block is below
     the view. The slot (the li) is the sticky element; the cloned header is the
     control. */
  var liveBandSlot = el('li', 'liveband-slot');
  liveBandSlot.hidden = true;
  var liveBandSrcRow = null;   /* the header node the slot's copy was cloned from */

  /* Spec 242: the mirror of the bottom pin. The live header top-pins natively only
     while its own li is still on screen; a list-level slot at the FRONT of the list
     holds a faithful clone once the whole block has gone above the scrollport, so
     the header stays pinned at the top for as long as the entry is off-screen. */
  var topBandSlot = el('li', 'topband-slot');
  topBandSlot.hidden = true;
  var topBandSrcRow = null;

  function bandText(entry) {
    var parts = entry.type === 'song' ? songParts(entry) : null;
    if (parts) return parts.reference ? parts.reference + ' — ' + parts.title : parts.title;
    return entryLabel(entry);
  }

  /* Spec 323: one entry row (header + block) as a fresh node — the builder the
     full render and the in-place reconcile share. */
  function buildEntryLi276(entry, index) {
    var item = el('li', 'entryli');
    item.dataset.index = String(index);
    item.dataset.entryKey = entry.key || '';
    item.appendChild(entryRowContent(entry, index));
    var inner = buildInner(entry, index);
    var kindIcon = entryKindIcon(entry);
    if (kindIcon) item.querySelector('.entryrow').appendChild(kindIcon);
    if (inner) {
      item.appendChild(inner);
      /* The header names its block (FR-008). An entry with no inner — a break,
         an empty block — never gets the pair: there is nothing to expand. */
      var row = item.querySelector('.entryrow');
      if (row) {
        row.setAttribute('aria-controls', inner.id);
        /* ...and shows its state (FR-001, research D007): one stroked chevron,
           trailing in the header line, aria-hidden because the row's own name
           carries the entry. Only a header that got an inner gets one — a
           break or an empty block renders nothing to point with (FR-010). */
        var chev = el('span', 'entrychev');
        chev.setAttribute('aria-hidden', 'true');
        var svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
        svg.setAttribute('viewBox', '0 0 20 20');
        var poly = document.createElementNS('http://www.w3.org/2000/svg', 'polyline');
        poly.setAttribute('points', '7 4 13 10 7 16');
        svg.appendChild(poly);
        chev.appendChild(svg);
        row.appendChild(chev);
      }
    }
    return item;
  }

  function renderList() {
    entryList.replaceChildren();
    /* Spec 242: the top pin's slot leads the list; the two bottom slots trail it. */
    entryList.appendChild(topBandSlot);
    dock.entries.forEach(function (entry, index) {
      entryList.appendChild(buildEntryLi276(entry, index));
    });
    /* The two pinned slots live at the list's end, after every entry (spec 208):
       the NEXT band at the edge, the live header's pin directly above it. */
    entryList.appendChild(nextBandSlot);
    entryList.appendChild(liveBandSlot);
    runNote.hidden = dock.entries.length > 0;
    if (!dock.entries.length) runNote.textContent = 'This Tata Ibadah has no entries yet.';
  }

  /* The signature of a header row's own displayed content — client-only state
     (classes, aria-current, aria-expanded, the hidden chevron, inline style)
     stripped, so only a real content change reads as changed (spec 323 FR-007). */
  function rowSig276(row) {
    if (!row) return '';
    var clone = row.cloneNode(true);
    Array.prototype.forEach.call([clone].concat(Array.prototype.slice.call(clone.querySelectorAll('*'))), function (node) {
      if (node.classList && node.classList.contains('entrychev')) node.removeAttribute('hidden');
      ['style', 'aria-current', 'aria-expanded', 'aria-controls', 'class'].forEach(function (name) {
        node.removeAttribute(name);
      });
    });
    return clone.innerHTML;
  }

  /* Reconcile the runner list to dock.entries in place (spec 323 FR-007, FR-009,
     FR-010): unchanged rows keep their DOM nodes; a changed header repaints in
     place and wears the shared soft flash; an entry whose screens changed rebuilds
     only its block body; added rows enter in order; removed rows leave. The pinned
     slots are never rebuilt and the scroll offset is kept. */
  function reconcileList276() {
    var live = {};
    Array.prototype.forEach.call(entryList.querySelectorAll('.entryli'), function (li) {
      var key = li.dataset.entryKey || '';
      if (key && !live[key]) live[key] = li;
    });
    var seen = {};
    var ordered = [];
    var scroll = runBody ? runBody.scrollTop : 0;
    dock.entries.forEach(function (entry, index) {
      var key = entry.key || '';
      var fresh = buildEntryLi276(entry, index);
      var li = (key && !seen[key] && live[key]) ? live[key] : null;
      var entering = false;
      if (!li) {
        li = fresh;
        entering = true;
      } else {
        seen[key] = true;
        li.dataset.index = String(index);
        var row = li.querySelector('.entryrow');
        var freshRow = fresh.querySelector('.entryrow');
        if (row && freshRow) {
          var changed = rowSig276(row) !== rowSig276(freshRow);
          if (freshRow.hasAttribute('aria-controls')) row.setAttribute('aria-controls', freshRow.getAttribute('aria-controls'));
          else row.removeAttribute('aria-controls');
          row.replaceChildren.apply(row, Array.prototype.slice.call(freshRow.childNodes));
          if (changed) {
            row.classList.remove('entryflash');
            void row.offsetWidth;
            row.classList.add('entryflash');
          }
        }
        var inner = li.querySelector('.entryinner');
        var freshInner = fresh.querySelector('.entryinner');
        if (inner && freshInner) {
          var body = inner.querySelector('.entryinner__body');
          var freshBody = freshInner.querySelector('.entryinner__body');
          if (body && freshBody && body.innerHTML !== freshBody.innerHTML) {
            body.replaceChildren.apply(body, Array.prototype.slice.call(freshBody.childNodes));
          }
        } else if (!inner && freshInner) {
          li.appendChild(freshInner);
        } else if (inner && !freshInner) {
          inner.remove();
        }
      }
      if (entering) {
        li.classList.add('is-entering');
        window.setTimeout(function () { li.classList.remove('is-entering'); }, 220);
      }
      ordered.push(li);
    });
    /* Drop the rows whose entry is gone. */
    Array.prototype.forEach.call(entryList.querySelectorAll('.entryli'), function (li) {
      if (ordered.indexOf(li) === -1) li.remove();
    });
    /* Place the rows in order before the NEXT band (the pinned slots stay put). */
    ordered.forEach(function (li) { entryList.insertBefore(li, nextBandSlot); });
    runNote.hidden = dock.entries.length > 0;
    if (!dock.entries.length) runNote.textContent = 'This Tata Ibadah has no entries yet.';
    if (runBody && scroll) runBody.scrollTop = scroll;
  }

  /* ---------- views and focus ----------------------------------------------- */

  function focusPanel() {
    try { panel.focus({preventScroll: true}); } catch (e) { panel.focus(); }
  }

  /* ---------- the picker's cursor -------------------------------------------- */

  function pickRows() {
    return Array.prototype.slice.call(pickBody.querySelectorAll('.servicerow'));
  }

  /* An arrow-move cursor for the picker: the panel keeps the keyboard (every control
     is tabindex="-1"), so this is a marked row, not a focused one. The last row the
     operator touched stays marked when they come back from a service. */
  function setPickCursor(index, scroll) {
    var rows = pickRows();
    if (!rows.length) { dock.pickIndex = -1; return; }
    var i = Math.max(0, Math.min(index, rows.length - 1));
    dock.pickIndex = i;
    rows.forEach(function (row, n) {
      var on = n === i;
      row.classList.toggle('is-cursor', on);
      if (on) row.setAttribute('aria-current', 'true');
      else row.removeAttribute('aria-current');
    });
    if (scroll) {
      try { rows[i].scrollIntoView({block: 'nearest'}); }
      catch (e) { rows[i].scrollIntoView(); }
    }
  }

  function openCursorRow() {
    var rows = pickRows();
    var row = rows[dock.pickIndex];
    if (!row) return;
    openService(Number(row.dataset.service), row.dataset.name, row.dataset.date);
  }

  function setView(name, back) {
    if (panel.dataset.view === name) return;
    panel.dataset.view = name;
    var incoming = name === 'run' ? viewRun : viewPick;
    var outgoing = name === 'run' ? viewPick : viewRun;
    outgoing.classList.remove('is-active', 'is-in-forward', 'is-in-back');
    incoming.classList.add('is-active');
    incoming.classList.remove('is-in-forward', 'is-in-back');
    void incoming.offsetWidth;                       /* restart the animation */
    incoming.classList.add(back ? 'is-in-back' : 'is-in-forward');
    window.setTimeout(function () {
      incoming.classList.remove('is-in-forward', 'is-in-back');
    }, 220);
    if (name === 'pick') {
      var rows = pickRows();
      if (rows.length && dock.pickIndex < 0) setPickCursor(0, false);
      else if (rows.length) setPickCursor(dock.pickIndex, true);
    }
    cancelEscapeHold();
    if (keysOpen) applyKeysGroup();
    focusPanel();
  }

  function openService(id, name, date) {
    /* Spec 204: an explicit open starts every block shut. The overrides are keyed by
       entry index alone, so keeping them would open the same POSITION of the next
       service — including this one opened again. The live entry needs no exception
       here: effectiveOpen() asks liveEntry() first, which reads the display state.
       A crossing and a re-read are not opens and keep what the operator opened. */
    entryOverrides.clear();
    /* Spec 200: opening the service that is already on air is a deliberate return
       to the live show — re-enter following before its rows are painted, so sync
       centres the live entry as part of this same open. Only an explicit open does
       this: the 10 s re-read and a display echo must never drag a browsing hand. */
    var onAir = gkpsDisplay.read();
    centreOnOpen = !!(onAir && onAir.service === id && onAir.on === true && !onAir.goto);
    if (centreOnOpen) setFollowing(true);
    dock.service = id;
    dock.name = name;
    dock.date = date;
    dock.entries = [];
    dock.screens = [];
    dock.stops = [];
    dock.lastEntry = null;
    runService.textContent = name;
    runDate.textContent = date;
    entryList.replaceChildren();
    runNote.hidden = true;
    setView('run', false);
    loadServiceData(id);
  }

  /* The one load path: fetch (or read from cache), rebuild the list, repaint in place. */
  function loadServiceData(id, quietIfSame) {
    var wanted = id;
    fetchService(id).then(function (data) {
      if (dock.service !== wanted) return;
      if (!data) {
        runNote.hidden = false;
        runNote.textContent = 'The service could not be loaded.';
        return;
      }
      var json = JSON.stringify(data);
      if (quietIfSame && lastLoad.id === wanted && lastLoad.json === json) return;
      lastLoad = {id: wanted, json: json};
      dock.entries = data.entries;
      dock.screens = data.screens;
      buildStops();
      renderList();
      sync(gkpsDisplay.read());
      refreshMarks276();
      /* Opening the on-air service is a return to the live show: centre once,
         after its rows are painted, as part of this same open. */
      if (centreOnOpen) {
        centreOnOpen = false;
        scheduleCenter();
      }
    });
  }

  /* Re-read what is on air (spec 195 US6): the dock drops its per-service cache and
     loads again. The editing browser cannot reach this one -- OBS is its own browser
     -- so a channel message covers the same-browser case and a timer discovers the
     rest, the same islands the projector re-reads. */
  function applyFreshData(id, data) {
    if (!data) return;
    var state = gkpsDisplay.read();
    var onAir = state.service === id;
    var next = onAir ? window.GKPSDisplayTransitions.decide(
      {entries: dock.entries, screens: dock.screens}, data, state.screen) : null;
    dock.entries = data.entries;
    dock.screens = data.screens;
    lastLoad = {id: id, json: JSON.stringify(data)};
    buildStops();
    reconcileList276();
    if (onAir) {
      var freshState = Object.assign({}, state, {screen: Math.max(0, Number(next) || 0)});
      sync(freshState);
      if (state.screen !== freshState.screen) unguardedMedia(function () { gkpsDisplay.screen(freshState.screen); });
    } else {
      /* Spec 323 FR-011: a browsing dock (the shown service is not the one on air)
         applies the re-read in place too and writes no display state. */
      sync(state);
    }
    refreshMarks276();
  }

  function refreshService() {
    if (dock.service == null) return;
    delete cache[dock.service];
    fetchService(dock.service).then(function (data) { applyFreshData(dock.service, data); });
  }

  /* ---------- projection (the state's verbs) -------------------------------- */

  /* `keepShown` (spec 275) is the item-click path's alone: a screen row (or the Next
     band) moves the place and carries the eye's shown/hidden flag through, instead of
     bringing the words up. With nothing on air there is no flag to keep, and the click
     starts the display shown, as it always did. Every other caller omits it. */
  function projectScreen(index, keepShown) {
    if (dock.service == null || !dock.screens.length) return;
    var target = Math.max(0, Math.min(index, dock.screens.length - 1));
    var state = gkpsDisplay.read();
    var shown = keepShown && state.service != null ? state.on === true : true;
    if (state.service === dock.service) gkpsDisplay.screen(target, shown);
    else gkpsDisplay.show(dock.service, target, shown);
  }

  function step(delta) {
    if (dock.service == null || !dock.stops.length) return;
    var state = gkpsDisplay.read();
    /* The transport steps what is on air: the go to while one is up, the service
       otherwise (FR-015). */
    if (state.goto) { stepGoto(delta); return; }
    /* PDF/deck entries page first (spec 276): the arrows move pages within
       the live entry and only step screens at the page boundaries — and
       only while the media screen itself is live, not at its trailing rest. */
    var liveMedia = liveMediaEntry();
    var onMediaScreen = mediaFamilyOfScreen276(dock.screens[state.screen]);
    if (onMediaScreen && liveMedia && (liveMedia.family === 'pdf' || liveMedia.family === 'slides')) {
      var minfo = readMediaInfo276();
      if (minfo && minfo.entry_key === liveMedia.key && minfo.page_count) {
        var wantPage = (minfo.page || 1) + delta;
        if (wantPage >= 1 && wantPage <= minfo.page_count) {
          writeMediaCmd276({entry_key: liveMedia.key, page: wantPage});
          return;
        }
      }
    }
    var base = state.service === dock.service ? state.screen : -1;
    var list = dock.stops;
    var at = list.indexOf(base);
    var target;
    if (at >= 0) {
      target = list[Math.max(0, Math.min(list.length - 1, at + delta))];
    } else if (base < 0) {
      target = list[0];
    } else {
      /* a divider screen left in stored state: snap to the nearest content screen */
      var next = null;
      for (var i = 0; i < list.length; i++) {
        if (list[i] > base) { next = list[i]; break; }
      }
      if (delta > 0) target = next == null ? list[list.length - 1] : next;
      else target = next == null ? list[list.length - 1] : (list[list.indexOf(next) - 1] != null ? list[list.indexOf(next) - 1] : list[0]);
    }
    projectScreen(target);
  }

  function entryOfScreen(index) {
    for (var i = 0; i < dock.entries.length; i++) {
      var entry = dock.entries[i];
      if (index >= entry.start && index <= entry.end) return i;
    }
    return -1;
  }

  /* A section break is a hairline in the list, not a place the service stands:
     it has no inner, is not clickable, and every step passes over its blank
     screens (a Tata Ibadah can end in a run of unfilled section breaks). */
  function isDivider(entry) {
    return !!entry && entry.type === 'break';
  }

  function contentEntries() {
    return dock.entries.filter(function (entry) { return !isDivider(entry); });
  }

  function buildStops() {
    dock.stops = [];
    dock.entries.forEach(function (entry) {
      if (isDivider(entry)) return;
      for (var i = entry.start; i <= entry.end; i++) dock.stops.push(i);
    });
  }

  /* Which entry of this dock's service is on air right now (-1: none) — the
     liveness fact every effective-state question starts from. */
  function liveEntry() {
    var state = gkpsDisplay.read();
    if (state && state.service != null && state.service === dock.service) {
      return entryOfScreen(state.screen);
    }
    return -1;
  }

  /* A rest row is a blank screen with nothing to control: while one is live
     the transport's contextual slot resets to neutral — no fit chip, page
     strip, video controls, pad row, bait strip or edition chip — for every
     entry kind (spec 276 amendment). A service entry rests on its trailing
     blank; a go to song rests on each bait's blank. The prev/next/centre
     navigation is not contextual and always stays. */
  function liveScreenIsRest276() {
    var state = gkpsDisplay.read();
    if (!state) return false;
    if (state.goto) {
      if (state.goto.kind !== 'song' || !shown.payload || shown.payload.kind !== 'song') {
        return false;
      }
      var gotoScreen = (shown.payload.screens || [])[state.goto.index];
      return !!(gotoScreen && gotoScreen.blank);
    }
    if (state.service == null || state.service !== dock.service) return false;
    var screen = dock.screens[state.screen];
    return !!(screen && screen.blank);
  }

  /* The one question every painter asks (FR-006): does this entry's block stand
     open? The live entry's does — locked open while its service is on air — and
     any other answers the page-memory override its header's toggle recorded
     (absent = closed). Nothing here is persisted: a reload forgets every
     override. */
  function effectiveOpen(index) {
    if (liveEntry() === index) return true;
    return entryOverrides.get(index) === true;
  }

  /* The same question asked of a block element — finishMorph only holds the node.
     Its id carries the index; an unparseable one never closes a block by accident. */
  function effectiveOpenFor(inner) {
    var n = Number(String(inner.id || '').replace('entryinner-', ''));
    if (isNaN(n)) return true;
    return effectiveOpen(n);
  }

  /* The painters of a block's state (D003): one input everywhere — crossing,
     repaint and hand toggle can never disagree about the same block. */
  function paintInner(inner, open) {
    inner.classList.toggle('is-open', open);
    inner.setAttribute('aria-hidden', open ? 'false' : 'true');
    if ('inert' in inner) inner.inert = !open;
  }

  /* The header mirrors the same state (FR-008) — and only a header that names a
     block carries the pair; a break or an empty entry never got aria-controls. */
  function paintEntry(inner, open) {
    paintInner(inner, open);
    var li = inner.closest('.entryli');
    var row = li && li.querySelector('.entryrow');
    if (row && row.hasAttribute('aria-controls')) {
      row.setAttribute('aria-expanded', open ? 'true' : 'false');
    }
  }

  /* ---------- glide and centring (200 ms sine in-out, clamped) -------------- */

  var glideFrame = null;
  var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)');

  /* Spec 205: one pace for every re-centre — glideScroll, glideRow and the
     crossing morph's carried scroll all read it, so expand, collapse and scroll
     stay one motion. Halved from spec 200's 400 ms: at a fast advance cadence the
     longer glide was still easing in when the next step retargeted it, and the
     list bobbed up and down. */
  var CENTRE_MS = 200;

  var glideTarget = null;

  function glideScroll(target) {
    /* Several notices can land for one move (the state echoes back to this tab).
       Restarting the glide each time would hold it at its start, so a glide that
       is already heading to this target is left alone. */
    if (glideFrame && glideTarget !== null && Math.abs(target - glideTarget) < 2) return;
    if (glideFrame) { window.cancelAnimationFrame(glideFrame); glideFrame = null; }
    glideTarget = target;
    if (reduceMotion.matches) { runBody.scrollTop = target; updatePins(); return; }
    /* `from` is read on the first frame, not here: closing a block can shrink the
       scroll range for a moment and the browser clamps scrollTop, so the position
       this glide actually starts from may differ from the one at call time. */
    var from = null;
    var started = performance.now();
    function frame(now) {
      if (from === null) {
        from = runBody.scrollTop;
        started = now;
        if (Math.abs(target - from) < 1) { glideFrame = null; return; }
      }
      /* The list may still be growing (the arriving block opening), so the
         reachable end moves during the glide: clamp against it every frame rather
         than freezing a target that was measured too early. */
      var max = runBody.scrollHeight - runBody.clientHeight;
      var to = Math.max(0, Math.min(target, max));
      var t = Math.min(1, (now - started) / CENTRE_MS);
      runBody.scrollTop = from + (to - from) * ease(t);
      updatePins();
      if (t < 1) glideFrame = window.requestAnimationFrame(frame);
      else { glideFrame = null; bandHoldUntil = performance.now() + 300; }
    }
    glideFrame = window.requestAnimationFrame(frame);
  }

  /* A sticky row's offsetTop is its PINNED position (600 in the probe), not where
     the row lives in the list (250) — aiming by it can never unpin the row, which is
     why an entry near the fold would not centre. Measure the row's non-sticky parent
     for entry rows; screen rows are not sticky themselves and are safe. */
  function layoutTop(node) {
    if (node.classList.contains('entryrow')) {
      var li = node.closest('.entryli');
      if (li) return li.offsetTop;
    }
    return node.offsetTop;
  }

  /* Spec 200: drive the row's own offset from the scrollport centre to zero on the
     shared pace (CENTRE_MS). Deriving the target from the row each frame keeps a
     crossing's block reflow or the band's hide from landing the glide short. */
  function rowOffset(node) {
    var box = runBody.getBoundingClientRect();
    var r = node.getBoundingClientRect();
    return ((r.top + r.bottom) / 2) - ((box.top + box.bottom) / 2);
  }

  function glideRow(node) {
    if (glideFrame) { window.cancelAnimationFrame(glideFrame); glideFrame = null; }
    /* A click may have moved the list since the last scroll frame (the clamp in
       sync, or a pending centre): reconcile the pin states in this paint, before
       the first eased frame, so no stale header is carried into the glide. */
    updatePins();
    if (reduceMotion.matches) { runBody.scrollTop += rowOffset(node); updatePins(); return; }
    var start = null;
    var started = performance.now();
    function current() { return liveNode() || node; }
    function frame(now) {
      if (start === null) { start = rowOffset(current()); started = now; }
      var t = Math.min(1, (now - started) / CENTRE_MS);
      var eased = ease(t);
      var want = start * (1 - eased);
      if (t < 1) {
        runBody.scrollTop += rowOffset(current()) - want;
        updatePins();
        glideFrame = window.requestAnimationFrame(frame);
      } else {
        runBody.scrollTop += rowOffset(current());   /* land exactly on the centre */
        updatePins();
        glideFrame = null;
        bandHoldUntil = performance.now() + 300;
      }
    }
    glideFrame = window.requestAnimationFrame(frame);
  }

  function centerRow(node) {
    if (!node) return;
    glideRow(node);
  }

  /* The centring target is always the live INNER row (the current screen, or a
     song's current bait row); the entry's label row only stands in when the screen
     has no row of its own. */
  function liveNode() {
    return entryList.querySelector('.screenerow[aria-current="true"]') ||
           entryList.querySelector('.entryrow[aria-current="true"]') ||
           offBody.querySelector('.offrow[aria-current="true"]');
  }

  /* One centring per frame, whatever number of state notices arrived. */
  var centerFrame = 0;

  function scheduleCenter() {
    if (centerFrame) return;
    centerFrame = window.requestAnimationFrame(function () {
      centerFrame = 0;
      centerRow(liveNode());
    });
  }

  /* One continuous crossing (mockup v14/v15): both inner heights are animated by
     hand and, on the same curve, the arriving row's screen position blends from
     where it is to the middle. Because scrollTop is derived from the row's live
     layout position each frame, the collapsing block and the opening block cannot
     tug the row around — expand, collapse and scroll are one transition. */
  var morphFrame = 0;
  var morphState = null;

  function easeInOut(t) {
    return t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
  }

  /* Spec 205: every re-centre — a glide or the carried part of a crossing morph —
     shares this sine in-out over CENTRE_MS. Spec 200 softened it further (half
     sine, half quintic smootherstep); under fast advancing the flatter ends left
     each retargeted glide easing in from near-zero, so the blend is dropped and
     the plain sine kept. The operator's own block toggle keeps its 230 ms
     ease-in-out below. */
  function ease(t) {
    return .5 - Math.cos(Math.PI * t) / 2;
  }

  function startMorph(outInner, inInner, node, outEffectiveOpen, carry) {
    cancelPendingCenter();
    cancelToggleMorph(outInner);
    cancelToggleMorph(inInner);
    if (morphState) finishMorph();
    var outBody = outInner.querySelector('.entryinner__body');
    var inBody = inInner.querySelector('.entryinner__body');
    var hOut = outBody ? outBody.offsetHeight : outInner.offsetHeight;
    var hIn = inBody ? inBody.offsetHeight : 0;
    /* A hand-opened override (SC-005) keeps the departing block open: the crossing
       does not collapse it. An arriving block already peeked open keeps its height:
       only a closed block is opened by the morph. */
    var keepOutOpen = !!outEffectiveOpen;
    var inWasOpen = inInner.classList.contains('is-open');
    var box = runBody.getBoundingClientRect();
    var rect = node.getBoundingClientRect();
    var startY = rect.top - box.top;
    var centreY = (runBody.clientHeight - node.offsetHeight) / 2;
    var started = performance.now();
    var duration = CENTRE_MS;

    if (!keepOutOpen) outInner.classList.add('is-morph');
    if (!inWasOpen) {
      inInner.classList.add('is-morph');
      inInner.classList.add('is-open');              /* pointer events; height is inline */
      /* sync() skips both inners while the morph runs, so the arriving block's
         inert/aria-hidden must be cleared HERE — otherwise the block opens visible
         but unclickable. */
      inInner.setAttribute('aria-hidden', 'false');
      if ('inert' in inInner) inInner.inert = false;
    }
    morphState = {out: outInner, inn: inInner, node: node,
                  carry: carry !== false, moved: false};
    if (reduceMotion.matches) { finishMorph(); return; }

    function frame(now) {
      morphState.moved = true;
      var t = Math.min(1, (now - started) / duration);
      var e = ease(t);
      if (!keepOutOpen) outInner.style.gridTemplateRows = Math.max(0, hOut * (1 - e)) + 'px';
      if (!inWasOpen) inInner.style.gridTemplateRows = Math.max(0, hIn * e) + 'px';
      /* Spec 200: in browsing the morph animates the two block heights only —
         no second motion may drag the list after the operator's hand. */
      if (morphState.carry) {
        /* Drive the row's live viewport position to the centre on this same curve:
           no offsetTop/rect coordinate mismatch, and no second glide at the end. */
        var rowTop = node.getBoundingClientRect().top - runBody.getBoundingClientRect().top;
        runBody.scrollTop += rowTop - centreY;
      }
      updatePins();
      if (t < 1) morphFrame = window.requestAnimationFrame(frame);
      else finishMorph();
    }
    morphFrame = window.requestAnimationFrame(frame);
  }

  function finishMorph() {
    if (morphFrame) { window.cancelAnimationFrame(morphFrame); morphFrame = 0; }
    bandHoldUntil = performance.now() + 300;
    if (!morphState) return;
    var out = morphState.out;
    var inn = morphState.inn;
    var node = morphState.node;
    var carry = morphState.carry;
    var moved = morphState.moved;
    morphState = null;
    out.classList.remove('is-morph');
    inn.classList.remove('is-morph');
    out.style.gridTemplateRows = '';
    inn.style.gridTemplateRows = '';
    /* Both blocks land in their effective state (D010): a departing block the
       operator opened by hand stays open, and a mid-crossing toggle's recorded
       request lands exactly here — at the end of a crossing this settle paint is
       the single writer. */
    paintEntry(out, effectiveOpenFor(out));
    paintEntry(inn, effectiveOpenFor(inn));
    /* Only the instant (reduced-motion) path ran no frames; a carried morph already
       placed its row, and a browsing morph must never move the list. */
    if (node && carry && !moved) centerRow(node);
    updatePins();
  }

  /* A hand toggle morphs its one block the way the crossing morphs its pair:
     measured pixels on grid-template-rows over 230 ms of the same easeInOut(t),
     .is-morph suppressing the CSS transition. Several blocks may be mid-flight at
     once, so each animation is tracked by its inner element. No scroll, no glide,
     no centring is touched — expanding is peeking (FR-007/A4). */
  var toggleMorphs = new Map();          /* inner element -> frame handle */

  function cancelToggleMorph(inner) {
    var frame = toggleMorphs.get(inner);
    if (frame) { window.cancelAnimationFrame(frame); toggleMorphs.delete(inner); }
  }

  function startToggleMorph(inner, open) {
    var body = inner.querySelector('.entryinner__body');
    var full = body ? body.offsetHeight : 0;
    /* Where the height stands right now: mid-morph (a second click flips the
       target), open, or shut. */
    var from = inner.classList.contains('is-morph') && inner.style.gridTemplateRows
      ? parseFloat(inner.style.gridTemplateRows)
      : (inner.classList.contains('is-open') ? full : 0);
    var to = open ? full : 0;
    cancelToggleMorph(inner);
    inner.classList.add('is-morph');
    inner.classList.add('is-open');       /* pointer events; height is inline */
    inner.setAttribute('aria-hidden', open ? 'false' : 'true');
    if ('inert' in inner) inner.inert = !open;
    var started = performance.now();
    var duration = 230;
    if (from === to) { finishToggleMorph(inner, open); return; }

    function frame(now) {
      var t = Math.min(1, (now - started) / duration);
      var e = easeInOut(t);
      /* Spec 208: read the pin geometry BEFORE this frame's height write — at
         frame start layout is clean, so the corners track the morph without a
         forced mid-frame flush (which would perturb the frame timing of clicks
         landing on the moving rows). The write's own change is caught next frame. */
      updatePins();
      inner.style.gridTemplateRows = Math.max(0, from + (to - from) * e) + 'px';
      if (t < 1) toggleMorphs.set(inner, window.requestAnimationFrame(frame));
      else finishToggleMorph(inner, open);
    }
    toggleMorphs.set(inner, window.requestAnimationFrame(frame));
  }

  function finishToggleMorph(inner, open) {
    cancelToggleMorph(inner);
    inner.classList.remove('is-morph');
    inner.style.gridTemplateRows = '';
    paintEntry(inner, open);
    updatePins();
  }

  /* The header's one job (FR-002/FR-005): flip this entry's block, nothing else.
     The override is page memory only (A2); the live entry is locked open and a
     crossing's morph owns its block until it settles — the recorded request lands
     in the settle paint (D005). */
  function toggleBlock(index) {
    if (liveEntry() === index) return;              /* live = locked open (FR-006) */
    var inner = document.getElementById('entryinner-' + index);
    if (!inner) return;                             /* a break or an empty block */
    var next = !effectiveOpen(index);
    entryOverrides.set(index, next);
    if (next) setFollowing(false);              /* opening another entry browses */
    if (morphState && (morphState.out === inner || morphState.inn === inner)) return;
    /* FR-005's reduce half (US3/AC5): the swap paints at once — the same finish
       path a morph lands on, without ever requesting a frame. */
    if (reduceMotion.matches) { finishToggleMorph(inner, next); return; }
    startToggleMorph(inner, next);
  }

  function cancelPendingCenter() {
    if (morphState) finishMorph();
    if (glideFrame) { window.cancelAnimationFrame(glideFrame); glideFrame = null; }
    glideTarget = null;
  }

  /* A hand on the list wins over any pending centring or glide. */
  runBody.addEventListener('wheel', cancelPendingCenter, {passive: true});
  runBody.addEventListener('pointerdown', cancelPendingCenter);
  /* The same hand that wins a glide also hands the list back to the operator. */
  runBody.addEventListener('wheel', function () { setFollowing(false); }, {passive: true});

  /* ---------- the pinned row and the NEXT band ------------------------------ */

  /* The header's corners follow its pin state (spec 208). A paint-only class:
     it moves no layout, so it reads the geometry on every path that moves the
     list and never waits behind the band's motion guard below. Pinned means
     the header's top sits at the scrollport's edge AND its block still reaches
     below that edge — a row scrolled out above the list is not pinned. */
  function updateStuck() {
    var liveEntry = entryList.querySelector('.entryli[data-live="true"]');
    var row = liveEntry && liveEntry.querySelector('.entryrow');
    if (!row) return;
    var box = runBody.getBoundingClientRect();
    var stuck = row.getBoundingClientRect().top - box.top <= 0.5 &&
      liveEntry.getBoundingClientRect().bottom > box.top + 0.5;
    row.classList.toggle('is-stuck', stuck);
  }

  /* Spec 208 (US4): the strip stands while the live header is not fully visible
     at the bottom edge — partially cut or fully below (owner ruling). Its
     writes sit below every row the motions place, so it tracks per frame
     outside the band's guard. The stack ruling: the NEXT band keeps the edge
     while the live block straddles it; the strip pins directly above the band
     then, and takes the edge itself when the band is hidden or scrolled out
     with its block. Inset arithmetic matches the band's own: the pinned edge
     is the content edge plus the inset (bottom: -10 lands flush). */
  function updateLiveBand() {
    var liveEntry = entryList.querySelector('.entryli[data-live="true"]');
    var row = liveEntry && liveEntry.querySelector('.entryrow');
    if (!row) { liveBandSlot.hidden = true; return; }
    var box = runBody.getBoundingClientRect();
    /* Clip exactly when the header's bottom TOUCHES the NEXT band (owner: "only
       clip right when the bottom part of the entry headers is touching the next
       band"). The band's top is the boundary: before it the header is fully clear
       and the pin would add a second header-height of chrome — too tall. At the
       boundary the clone sits exactly over the real header (its bottom at the
       band's top, one header-height tall), so it takes over with no added height. */
    var bandRect = nextBand.hidden ? null : nextBand.getBoundingClientRect();
    var clipEdge = bandRect ? bandRect.top : box.bottom;
    var rowRect = row.getBoundingClientRect();
    var show = rowRect.bottom > clipEdge - 0.5;
    liveBandSlot.hidden = !show;
    if (!show) return;
    /* A faithful copy of the live header (number + name + verses + chevron),
       re-cloned only when the source header node changes (a crossing or a
       re-read rebuild), not on every frame. It is not a second "current" row
       and not a toggle — clicking it re-centres the live row. */
    if (liveBandSrcRow !== row) {
      var clone = row.cloneNode(true);
      clone.setAttribute('aria-current', 'false');
      clone.removeAttribute('aria-controls');
      liveBandSlot.replaceChildren(clone);
      liveBandSrcRow = row;
    }
    /* Stack directly above the NEXT band's MEASURED top. The body has no bottom
       padding now, so the inset is exactly the distance from the scrollport edge
       to the band's top; measuring keeps them abutted in every state. */
    liveBandSlot.style.bottom = (bandRect ? box.bottom - bandRect.top : 0) + 'px';
  }

  /* Spec 248: the top half of the pin pair. The real header sticky-pins at the
     top while its li is on screen; the clone takes over as soon as the header's
     own top would be clipped (the block's top crossing the scrollport), not only
     once the whole block is above. It covers the departing header at that exact
     point — one header, never a second band. */
  var coveredRow = null;                 /* the real header the clone covers */
  function updateTopBand() {
    var liveEntry = entryList.querySelector('.entryli[data-live="true"]');
    var row = liveEntry && liveEntry.querySelector('.entryrow');
    if (coveredRow && coveredRow !== row) {
      coveredRow.classList.remove('is-covered');
      coveredRow = null;
    }
    if (!row) { topBandSlot.hidden = true; return; }
    var box = runBody.getBoundingClientRect();
    var show = liveEntry.getBoundingClientRect().top <= box.top + 0.5 &&
      row.getBoundingClientRect().top <= box.top + 0.5;
    topBandSlot.hidden = !show;
    if (!show) {
      if (coveredRow) { coveredRow.classList.remove('is-covered'); coveredRow = null; }
      return;
    }
    row.classList.add('is-covered');
    coveredRow = row;
    if (topBandSrcRow !== row) {
      var clone = row.cloneNode(true);
      clone.setAttribute('aria-current', 'false');
      clone.removeAttribute('aria-controls');
      clone.classList.remove('is-covered');
      topBandSlot.replaceChildren(clone);
      topBandSrcRow = row;
    }
  }

  /* The three pin states read together on every geometry path (FR-002/FR-008). */
  function updatePins() { updateStuck(); updateLiveBand(); updateTopBand(); }

  function updateBand() {
    var box = runBody.getBoundingClientRect();
    var liveEntry = entryList.querySelector('.entryli[data-live="true"]');
    var next = null;
    if (liveEntry) {
      var index = Number(liveEntry.dataset.index);
      for (var i = index + 1; i < dock.entries.length; i++) {
        if (!isDivider(dock.entries[i])) { next = dock.entries[i]; break; }
      }
    }
    if (!next) {
      nextBand.hidden = true;
      nextBandSlot.hidden = true;
      return;
    }
    /* Always sticky: the band holds the edge at every scroll position while a
       next entry exists — no yield on the live block's end (owner ruling). The
       label settles outside a motion guard; the band's presence never waits. */
    nextBand.dataset.screen = String(next.start);
    if (!glideFrame && !morphFrame && performance.now() >= bandHoldUntil) {
      nextBandLabel.textContent = bandText(next);
    }
    /* Always shown while a next entry exists — regardless of whether the next
       row is on screen (owner). The list fills the scrollport (#entryList
       min-height: 100%), so the slot pins at the edge even when all entries fit. */
    nextBand.hidden = false;
    nextBandSlot.hidden = false;
  }

  var scrollScheduled = false;
  runBody.addEventListener('scroll', function () {
    if (scrollScheduled) return;
    scrollScheduled = true;
    window.requestAnimationFrame(function () { scrollScheduled = false; updatePins(); updateBand(); });
  }, {passive: true});

  /* ---------- edition chip and bait strip ------------------------------------ */

  function translationOptions(screen) {
    var translations = (screen && screen.translations) || {};
    return Object.keys(translations).filter(function (key) {
      return translations[key] && translations[key].line;
    });
  }

  function updateChip(live, activeEntry) {
    var screen = dock.screens[dock.screen] || null;
    var options = translationOptions(screen);
    if (!live || !options.length) {
      transChip.hidden = true;
      transChip.setAttribute('aria-pressed', 'false');
      paintMediaTransport();
      return;
    }
    var entry = dock.entries[activeEntry] || {};
    var own = entry.translation || options[0];
    var shown = dock.translation || own;
    transChip.hidden = false;
    transChip.textContent = shown;
    transChip.dataset.editions = options.join(',');
    transChip.setAttribute('aria-pressed', shown !== own ? 'true' : 'false');
    paintMediaTransport();
  }

  function updateBaitFades() {
    var max = baitChips.scrollWidth - baitChips.clientWidth;
    baitChips.classList.toggle('is-left', baitChips.scrollLeft > 2);
    baitChips.classList.toggle('is-right', max > 2 && baitChips.scrollLeft < max - 2);
  }

  function renderBaits(live, activeEntry) {
    baitChips.replaceChildren();
    /* At a rest row the slot resets: no bait strip, whatever the entry. */
    if (liveScreenIsRest276()) { baitStrip.hidden = true; return; }
    var entry = live && activeEntry >= 0 ? dock.entries[activeEntry] : null;
    var baits = (entry && entry.baits) || [];
    baitStrip.hidden = !baits.length;
    if (!baits.length) return;
    var liveChip = null;
    baits.forEach(function (bait) {
      var chip = el('button', 'bait', String(bait.number));
      chip.type = 'button';
      chip.tabIndex = -1;
      chip.dataset.screen = String(bait.start);
      var current = dock.screen >= bait.start && dock.screen <= bait.end;
      chip.setAttribute('aria-pressed', current ? 'true' : 'false');
      if (current) liveChip = chip;
      baitChips.appendChild(chip);
    });
    updateBaitFades();
    if (liveChip) {
      var target = liveChip.offsetLeft - (baitChips.clientWidth - liveChip.offsetWidth) / 2;
      try { baitChips.scrollTo({left: target, behavior: reduceMotion.matches ? 'auto' : 'smooth'}); }
      catch (e) { baitChips.scrollLeft = target; }
    }
  }

  baitChips.addEventListener('scroll', updateBaitFades, {passive: true});

  /* ---------- the go to (spec 185) ------------------------------------------- */

  /* The find band is a layer over the dock, and it is where the index is read: the
     lookup module is injected on the first open, so a dock that is never searched
     pays nothing for a 29 KB index (D004). */
  var find = {open: false, rows: [], choice: 0, status: 'idle', fromPicker: false};
  var shown = {key: '', payload: null, loading: false};

  function measureBand() {
    var transport = transportRow.scrollHeight || 40;
    bandSwap.style.setProperty('--transport-h', transport + 'px');
    var band = findBand.scrollHeight;
    if (band) bandSwap.style.setProperty('--band-h', band + 'px');
  }

  function ensureLibrary() {
    if (window.GKPSProjectorLibrary) return;
    var tag = document.createElement('script');
    tag.src = panel.dataset.libraryUrl || '/static/web/projector-library.js';
    tag.onerror = function () { find.status = 'failed'; paintFind(); };
    document.head.appendChild(tag);
  }

  function paintFind() {
    var row = find.rows[find.choice] || null;
    var typed = findInput.value.trim();
    findResult.dataset.match = row ? 'true' : 'false';
    findResult.disabled = !row;
    if (find.status === 'loading') findLabel.textContent = 'Loading search…';
    else if (find.status === 'failed') findLabel.textContent = 'Could not load — try again';
    else if (!typed) findLabel.textContent = 'Start typing to find a match';
    else if (!row) findLabel.textContent = 'No matching passage or song';
    else findLabel.textContent = row.label;
    findCount.textContent = find.rows.length
      ? (find.choice + 1) + ' / ' + find.rows.length : '0 / 0';
  }

  function refreshFind() {
    if (find.status !== 'ready' || !window.GKPSProjectorLibrary) { paintFind(); return; }
    find.rows = window.GKPSProjectorLibrary.lookup(findInput.value) || [];
    find.choice = 0;
    paintFind();
  }

  function openFind() {
    if (find.open || keysOpen) return;
    /* The picker may start a go to with nothing underneath it (FR-002); from the
       runner the band still needs the service it browses. */
    if (dock.service == null && panel.dataset.view !== 'pick') return;
    find.fromPicker = panel.dataset.view === 'pick';
    cancelEscapeHold();
    find.open = true;
    find.status = window.GKPSProjectorLibrary && window.GKPSProjectorLibrary.ready()
      ? 'ready' : 'loading';
    find.rows = [];
    find.choice = 0;
    findInput.value = '';
    findInput.disabled = find.status !== 'ready';
    /* The footer that carries the band is hidden on the picker until the band needs it
       (FR-002), so it is shown before its rows are measured. */
    panel.classList.add('is-find');
    measureBand();
    bandSwap.classList.add('is-find');
    findScrim.hidden = false;
    window.requestAnimationFrame(function () { findScrim.classList.add('is-on'); });
    paintFind();
    ensureLibrary();
    try { findInput.focus({preventScroll: true}); } catch (e) { findInput.focus(); }
  }

  function closeFind() {
    if (!find.open) return;
    find.open = false;
    bandSwap.classList.remove('is-find');
    /* The footer folds away with the band on the picker, after its own 200 ms. */
    window.setTimeout(function () {
      if (!find.open) panel.classList.remove('is-find');
    }, 210);
    findScrim.classList.remove('is-on');
    window.setTimeout(function () { if (!find.open) findScrim.hidden = true; }, 170);
    findInput.value = '';
    findInput.disabled = false;
    find.rows = [];
    find.choice = 0;
    find.status = 'idle';
    paintFind();
    focusPanel();
  }

  /* What is on air as a pointer (FR-001): the payload that paints it is fetched here
     and cached, keyed by the goto, never stored (D003). */
  function gotoKey(goto) {
    if (!goto) return '';
    return goto.kind === 'song' ? 'song:' + goto.song_id
      : 'passage:' + goto.book_id + ':' + goto.chapter;
  }

  function fetchGoto(state) {
    var key = gotoKey(state.goto);
    if (shown.key === key) return;                 /* held or already in flight */
    shown.key = key;
    shown.payload = null;
    shown.loading = true;
    var url = state.goto.kind === 'song'
      ? '/projector/goto/song/' + state.goto.song_id + '/'
      : '/projector/goto/chapter/' + state.goto.book_id + '/' + state.goto.chapter + '/';
    window.fetch(url, {credentials: 'same-origin', cache: 'no-store'})
      .then(function (response) {
        if (!response.ok) throw new Error('HTTP ' + response.status);
        return response.json();
      })
      .then(function (payload) {
        shown.loading = false;
        shown.payload = state.goto.kind === 'song'
          ? {kind: 'song', label: payload.label, screens: payload.screens || [],
             baits: payload.baits || []}
          : {kind: 'passage', label: payload.label, editions: payload.editions || {}};
        sync(gkpsDisplay.read());
      })
      .catch(function () {
        shown.loading = false;
        shown.payload = null;
        var key2 = gotoKey(gkpsDisplay.read().goto);
        if (key2 === key) {
          shown.key = '';                          /* a later sync may retry */
          runNote.hidden = false;
          runNote.textContent = 'The go to could not be loaded.';
        }
      });
  }

  function gotoLabelOf(state) {
    if (gotoBusy || !shown.payload) return 'Loading…';
    if (shown.payload.kind === 'song') return shown.payload.label;
    var editions = shown.payload.editions || {};
    var edition = editions.TB || editions[Object.keys(editions)[0]];
    if (!edition) return 'Loading…';
    return edition.name + ' ' + state.goto.chapter + ':' + state.goto.verse;
  }

  function baitHeads(payload) {
    return (payload.baits || []).map(function (bait) {
      return {kind: 'head', number: bait.number};
    });
  }

  function songRows(payload) {
    var rows = [];
    (payload.baits || []).forEach(function (bait) {
      rows.push({kind: 'head', label: 'Bait ' + bait.number});
      for (var i = bait.start; i <= bait.end; i++) {
        var screen = payload.screens[i];
        if (!screen) continue;
        if (screen.blank) { rows.push({kind: 'rest', pos: i, label: 'Rest'}); continue; }
        rows.push({kind: 'lyric', pos: i,
                   label: (screen.lines || []).map(function (line) { return line.text; })
                     .join(' ')});
      }
    });
    return rows;
  }

  function passageRows(payload) {
    var editions = payload.editions || {};
    var edition = editions.TB || editions[Object.keys(editions)[0]];
    var verses = (edition && edition.verses) || [];
    return verses.map(function (verse) {
      return {kind: 'verse', pos: verse.n, label: verse.n + '. ' + verse.text};
    });
  }

  var lastBlockSig276 = '';
  function renderBlock(state) {
    if (!state.goto) { offBlock.hidden = true; entryList.hidden = false; lastBlockSig276 = ''; return; }
    entryList.hidden = true;
    offBlock.hidden = false;
    fetchGoto(state);
    offLabel.textContent = gotoLabelOf(state);
    if (!shown.payload) return;
    var rows = shown.payload.kind === 'song' ? songRows(shown.payload)
      : passageRows(shown.payload);
    var current = state.goto.kind === 'song' ? state.goto.index : state.goto.verse;
    /* Spec 323 US3/AC5: a re-read that changes nothing leaves the block's rows alone. */
    var blockSig = (offLabel.textContent || '') + '|' +
      rows.map(function (row) { return row.kind + ':' + row.pos + ':' + row.label; }).join('\n') +
      '|' + current;
    if (blockSig === lastBlockSig276 && offBody.children.length) return;
    lastBlockSig276 = blockSig;
    offBody.replaceChildren();
    rows.forEach(function (row) {
      if (row.kind === 'head') {
        offBody.appendChild(el('div', 'baithead', row.label));
        return;
      }
      var button = el('button', 'screenerow' + (row.kind === 'rest' ? ' is-rest' : ''),
                      row.label);
      button.type = 'button';
      button.tabIndex = -1;
      button.classList.add('offrow');
      button.dataset.pos = String(row.pos);
      button.setAttribute('aria-current', row.pos === current ? 'true' : 'false');
      offBody.appendChild(button);
    });
  }

  function pickBaitTarget(payload, index, step, last) {
    var baits = payload.baits || [];
    if (!baits.length) return null;
    var at = -1;
    baits.forEach(function (bait, n) { if (index >= bait.start && index <= bait.end) at = n; });
    if (last) return step > 0 ? baits[baits.length - 1].start : baits[0].start;
    at = Math.max(0, Math.min(baits.length - 1, (at < 0 ? 0 : at) + step));
    return baits[at].start;
  }

  function paintGotoTransport(state) {
    var payload = shown.payload;
    var goto = state.goto;
    /* At a rest row the slot resets with every other entry kind's: no chip,
       no baits, and the media slot closes too (spec 276 amendment). The
       prev/next disabling below still runs — navigation is not contextual. */
    var atRest = liveScreenIsRest276();
    if (atRest) paintMediaTransport();
    /* Edition chip: the go to's own editions, with the one it shows (FR-002). */
    if (!atRest && payload && payload.kind === 'passage') {
      var codes = Object.keys(payload.editions || {});
      if (codes.length) {
        transChip.hidden = false;
        transChip.textContent = goto.translation || codes[0];
        transChip.dataset.editions = codes.join(',');
        transChip.setAttribute('aria-pressed', 'false');
      } else {
        transChip.hidden = true;
      }
    } else {
      transChip.hidden = true;
    }
    /* Baits: the song's own, with the one on air pressed. */
    baitChips.replaceChildren();
    var baits = (payload && payload.kind === 'song' && payload.baits) || [];
    baitStrip.hidden = !baits.length || atRest;
    if (baits.length && !atRest) {
      baits.forEach(function (bait) {
        var chip = el('button', 'bait', String(bait.number));
        chip.type = 'button';
        chip.tabIndex = -1;
        chip.dataset.screen = String(bait.start);
        chip.setAttribute('aria-pressed',
          goto.index >= bait.start && goto.index <= bait.end ? 'true' : 'false');
        baitChips.appendChild(chip);
      });
      updateBaitFades();
    }
    var lastIndex = payload && payload.screens ? payload.screens.length - 1 : 0;
    if (goto.kind === 'song') {
      prevBtn.disabled = goto.index <= 0;
      nextBtn.disabled = goto.index >= lastIndex;
    } else {
      var verses = payload && payload.editions
        ? (payload.editions[goto.translation] || payload.editions.TB || {}).verses || [] : [];
      var first = verses.length ? verses[0].n : null;
      var end = verses.length ? verses[verses.length - 1].n : null;
      prevBtn.disabled = first == null || goto.verse <= first;
      nextBtn.disabled = end == null || goto.verse >= end;
    }
  }

  function adoptGoto(row, payload) {
    /* A go to chosen on the picker stands alone: it never adopts the marked service
       (FR-004). Chosen from the runner, it keeps adopting the browsed service, so Back
       always has a place to land (FR-016 of spec 185). */
    if (!find.fromPicker && gkpsDisplay.read().service == null) {
      gkpsDisplay.show(dock.service, 0);
    }
    if (payload.kind === 'song') {
      gkpsDisplay.goTo({kind: 'song', song_id: row.target.song_id, index: 0});
      return;
    }
    gkpsDisplay.goTo({kind: 'passage', book_id: payload.book_id, chapter: payload.chapter,
                      verse: payload.verse, translation: payload.translation});
  }

  function chooseFind(index) {
    var row = find.rows[index];
    if (!row || !window.GKPSProjectorLibrary) return;
    var fromPicker = find.fromPicker;
    find.status = 'loading';
    paintFind();
    window.GKPSProjectorLibrary.detour(row).then(function (payload) {
      if (!payload) throw new Error('Nothing to paint');
      /* The block paints from this same payload: one request per selection, never two. */
      shown.key = gotoKey(payload.kind === 'song'
        ? {kind: 'song', song_id: row.target.song_id}
        : {kind: 'passage', book_id: payload.book_id, chapter: payload.chapter});
      shown.payload = payload.kind === 'song'
        ? {kind: 'song', label: payload.label, screens: payload.screens || [],
           baits: payload.baits || []}
        : {kind: 'passage', label: payload.label, editions: payload.editions || {}};
      shown.loading = false;
      adoptGoto(row, payload);
      closeFind();
      /* The block is where a go to is stepped and `Back` lives, so a go to started on
         the picker hands the stage to the runner (FR-004). */
      if (fromPicker) setView('run', false);
    }).catch(function () {
      find.status = 'failed';
      findInput.disabled = false;
      paintFind();
    });
  }

  function stepGoto(delta) {
    var state = gkpsDisplay.read();
    if (!state.goto) return;
    if (!shown.payload) return;
    var target;
    if (state.goto.kind === 'song') {
      var last = (shown.payload.screens || []).length - 1;
      target = Math.max(0, Math.min(state.goto.index + delta, last));
    } else {
      var verses = ((shown.payload.editions || {})[state.goto.translation]
                    || (shown.payload.editions || {}).TB || {}).verses || [];
      var at = verses.findIndex(function (verse) { return verse.n === state.goto.verse; });
      if (at < 0) at = 0;
      var next = verses[Math.max(0, Math.min(at + delta, verses.length - 1))];
      target = next ? next.n : state.goto.verse;
    }
    gkpsDisplay.stepGoto(target);
  }

  /* ---------- the state ------------------------------------------------------ */

  function sync(state) {
    if (!state) state = gkpsDisplay.read();
    var live = state.service != null && state.service === dock.service;
    dock.on = live && state.on === true;
    dock.screen = live ? state.screen : 0;
    dock.translation = live ? state.translation : null;

    /* A go to can stand with no service underneath it (FR-003): it is what is on air,
       so the dock paints its block though no service is live. */
    var hadGoto = dock.goto != null;
    var goto = state.goto && (live || state.service == null) ? state.goto : null;
    dock.goto = goto;
    /* The runner holding a go to alone names its mode; the block below names the go to
       itself, so the head does not repeat it. */
    var alone = goto != null && state.service == null;
    panel.classList.toggle('is-alone', alone);
    if (alone) runService.textContent = 'Go To';
    else if (dock.name) runService.textContent = dock.name;
    /* A go to that stood alone and has just ended leaves the dock with nothing to run,
       so Back hands it back to the picker it was started from (FR-004). */
    if (hadGoto && !goto && state.service == null && panel.dataset.view === 'run') {
      setView('pick', true);
    }
    /* The switch-service control is disabled, not hidden, while a go to is up: the
       head keeps its width and the exit stays visible (FR-019). */
    /* A go to can stand with no service underneath it: there is none to lose, and the
       control returns to the picker (FR-004). */
    switchBtn.disabled = !!dock.goto && state.service != null;

    blankBtn.setAttribute('aria-pressed', dock.on ? 'false' : 'true');
    var title = dock.on ? 'Hide words'
      : (dock.goto ? 'Show words' : 'Display this service');
    /* Media entries cannot be hidden while they are on air (spec 276). */
    blankBtn.disabled = !!(dock.on && !dock.goto && liveMediaEntry());
    if (blankBtn.disabled) title = 'Media on screen cannot be hidden';
    blankBtn.title = title;
    blankBtn.setAttribute('aria-label', title);

    if (dock.goto) {
      /* What is on air is the go to, and nothing else: the service's own rows are not
         drawn, and no picker row wears the pill (FR-007, FR-017). */
      renderBlock(state);
      paintGotoTransport(state);
      pickBody.querySelectorAll('.onscreen').forEach(function (pill) { pill.hidden = true; });
      /* The service's rows are not drawn, so none of them is marked as on air (FR-017). */
      entryList.querySelectorAll('[aria-current="true"]').forEach(function (row) {
        row.setAttribute('aria-current', 'false');
        row.classList.remove('is-stuck');
      });
      liveBandSlot.hidden = true;
      topBandSlot.hidden = true;
      runNote.hidden = true;
      return;
    }
    renderBlock(state);

    var activeEntry = live ? entryOfScreen(state.screen) : -1;
    if (activeEntry >= 0 && isDivider(dock.entries[activeEntry])) activeEntry = -1;

    /* A crossing travels as ONE motion: the old block closes and the new one opens
       on a single 230 ms curve, and the arriving row's place on screen rides that
       same curve into the middle. No instant jump, no second phase to wait for. */
    var crossing = live && activeEntry >= 0 && activeEntry !== dock.lastEntry;
    var departingLi = crossing ? entryList.querySelector('.entryli[data-live="true"]') : null;
    var arrivingLi = crossing ? entryList.querySelector('.entryli[data-index="' + activeEntry + '"]') : null;
    var departingInner = departingLi ? departingLi.querySelector('.entryinner') : null;
    var arrivingInner = arrivingLi ? arrivingLi.querySelector('.entryinner') : null;
    var arrivingRow = crossing
      ? (entryList.querySelector('.screenerow[data-screen="' + state.screen + '"]') ||
         (arrivingLi && arrivingLi.querySelector('.entryrow')))
      : null;
    var morphing = !!(departingInner && arrivingInner && arrivingInner !== departingInner &&
                      arrivingRow && departingInner.classList.contains('is-open'));
    /* A hand-opened override keeps the departing block open through the hand-off
       (SC-005): the crossing animates only what the effective state says closes. */
    var outEffectiveOpen = departingLi
      ? effectiveOpen(Number(departingLi.dataset.index)) : false;
    /* The morph starts after the repaint and the band move (below): its target must
       be measured against the layout the arriving row will actually have. */

    entryList.querySelectorAll('.entryli').forEach(function (li) {
      var index = Number(li.dataset.index);
      var current = live && index === activeEntry;
      li.dataset.live = current ? 'true' : 'false';
      var open = effectiveOpen(index);
      var row = li.querySelector('.entryrow');
      if (row) {
        row.setAttribute('aria-current', current ? 'true' : 'false');
        /* Spec 208: only the live header wears the stuck state — a row losing
           liveness loses it in the same paint, never inheriting it back later. */
        if (!current) row.classList.remove('is-stuck');
        /* The bottom pin is a clone of this header (spec 208, US4); updateLiveBand
           re-clones it when the source node changes, so nothing to paint here. */
        if (row.hasAttribute('aria-controls')) {
          row.setAttribute('aria-expanded', open ? 'true' : 'false');
        }
      }
      var inner = li.querySelector('.entryinner');
      /* A morphing block's classes belong to the animation that owns it — the
         settle paint is its single writer (D010). Everything else paints from
         the effective state here. */
      if (inner && !inner.classList.contains('is-morph') &&
          !(morphing && (inner === departingInner || inner === arrivingInner))) {
        paintInner(inner, open);
      }
      var chev = li.querySelector('.entrychev');
      if (chev) chev.hidden = current;              /* the live row has no chevron */
      li.querySelectorAll('.screenerow').forEach(function (screenRow) {
        screenRow.setAttribute('aria-current',
          current && Number(screenRow.dataset.screen) === state.screen ? 'true' : 'false');
      });
    });

    pickBody.querySelectorAll('.onscreen').forEach(function (pill) {
      pill.hidden = !(state.service != null && state.on === true &&
                      Number(pill.dataset.onscreenFor) === state.service);
    });

    var at = dock.stops.indexOf(live ? state.screen : -1);
    prevBtn.disabled = !live || at <= 0;
    nextBtn.disabled = !live || at < 0 || at >= dock.stops.length - 1;

    if (!morphing) {
      /* Closing a block can shorten the list below the current position; clamp in
         this same frame so a glide starts from a position that really exists. */
      runBody.scrollTop = Math.min(runBody.scrollTop,
                                   Math.max(0, runBody.scrollHeight - runBody.clientHeight));
    }

    updateChip(live, activeEntry);
    renderBaits(live, activeEntry);
    updatePins();
    updateBand();
    if (morphing) startMorph(departingInner, arrivingInner, arrivingRow, outEffectiveOpen, following);

    /* Spec 200: an advance is a notice for the same service, no go to, and a moved
       screen. Display flips, re-reads, reloads, service changes and go to rows all
       fail this test, so the list stays exactly where the operator left it. */
    var notice = {service: state.service, screen: state.screen,
                  goto: state.goto ? JSON.stringify(state.goto) : null};
    var advance = !!lastNotice && !state.goto &&
                  lastNotice.goto === null &&
                  lastNotice.service === state.service &&
                  lastNotice.screen !== state.screen;
    lastNotice = notice;
    if (centreBtn) centreBtn.disabled = !liveNode();
    if (live && following && advance && !morphing) scheduleCenter();
    dock.lastEntry = live ? activeEntry : null;
  }

  /* ---------- controls ------------------------------------------------------- */

  pickBody.addEventListener('click', function (event) {
    var row = event.target.closest('.servicerow');
    if (!row) return;
    setPickCursor(pickRows().indexOf(row), false);
    openService(Number(row.dataset.service), row.dataset.name, row.dataset.date);
  });

  entryList.addEventListener('click', function (event) {
    if (gotoBusy) return;                    /* nothing changes what is on air */
    var band = event.target.closest('.nextband');
    if (band) {
      setFollowing(true);                      /* the sticky band re-enters following */
      projectScreen(Number(band.dataset.screen), true);   /* an item click: keep the eye's flag */
      focusPanel();
      return;
    }
    var liveStrip = event.target.closest('.liveband-slot, .topband-slot');
    if (liveStrip) {
      /* Either pinned strip is the centre control's own act (spec 208 / 242):
         back to the live row, the current screen kept, following returned — it
         never projects a different screen. */
      setFollowing(true);
      var stripNode = liveNode();
      if (stripNode) centerRow(stripNode);
      focusPanel();
      return;
    }
    var screenRow = event.target.closest('.screenerow');
    if (screenRow) {
      setFollowing(true);                      /* an item click re-enters following */
      projectScreen(Number(screenRow.dataset.screen), true);   /* keep the eye's flag (spec 275) */
      focusPanel();
      return;
    }
    var row = event.target.closest('.entryrow');
    if (!row) return;
    /* No block, no action: a break or an empty entry's header is inert — no
       toggle, no projection, no write (FR-010). Every other header flips its
       own block and hands the keyboard back to the panel; it never projects —
       the items inside are the jump targets (FR-002, US2). */
    if (!row.hasAttribute('aria-controls')) return;
    toggleBlock(Number(row.dataset.index));
    focusPanel();
  });

  baitChips.addEventListener('click', function (event) {
    if (gotoBusy) return;
    var chip = event.target.closest('.bait');
    if (!chip) return;
    if (gkpsDisplay.read().goto) gkpsDisplay.stepGoto(Number(chip.dataset.screen));
    else projectScreen(Number(chip.dataset.screen));
    focusPanel();
  });

  offBack.addEventListener('click', function () {
    gkpsDisplay.back();
    focusPanel();
  });

  offBody.addEventListener('click', function (event) {
    var row = event.target.closest('.offrow');
    if (!row) return;
    gkpsDisplay.stepGoto(Number(row.dataset.pos));
    focusPanel();
  });

  function flipEdition() {
    var editions = (transChip.dataset.editions || '').split(',').filter(Boolean);
    if (!editions.length) return;
    var index = editions.indexOf(transChip.textContent);
    gkpsDisplay.flip(editions[(index + 1) % editions.length] || null);
  }

  blankBtn.addEventListener('click', function () {
    if (gotoBusy) return;
    var state = gkpsDisplay.read();
    /* A go to standing with no service is still something to hide and resume
       (FR-003), so the browsed service is only needed when there is nothing else. */
    if (dock.service == null && !state.goto) return;
    if (state.service === dock.service || state.service == null) {
      if (state.on) gkpsDisplay.hide();           /* Hide words: the place is kept */
      /* Resume in place — and `screen()` would end a go to, which a resume must not. */
      else if (state.goto) gkpsDisplay.resume();
      else gkpsDisplay.screen(state.screen);      /* resume where it was paused */
    } else {
      gkpsDisplay.show(dock.service, 0);          /* display from the start */
    }
    focusPanel();
  });

  findBtn.addEventListener('click', function () { openFind(); });
  findScrim.addEventListener('pointerdown', function (event) {
    event.preventDefault();
    closeFind();
  });
  findResult.addEventListener('click', function () { chooseFind(find.choice); });
  findInput.addEventListener('input', refreshFind);
  findInput.addEventListener('keydown', function (event) {
    var key = event.key;
    if (key === 'Escape') { event.preventDefault(); event.stopPropagation(); closeFind(); return; }
    if (key === 'ArrowDown' || key === 'ArrowUp') {
      event.preventDefault(); event.stopPropagation();
      if (!find.rows.length) return;
      find.choice = (find.choice + (key === 'ArrowDown' ? 1 : -1) + find.rows.length)
        % find.rows.length;
      paintFind();
      return;
    }
    if (key === 'Tab') {
      /* Commit the marked match; the dock keeps its keyboard on the panel when
         closeFind resolves, which is the next target after the find field. */
      if (find.rows.length) chooseFind(find.choice === undefined ? 0 : find.choice);
      return;
    }
    if (key === 'Enter') { event.preventDefault(); event.stopPropagation(); chooseFind(find.choice); return; }
    if (key === 'Backspace' && !findInput.value) {
      event.preventDefault(); event.stopPropagation(); closeFind();
    }
  });
  /* The library is injected on the first open and its index is fetched then; this is
     where the band learns that the query can finally be answered. */
  document.addEventListener('projector-library:ready', function () {
    /* A chapter or book step asked for before the index arrived replays here. */
    if (pendingStep) {
      var step = pendingStep;
      pendingStep = null;
      passageStep(step.action, step.level);
    }
    if (!find.open || find.status === 'ready') return;
    find.status = 'ready';
    findInput.disabled = false;
    refreshFind();
    try { findInput.focus({preventScroll: true}); } catch (e) { findInput.focus(); }
  });
  window.addEventListener('resize', function () { measureBand(); updatePins(); });

  transChip.addEventListener('click', function () { if (gotoBusy) return; flipEdition(); focusPanel(); });
  prevBtn.addEventListener('click', function () { if (gotoBusy) return; step(-1); focusPanel(); });
  centreBtn.addEventListener('click', function () {
    if (gotoBusy || centreBtn.disabled) return;
    setFollowing(true);
    var node = liveNode();                   /* includes the go to's marked row */
    if (node) centerRow(node);
    focusPanel();
  });
  nextBtn.addEventListener('click', function () { if (gotoBusy) return; step(1); focusPanel(); });
  switchBtn.addEventListener('click', function () { setView('pick', true); });
  reloadBtn.addEventListener('click', function () { window.location.reload(); });

  /* ---------- the shortcut sheet (K) ----------------------------------------- */

  /* A layer, not a view: it opens over whichever view is showing, lists the dock's own
     keys, and while it is up nothing behind it acts (FR-007). The picker's own two keys
     ride with the view, so the runner's sheet never offers a key it does not have
     (FR-008). */
  var keysOpen = false;
  var keysheet = document.getElementById('keysheet');
  var keysScrim = document.getElementById('keysScrim');
  var keysSheetClose = document.getElementById('keysClose');

  function applyKeysGroup() {
    if (!keysheet) return;
    keysheet.querySelectorAll('.ksgroup[data-keys="pick"]').forEach(function (group) {
      group.hidden = panel.dataset.view !== 'pick';
    });
  }

  function setKeysOpen(open) {
    if (!keysheet || keysOpen === open) return;
    if (open) { closeFind(); cancelEscapeHold(); }
    keysOpen = open;
    keysheet.hidden = !open;
    keysheet.setAttribute('aria-hidden', open ? 'false' : 'true');
    root.classList.toggle('keys-open', open);
    if (open) {
      applyKeysGroup();
      void keysheet.offsetWidth;                  /* restart the entry animation */
      keysheet.classList.add('is-on');
    } else {
      keysheet.classList.remove('is-on');
      focusPanel();
    }
  }

  if (keysSheetClose) keysSheetClose.addEventListener('click', function () {
    setKeysOpen(false);
  });
  if (keysScrim) keysScrim.addEventListener('pointerdown', function (event) {
    event.preventDefault();
    setKeysOpen(false);
  });

  /* ---------- keyboard (the dock owns it) ------------------------------------ */

  /* The held `Esc` (FR-001): the same gesture the projector uses to leave fullscreen,
     and the same 900 ms, but a release before it cancels the whole thing — the dock's
     own rule, which the projector's timer does not need. */
  var escapeHold = null;

  function cancelEscapeHold() {
    if (escapeHold == null) return;
    window.clearTimeout(escapeHold);
    escapeHold = null;
  }

  function startEscapeHold() {
    cancelEscapeHold();
    escapeHold = window.setTimeout(function () {
      escapeHold = null;
      if (find.open || keysOpen) return;
      if (panel.dataset.view === 'run') setView('pick', true);
    }, 900);
  }

  function unitAt() {
    var state = gkpsDisplay.read();
    var live = state.service === dock.service;
    var index = live ? state.screen : 0;
    var entryIndex = entryOfScreen(index);
    return {index: index, entryIndex: entryIndex,
            entry: entryIndex >= 0 ? dock.entries[entryIndex] : null};
  }

  function baitIndexOf(entry, index) {
    var baits = entry.baits || [];
    for (var i = 0; i < baits.length; i++) {
      if (index >= baits[i].start && index <= baits[i].end) return i;
    }
    return -1;
  }

  /* The projector's own boundary arithmetic (projector.js `unitBoundary`): a plain
     Home / End takes the unit on show, `Shift` its first or last bait, and
     `Ctrl`/`⌘` the service's first or last entry. The plain chord never reaches the
     service's own ends — that is what the modifier is for (FR-012). */
  function unitBoundary(last, modifier, at) {
    if (modifier === 'entry') {
      var entries = contentEntries();
      if (entries.length) projectScreen(entries[last ? entries.length - 1 : 0].start);
      return;
    }
    var entry = at.entry;
    if (!entry || isDivider(entry)) return;      /* between entries: nothing moves */
    if (entry.type === 'song' && (entry.baits || []).length) {
      var baits = entry.baits;
      var bait = baits[modifier === 'bait'
        ? (last ? baits.length - 1 : 0)
        : Math.max(0, baitIndexOf(entry, at.index))];
      if (bait) {
        projectScreen(last && modifier !== 'bait'
          ? Math.max(bait.start, bait.end - 1) : bait.start);
      }
      return;
    }
    /* A text entry has no bait to take, so `Shift` falls through to the entry's own
       ends — exactly the projector's `unitBoundary` (FR-012), so one chord lands on one
       screen on both surfaces. */
    var screen = dock.screens[entry.end];
    projectScreen(last
      ? Math.max(entry.start, entry.end - (screen && screen.blank ? 1 : 0))
      : entry.start);
  }

  /* ---------- the go to's own units (FR-005, FR-009) ------------------------- */

  /* Raised while the go to's content or a crossing is in flight: every key and every
     pointer action that could change what is on air is refused until it settles. */
  var gotoBusy = false;
  var pendingStep = null;

  function setGotoBusy(on) {
    gotoBusy = on;
    panel.dataset.gotoBusy = on ? 'true' : 'false';
    if (dock.goto) offLabel.textContent = gotoLabelOf(gkpsDisplay.read());
  }

  function passageStep(action, level) {
    var state = gkpsDisplay.read();
    var goto = state.goto;
    if (!goto || goto.kind !== 'passage') return false;
    var payload = shown.payload;
    if (!payload || payload.kind !== 'passage') return false;
    /* A chapter or book step reads the index; the band is not the only way in, so the
       first such step loads the module and replays itself when it arrives. */
    if (!window.GKPSProjectorLibrary || !window.GKPSProjectorLibrary.ready()) {
      pendingStep = {action: action, level: level};
      ensureLibrary();
      return false;
    }
    var current = {book_id: goto.book_id, chapter: goto.chapter, verse: goto.verse,
                   translation: goto.translation, editions: payload.editions || {}};
    var moved = window.GKPSProjectorLibrary.movePassage(current, action, level);
    if (!moved) return false;
    if (moved.detour) { gkpsDisplay.stepGoto(moved.detour.verse); return true; }
    if (gotoBusy) return false;
    setGotoBusy(true);
    window.GKPSProjectorLibrary.fetchChapter(moved.request.book_id, moved.request.chapter,
      moved.request.verse, moved.request.edition).then(function (data) {
        if (!data) return;
        /* The block paints from this same payload: one request per crossing, never two
           (FR-005) — the fetch the step already made becomes the block's own. */
        shown.key = gotoKey({kind: 'passage', book_id: data.book_id, chapter: data.chapter});
        shown.payload = {kind: 'passage', label: data.label, editions: data.editions || {}};
        shown.loading = false;
        gkpsDisplay.goTo({kind: 'passage', book_id: data.book_id, chapter: data.chapter,
                          verse: data.verse, translation: data.translation});
      }).catch(function () {
        runNote.hidden = false;
        runNote.textContent = 'The go to could not be loaded.';
      }).then(function () { setGotoBusy(false); });
    return true;
  }

  /* Home / End inside a go to: the projector's own `gotoBoundary`. */
  function gotoBoundary(last, modifier) {
    var state = gkpsDisplay.read();
    var goto = state.goto;
    if (!goto) return;
    if (goto.kind === 'passage') {
      passageStep(last ? 'last' : 'first',
                  modifier === 'entry' ? 'ctrl' : modifier === 'bait' ? 'shift' : 'plain');
      return;
    }
    if (modifier === 'entry') return;            /* a song has no book to take */
    var payload = shown.payload;
    if (!payload || payload.kind !== 'song') return;
    var baits = payload.baits || [];
    if (!baits.length) return;
    if (modifier === 'bait') {
      gkpsDisplay.stepGoto(last ? baits[baits.length - 1].start : baits[0].start);
      return;
    }
    var at = 0;
    baits.forEach(function (bait, n) {
      if (goto.index >= bait.start && goto.index <= bait.end) at = n;
    });
    var bait = baits[Math.max(0, Math.min(at, baits.length - 1))];
    gkpsDisplay.stepGoto(last ? Math.max(bait.start, bait.end - 1) : bait.start);
  }

  function stepUnit(delta, unit) {
    var state = gkpsDisplay.read();
    if (state.goto) {
      if (state.goto.kind === 'passage') {
        passageStep(delta > 0 ? 'next' : 'previous',
                    unit === 'entry' ? 'ctrl' : unit === 'bait' ? 'shift' : 'plain');
        return;
      }
      if (unit === 'entry') return;              /* a song has no book to take */
      if (unit === 'bait' && shown.payload && shown.payload.kind === 'song') {
        var target = pickBaitTarget(shown.payload, state.goto.index, delta, false);
        if (target != null) gkpsDisplay.stepGoto(target);
        return;
      }
      stepGoto(delta);
      return;
    }
    var at = unitAt();
    if (unit === 'entry') {
      var entries = contentEntries();
      if (!entries.length) return;
      var here = -1;
      for (var i = 0; i < entries.length; i++) {
        if (at.index >= entries[i].start && at.index <= entries[i].end) here = i;
      }
      if (here < 0) here = 0;
      var next = Math.max(0, Math.min(entries.length - 1, here + delta));
      if (next !== here) projectScreen(entries[next].start);
      return;
    }
    if (unit === 'bait' && at.entry && (at.entry.baits || []).length) {
      var baits = at.entry.baits;
      var bait = Math.max(0, baitIndexOf(at.entry, at.index));
      bait = Math.max(0, Math.min(baits.length - 1, bait + delta));
      projectScreen(baits[bait].start);
      return;
    }
    step(delta);
  }

  function edgeOf(unit, end) {
    unitBoundary(end, unit, unitAt());
  }

  var keyNavTimers = new Map();
  function navButtonForKey(key) {
    if (key === 'ArrowUp' || key === 'ArrowLeft' || key === 'PageUp') return prevBtn;
    if (key === 'ArrowDown' || key === 'ArrowRight' || key === 'PageDown') return nextBtn;
    return null;
  }
  function pressNavButton(btn) {
    if (!btn) return;
    btn.classList.add('is-key-pressed');
    if (keyNavTimers.has(btn)) { clearTimeout(keyNavTimers.get(btn)); keyNavTimers.delete(btn); }
  }
  function releaseNavButton(btn) {
    if (!btn) return;
    if (keyNavTimers.has(btn)) clearTimeout(keyNavTimers.get(btn));
    keyNavTimers.set(btn, setTimeout(function () {
      btn.classList.remove('is-key-pressed');
      keyNavTimers.delete(btn);
    }, 120));
  }

  panel.addEventListener('keydown', function (event) {
    if (event.altKey) return;
    var key = event.key;
    var shift = event.shiftKey;
    var ctrl = event.ctrlKey || event.metaKey;
    /* The sheet is a layer: it owns the Esc and the `K`, and nothing behind it acts. */
    if (keysOpen) {
      if (key === 'Escape' || key === 'k' || key === 'K') {
        event.preventDefault();
        setKeysOpen(false);
      }
      return;
    }
    /* While the band is open it owns the keys: the covered dock acts on nothing. */
    if (find.open) {
      if (key === 'Escape') { event.preventDefault(); closeFind(); }
      return;
    }
    /* A hold, not a tap: a press released before 900 ms moves nothing (FR-001). */
    if (key === 'Escape') {
      event.preventDefault();
      if (panel.dataset.view === 'run' && !event.repeat) startEscapeHold();
      return;
    }
    if ((key === 'k' || key === 'K') && !ctrl && !shift) {
      event.preventDefault();
      setKeysOpen(true);
      return;
    }
    if (panel.dataset.view === 'pick') {
      var rows = pickRows();
      if (!rows.length) return;
      /* Only the two arrows move the mark (FR-006); the rest of the pad is inert here. */
      if (key === 'ArrowDown' || key === 'ArrowUp') {
        event.preventDefault();
        var step0 = key === 'ArrowDown' ? 1 : -1;
        setPickCursor((dock.pickIndex < 0 ? (step0 > 0 ? -1 : 0) : dock.pickIndex) + step0, true);
        return;
      }
      if (key === 'Enter') {
        event.preventDefault();
        openCursorRow();
        return;
      }
      if ((key === 'g' || key === 'G') && !ctrl && !shift) {
        event.preventDefault();
        openFind();
        return;
      }
      return;                                    /* the picker has no other keys */
    }
    if (panel.dataset.view !== 'run') return;
    if (gotoBusy) return;                        /* nothing changes what is on air */
    if (ctrl && (key === 'PageUp' || key === 'PageDown')) return;   /* the browser's tabs */
    if ((key === 'g' || key === 'G') && !ctrl) { event.preventDefault(); openFind(); return; }
    var unit = shift ? 'bait' : ctrl ? 'entry' : 'screen';
    if (key === 'ArrowDown' || key === 'ArrowRight' || key === 'PageDown' ||
        key === 'ArrowUp' || key === 'ArrowLeft' || key === 'PageUp') {
      event.preventDefault();
      var navBtn = navButtonForKey(key);
      /* The pressed effect belongs to the plain screen step. Shift steps baits and
         Ctrl steps entries (the unit above) without the prev/next highlight. */
      if (!shift && !ctrl && navBtn && !navBtn.disabled) pressNavButton(navBtn);
      stepUnit(navBtn === prevBtn ? -1 : 1, unit);
      return;
    }
    if (key === 'Home') { event.preventDefault(); edgeOf(unit, false); return; }
    if (key === 'End') { event.preventDefault(); edgeOf(unit, true); return; }
    if (ctrl) return;                                   /* leave other combos alone */
    if (key === ' ') {
      event.preventDefault();
      /* On a live video entry Space is play/pause, as on the projector;
         everywhere else it keeps its show/hide meaning (spec 276). At a
         rest row the transport has reset, so Space is show/hide again —
         never a play press on a clip held behind the placeholder. */
      var liveVideo = liveMediaEntry();
      if (dock.on && liveVideo && liveVideo.family === 'video' && !liveScreenIsRest276()) {
        var vinfo = readMediaInfo276();
        writeMediaCmd276({entry_key: liveVideo.key, intent: vinfo && vinfo.playing ? 'pause' : 'play'});
      } else {
        blankBtn.click();
      }
      return;
    }
    if (key === 't' || key === 'T') {
      var liveMedia = liveMediaEntry();
      if (liveMedia && (liveMedia.family === 'image' || liveMedia.family === 'pdf')) cycleFit();
      else flipEdition();
    }
  });

  panel.addEventListener('keyup', function (event) {
    if (event.key === 'Escape') cancelEscapeHold();
    var navBtn = navButtonForKey(event.key);
    if (navBtn) releaseNavButton(navBtn);
  });
  window.addEventListener('blur', function () {
    cancelEscapeHold();
    [prevBtn, nextBtn].forEach(function (btn) {
      if (!btn) return;
      btn.classList.remove('is-key-pressed');
      if (keyNavTimers.has(btn)) { clearTimeout(keyNavTimers.get(btn)); keyNavTimers.delete(btn); }
    });
  });
  document.addEventListener('visibilitychange', function () {
    if (document.hidden) { cancelEscapeHold(); return; }
    if (find.open) parkFocus();                  /* the band keeps the keyboard (FR-015) */
  });

  /* A click must leave the focus where the keyboard lives, not on the clicked
     button: otherwise Space would re-press the last thing clicked. The panel is the
     only focusable thing here, so a click on the page AROUND it would leave focus on
     <body> and kill every shortcut while the transport — which tracks the window's
     focus — still reads armed. Park focus again for those too. */
  /* The focus belongs to whoever is taking the keys: the band's field while it is open
     and usable, the panel otherwise (FR-015). A window that comes back from another app
     re-parks it, because the dock's own panel is not what the operator is typing into. */
  function parkFocus() {
    if (find.open && !findInput.disabled) {
      try { findInput.focus({preventScroll: true}); return; } catch (e) { /* fall through */ }
    }
    focusPanel();
  }

  panel.addEventListener('pointerdown', parkFocus);

  document.addEventListener('pointerdown', function (event) {
    if (panel.contains(event.target)) return;
    window.requestAnimationFrame(parkFocus);
  }, true);

  document.addEventListener('focusin', function (event) {
    if (panel.contains(event.target)) return;
    window.requestAnimationFrame(parkFocus);
  });


  /* The transport arrows fill while this window holds the keyboard. */
  function markFocus() {
    root.classList.add('win-focus');
    if (find.open) parkFocus();
  }
  function clearFocus() { root.classList.remove('win-focus'); }
  window.addEventListener('focus', markFocus);
  window.addEventListener('blur', clearFocus);
  if (document.hasFocus()) markFocus(); else clearFocus();

  /* ---------- appearance (shared key and glyphs with the public site) -------- */

  var systemTheme = window.matchMedia('(prefers-color-scheme: dark)');
  var morphTimer = null;

  function applyTheme(mode, persist) {
    // The dock keeps three modes (spec 267 FR-015); daynight belongs to the
    // reading site only, so a stored daynight is ignored without overwriting.
    if (mode !== 'light' && mode !== 'dark' && mode !== 'system') mode = 'dark';
    root.dataset.themeMode = mode;
    root.dataset.theme = mode === 'system'
      ? (systemTheme.matches ? 'dark' : 'light') : mode;
    var label = 'Appearance: ' + mode.charAt(0).toUpperCase() + mode.slice(1);
    themeBtn.setAttribute('aria-label', label);
    themeBtn.title = label;
    if (persist) {
      try { localStorage.setItem('gkps-theme', mode); } catch (e) { /* private mode */ }
      /* A user switch morphs (colour sweep + icon pop); loading never does. */
      root.classList.add('theme-morph');
      window.clearTimeout(morphTimer);
      morphTimer = window.setTimeout(function () { root.classList.remove('theme-morph'); }, 420);
    }
  }

  themeBtn.addEventListener('click', function () {
    var mode = root.dataset.themeMode;
    if (mode !== 'light' && mode !== 'dark' && mode !== 'system') mode = 'dark';
    applyTheme(mode === 'system' ? 'dark' : mode === 'dark' ? 'light' : 'system', true);
    focusPanel();
  });

  systemTheme.addEventListener('change', function () {
    if (root.dataset.themeMode === 'system') applyTheme('system', false);
  });

  /* ---------- boot ----------------------------------------------------------- */

  applyTheme(root.dataset.themeMode || 'dark', false);
  setFollowing(true);
  gkpsDisplay.subscribe(sync);
  if (pickRows().length) setPickCursor(0, false);

  /* ---------- the 15 s idle return (spec 200) ------------------------------- */

  /* Scrolls, presses and keys mark activity; a moving pointer with no button down
     does not. A press still held suspends the count until it is released. */
  ['wheel', 'pointerdown', 'pointerup', 'pointercancel', 'keydown'].forEach(function (name) {
    document.addEventListener(name, function (event) {
      if (event.type === 'pointerdown') idleHolding = true;
      if (event.type === 'pointerup' || event.type === 'pointercancel') idleHolding = false;
      idleLastActivity = performance.now();
    }, {passive: true});
  });

  function offScreen(node) {
    var box = runBody.getBoundingClientRect();
    var r = node.getBoundingClientRect();
    return r.bottom <= box.top || r.top >= box.bottom;
  }

  window.setInterval(function () {
    var now = performance.now();
    if (idleHolding) idleLastActivity = now;
    if (now - idleLastActivity < IDLE_MS) return;
    /* FR-008: read every condition here, at the moment the clock fires. */
    var state = gkpsDisplay.read();
    var quiet = panel.dataset.view === 'run' && dock.service != null &&
                state.service === dock.service && state.on === true && !state.goto &&
                !find.open && !keysOpen && !document.hidden;
    var node = quiet ? liveNode() : null;
    if (quiet) {
      var otherOpen = false;
      entryList.querySelectorAll('.entryinner.is-open').forEach(function (inner) {
        var li = inner.closest('.entryli');
        if (li && li.dataset.live !== 'true') otherOpen = true;
      });
      quiet = !otherOpen && !!node && offScreen(node);
    }
    if (quiet) {
      setFollowing(true);                       /* the idle return is a re-entry */
      centerRow(node);
    }
    idleLastActivity = now;                    /* one glide per idle stretch */
  }, 100);

  /* ---------- the re-read (spec 195 US6) -------------------------------------- */

  /* A saved change in the editing browser cannot reach this one (OBS is its own
     browser), so the dock listens for the same-browser `update` message and, when
     no message can arrive, discovers the change on a 10 s re-read while a service
     is open and the page is visible. renderList paints only what changed rows. */
  (function wireReread() {
    var channelName = window.gkpsDisplay ? window.gkpsDisplay.channel : 'gkps-service-display';
    var channel = null;
    try { channel = new BroadcastChannel(channelName); } catch (e) { channel = null; }
    if (channel) {
      channel.addEventListener('message', function (event) {
        var message = event.data || {};
        if (message.type !== 'update') return;
        cache = {};
        refreshService();
      });
    }
    window.setInterval(function () {
      if (document.hidden || dock.service == null) return;
      var id = dock.service;
      fetch('/freshness/page/?kind=service&id=' + encodeURIComponent(id),
            {credentials: 'same-origin', cache: 'no-store'})
        .then(function (response) { return response.ok ? response.json() : null; })
        .then(function (data) {
          if (!data || data.version == null) return;
          if (knownVersions[id] == null) { knownVersions[id] = data.version; return; }
          if (data.version === knownVersions[id]) return;
          knownVersions[id] = data.version;
          delete cache[id];
          fetchService(id).then(function (fresh) { applyFreshData(id, fresh); });
        })
        .catch(function () { /* the next poll retries */ });
    }, Number(window.GKPS_FRESHNESS_INTERVAL) || 10000);
  })();

  /* ---------- media transport (spec 276) -------------------------------------
     The dock's transport row gains media controls in its contextual slot:
     a page strip for PDFs/decks, white-list byte state, video transport,
     and — for images/PDFs — the fit toggle plus the conditional joystick
     pad row. Commands travel on `gkps-media`; the source answers on
     `gkps-media-info` (research D004). While a held video plays, every
     navigation that would move the live entry prompts first (FR-010). */

  var elFitChip276 = document.getElementById('fitChip');
  var elFitIcon276 = document.getElementById('fitIcon');
  var elMediaPages276 = document.getElementById('mediaPages');
  var elMediaPageChips276 = document.getElementById('mediaPageChips');
  var elMediaVideoCtl276 = document.getElementById('mediaVideoCtl');
  var elPlayPauseBtn276 = document.getElementById('playPauseBtn');
  var elPPIcon276 = document.getElementById('ppIcon');
  var elMediaStopBtn276 = document.getElementById('mediaStopBtn');
  var elMediaPadRow276 = document.getElementById('mediaPadRow');
  var elDpad276 = document.getElementById('mediaDpad');
  var elSeekWrap276 = document.getElementById('mediaSeekWrap');
  var elSeek276 = document.getElementById('mediaSeek');
  var elSeekTime276 = document.getElementById('mediaSeekTime');
  var elMediaPrompt276 = document.getElementById('mediaSwitchPrompt');
  var MEDIA_CMD_KEY = 'gkps-media';
  var MEDIA_INFO_KEY = 'gkps-media-info';
  var mediaChannel276 = null;
  try { mediaChannel276 = new BroadcastChannel('gkps-media-channel'); } catch (e) { mediaChannel276 = null; }

  var FIT_SVGS_276 = {
    contain: '<svg viewBox="0 0 20 20" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 8L2.5 2.5M2.5 7.5v-5h5M12 8l5.5-5.5M17.5 7.5V2.5h-5M8 12L2.5 17.5M2.5 12.5v5h5M12 12l5.5 5.5M17.5 12.5v5h-5"/></svg>',
    width: '<svg viewBox="0 0 20 20" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 10H2M5.5 6.5L2 10l3.5 3.5M11 10h7M14.5 6.5L18 10l-3.5 3.5"/></svg>',
    height: '<svg viewBox="0 0 20 20" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 9V2M6.5 5.5L10 2l3.5 3.5M10 11v7M6.5 14.5L10 18l3.5-3.5"/></svg>'
  };
  var PP_GLYPHS_276 = {
    play: '<svg viewBox="0 0 20 20" width="16" height="16" fill="currentColor" aria-hidden="true"><path d="M7 4.5v11l9-5.5z"/></svg>',
    pause: '<svg viewBox="0 0 20 20" width="16" height="16" fill="currentColor" aria-hidden="true"><path d="M6.5 4.5h2.6v11H6.5zM11 4.5h2.6v11H11z"/></svg>'
  };

  function readMediaInfo276() {
    try { return JSON.parse(localStorage.getItem(MEDIA_INFO_KEY) || 'null'); }
    catch (e) { return null; }
  }
  function readMediaCmd276() {
    try { return JSON.parse(localStorage.getItem(MEDIA_CMD_KEY) || 'null'); }
    catch (e) { return null; }
  }
  function writeMediaCmd276(patch) {
    var cur = readMediaCmd276() || {};
    var next = {
      entry_key: patch.entry_key !== undefined ? patch.entry_key : (cur.entry_key || null),
      page: patch.page !== undefined ? patch.page : (cur.page || 1),
      fit: patch.fit || cur.fit || 'contain',
      intent: patch.intent !== undefined ? patch.intent : (cur.intent || null),
      seek_s: patch.seek_s !== undefined ? patch.seek_s : (cur.seek_s != null ? cur.seek_s : null),
      seek_seq: patch.seek_seq !== undefined ? patch.seek_seq : (Number(cur.seek_seq) || 0),
      /* Every transport press is a new edge, even a repeated play (spec 276 fix). */
      seq: patch.intent !== undefined ? (Number(cur.seq) || 0) + 1 : (Number(cur.seq) || 0)
    };
    try { localStorage.setItem(MEDIA_CMD_KEY, JSON.stringify(next)); } catch (e) { /* private mode */ }
    if (mediaChannel276) mediaChannel276.postMessage({type: 'cmd'});
    return next;
  }

  function mediaFamilyOfScreen276(screen) {
    if (!screen || screen.blank) return null;
    var keys = [['image_sha256', 'image'], ['video_sha256', 'video'],
                ['pdf_sha256', 'pdf'], ['slides_sha256', 'slides']];
    for (var i = 0; i < keys.length; i++) {
      if (screen[keys[i][0]]) return {family: keys[i][1], sha: screen[keys[i][0]]};
    }
    return null;
  }

  function liveMediaEntry() {
    var idx = liveEntry();
    if (idx < 0) return null;
    var entry = dock.entries[idx];
    if (!entry || entry.type !== 'media') return null;
    for (var s = entry.start; s <= entry.end; s++) {
      var m = mediaFamilyOfScreen276(dock.screens[s]);
      if (m) return {entry: entry, index: idx, family: m.family, sha: m.sha,
                     key: entry.pk != null ? 'entry-' + entry.pk : entry.key};
    }
    return null;
  }

  function cmdFitFor276(m) {
    var info = readMediaInfo276();
    var cmd = readMediaCmd276();
    if (info && info.entry_key === m.key && info.fit) return info.fit;
    if (cmd && cmd.entry_key === m.key && cmd.fit) return cmd.fit;
    return 'contain';
  }

  var lastFitGlyph276 = null;
  function setFitGlyph276(fit) {
    elFitChip276.title = 'Fit: ' + fit + ' (T)';
    elFitChip276.setAttribute('aria-label', 'Fit: ' + fit);
    var active = fit !== 'contain';
    elFitChip276.classList.toggle('is-fit-active', active);
    elFitChip276.setAttribute('aria-pressed', String(active));
    if (lastFitGlyph276 === fit) return;
    lastFitGlyph276 = fit;
    elFitIcon276.innerHTML = FIT_SVGS_276[fit];
    elFitIcon276.classList.remove('ic-in');
    void elFitIcon276.offsetWidth;
    elFitIcon276.classList.add('ic-in');
  }

  function cycleFit() {
    var m = liveMediaEntry();
    if (!m || (m.family !== 'image' && m.family !== 'pdf')) return;
    if (liveScreenIsRest276()) return;   /* the transport resets at rest */
    var cur = cmdFitFor276(m);
    var next = cur === 'contain' ? 'width' : cur === 'width' ? 'height' : 'contain';
    writeMediaCmd276({entry_key: m.key, fit: next});
    setFitGlyph276(next);
  }

  var lastPlayGlyph276 = null;
  function setPlayGlyph276(playing) {
    var glyph = playing ? 'pause' : 'play';
    elPlayPauseBtn276.classList.toggle('tbtn-primary', !playing);
    elPlayPauseBtn276.setAttribute('aria-pressed', String(playing));
    elPlayPauseBtn276.title = playing ? 'Pause' : 'Play';
    elPlayPauseBtn276.setAttribute('aria-label', playing ? 'Pause' : 'Play');
    if (lastPlayGlyph276 === glyph) return;
    lastPlayGlyph276 = glyph;
    elPPIcon276.innerHTML = PP_GLYPHS_276[glyph];
    elPPIcon276.classList.remove('ic-in');
    void elPPIcon276.offsetWidth;
    elPPIcon276.classList.add('ic-in');
  }

  var lastStripKey276 = '';
  function paintPageChips276(m, info, cmd) {
    var sameHeld = info && info.entry_key === m.key;
    var count = sameHeld ? info.page_count : null;
    var current = sameHeld && info.page ? info.page : (cmd && cmd.entry_key === m.key ? cmd.page : 1) || 1;
    var stripKey = m.key + '|' + count + '|' + current;
    if (stripKey === lastStripKey276) return;
    lastStripKey276 = stripKey;
    elMediaPageChips276.replaceChildren();
    var total = count || current;
    var liveChip = null;
    for (var n = 1; n <= total; n++) {
      var chip = el('button', 'bait', String(n));
      chip.type = 'button';
      chip.tabIndex = -1;
      chip.dataset.page = String(n);
      chip.setAttribute('aria-pressed', n === current ? 'true' : 'false');
      if (n === current) liveChip = chip;
      (function (page) {
        chip.addEventListener('click', function () {
          writeMediaCmd276({entry_key: m.key, page: page});
          focusPanel();
        });
      })(n);
      elMediaPageChips276.appendChild(chip);
    }
    updateMediaPageFades276();
    /* Centre the current page, exactly as the bait strip centres its live bait. */
    if (liveChip) {
      var target = liveChip.offsetLeft - (elMediaPageChips276.clientWidth - liveChip.offsetWidth) / 2;
      try { elMediaPageChips276.scrollTo({left: target, behavior: reduceMotion.matches ? 'auto' : 'smooth'}); }
      catch (e) { elMediaPageChips276.scrollLeft = target; }
    }
  }

  function updateMediaPageFades276() {
    var max = elMediaPageChips276.scrollWidth - elMediaPageChips276.clientWidth;
    elMediaPageChips276.classList.toggle('is-left', elMediaPageChips276.scrollLeft > 2);
    elMediaPageChips276.classList.toggle('is-right', max > 2 && elMediaPageChips276.scrollLeft < max - 2);
  }
  elMediaPageChips276.addEventListener('scroll', updateMediaPageFades276, {passive: true});

  /* ---------- companion byte state + reconcile (FR-006, D006) ---------- */

  var mediaComp276 = {token: '', files: {}, transfers: [], retrying: [], manifest: {},
                      manifestSig: '', manifestAnswered: false, answered: false,
                      reachable: false, asked: {}, syncedSig: '', busy: false};
  var mediaMarkTimer276 = null;
  function companion276(path, options) {
    options = options || {};
    options.mode = 'cors';
    options.cache = 'no-store';
    return fetch('http://127.0.0.1:63174/v1' + path, options)
      .then(function (r) { return r.ok ? r.json() : Promise.reject(new Error('companion ' + path)); });
  }
  function refreshCompanion276() {
    return companion276('/status').then(function (status) {
      mediaComp276.token = status.write_token || '';
      return Promise.all([companion276('/transfers'), companion276('/files')]);
    }).then(function (res) {
      mediaComp276.reachable = true;
      mediaComp276.answered = true;
      mediaComp276.transfers = res[0].transfers || [];
      mediaComp276.retrying = res[0].retrying || [];
      mediaComp276.files = {};
      (res[1].files || []).forEach(function (f) { mediaComp276.files[f.sha256] = f; });
      return mediaComp276;
    }).catch(function () {
      mediaComp276.reachable = false;
      mediaComp276.files = {};
      mediaComp276.transfers = [];
      mediaComp276.retrying = [];
      return mediaComp276;
    });
  }
  /* Spec 323: the cloud manifest names the files eligible online for the services
     today or later; the marks and the auto-download reconcile read it. */
  function refreshManifest276() {
    return fetch('/media-library/cloud/manifest/', {credentials: 'same-origin', cache: 'no-store'})
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (man) {
        if (!man) return mediaComp276;
        var map = {};
        (man.files || []).forEach(function (f) { map[f.sha256] = f; });
        var sig = Object.keys(map).sort().join(',');
        if (mediaComp276.manifestAnswered && sig !== mediaComp276.manifestSig) mediaComp276.asked = {};
        mediaComp276.manifest = map;
        mediaComp276.manifestSig = sig;
        mediaComp276.manifestAnswered = true;
        return mediaComp276;
      })
      .catch(function () { return mediaComp276; });
  }
  function mediaEntries276() {
    return (dock.entries || []).filter(function (entry) { return entry.type === 'media'; });
  }
  function marksNeedPoll276() {
    var unsettled = false;
    mediaEntries276().forEach(function (entry) {
      if (unsettled) return;
      var st = markState276(entry);
      if (st && (st.state === 'unknown' || st.state === 'downloading')) unsettled = true;
    });
    return unsettled;
  }
  /* The 2 s companion poll runs only while a media entry is unsettled (FR-006). */
  function ensureMarksPoll276() {
    if (marksNeedPoll276()) {
      if (!mediaMarkTimer276) {
        mediaMarkTimer276 = setInterval(function () {
          if (document.hidden) return;
          refreshCompanion276().then(refreshManifest276).then(function () {
            paintMarks276();
            reconcileAutoDownloads276();
            ensureMarksPoll276();
            paintMediaTransport();
          });
        }, 2000);
      }
    } else if (mediaMarkTimer276) {
      clearInterval(mediaMarkTimer276);
      mediaMarkTimer276 = null;
    }
  }
  /* The manifest's whole hash set goes to the companion's prune-and-sync endpoint
     (sending only the open service's hashes would delete other services' retry rows). */
  function syncManifestHashes276() {
    var hashes = Object.keys(mediaComp276.manifest || {});
    var sig = hashes.slice().sort().join(',');
    if (mediaComp276.syncedSig === sig) return Promise.resolve();
    var headers = {'Content-Type': 'application/json', 'X-GKPS-Media-Token': mediaComp276.token};
    return fetch('http://127.0.0.1:63174/v1/auto-downloads/sync',
                 {method: 'POST', mode: 'cors', headers: headers,
                  body: JSON.stringify({hashes: hashes})})
      .then(function () { mediaComp276.syncedSig = sig; })
      .catch(function () { /* the transfer below still starts it */ });
  }
  function askAutoDownload276(sha) {
    var file = (mediaComp276.manifest || {})[sha];
    if (!file) return Promise.resolve();
    var headers = {'Content-Type': 'application/json', 'X-GKPS-Media-Token': mediaComp276.token};
    return fetch('/media-library/cloud/' + sha + '/download/',
                 {credentials: 'same-origin', cache: 'no-store'})
      .then(function (r) { return r.ok ? r.json() : Promise.reject(new Error('download permission')); })
      .then(function (perm) {
        var body = {direction: 'download', automatic: true, eligible_until: file.eligible_until};
        Object.keys(perm).forEach(function (k) { body[k] = perm[k]; });
        return fetch('http://127.0.0.1:63174/v1/transfers',
                     {method: 'POST', mode: 'cors', headers: headers, body: JSON.stringify(body)});
      })
      .then(function (r) { return r.ok ? true : Promise.reject(new Error('transfer refused')); });
  }
  /* Ask the companion for an automatic download of every media entry's file of the
     open service that is not local and is eligible online (spec 323 FR-005, D003). */
  function reconcileAutoDownloads276() {
    if (!mediaComp276.reachable || !mediaComp276.manifestAnswered) return;
    var todo = [];
    mediaEntries276().forEach(function (entry) {
      var m = entryMedia276(entry);
      if (!m) return;
      if (mediaComp276.files[m.sha]) return;
      if (!(mediaComp276.manifest || {})[m.sha]) return;
      if (mediaComp276.asked[m.sha]) return;
      if (todo.indexOf(m.sha) === -1) todo.push(m.sha);
    });
    if (!todo.length) return;
    mediaComp276.busy = true;
    syncManifestHashes276().then(function () {
      return Promise.all(todo.map(function (sha) {
        return askAutoDownload276(sha).then(function () {
          mediaComp276.asked[sha] = true;
        }).catch(function () { /* a later poll retries */ });
      }));
    }).then(function () {
      mediaComp276.busy = false;
      return refreshCompanion276();
    }).then(function () {
      paintMarks276();
      ensureMarksPoll276();
      paintMediaTransport();
    }).catch(function () {
      mediaComp276.busy = false;
    });
  }
  /* Spec 323: the marks' data at boot and on every service re-read. */
  function refreshMarks276() {
    return refreshCompanion276().then(refreshManifest276).then(function () {
      paintMarks276();
      reconcileAutoDownloads276();
      ensureMarksPoll276();
      return mediaComp276;
    });
  }

  /* ---------- paint the transport's media slot --------------------------- */

  function grabMediaEls276() {
    /* The dock boots (and paints) before this section's assignments run;
       resolve lazily so an early paint can never dereference undefined. */
    elFitChip276 = elFitChip276 || document.getElementById('fitChip');
    elFitIcon276 = elFitIcon276 || document.getElementById('fitIcon');
    elMediaPages276 = elMediaPages276 || document.getElementById('mediaPages');
    elMediaPageChips276 = elMediaPageChips276 || document.getElementById('mediaPageChips');
    elMediaVideoCtl276 = elMediaVideoCtl276 || document.getElementById('mediaVideoCtl');
    elPlayPauseBtn276 = elPlayPauseBtn276 || document.getElementById('playPauseBtn');
    elPPIcon276 = elPPIcon276 || document.getElementById('ppIcon');
    elMediaStopBtn276 = elMediaStopBtn276 || document.getElementById('mediaStopBtn');
    elMediaPadRow276 = elMediaPadRow276 || document.getElementById('mediaPadRow');
    elDpad276 = elDpad276 || document.getElementById('mediaDpad');
    elSeekWrap276 = elSeekWrap276 || document.getElementById('mediaSeekWrap');
    elSeek276 = elSeek276 || document.getElementById('mediaSeek');
    elSeekTime276 = elSeekTime276 || document.getElementById('mediaSeekTime');
    elMediaPrompt276 = elMediaPrompt276 || document.getElementById('mediaSwitchPrompt');
  }

  function paintMediaTransport() {
    grabMediaEls276();
    if (!elFitChip276) return;
    var m = liveMediaEntry();
    /* At a rest row the media slot resets with the rest of the transport
       (spec 276 amendment): entry-level liveness still counts for the eye
       and the byte poll, but nothing here paints, presses or pans. */
    var atRest276 = liveScreenIsRest276();
    if (atRest276) {
      m = null;
      /* A held D-pad direction or a dragging seek must not outlive the
         reset: stop dead, exactly as a release does. */
      seekDragging276 = false;
      if (elDpad276 && typeof dpadHeld276 !== 'undefined' && dpadHeld276) {
        var anyHeld276 = Object.keys(dpadHeld276).some(function (dir) { return dpadHeld276[dir]; });
        Object.keys(dpadHeld276).forEach(function (dir) { dpadHeld276[dir] = false; });
        elDpad276.querySelectorAll('[data-dir].is-held').forEach(function (b) {
          b.classList.remove('is-held');
        });
        if (anyHeld276) postDpadRate276();
      }
    }
    var info = readMediaInfo276();
    var cmd = readMediaCmd276();
    var fitOn = !!(m && (m.family === 'image' || m.family === 'pdf'));
    elFitChip276.hidden = !fitOn;
    if (fitOn) setFitGlyph276(cmdFitFor276(m));
    elMediaPages276.hidden = !(m && (m.family === 'pdf' || m.family === 'slides'));
    elMediaVideoCtl276.hidden = !(m && m.family === 'video');
    if (m && m.family === 'video') {
      /* No local bytes, nothing to play: disable rather than appear dead. */
      var bytesReady = !!mediaComp276.files[m.sha];
      elPlayPauseBtn276.disabled = !bytesReady;
      elMediaStopBtn276.disabled = !bytesReady;
      elSeek276.disabled = !bytesReady;
      if (info) setPlayGlyph276(!!info.playing);
    }
    /* The pad row swaps payload by family: joystick for image/PDF pan,
       a seek slider for video (same conditional row). */
    var isVideo276 = !!(m && m.family === 'video');
    elDpad276.hidden = isVideo276 || atRest276;
    /* A direction disables where it has nowhere to go: an axis with no
       overflow, or pan already at that end of its travel. The source
       publishes pan signed opposite the scroll direction — holding
       down/right drives pan to -limit, up/left to +limit — so down/right
       disable at -limit and up/left at +limit. Only the current entry's
       own published pan counts; until the source answers for it, every
       direction reads disabled rather than inviting a dead press. */
    if (elDpad276) {
      var padInfo276 = (info && m && info.entry_key === m.key && info.pan && info.overflow)
        ? info : null;
      elDpad276.querySelectorAll('[data-dir]').forEach(function (b) {
        var dir = b.dataset.dir;
        if (!padInfo276) { b.disabled = true; releaseDpadDir276(dir, b); return; }
        var vertical = dir === 'up' || dir === 'down';
        var lim = Number(vertical ? padInfo276.overflow.y : padInfo276.overflow.x) || 0;
        var pos = Number(vertical ? padInfo276.pan.y : padInfo276.pan.x) || 0;
        b.disabled = lim <= 2 || ((dir === 'up' || dir === 'left') ? pos >= lim : pos <= -lim);
        /* Reaching the end under a held finger: end the hold now. The
           browser fires no capture loss for a mid-hold disable, so the
           held face would otherwise stick until release. */
        if (b.disabled) releaseDpadDir276(dir, b);
      });
    }
    elSeekWrap276.hidden = !isVideo276;
    if (isVideo276 && info && !seekDragging276) {
      var dur276 = Number(info.duration_s) || 0;
      elSeek276.value = String(dur276 ? Math.round(((Number(info.position_s) || 0) / dur276) * 1000) : 0);
      elSeekTime276.textContent = mediaClock276(info.position_s) + ' / ' + mediaClock276(dur276);
    }
    if (m && (!cmd || cmd.entry_key !== m.key)) {
      var sameHeld = info && info.entry_key === m.key;
      writeMediaCmd276({
        entry_key: m.key,
        page: sameHeld && info.page ? info.page : 1,
        fit: fitOn ? cmdFitFor276(m) : 'contain',
        intent: null
      });
    }
    if (m && (m.family === 'pdf' || m.family === 'slides')) paintPageChips276(m, info, cmd);
    if (m && !mediaComp276.files[m.sha]) reconcileAutoDownloads276();
    var padOpen = !!((fitOn && info && info.entry_key === m.key && info.overflow &&
                     (info.overflow.x > 2 || info.overflow.y > 2)) || isVideo276);
    elMediaPadRow276.classList.toggle('is-open', padOpen);
    elMediaPadRow276.classList.toggle('has-seek', isVideo276);
    lastStripKey276 = (m && (m.family === 'pdf' || m.family === 'slides')) ? lastStripKey276 : '';
  }

  window.addEventListener('storage', function (event) {
    if (event.key === MEDIA_INFO_KEY) paintMediaTransport();
  });

  elFitChip276.addEventListener('click', function () { cycleFit(); focusPanel(); });
  elPlayPauseBtn276.addEventListener('click', function () {
    var m = liveMediaEntry();
    if (!m || m.family !== 'video' || liveScreenIsRest276()) return;
    var info = readMediaInfo276();
    writeMediaCmd276({entry_key: m.key, intent: info && info.playing ? 'pause' : 'play'});
    focusPanel();
  });
  elMediaStopBtn276.addEventListener('click', function () {
    var m = liveMediaEntry();
    if (!m || m.family !== 'video' || liveScreenIsRest276()) return;
    writeMediaCmd276({entry_key: m.key, intent: 'stop'});
    focusPanel();
  });

  /* ---------- video seek slider (spec 276) ---------------------------------- */

  function mediaClock276(seconds) {
    seconds = Number(seconds) || 0;
    if (!isFinite(seconds) || seconds < 0) seconds = 0;
    return Math.floor(seconds / 60) + ':' + String(Math.floor(seconds % 60)).padStart(2, '0');
  }
  var seekDragging276 = false;
  var seekLastCommit276 = 0;
  /* Seek on press-down and live while dragging (throttled), final commit on
     release — the clip follows the thumb instead of jumping at let-go. */
  function commitSeek276() {
    var m = liveMediaEntry();
    if (!m || m.family !== 'video' || liveScreenIsRest276()) return;
    var info = readMediaInfo276();
    var dur = info ? Number(info.duration_s) || 0 : 0;
    if (!dur) return;
    seekLastCommit276 = Date.now();
    var cmdNow = readMediaCmd276() || {};
    writeMediaCmd276({
      entry_key: m.key,
      seek_s: (Number(elSeek276.value) / 1000) * dur,
      seek_seq: (Number(cmdNow.seek_seq) || 0) + 1
    });
  }
  elSeek276.addEventListener('pointerdown', function () {
    seekDragging276 = true;
    commitSeek276();
  });
  elSeek276.addEventListener('input', function () {
    var info = readMediaInfo276();
    var dur = info ? Number(info.duration_s) || 0 : 0;
    if (dur) {
      elSeekTime276.textContent = mediaClock276((Number(elSeek276.value) / 1000) * dur) +
        ' / ' + mediaClock276(dur);
    }
    if (Date.now() - seekLastCommit276 > 120) commitSeek276();
  });
  elSeek276.addEventListener('change', function () {
    seekDragging276 = false;
    commitSeek276();
  });

  /* ---------- the D-pad: hold a direction to pan, release stops dead ------ */

  var dpadHeld276 = {};
  var DPAD_VEC276 = {up: {x: 0, y: -1}, down: {x: 0, y: 1}, left: {x: -1, y: 0}, right: {x: 1, y: 0}};
  function postDpadRate276() {
    var x = 0, y = 0;
    Object.keys(dpadHeld276).forEach(function (dir) {
      if (dpadHeld276[dir]) { x += DPAD_VEC276[dir].x; y += DPAD_VEC276[dir].y; }
    });
    x = Math.max(-1, Math.min(1, x));
    y = Math.max(-1, Math.min(1, y));
    if (mediaChannel276) mediaChannel276.postMessage({type: 'pan-rate', x: x, y: y});
  }
  /* Ending one direction's hold: shared by the pointer release and by
     the paint disabling a button under a finger. */
  function releaseDpadDir276(dir, btn) {
    if (typeof dpadHeld276 === 'undefined' || !dpadHeld276 || !dpadHeld276[dir]) return false;
    dpadHeld276[dir] = false;
    if (btn) btn.classList.remove('is-held');
    postDpadRate276();
    return true;
  }
  elDpad276.querySelectorAll('[data-dir]').forEach(function (btn) {
    var dir = btn.dataset.dir;
    btn.addEventListener('pointerdown', function (event) {
      /* Chromium still delivers pointerdown to disabled buttons: a
         direction with nowhere to go must not take a hold (or paint one). */
      if (btn.disabled) return;
      event.preventDefault();
      try { btn.setPointerCapture(event.pointerId); } catch (e) { /* synthetic */ }
      dpadHeld276[dir] = true;
      btn.classList.add('is-held');
      postDpadRate276();
    });
    function release() {
      if (releaseDpadDir276(dir, btn)) focusPanel();
    }
    btn.addEventListener('pointerup', release);
    btn.addEventListener('pointercancel', release);
    btn.addEventListener('lostpointercapture', release);
  });

  /* ---------- the playing-video switch guard (FR-010, D005) --------------- */

  var mediaPromptPending276 = null;
  var mediaGuardOff276 = false;
  function unguardedMedia(fn) {
    mediaGuardOff276 = true;
    try { fn(); } finally { mediaGuardOff276 = false; }
  }
  function infoEntryKey276() {
    var i = readMediaInfo276();
    return i ? i.entry_key : null;
  }
  /* The guard compares screens, not entries: moving within the video
     entry to its trailing rest row is still leaving the playing screen. */
  function screenKey276(service, screen) {
    return service == null ? null : Number(service) + ':' + (Number(screen) || 0);
  }
  function currentScreenKey276() {
    var st = gkpsDisplay.read();
    return screenKey276(st.service, st.screen);
  }
  function showMediaPrompt276(onConfirm) {
    mediaPromptPending276 = onConfirm;
    elMediaPrompt276.hidden = false;
  }
  function hideMediaPrompt276() {
    elMediaPrompt276.hidden = true;
    mediaPromptPending276 = null;
  }
  function guardMove276(targetKey, exec) {
    var info = readMediaInfo276();
    if (mediaGuardOff276 || !info || !info.playing) { exec(); return; }
    if (targetKey && targetKey === currentScreenKey276()) { exec(); return; }
    if (!elMediaPrompt276.hidden) return;
    showMediaPrompt276(function () {
      writeMediaCmd276({intent: 'pause'});
      exec();
    });
  }
  document.getElementById('mediaPromptStay').addEventListener('click', function () {
    hideMediaPrompt276();
    focusPanel();
  });
  function confirmMediaPrompt276() {
    var cb = mediaPromptPending276;
    hideMediaPrompt276();
    if (cb) cb();
    focusPanel();
  }
  document.getElementById('mediaPromptSwitch').addEventListener('click', confirmMediaPrompt276);
  document.getElementById('mediaPromptScrim').addEventListener('click', function () {
    hideMediaPrompt276();
    focusPanel();
  });
  document.addEventListener('keydown', function (event) {
    if (elMediaPrompt276.hidden) return;
    /* While the prompt is up it owns the keyboard, like the keysheet and
       the find band: Escape stays, and everything else — Enter included —
       is swallowed before it reaches the dock, so no stray keypress can
       confirm a switch the operator did not choose. */
    event.preventDefault();
    event.stopPropagation();
    if (event.key === 'Escape') {
      hideMediaPrompt276();
      focusPanel();
    }
  }, true);
  (function wrapDisplayVerbs276() {
    var origShow = gkpsDisplay.show;
    var origScreen = gkpsDisplay.screen;
    var origGoTo = gkpsDisplay.goTo;
    var origBack = gkpsDisplay.back;
    var origRelease = gkpsDisplay.release;
    var origHide = gkpsDisplay.hide;
    var origResume = gkpsDisplay.resume;
    var origStepGoto = gkpsDisplay.stepGoto;
    /* `shown` (spec 275) rides through the guard: an item click that keeps
       the words hidden must still land hidden after a Pause & switch. */
    gkpsDisplay.show = function (service, screen, shown) {
      guardMove276(screenKey276(Number(service), Number(screen) || 0),
                   function () { origShow(service, screen, shown); });
    };
    gkpsDisplay.screen = function (screen, shown) {
      var st = gkpsDisplay.read();
      guardMove276(screenKey276(st.service, Number(screen) || 0),
                   function () { origScreen(screen, shown); });
    };
    gkpsDisplay.goTo = function (g) {
      guardMove276('__goto__', function () { origGoTo(g); });
    };
    gkpsDisplay.back = function () {
      var st = gkpsDisplay.read();
      guardMove276(screenKey276(st.service, st.screen),
                   function () { origBack(); });
    };
    gkpsDisplay.release = function () {
      guardMove276(null, function () { origRelease(); });
    };
    /* The stop (eye) verb and its keyboard twin Space route through hide —
       guard them too; resume keeps the place, so it only prompts when the
       return would land on a different entry than the held video. */
    gkpsDisplay.hide = function () {
      guardMove276(null, function () { origHide(); });
    };
    gkpsDisplay.resume = function () {
      var st = gkpsDisplay.read();
      guardMove276(screenKey276(st.service, st.screen),
                   function () { origResume(); });
    };
    gkpsDisplay.stepGoto = function (position) {
      guardMove276('__goto__', function () { origStepGoto(position); });
    };
    switchBtn.addEventListener('click', function (event) {
      var info = readMediaInfo276();
      if (!info || !info.playing || mediaGuardOff276) return;
      event.stopPropagation();
      guardMove276(null, function () { setView('pick', true); });
    }, true);
  })();

  refreshMarks276().then(function () { paintMediaTransport(); });

  /* A refresh lands where the operator already is (FR-016): the service on air opens
     in the runner — or, when the go to stands alone, the runner holding its block.
     Nothing on air leaves the picker, and a service this picker does not list cannot
     be opened, so the dock stays put rather than guess. */
  (function resumeOnAir() {
    var state = gkpsDisplay.read();
    if (state.goto && state.service == null) { setView('run', false); return; }
    if (state.service == null) return;
    var row = pickRows().filter(function (candidate) {
      return Number(candidate.dataset.service) === Number(state.service);
    })[0];
    if (!row) return;
    openService(Number(row.dataset.service), row.dataset.name, row.dataset.date);
  })();

  focusPanel();
})();
