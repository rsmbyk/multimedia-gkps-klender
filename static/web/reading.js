/*
 * Shell behavior for the public reading pages (spec 004).
 *
 * Ported from the accepted mockup (scratch/revamp-mockup/
 * index-search-indonesian-terms.html): the open / mini / closed state
 * machine, content-based restoration, filters, tooltips, theme, and the
 * search keeping its last result set. Content and sidebars are
 * server-rendered; this file only moves and marks them.
 */
(function () {
  'use strict';

  var root = document.documentElement;
  var HOVER_DELAY = 150;                 /* ms before a rail tooltip appears */
  var SECTION_NAMES = { alkitab: 'Alkitab', kidung: 'Kidung', tatib: 'Tata Ibadah' };
  var mqNarrow = window.matchMedia('(max-width: 720px)');
  var mqSongNarrow = window.matchMedia('(max-width: 1272px)');
  /* The drawer shell's own width (spec 138): the same number the stylesheet
     uses to turn the columns into drawers over the page. */
  var mqOverlay = window.matchMedia('(max-width: 1272px)');

  var panel = document.getElementById('panel');
  var panelCollapse = document.getElementById('panelCollapse');
  var panelExpand = document.getElementById('panelExpand');
  var panelBody = document.getElementById('panelBody');
  var panelEmpty = document.getElementById('panelEmpty');
  var indUp = document.getElementById('indUp');
  var indDown = document.getElementById('indDown');
  var filter = document.getElementById('bookFilter');
  var rail = document.querySelector('.rail');
  var railMediaLibrary = document.getElementById('railMediaLibrary');
  var railSearch = document.getElementById('railSearch');
  var alkBtn = rail.querySelector('[data-panel="alkitab"]');
  var kidBtn = rail.querySelector('[data-panel="kidung"]');
  var tatBtn = rail.querySelector('[data-panel="tatib"]');
  var chaptersEl = document.getElementById('chapters');
  var chList = document.getElementById('chList');
  var chBody = document.getElementById('chBody');
  var chCollapse = document.getElementById('chCollapse');
  var drawerControl = document.getElementById('drawerControl');
  var drawerBackdrop = document.getElementById('drawerBackdrop');
  var chUp = document.getElementById('chUp');
  var chDown = document.getElementById('chDown');
  var songFilterEl = document.getElementById('songFilter');
  var songSortBtn = document.getElementById('songSort');
  var songEmpty = document.getElementById('chEmpty');
  var searchForm = document.getElementById('globalSearch');
  var searchQuery = document.getElementById('searchQuery');
  var readEl = document.getElementById('read');
  var readBody = document.getElementById('readBody');
  var langTb = document.getElementById('langTb');
  var langSim = document.getElementById('langSim');
  var stage = document.querySelector('.stage');
  var panelTitleEl = document.getElementById('panelTitle');
  var panelFilterLabel = document.querySelector('label[for="bookFilter"]');
  var chTitleEl = document.getElementById('chTitle');
  var chFilterLabel = document.querySelector('label[for="songFilter"]');
  var chSearchEl = document.querySelector('.ch__search');

  var activeSection = root.dataset.section || 'alkitab';
  var songSort = 'm';                    /* 'm' = last modified, 'title' = alphabetical */
  var idleCollapseTimer = null;
  var deferralHeld = false;
  var IDLE_COLLAPSE_DELAY = 900000;
  var navBeforeCh = null;
  var pendingAnchor = null;
  var railCloseTimer = null;
  var railCloseListener = null;
  var selectionTransitionRestores = new WeakMap();

  /* What the current DOM marks as this page's own content; refreshed after
     every in-page navigation. */
  function readPageState() {
    var tile = panelBody.querySelector('.book[aria-current="true"]');
    var row = chList.querySelector('.songrow[aria-current="true"]');
    var chapterTile = chList.querySelector('.ch-num[aria-current="true"]');
    return {
      tileName: tile ? tile.dataset.name : null,
      songId: row ? row.dataset.i : null,
      chapter: chapterTile ? chapterTile.dataset.n : null
    };
  }
  var pageState = readPageState();

  /* Identity of what the reading stage shows. Unlike pageState it survives a
     section switch (which clears the lists), so restoration can rebuild. */
  var KIND_SECTION = { bible: 'alkitab', song: 'kidung', tatib: 'tatib' };
  var stageInfo = (function () {
    var s = readPageState();
    return {
      tile: s.tileName, chapter: s.chapter, song: s.songId,
      url: window.location.pathname + window.location.search
    };
  })();
  function readKind() {
    return readEl && readEl.dataset.kind ? readEl.dataset.kind : '';
  }
  function stageSection() {
    return KIND_SECTION[readKind()] || null;
  }

  function cancelIdleCollapse() {
    if (idleCollapseTimer !== null) window.clearTimeout(idleCollapseTimer);
    idleCollapseTimer = null;
  }
  function idleCollapseIsDeferred() {
    return panel.contains(document.activeElement)
      || !!document.querySelector('.ui.modal.visible, dialog[open], .is-dragging');
  }
  function scheduleIdleCollapse(delay, resumeAfterDeferred) {
    cancelIdleCollapse();
    if (mqNarrow.matches || root.dataset.nav !== 'open'
        || activeSection !== stageSection()) return;
    idleCollapseTimer = window.setTimeout(function () {
      idleCollapseTimer = null;
      if (mqNarrow.matches || root.dataset.nav !== 'open'
          || activeSection !== stageSection()) return;
      if (document.visibilityState === 'hidden') return;
      if (idleCollapseIsDeferred()) {
        /* A modal or an active drag can outlive the idle interval. Check again
           until it ends, then give the operator a full quiet interval. The
           state watcher below does the same thing without waiting a second. */
        deferralHeld = true;
        if (!panel.contains(document.activeElement)) scheduleIdleCollapse(1000, true);
        return;
      }
      if (resumeAfterDeferred) { scheduleIdleCollapse(); return; }
      if (activeSection === 'alkitab') miniPanel();
      else closePanel();
    }, delay == null ? IDLE_COLLAPSE_DELAY : delay);
  }
  function noteSidebarActivity() {
    scheduleIdleCollapse();
  }
  /* One closed list, two surfaces. Capture is not decoration: `scroll` is
     dispatched at the scroller (#panelBody) and never bubbles to #panel, so a
     bubble listener misses the scrollbar drag spec 072 meant to count. Capture
     also covers any scroller a future list adds under the same surface. */
  var ACTIVITY_EVENTS = ['pointerdown', 'pointermove', 'keydown', 'focusin', 'wheel', 'scroll'];
  ACTIVITY_EVENTS.forEach(function (eventName) {
    rail.addEventListener(eventName, noteSidebarActivity, { capture: true, passive: true });
    panel.addEventListener(eventName, noteSidebarActivity, { capture: true, passive: true });
  });
  panel.addEventListener('focusout', function (event) {
    if (!panel.contains(event.relatedTarget)) {
      deferralHeld = false;              /* focus leaving is a deferral ending */
      noteSidebarActivity();
    }
  });
  /* The end of a deferral is state, not a seventh activity event: the grip's
     .is-dragging class, a dialog's [open], a modal's .visible. Watching those
     attributes in the body's subtree restarts the interval the moment the last
     one clears, rather than up to a second later on the expiry poll. The poll
     stays as the backstop for browsers with no MutationObserver. */
  function onDeferralChanged() {
    if (idleCollapseIsDeferred()) {
      deferralHeld = true;
      return;
    }
    if (!deferralHeld) return;
    deferralHeld = false;
    scheduleIdleCollapse();
  }
  if (window.MutationObserver) {
    new window.MutationObserver(onDeferralChanged).observe(document.body, {
      attributes: true, subtree: true, attributeFilter: ['class', 'open']
    });
  }
  document.addEventListener('visibilitychange', function () {
    if (document.visibilityState === 'hidden') cancelIdleCollapse();
    else scheduleIdleCollapse();
  });
  function onIdleCollapseViewportChange() {
    if (mqNarrow.matches) cancelIdleCollapse();
    else scheduleIdleCollapse();
  }
  if (mqNarrow.addEventListener) mqNarrow.addEventListener('change', onIdleCollapseViewportChange);
  else mqNarrow.addListener(onIdleCollapseViewportChange);

  /* After a stage swap the element references below point at detached nodes;
     re-grab them from the fresh markup. */
  function refreshStageRefs() {
    readEl = document.getElementById('read');
    readBody = document.getElementById('readBody');
    langTb = document.getElementById('langTb');
    langSim = document.getElementById('langSim');
    searchForm = document.getElementById('globalSearch');
    searchQuery = document.getElementById('searchQuery');
    editionBlocks = [];
    if (readBody) {
      readBody.querySelectorAll('.read__ed').forEach(function (el) {
        editionBlocks.push({ ed: el.dataset.ed, el: el });
      });
    }
  }

  /* Keep stable reading nodes mounted while applying a server or saved-copy
     response. Stable keys let rows move without losing identity; unkeyed nodes
     are matched in place by position and element type. */
  function nodeIdentity(node) {
    if (!node || node.nodeType !== 1) return null;
    /* A Bible edition block's label is its book translation's name, which the
       TB and SIM versions share for books like Rut; identify the block by its
       edition, not the label. */
    var attrs = ['id', 'data-entry-pk', 'data-old-item-pk', 'data-anchor',
      'data-entry-after', 'data-i', 'data-ed', 'data-name', 'data-bucket',
      'data-testament', 'data-move-grip'];
    for (var i = 0; i < attrs.length; i++) {
      var value = node.getAttribute(attrs[i]);
      if (value !== null) return node.tagName + ':' + attrs[i] + ':' + value;
    }
    if (node.tagName === 'LI') {
      var row = node.querySelector('a[data-i], a.book[data-name], a.songrow, a.ch-num');
      if (row) return 'LI:row:' + (nodeIdentity(row) || row.getAttribute('href') || '');
      var grip = node.querySelector('[data-move-grip]');
      if (grip) return 'LI:grip:' + grip.getAttribute('data-move-grip');
    }
    if (node.matches('a[href]')) return 'A:href:' + node.getAttribute('href');
    return null;
  }

  function compatibleNodes(live, fresh) {
    if (!live || !fresh || live.nodeType !== fresh.nodeType) return false;
    if (live.nodeType !== 1) return true;
    if (live.tagName !== fresh.tagName) return false;
    var liveKey = nodeIdentity(live);
    var freshKey = nodeIdentity(fresh);
    if (liveKey !== freshKey) return false;
    if (live.id === 'read' && live.dataset.kind !== fresh.dataset.kind) return false;
    return true;
  }

  function reconcileNode(live, fresh) {
    if (!compatibleNodes(live, fresh)) {
      var replacement = document.importNode(fresh, true);
      if (live && live.parentNode) live.parentNode.replaceChild(replacement, live);
      return replacement;
    }
    if (live.nodeType !== 1) {
      if (live.nodeValue !== fresh.nodeValue) live.nodeValue = fresh.nodeValue;
      return live;
    }
    if (live.isEqualNode(fresh)) return live;
    var selectionChanged = live.matches('.book, .songrow, .ch-num')
      && live.getAttribute('aria-current') !== fresh.getAttribute('aria-current');

    Array.prototype.slice.call(live.attributes).forEach(function (attribute) {
      if (!fresh.hasAttribute(attribute.name)) live.removeAttribute(attribute.name);
    });
    Array.prototype.forEach.call(fresh.attributes, function (attribute) {
      if (live.getAttribute(attribute.name) !== attribute.value) {
        live.setAttribute(attribute.name, attribute.value);
      }
    });
    if (selectionChanged) {
      var transitionState = selectionTransitionRestores.get(live);
      if (transitionState) window.clearTimeout(transitionState.timer);
      else transitionState = {
        value: live.style.getPropertyValue('transition'),
        priority: live.style.getPropertyPriority('transition')
      };
      live.style.setProperty('transition', 'none', 'important');
      transitionState.timer = window.setTimeout(function () {
        if (transitionState.value) {
          live.style.setProperty('transition', transitionState.value, transitionState.priority);
        } else {
          live.style.removeProperty('transition');
        }
        selectionTransitionRestores.delete(live);
      }, 250);
      selectionTransitionRestores.set(live, transitionState);
    }
    reconcileChildren(live, fresh);
    return live;
  }

  function reconcileChildren(liveParent, freshParent) {
    var desired = Array.prototype.slice.call(freshParent.childNodes);
    var cursor = liveParent.firstChild;
    desired.forEach(function (freshChild) {
      var key = nodeIdentity(freshChild);
      var candidate = null;
      if (key) {
        candidate = Array.prototype.find.call(liveParent.childNodes, function (child) {
          return nodeIdentity(child) === key && compatibleNodes(child, freshChild);
        });
      } else if (freshChild.nodeType === 1) {
        var search = cursor;
        while (search) {
          if (!nodeIdentity(search) && compatibleNodes(search, freshChild)) {
            candidate = search;
            break;
          }
          search = search.nextSibling;
        }
      } else if (compatibleNodes(cursor, freshChild) && !nodeIdentity(cursor)) {
        candidate = cursor;
      }
      if (!candidate) {
        candidate = document.importNode(freshChild, true);
        liveParent.insertBefore(candidate, cursor);
      } else {
        if (candidate !== cursor) liveParent.insertBefore(candidate, cursor);
        reconcileNode(candidate, freshChild);
      }
      cursor = candidate.nextSibling;
    });
    while (cursor) {
      var next = cursor.nextSibling;
      liveParent.removeChild(cursor);
      cursor = next;
    }
  }

  /* ---------- spec 290: in-place change cues for a quiet refresh ---------- */
  /* Spec 311: client-only state and order bookkeeping are not row content. The
     live DOM carries focus/tab stops, navigation markers, earlier cue classes,
     inline motion styles and filter state that the fresh server markup lacks;
     the server also renumbers a song row's order index and a contents row's
     position. Strip those before comparing, so only a row's own displayed
     content marks it as changed. */
  var QUIET_IGNORED_ATTRS = ['tabindex', 'style', 'data-nav-group', 'data-list-nav',
    'aria-describedby', 'data-tip-open', 'aria-current'];
  var QUIET_IGNORED_CLASSES = ['row-flash', 'tatib__flash', 'target-flash',
    'freshness-row-enter', 'row-exit', 'focus-restore-quiet', 'is-modal-origin',
    'is-hidden', 'is-dragging', 'is-grabbing'];
  function quietRowSignature(rowEl, el) {
    var clone = rowEl.cloneNode(true);
    var contents = !!(el && el.hasAttribute && el.hasAttribute('data-txt'));
    var nodes = [clone].concat(Array.prototype.slice.call(clone.querySelectorAll('*')));
    nodes.forEach(function (node) {
      QUIET_IGNORED_ATTRS.forEach(function (name) { node.removeAttribute(name); });
      if (node.hasAttribute('data-o')) node.removeAttribute('data-o');
      if (contents && node.hasAttribute('data-num')) node.removeAttribute('data-num');
      if (node.classList && node.classList.length) {
        QUIET_IGNORED_CLASSES.forEach(function (name) { node.classList.remove(name); });
        if (!node.classList.length) node.removeAttribute('class');
      }
    });
    /* A contents row's number is its position in the service order; an add, delete
       or reorder renumbers it without changing the row's own content. A song row's
       number is content, so it stays in the signature. */
    if (contents) {
      var cell = clone.querySelector('.songrow__c');
      if (cell) cell.textContent = '';
    }
    return clone.outerHTML;
  }
  function quietRecords(roots) {
    var records = [];
    roots.forEach(function (spec) {
      if (!spec.root) return;
      Array.prototype.forEach.call(spec.root.querySelectorAll(spec.selector), function (el) {
        var key = nodeIdentity(el);
        if (!key) return;
        var rowEl = el.closest('li') || el;
        var rect = rowEl.getBoundingClientRect();
        records.push({
          key: key, el: el, rowEl: rowEl, sig: quietRowSignature(rowEl, el),
          top: rect.height
            ? rect.top + (spec.scroller ? spec.scroller.scrollTop : window.scrollY)
            : null
        });
      });
    });
    return records;
  }
  function snapshotQuietRows() {
    return {
      sidebar: quietRecords([
        {root: panelBody, selector: '.book, .songrow', scroller: panelBody},
        {root: chList, selector: '.book, .songrow', scroller: chBody}
      ]),
      entries: quietRecords([
        {root: document.getElementById('readBody') || readBody,
         selector: '[data-entry-pk], [data-old-item-pk]', scroller: null}
      ])
    };
  }
  function flipQuietRow(el, delta) {
    var prevTransition = el.style.getPropertyValue('transition');
    var prevTransitionPriority = el.style.getPropertyPriority('transition');
    var prevTransform = el.style.getPropertyValue('transform');
    el.style.setProperty('transition', 'none', 'important');
    el.style.setProperty('transform', 'translateY(' + delta + 'px)');
    void el.offsetHeight;
    window.requestAnimationFrame(function () {
      if (!document.contains(el)) return;
      el.style.setProperty('transition', 'transform 200ms var(--ease-timing)', 'important');
      el.style.setProperty('transform', 'none');
      window.setTimeout(function () {
        el.style.removeProperty('transform');
        el.style.removeProperty('transition');
        if (prevTransition) {
          el.style.setProperty('transition', prevTransition, prevTransitionPriority);
        }
        if (prevTransform) el.style.setProperty('transform', prevTransform);
      }, 230);
    });
  }
  function diffQuietGroup(before, now, flashClass, reduce) {
    var byKey = {};
    before.forEach(function (record) {
      (byKey[record.key] = byKey[record.key] || []).push(record);
    });
    now.forEach(function (record) {
      var queue = byKey[record.key];
      var old = queue && queue.length ? queue.shift() : null;
      if (!old) {
        if (!reduce) record.rowEl.classList.add('freshness-row-enter');
        /* Spec 311: an added row also flashes with its surface cue; under
           reduced motion the enter is skipped and the flash colour remains. */
        record.el.classList.add(flashClass);
        return;
      }
      if (old.sig !== record.sig) record.el.classList.add(flashClass);
      if (!reduce && old.top !== null && record.top !== null) {
        var delta = old.top - record.top;
        if (Math.abs(delta) > 1) flipQuietRow(record.rowEl, delta);
      }
    });
  }
  function applyQuietChanges(snap) {
    var reduce = prefersReduce();
    var current = snapshotQuietRows();
    diffQuietGroup(snap.sidebar, current.sidebar, 'row-flash', reduce);
    diffQuietGroup(snap.entries, current.entries, 'tatib__flash', reduce);
  }

  function setTextIfChanged(element, value) {
    value = value || '';
    if (element && element.textContent !== value) element.textContent = value;
  }

  function panelOwner() {
    return activeSection === 'kidung' ? kidBtn
         : activeSection === 'tatib' ? tatBtn : alkBtn;
  }

  function cancelPendingRailClose() {
    if (railCloseTimer !== null) window.clearTimeout(railCloseTimer);
    railCloseTimer = null;
    if (railCloseListener) chaptersEl.removeEventListener('transitionend', railCloseListener);
    railCloseListener = null;
  }

  function transitionDurationMs() {
    var ease = getComputedStyle(root).getPropertyValue('--ease').trim();
    var amount = parseFloat(ease);
    if (isNaN(amount)) return 200;
    return ease.indexOf('ms') !== -1 ? amount : amount * 1000;
  }

  /* ---------- tooltips: rail buttons get a delayed tip, instantly on focus ---------- */
  var tipTimer = null;
  var tipTarget = null;
  function showTip(btn) {
    hideTip();
    tipTarget = btn;
    btn.setAttribute('data-tip-open', 'true');
    btn.setAttribute('aria-describedby', 'tip-' + (btn.dataset.tip || '').replace(/\s+/g, '-'));
  }
  function hideTip() {
    if (tipTarget) {
      tipTarget.removeAttribute('data-tip-open');
      tipTarget.removeAttribute('aria-describedby');
    }
    tipTarget = null;
    if (tipTimer) { window.clearTimeout(tipTimer); tipTimer = null; }
  }
  function bindTip(el) {
    el.addEventListener('pointerenter', function (event) {
      if (event.pointerType === 'touch') return;      /* no hover tooltips on touch */
      window.clearTimeout(tipTimer);
      tipTimer = window.setTimeout(function () { showTip(el); }, HOVER_DELAY);
    });
    el.addEventListener('pointerleave', hideTip);
    el.addEventListener('focus', function () {
      /* Closing a panel puts focus back on its rail tile, and a pointer-driven focus
         must not raise the label: only a keyboard focus should (review report). */
      if (!el.matches(':focus-visible')) return;
      showTip(el);
    });
    el.addEventListener('blur', hideTip);
  }
  /* A rail click leaves focus on the tile, and a focused tile keeps its label up --
     which reads as a stuck tooltip once the sidebar it opened has closed. */
  rail.addEventListener('click', function (event) {
    hideTip();
    window.setTimeout(hideTip, 260);         /* after any re-focus the state change does */
    var mainMenu = event.target.closest('.rail__btn[data-panel]');
    if (mainMenu && railMediaLibrary) railMediaLibrary.removeAttribute('aria-current');
  });
  rail.querySelectorAll('.rail__btn[data-tip]').forEach(function (btn) {
    bindTip(btn);
    btn.addEventListener('keydown', function (event) {
      if (event.key === 'Escape' && btn.getAttribute('data-tip-open') === 'true') {
        event.stopPropagation();
        hideTip();
      }
    });
  });

  /* floating tooltip for mini book tiles; lives outside the clip-wiped panel */
  var ftip = document.createElement('div');
  ftip.className = 'ftip';
  ftip.id = 'ftip';
  ftip.setAttribute('role', 'tooltip');
  document.body.appendChild(ftip);
  var ftimer = null;
  function showTileTip(tile) {
    if (root.dataset.nav !== 'mini') return;
    ftip.textContent = tile.dataset.tip;
    var r = tile.getBoundingClientRect();
    var pr = panel.getBoundingClientRect();
    ftip.style.left = (pr.right + 10) + 'px';
    ftip.style.top = (r.top + r.height / 2) + 'px';
    ftip.classList.add('show');
    tile.setAttribute('aria-describedby', 'ftip');
  }
  function hideTileTip() {
    ftip.classList.remove('show');
    if (ftimer) { window.clearTimeout(ftimer); ftimer = null; }
    var held = document.querySelector('[aria-describedby="ftip"]');
    if (held) held.removeAttribute('aria-describedby');
  }
  function bindFloatTip(el) {
    if (boundFloatTips.has(el)) return;
    boundFloatTips.add(el);
    el.addEventListener('pointerenter', function (event) {
      if (root.dataset.nav !== 'mini' || event.pointerType === 'touch') return;
      window.clearTimeout(ftimer);
      ftimer = window.setTimeout(function () { showTileTip(el); }, HOVER_DELAY);
    });
    el.addEventListener('pointerleave', hideTileTip);
    el.addEventListener('focus', function () {
      if (root.dataset.nav === 'mini' && el.matches(':focus-visible')) showTileTip(el);
    });
    el.addEventListener('blur', hideTileTip);
  }
  var boundFloatTips = new WeakSet();
  /* Every tooltip is about a state that a transition is about to change: a focused
     tile keeps its own label up, and a tile's floating label can be showing under the
     pointer as the panel closes, where no pointerleave ever arrives. Clear them all at
     each transition rather than guessing which one is up. */
  function hideTips() { hideTip(); hideTileTip(); }
  function bindPanelTips() {
    panelBody.querySelectorAll('.book').forEach(bindFloatTip);
  }
  bindPanelTips();
  bindFloatTip(panelExpand);

  /* Theme is owned by static/web/theme.js (spec 267). */

  /* ---------- reading edition (TB / SIM) ---------- */
  var editionBlocks = [];
  if (readBody) {
    readBody.querySelectorAll('.read__ed').forEach(function (el) {
      editionBlocks.push({ ed: el.dataset.ed, el: el });
    });
  }
  function currentEdition() {
    return readEl && readEl.getAttribute('lang') === 'sim' ? 'sim' : 'tb';
  }
  var rememberedEdition = root.dataset.bibleEdition;
  var requestedEdition = new URLSearchParams(location.search).get('ed') === 'sim' ? 'sim' : null;
  var selectedEdition = rememberedEdition === 'sim' || rememberedEdition === 'tb'
    ? rememberedEdition : requestedEdition || currentEdition();
  /* The document root survives every in-page menu and stage swap, but a full
     load gets a fresh root. Keep the tab-local choice there so shell hooks can
     reinitialize without mistaking a non-Bible page's language for the choice. */
  root.dataset.bibleEdition = selectedEdition;
  function syncRailTranslationLabels() {
    var names = selectedEdition === 'sim'
      ? { alkitab: 'Bibel', kidung: 'Doding', tatib: 'Agenda' }
      : { alkitab: 'Alkitab', kidung: 'Kidung', tatib: 'Tata Ibadah' };
    Object.keys(names).forEach(function (section) {
      var button = rail.querySelector('[data-panel="' + section + '"]');
      if (!button) return;
      var label = names[section];
      if (button.dataset.tip !== label) button.dataset.tip = label;
      if (button.getAttribute('aria-label') !== label) button.setAttribute('aria-label', label);
      if (button.getAttribute('data-tip-open') === 'true') {
        button.setAttribute('aria-describedby', 'tip-' + label.replace(/\s+/g, '-'));
      }
    });
  }
  function syncBibleSidebar() {
    if (activeSection !== 'alkitab') return;
    var simPrimary = selectedEdition === 'sim';
    panelBody.querySelectorAll('.group__head[data-label-tb]').forEach(function (heading) {
      var label = heading.dataset[simPrimary ? 'labelSim' : 'labelTb'];
      if (label && heading.textContent !== label) heading.textContent = label;
    });
    panelBody.querySelectorAll('.book').forEach(function (row) {
      var tb = row.dataset.name || '';
      var sim = row.dataset.sim || '';
      var hasTb = row.dataset.hasTb ? row.dataset.hasTb === 'true' : !!tb;
      var hasSim = row.dataset.hasSim ? row.dataset.hasSim === 'true' : !!sim;
      var primary = simPrimary && hasSim ? sim : tb;
      var secondary = hasTb && hasSim ? (simPrimary ? tb : sim) : '';
      var code = simPrimary ? row.dataset.simCode || row.dataset.tbCode
        : row.dataset.tbCode || '';
      var name = row.querySelector('.book__n');
      var other = row.querySelector('.book__s');
      var abbreviation = row.querySelector('.book__a');
      if (name && name.textContent !== primary) name.textContent = primary;
      if (abbreviation && code && abbreviation.textContent !== code) {
        abbreviation.textContent = code;
      }
      if (other) {
        if (secondary) {
          if (other.textContent !== secondary) other.textContent = secondary;
        } else other.remove();
      } else if (secondary && name) {
        other = document.createElement('span');
        other.className = 'book__s';
        other.textContent = secondary;
        row.appendChild(other);
      }
      var description = primary + (secondary ? ' (' + secondary + ')' : '');
      var tip = primary + (secondary ? ' — ' + secondary : '');
      if (row.getAttribute('aria-label') !== description) row.setAttribute('aria-label', description);
      if (row.dataset.tip !== tip) row.dataset.tip = tip;
      if (row.getAttribute('aria-describedby') === 'ftip') ftip.textContent = tip;
    });
  }
  function editionBlock(ed) {
    var found = null;
    editionBlocks.forEach(function (block) { if (block.ed === ed) found = block; });
    return found;
  }
  function syncVisibleBibleTitle() {
    if (!readEl || readEl.dataset.kind !== 'bible') return;
    var visibleBlock = null;
    editionBlocks.forEach(function (block) {
      if (!block.el.hidden) visibleBlock = block;
    });
    if (!visibleBlock) return;
    var name = visibleBlock.el.dataset.name || '';
    var readName = document.getElementById('readName');
    if (name && readName && readName.textContent !== name) readName.textContent = name;
    if (!name) return;
    var number = document.getElementById('readNo');
    document.title = name + (number && number.textContent ? ' ' + number.textContent : '')
      + ' — Multimedia GKPS Klender';
  }
  function decorateChapters() {
    if (activeSection !== 'alkitab') return;
    var ed = selectedEdition;
    chList.querySelectorAll('.ch-num').forEach(function (a) {
      var ok = ed === 'sim' ? a.dataset.sim === 'true' : a.dataset.tb === 'true';
      a.classList.toggle('no-data', !ok);
      if (ok) a.removeAttribute('aria-disabled');
      else a.setAttribute('aria-disabled', 'true');
    });
  }
  function setEdition(ed, remember) {
    if (!editionBlocks.length) return;
    editionBlocks.forEach(function (block) { block.el.hidden = block.ed !== ed; });
    if (readEl) readEl.setAttribute('lang', ed === 'tb' ? 'id' : 'sim');
    if (langTb) langTb.setAttribute('aria-pressed', String(ed !== 'sim'));
    if (langSim) langSim.setAttribute('aria-pressed', String(ed === 'sim'));
    if (langTb) langTb.parentElement.dataset.edition = ed;
    if (remember) {
      selectedEdition = ed;
      root.dataset.bibleEdition = ed;
    }
    decorateChapters();
    syncBibleSidebar();
    syncRailTranslationLabels();
    syncVisibleBibleTitle();
    syncTopbarIdentity();
  }
  function bindLangLinks() {
    if (!stage.dataset.langLinksBound) {
      stage.dataset.langLinksBound = 'true';
      stage.addEventListener('click', function (event) {
        var link = event.target.closest('#langTb, #langSim');
        if (!link || !stage.contains(link)) return;
        var want = link.id === 'langSim' ? 'sim' : 'tb';
        /* no text in the other edition: keep the last good view */
        if (!editionBlock(want) || want === currentEdition()) { event.preventDefault(); return; }
        event.preventDefault();
        setEdition(want, true);
      });
    }
    if (langTb) langTb.parentElement.classList.add('is-enhanced');
  }
  function restoreSelectedEdition() {
    if (selectedEdition !== currentEdition() && editionBlock(selectedEdition)) {
      setEdition(selectedEdition, false);
    }
  }
  restoreSelectedEdition();
  syncBibleSidebar();
  bindLangLinks();

  /* ---------- shared helpers ---------- */
  function prefersReduce() {
    return window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  }

  /* ---------- one target cue (spec 320) ----------
     Every picked destination gets the same soft 1.8 s flash: the contents stage
     entry, a Bible verse range, a song's named verses. One cue runs at a time;
     a new pick releases the old one at once and starts the full cue. */
  var activeTargetCue = null;
  function releaseTargetCue() {
    if (!activeTargetCue) return;
    var cue = activeTargetCue;
    activeTargetCue = null;
    window.clearTimeout(cue.timer);
    cue.els.forEach(function (el) {
      el.removeEventListener('animationend', cue.onEnd);
      el.removeEventListener('animationcancel', cue.onEnd);
      el.classList.remove('target-flash');
    });
  }
  function startTargetCue(els) {
    var targets = [].filter.call(els || [], function (el) { return !!el; });
    releaseTargetCue();
    if (!targets.length || prefersReduce()) return;
    var cue = { els: targets, timer: 0, onEnd: null };
    cue.onEnd = function (event) {
      if (cue.els.indexOf(event.target) === -1) return;
      if (event.animationName !== 'targetFlash') return;
      releaseTargetCue();
    };
    activeTargetCue = cue;
    targets.forEach(function (el) {
      el.classList.remove('target-flash');
      void el.offsetWidth;                 /* replay from the start */
      el.classList.add('target-flash');
      el.addEventListener('animationend', cue.onEnd);
      el.addEventListener('animationcancel', cue.onEnd);
    });
    /* A hidden tab or a throttled timer can delay the animation event; the
       fallback releases the cue so a stale class never blocks a later one. */
    cue.timer = window.setTimeout(function () {
      if (activeTargetCue === cue) releaseTargetCue();
    }, 2000);
  }

  /* An arrival cue needs a new target identity (spec 320 D008): a freshness poll
     or an unrelated save re-renders the same stage on the same URL and must not
     replay the cue. Back or Forward to that URL is a new arrival. */
  var lastTargetArrivalKey = null;
  function targetArrivalKey(anchor) {
    if (anchor) return 'ti:' + anchor;
    return window.location.pathname + window.location.search + window.location.hash;
  }
  function isNewTargetArrival(key) {
    if (key === lastTargetArrivalKey) return false;
    lastTargetArrivalKey = key;
    return true;
  }
  window.addEventListener('popstate', function () { lastTargetArrivalKey = null; });
  /* The reveal: centre a row in its scrollport. It belongs to the two
     "here you are" moments only -- opening a search result, or opening a
     sidebar on the page being read -- and it travels, so the rows just before
     the target are seen moving past. A plain item click uses ensureVisible()
     instead: no motion unless the row is clipped. */
  var revealPending = 0;
  function beginReveal() {                /* tests wait for data-scroll-anim to clear */
    revealPending += 1;
    root.dataset.scrollAnim = 'on';
  }
  function endReveal() {
    revealPending = Math.max(0, revealPending - 1);
    if (!revealPending) root.removeAttribute('data-scroll-anim');
  }
  function centerOf(row, body) {
    var r = row.getBoundingClientRect();
    var b = body.getBoundingClientRect();
    var max = Math.max(0, body.scrollHeight - body.clientHeight);
    return Math.max(0, Math.min(max,
      body.scrollTop + (r.top + r.height / 2) - (b.top + b.height / 2)));
  }
  function animateScroll(body, to, done) {
    var from = body.scrollTop;
    var ms = prefersReduce() ? 0 : Math.max(120, Math.min(180, transitionDurationMs() * 0.9));
    if (!ms || Math.abs(to - from) < 1) {
      body.scrollTop = to;
      if (done) done();
      return to;
    }
    var start = null;
    window.requestAnimationFrame(function step(now) {
      if (start === null) start = now;
      var t = Math.min(1, (now - start) / ms);
      var eased = 1 - Math.pow(1 - t, 3);  /* easeOutCubic */
      body.scrollTop = from + (to - from) * eased;
      if (t < 1) window.requestAnimationFrame(step);
      else { body.scrollTop = to; if (done) done(); }
    });
    return to;
  }
  function revealRow(row, body, opts) {
    if (!row || !body) return;
    if (prefersReduce()) {
      body.scrollTop = centerOf(row, body);
      return;
    }
    beginReveal();
    /* A collapsing or expanding pane has no usable geometry yet: measuring it now
       would aim the travel at a stale offset and then visibly correct it. When
       that is the case, wait for the layout and make one travel of it; when the
       pane is already laid out, travel at once. Either way the second pass
       re-centres after the push transition has reflowed the list -- unless the
       reader has moved on in the meantime. */
    var laidOut = body.getBoundingClientRect().height > 120;
    var landed = null;
    function settle() {
      window.setTimeout(function () {
        if (document.contains(row) && (landed === null || Math.abs(body.scrollTop - landed) <= 2)) {
          var corrected = centerOf(row, body);
          /* A pixel or two of reflow is not worth a second visible travel. */
          if (Math.abs(corrected - body.scrollTop) < 48) {
            body.scrollTop = corrected;
            endReveal();
          } else {
            animateScroll(body, corrected, endReveal);
          }
        } else endReveal();
      }, transitionDurationMs() + 40);
    }
    if (laidOut) landed = animateScroll(body, centerOf(row, body), settle);
    else settle();
  }
  /* Minimal nudge: move a list only as far as needed to show the row fully.
     Clicking an already visible item must never move the list. */
  function ensureVisible(row, body, inset) {
    if (!row) return;
    var r = row.getBoundingClientRect();
    var b = body.getBoundingClientRect();
    inset = inset || 0;
    if (r.top < b.top + inset) body.scrollTop -= (b.top + inset - r.top);
    else if (r.bottom > b.bottom - inset) body.scrollTop += (r.bottom - b.bottom + inset);
  }
  function markBookTile(name) {
    var key = name == null ? null : String(name);
    panelBody.querySelectorAll('.book').forEach(function (book) {
      if (key !== null && String(book.dataset.name) === key) book.setAttribute('aria-current', 'true');
      else book.removeAttribute('aria-current');
    });
  }
  function markRailTile() {
    if (activeSection === 'alkitab') {
      chList.querySelectorAll('.ch-num').forEach(function (x) {
        var on = !!pageState.chapter && x.dataset.n === pageState.chapter;
        if (on) x.setAttribute('aria-current', 'true');
        else x.removeAttribute('aria-current');
      });
      return;
    }
    if (activeSection === 'kidung') {
      chList.querySelectorAll('.songrow').forEach(function (x) {
        var on = !!pageState.songId && x.dataset.i === String(pageState.songId);
        if (on) x.setAttribute('aria-current', 'true');
        else x.removeAttribute('aria-current');
      });
      return;
    }
    /* Tata Ibadah contents rows are quicklinks, never a current destination. */
    chList.querySelectorAll('.songrow[aria-current]').forEach(function (row) {
      row.removeAttribute('aria-current');
    });
  }

  /* The Tata Ibadah item the stage was opened at: its contents row is a
     quicklink that is never selected, so it is flashed instead. */
  function stageAnchor() {
    var target = readBody ? readBody.querySelector('[data-search-target="true"]') : null;
    var section = target ? target.closest('[id^="ti-"]') : null;
    return section ? section.id.slice(3) : null;
  }
  function anchorFromUrl(url) {
    var hash = String(url || '').indexOf('#');
    return hash === -1 ? null : url.slice(hash + 1).replace(/^ti-/, '');
  }
  /* "here you are": centre the rows that identify what is on stage -- the panel
     tile (book / songbook / service) and the list row (chapter / song / contents
     item). Only ever called for the two reveal moments: a search result opened,
     or a sidebar opened on the page being read. */
  function revealCurrent(anchor) {
    revealRow(panelBody.querySelector('.book[aria-current="true"]'), panelBody);
    if (activeSection === 'alkitab') {
      revealRow(chList.querySelector('.ch-num[aria-current="true"]'), chBody);
    } else if (activeSection === 'kidung') {
      revealRow(chList.querySelector('.songrow[aria-current="true"]'), chBody);
    } else if (activeSection === 'tatib' && anchor) {
      var row = null;
      chList.querySelectorAll('.songrow').forEach(function (x) {
        if (x.dataset.i === anchor) row = x;
      });
      revealRow(row, chBody);
    }
  }

  /* ---------- chapters rail ---------- */
  function updateChInds() {
    if (root.dataset.ch !== 'open') {
      chUp.classList.remove('show');
      chDown.classList.remove('show');
      return;
    }
    var top = chBody.scrollTop;
    var rest = chBody.scrollHeight - top - chBody.clientHeight;
    chUp.classList.toggle('show', top > 2);
    chDown.classList.toggle('show', rest > 2);
  }
  chBody.addEventListener('scroll', updateChInds, { passive: true });
  window.addEventListener('resize', updateChInds);
  chUp.addEventListener('click', function () {
    chBody.scrollBy({ top: -chBody.clientHeight * 0.6, behavior: 'smooth' });
  });
  chDown.addEventListener('click', function () {
    chBody.scrollBy({ top: chBody.clientHeight * 0.6, behavior: 'smooth' });
  });

  function openChaptersInPlace(name) {
    hideTips();
    cancelPendingRailClose();
    /* The second level covers its parent rather than replacing it (spec 138):
       the parent stays open underneath, so the chevron returns to a drawer that
       is still there. The old phone rule closed the parent because the child
       pushed it off the stage; the drawer model has nothing to push. */
    navBeforeCh = null;
    markBookTile(name);
    root.dataset.ch = 'open';
    chBody.scrollTop = 0;
    decorateChapters();
    markRailTile();
    syncState();
    updateChInds();
    window.requestAnimationFrame(updateChInds);
  }
  function closeChapters(restorePanel) {
    hideTips();
    if (root.dataset.ch !== 'open') return;
    root.dataset.ch = 'closed';
    hideTileTip();
    if (restorePanel && navBeforeCh) {
      root.dataset.nav = navBeforeCh;
    }
    navBeforeCh = null;
    syncState();
    updateChInds();
  }
  chCollapse.addEventListener('click', function () {
    cancelPendingRailClose();
    closeChapters(true);
    var row = panelBody.querySelector('.book[aria-current="true"]');
    if (root.dataset.nav !== 'closed' && row) row.focus({ preventScroll: true });
    else panelOwner().focus();
  });

  /* book tiles: the page's own book toggles its chapter list in place;
     another book is a normal link to its own page */
  function bindPanelTiles() {
    if (!panelBody.dataset.tileClicksBound) {
      panelBody.dataset.tileClicksBound = 'true';
      panelBody.addEventListener('click', function (event) {
        var tile = event.target.closest('.book');
        if (!tile || !panelBody.contains(tile)) return;
        if (activeSection === 'alkitab' && tile.dataset.name === pageState.tileName) {
          /* the open book toggles its chapter list in place */
          event.preventDefault();
          hideTileTip();
          if (root.dataset.ch === 'open') closeChapters(true);
          else openChaptersInPlace(pageState.tileName);
          return;
        }
        /* another book / songbook / service: navigate in place */
        event.preventDefault();
        hideTileTip();
        var href = tile.getAttribute('href') || '';
        navigate(tile.href, {
          kind: activeSection === 'alkitab' ? 'bible-book'
            : /\/tatib\//.test(href) ? 'service' : 'lists',
          source: tile
        });
      });
    }
    if (!panel.dataset.modeClicksBound) {
      panel.dataset.modeClicksBound = 'true';
      panel.addEventListener('click', function (event) {
        var mode = event.target.closest('.panel__filter .panel__mode');
        if (!mode || !panel.contains(mode)) return;
        event.preventDefault();
        var target = mode.href;
        if (stageSection() === 'tatib' && stageInfo.tile) {
          target = new window.URL(stageInfo.url, window.location.href).pathname
            + new window.URL(mode.href, window.location.href).search;
        }
        navigate(target, { kind: 'mode', source: mode });
      });
    }
  }
  bindPanelTiles();

  /* ---------- Tata Ibadah contents: quicklinks that jump, never selected ---------- */
  function jumpTatibItem(anchor) {
    var target = document.getElementById(anchor);
    if (!target) return;
    target.scrollIntoView({ behavior: 'smooth', block: 'start' });
    startTargetCue([target]);
  }
  function bindChRows() {
    if (chList.dataset.rowClicksBound) return;
    chList.dataset.rowClicksBound = 'true';
    chList.addEventListener('click', function (event) {
      var link = event.target.closest('a');
      if (!link || !chList.contains(link)) return;
        var href = link.getAttribute('href') || '';
        if (href.charAt(0) === '#') {
          /* Tata Ibadah contents are quicklinks, never a destination */
          event.preventDefault();
          jumpTatibItem(href.slice(1));
          if (mqNarrow.matches) closeChapters(false);
          return;
        }
        if (link.classList.contains('ch-num') && link.classList.contains('no-data')) {
          event.preventDefault();          /* no text in this edition: inert tile */
          return;
        }
        if (link.classList.contains('ch-num') || link.classList.contains('songrow')) {
          event.preventDefault();
          navigate(link.href, {
            kind: link.classList.contains('ch-num') ? 'chapter' : 'song',
            source: link
          });
        }
    });
  }
  bindChRows();

  /* ---------- panel filter ---------- */
  /* One empty state per list, typed by what the list actually holds: no rows at
     all is emptiness, which invites the first one; rows the filter hid is a
     miss, which points at the search. The words live on the element's own data
     attributes, so each section names its own list and the panel keeps saying
     "songbooks" where the list says "songs" (spec 129). */
  function paintListEmpty(el, any, total) {
    if (!el) return;
    if (any) { el.hidden = true; return; }
    var state = total ? 'filter' : 'empty';
    el.dataset.state = state;
    var title = el.querySelector('.listempty__title');
    var hint = el.querySelector('.listempty__hint');
    if (title) title.textContent = el.dataset[state + 'Title'] || '';
    if (hint) hint.textContent = el.dataset[state + 'Hint'] || '';
    el.hidden = false;
  }
  /* entries.js (an entry deleted out of the service) types the same two lists. */
  window.shellListEmpty = paintListEmpty;

  /* Boot: neither list runs its filter until someone types, so a page that
     arrives with an empty list (a service with no sections, a songbook with no
     songs) has to be typed here (spec 129). */
  (function paintBootListEmpty() {
    var books = panelBody.querySelectorAll('.book').length;
    paintListEmpty(panelEmpty, books > 0, books);
    if (activeSection !== 'alkitab') {
      /* a section break is a row without being a section: while one is there the
         list is not empty, however few sections it holds */
      var rows = chList.querySelectorAll('.songrow').length;
      var dividers = chList.querySelectorAll('.toc__eos').length;
      paintListEmpty(songEmpty, rows > 0 || dividers > 0, rows);
    }
  }());

  function applyFilter(query) {
    var needle = (query || '').trim().toLowerCase();
    var any = false;
    var total = 0;
    panelBody.querySelectorAll('.group').forEach(function (group) {
      var shownInGroup = 0;
      group.querySelectorAll('.book').forEach(function (row) {
        total++;
        var hit = !needle
          || String(row.dataset.name).toLowerCase().indexOf(needle) !== -1
          || String(row.dataset.sim).toLowerCase().indexOf(needle) !== -1
          || String(row.dataset.tbCode).toLowerCase().indexOf(needle) !== -1
          || String(row.dataset.simCode).toLowerCase().indexOf(needle) !== -1
          || row.textContent.toLowerCase().indexOf(needle) !== -1;
        row.parentNode.classList.toggle('is-hidden', !hit);
        if (hit) { shownInGroup++; any = true; }
      });
      group.classList.toggle('is-hidden', shownInGroup === 0);
    });
    paintListEmpty(panelEmpty, any, total);
    if (needle) panelBody.scrollTop = 0;
    updateInds();
  }
  filter.addEventListener('input', function () { applyFilter(filter.value); });
  filter.addEventListener('keydown', function (event) {
    if (event.key !== 'Escape') return;
    if (filter.value) {
      /* with something to clear, Escape clears the filter and closes nothing */
      event.stopPropagation();
      filter.value = '';
      applyFilter('');
    }
    /* an empty filter has nothing to clear: the document handler closes the
       sidebar that holds this field (spec 290) */
  });

  /* ---------- song / section list filter ---------- */
  function applySongFilter(needle) {
    needle = (needle || '').trim().toLowerCase();
    if (activeSection === 'alkitab') {
      songEmpty.hidden = true;
      updateChInds();
      return;
    }
    var any = false;
    var total = 0;
    chList.querySelectorAll('.toc__eos').forEach(function (li) {
      li.classList.toggle('is-hidden', !!needle);
    });
    chList.querySelectorAll('.songrow').forEach(function (row) {
      total++;
      var hay = row.dataset.txt
        || row.querySelector('.songrow__t').textContent.toLowerCase()
           + ' ' + (row.dataset.num || '').toLowerCase();
      var hit = !needle || hay.indexOf(needle) !== -1;
      row.parentNode.classList.toggle('is-hidden', !hit);
      if (hit) any = true;
    });
    if (!any) {
      any = Array.prototype.some.call(chList.querySelectorAll('.toc__eos'), function (li) {
        return !li.classList.contains('is-hidden');
      });
    }
    paintListEmpty(songEmpty, any, total);
    if (needle) chBody.scrollTop = 0;
    updateChInds();
  }
  document.addEventListener('shell:local-entry-delete', function () {
    applySongFilter(songFilterEl.value);
    decorateChapters();
    markRailTile();
    syncState();
    updateChInds();
    window.requestAnimationFrame(updateChInds);
  });
  songFilterEl.addEventListener('input', function () { applySongFilter(songFilterEl.value); });
  songFilterEl.addEventListener('keydown', function (event) {
    if (event.key !== 'Escape') return;
    if (songFilterEl.value) {
      /* with something to clear, Escape clears the filter and closes nothing */
      event.stopPropagation();
      songFilterEl.value = '';
      applySongFilter('');
    }
    /* an empty filter has nothing to clear: the document handler closes the
       sidebar that holds this field (spec 290) */
  });

  /* ---------- song-list order: recently updated <-> alphabetical ---------- */
  function songRowEls() {
    /* A song row carries the sorter's data; a Tata Ibadah contents row is also a
       `.songrow` but carries only its anchor and label, so the sorter must not treat
       it as a song (spec 233 / R57: a list with no song rows is never reordered). */
    return Array.prototype.filter.call(chList.children, function (li) {
      var row = li.querySelector('.songrow');
      return !!row && row.hasAttribute('data-t') && row.hasAttribute('data-o')
        && row.hasAttribute('data-m');
    });
  }
  function applySongOrder() {
    /* R57 (spec 233): a hymn songbook keeps the server's number order and draws no
       sort control. With the control hidden the painted order is the page's own, so
       a refresh must not silently re-sort the list the reader is looking at. */
    if (!songSortBtn || songSortBtn.hidden) return;
    var rows = songRowEls();
    if (rows.length < 2) return;
    rows.sort(function (x, y) {
      var rx = x.querySelector('.songrow');
      var ry = y.querySelector('.songrow');
      if (songSort === 'title') {
        /* The key ignores a title's own leading "435. ", or A-Z would just repeat
           the file order. */
        var xt = String(rx.dataset.t || '');
        var yt = String(ry.dataset.t || '');
        if (xt !== yt) return xt < yt ? -1 : 1;
        return (parseInt(rx.dataset.o, 10) || 0) - (parseInt(ry.dataset.o, 10) || 0);
      }
      /* Last modified, newest first. Every song in the corpus currently shares one
         timestamp, so the tiebreak -- the file's own order -- is what you see. */
      var recent = (parseFloat(ry.dataset.m) || 0) - (parseFloat(rx.dataset.m) || 0);
      return recent || (parseInt(rx.dataset.o, 10) || 0) - (parseInt(ry.dataset.o, 10) || 0);
    });
    /* Keep every non-song row where it is: only the song rows trade places. */
    var slots = new Set(rows);
    var cursor = 0;
    var children = Array.prototype.map.call(chList.children, function (li) {
      return slots.has(li) ? rows[cursor++] : li;
    });
    children.forEach(function (li, index) {
      if (chList.children[index] !== li) chList.insertBefore(li, chList.children[index] || null);
    });
    updateChInds();
  }
  function syncSortBtn() {
    var recent = songSort === 'm';
    var label = recent
      ? 'Sort: last modified \u2014 switch to alphabetical'
      : 'Sort: alphabetical \u2014 switch to last modified';
    songSortBtn.setAttribute('aria-label', label);
    songSortBtn.title = label;
    songSortBtn.dataset.order = recent ? 'm' : 'title';
  }
  songSortBtn.addEventListener('click', function () {
    if (songSortBtn.hidden) return;
    songSort = songSort === 'm' ? 'title' : 'm';
    syncSortBtn();
    applySongOrder();
  });
  if (!songSortBtn.hidden) syncSortBtn();

  /* ---------- state machine: closed <-> open <-> mini ---------- */
  /* Browser Back unwinds the drawer stack one level at a time instead of
     leaving the page (owner request): each level (rail menu, section
     panel, chapters) pushes its own sentinel history entry when it opens
     at overlay widths, and the popstate handler spends the top entry on
     closing only that level. Closing a level by its own controls pops
     its sentinel (drawerPopExpected swallows the resulting popstate); a
     navigation's own history write supersedes the whole stack. Levels a
     swap opens are tracked without an entry while the swap runs
     (drawerNavSuppressed) and armed when it lands; a level a swap closes
     strands its entry above the stack (drawerInertTop), and the handler
     spends that stranded pop on the topmost open level. Armed only once
     the shell's base entry exists (drawerHistoryReady). */
  var drawerPrevOpen = {rail: false, panel: false, chapters: false};
  var drawerStack = [];        /* {level, url, armed}, bottom -> top */
  var drawerPopExpected = 0;   /* our own sentinel pops in flight */
  var drawerInertTop = 0;      /* sentinel entries stranded above the stack top by a swap */
  var drawerInertUrl = null;
  var drawerNavSuppressed = false;
  var drawerHistoryReady = false;
  function closeDrawerLevel(level) {
    if (level === 'chapters') closeChapters(true);
    else if (level === 'panel') closePanel();
    else if (level === 'rail') closeRail();
  }
  function syncSearchBtn() {
    var sidebarOpen = root.dataset.nav !== 'closed' || root.dataset.ch !== 'closed';
    if (root.dataset.read === 'on' || sidebarOpen) railSearch.removeAttribute('aria-current');
    else railSearch.setAttribute('aria-current', 'page');
  }
  function syncState() {
    var mode = root.dataset.nav;
    var panelOpen = mode !== 'closed';
    var sectionOpen = panelOpen || root.dataset.ch === 'open';
    var name = SECTION_NAMES[activeSection];
    syncRailTranslationLabels();
    alkBtn.setAttribute('aria-expanded', String(sectionOpen && activeSection === 'alkitab'));
    kidBtn.setAttribute('aria-expanded', String(sectionOpen && activeSection === 'kidung'));
    tatBtn.setAttribute('aria-expanded', String(sectionOpen && activeSection === 'tatib'));
    panelCollapse.setAttribute('aria-expanded', String(mode === 'open'));
    panelCollapse.setAttribute('aria-label', mode !== 'open'
      ? 'Open ' + name + ' panel'
      : activeSection === 'alkitab'
        ? 'Collapse ' + name + ' panel' : 'Close ' + name + ' panel');
    panelExpand.setAttribute('aria-expanded', String(mode === 'mini'));
    /* One control for the whole stack, and one attribute that tells the
       stylesheet to hold the page still behind it (spec 138). */
    var anyDrawerOpen = root.dataset.rail === 'open' || sectionOpen;
    var drawerNow = {
      rail: root.dataset.rail === 'open',
      panel: panelOpen,
      chapters: root.dataset.ch === 'open'
    };
    if (drawerHistoryReady && mqOverlay.matches) {
      var drawerOrder = ['rail', 'panel', 'chapters'];
      var di, closeLevel, openLevel;
      /* closes first, top level first: each pops its own sentinel */
      for (di = drawerOrder.length - 1; di >= 0; di--) {
        closeLevel = drawerOrder[di];
        if (drawerPrevOpen[closeLevel] && !drawerNow[closeLevel]) {
          for (var ci = drawerStack.length - 1; ci >= 0; ci--) {
            if (drawerStack[ci].level === closeLevel) {
              var removed = drawerStack.splice(ci, 1)[0];
              if (removed.armed && ci === drawerStack.length) {
                if (drawerNavSuppressed) {
                  drawerInertTop++;
                  drawerInertUrl = removed.url;
                } else {
                  drawerPopExpected++;
                  history.back();
                }
              }
              break;
            }
          }
        }
      }
      /* opens, bottom level first: rail under panel under chapters */
      for (di = 0; di < drawerOrder.length; di++) {
        openLevel = drawerOrder[di];
        if (!drawerPrevOpen[openLevel] && drawerNow[openLevel]
            && !drawerStack.some(function (e) { return e.level === openLevel; })) {
          var armed = !drawerNavSuppressed;
          drawerStack.push({level: openLevel, armed: armed,
                            url: location.pathname + location.search});
          if (armed) {
            history.pushState({gkps: true, gkpsDrawer: true, drawerLevel: openLevel,
                               url: location.pathname + location.search}, '', location.href);
          }
        }
      }
    }
    drawerPrevOpen = drawerNow;
    if (drawerControl) {
      drawerControl.dataset.glyph = anyDrawerOpen ? 'close' : 'menu';
      drawerControl.setAttribute('aria-expanded', String(anyDrawerOpen));
      drawerControl.setAttribute('aria-label', anyDrawerOpen ? 'Close the menu' : 'Open the menu');
    }
    if (drawerBackdrop) drawerBackdrop.hidden = !(anyDrawerOpen && mqOverlay.matches);
    if (anyDrawerOpen && mqOverlay.matches) root.dataset.drawerOpen = 'true';
    else delete root.dataset.drawerOpen;
    chCollapse.setAttribute('aria-expanded', String(root.dataset.ch === 'open'));
    chCollapse.setAttribute('aria-label', activeSection === 'alkitab'
      ? 'Close chapter list'
      : activeSection === 'tatib' ? 'Close Tata Ibadah sections' : 'Close song list');
    hideTileTip();
    updateInds();
    syncSearchBtn();
    syncTopbarIdentity();
  }

  function updateInds() {
    if (root.dataset.nav !== 'mini') {
      indUp.classList.remove('show');
      indDown.classList.remove('show');
      return;
    }
    var top = panelBody.scrollTop;
    var rest = panelBody.scrollHeight - top - panelBody.clientHeight;
    indUp.classList.toggle('show', top > 2);
    indDown.classList.toggle('show', rest > 2);
  }
  panelBody.addEventListener('scroll', updateInds, { passive: true });
  window.addEventListener('resize', updateInds);
  indUp.addEventListener('click', function () {
    panelBody.scrollBy({ top: -panelBody.clientHeight * 0.6, behavior: 'smooth' });
  });
  indDown.addEventListener('click', function () {
    panelBody.scrollBy({ top: panelBody.clientHeight * 0.6, behavior: 'smooth' });
  });

  /* scroll sync between open <-> mini: the tile at the centre stays centred */
  var pendingAnchor = null;
  function edgeOf(body) {
    var max = body.scrollHeight - body.clientHeight;
    if (body.scrollTop <= 2) return 'top';
    if (body.scrollTop >= max - 2) return 'bottom';
    return null;
  }
  function anchorName() {
    var viewport = panelBody.getBoundingClientRect();
    var mid = viewport.top + viewport.height / 2;
    var best = null, bestDistance = Infinity;
    panelBody.querySelectorAll('.book').forEach(function (book) {
      var r = book.getBoundingClientRect();
      if (!r.height || r.bottom < viewport.top || r.top > viewport.bottom) return;
      var distance = Math.abs((r.top + r.height / 2) - mid);
      if (distance < bestDistance) { bestDistance = distance; best = book; }
    });
    return best ? best.dataset.name : null;
  }
  function centerBook(name) {
    var viewport = panelBody.getBoundingClientRect();
    var target = null;
    panelBody.querySelectorAll('.book').forEach(function (book) {
      if (book.dataset.name === name) target = book;
    });
    if (!target) return;
    var r = target.getBoundingClientRect();
    if (!r.height) return;
    panelBody.scrollTop += (r.top + r.height / 2) - (viewport.top + viewport.height / 2);
  }
  function snapshotPos() {
    var edge = edgeOf(panelBody);
    return { edge: edge, anchor: edge ? null : anchorName() };
  }
  function restorePos(snapshot) {
    if (snapshot.edge === 'top') panelBody.scrollTop = 0;
    else if (snapshot.edge === 'bottom') panelBody.scrollTop = panelBody.scrollHeight;
    else if (snapshot.anchor) centerBook(snapshot.anchor);
    updateInds();
    if (snapshot.anchor) {
      pendingAnchor = snapshot.anchor;
      window.requestAnimationFrame(function () {
        if (pendingAnchor === snapshot.anchor) { centerBook(snapshot.anchor); updateInds(); }
      });
    }
  }
  panel.addEventListener('transitionend', function (event) {
    if (event.propertyName !== 'width' || !pendingAnchor) return;
    var anchor = pendingAnchor;
    pendingAnchor = null;
    centerBook(anchor);
    updateInds();
  });
  ['wheel', 'touchstart', 'keydown'].forEach(function (ev) {
    panelBody.addEventListener(ev, function () { pendingAnchor = null; }, { passive: true });
  });

  function openPanel() {
    hideTips();
    cancelPendingRailClose();
    if (mqNarrow.matches && root.dataset.ch === 'open') closeChapters();
    if (root.dataset.chMode === 'song' && mqSongNarrow.matches
        && root.dataset.ch === 'open') closeChapters();
    var previous = root.dataset.nav;
    var snapshot = previous === 'mini' ? snapshotPos() : null;
    root.dataset.nav = 'open';
    syncState();
    if (snapshot) { restorePos(snapshot); scheduleIdleCollapse(); return; }
    filter.focus();
    filter.select();
    scheduleIdleCollapse();
  }
  function miniPanel() {
    cancelIdleCollapse();
    var snapshot = root.dataset.nav === 'open' ? snapshotPos() : null;
    root.dataset.nav = 'mini';
    syncState();
    if (snapshot) restorePos(snapshot);
  }
  function closePanel() {
    cancelIdleCollapse();
    hideTips();
    cancelPendingRailClose();
    root.dataset.nav = 'closed';
    syncState();
  }
  function closeAllPanels() {
    if (railCloseListener) return;      /* ignore duplicate clicks during the wipe */
    if (root.dataset.ch !== 'open') { closePanel(); return; }
    /* At the overlay width the levels are one sheet over the page: they leave
       together, so the lower one is never seen sliding out after the top one
       (spec 138). Above it the columns still wipe in sequence. */
    if (mqOverlay.matches) {
      closeChapters();
      closePanel();
      return;
    }
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
      closeChapters();
      closePanel();
      return;
    }
    var section = activeSection;
    function finish(event) {
      if (event && (event.target !== chaptersEl || event.propertyName !== 'clip-path')) return;
      cancelPendingRailClose();
      if (activeSection === section && root.dataset.ch === 'closed') closePanel();
    }
    railCloseListener = finish;
    chaptersEl.addEventListener('transitionend', finish);
    closeChapters();
    railCloseTimer = window.setTimeout(finish, transitionDurationMs() + 50);
  }
  /* ---------- the drawer shell: the menu, the backdrop, the whole stack ----------
     One gesture each: the toolbar's control opens the menu when nothing is open
     and closes whatever is open otherwise; the backdrop closes the lot. */
  function openRail() {
    hideTips();
    cancelPendingRailClose();
    root.dataset.rail = 'open';
    syncState();
  }
  function closeRail() {
    if (root.dataset.rail !== 'open') return;
    root.dataset.rail = 'closed';
    syncState();
  }
  function closeEverything() {
    closeAllPanels();
    closeRail();
    syncState();
  }
  if (drawerControl) {
    drawerControl.addEventListener('click', function () {
      if (root.dataset.rail === 'open' || root.dataset.nav !== 'closed'
          || root.dataset.ch === 'open') {
        closeEverything();
        return;
      }
      openRail();
    });
  }
  if (drawerBackdrop) {
    drawerBackdrop.addEventListener('click', closeEverything);
  }
  /* Crossing-triggered, not every resize (spec 296 review): a height-only
     resize — the software keyboard opening over a focused filter — must not
     close the drawer it just opened. */
  function onOverlayChange(event) {
    /* above the overlay width the menu has no drawer to be in */
    if (!event.matches && root.dataset.rail === 'open') closeRail();
  }
  function onNarrowChange(event) {
    /* entering the phone width: the open columns become a drawer over the
       page, so the shell arrives on the page with nothing over it */
    if (!event.matches) return;
    if (root.dataset.nav !== 'closed' || root.dataset.ch === 'open'
        || root.dataset.rail === 'open') {
      root.dataset.rail = 'closed';
      root.dataset.nav = 'closed';
      root.dataset.ch = 'closed';
      syncState();
    }
  }
  if (mqOverlay.addEventListener) {
    mqOverlay.addEventListener('change', onOverlayChange);
    mqNarrow.addEventListener('change', onNarrowChange);
  } else {
    var wasOverlay = mqOverlay.matches, wasNarrow = mqNarrow.matches;
    window.addEventListener('resize', function () {
      var overlayNow = mqOverlay.matches, narrowNow = mqNarrow.matches;
      if (overlayNow !== wasOverlay) { onOverlayChange({matches: overlayNow}); wasOverlay = overlayNow; }
      if (narrowNow !== wasNarrow) { onNarrowChange({matches: narrowNow}); wasNarrow = narrowNow; }
    });
  }

  panelCollapse.addEventListener('click', function () {
    if (activeSection === 'alkitab') {
      if (root.dataset.nav === 'open') { miniPanel(); alkBtn.focus(); }
      else if (root.dataset.nav === 'mini') openPanel();
      return;
    }
    closePanel();
    panelOwner().focus();
  });
  panelExpand.addEventListener('click', openPanel);

  /* rail menus: the page's own section toggles in place; another section is
     an ordinary link to its root */
  function railBtnClick(name, btn) {
    return function (event) {
      event.preventDefault();
      var fromClosed = root.dataset.nav === 'closed' && root.dataset.ch === 'closed';
      /* the phone's menu is the rail: choosing a section keeps it underneath
         the list that slides over it (spec 138) */
      if (mqNarrow.matches) root.dataset.rail = 'open';
      var railFetchPending = activeFetches.some(function (f) {
        return !f.done && f.kind === 'rail';
      });
      if (name !== activeSection || railFetchPending) {
        /* another section — or a rail fetch still in flight: the new tile wins */
        navigate(btn.getAttribute('href'), { kind: 'rail', section: name, source: btn });
        return;
      }
      if (root.dataset.nav === 'open') {
        closeAllPanels();
        btn.focus();
        return;
      }
      openPanel();
      /* On a phone the drawer you asked for is the one you get: restoring the
         path would open a contents drawer over the list you just opened. */
      if (fromClosed && !mqNarrow.matches) restoreCurrentPath(name);
    };
  }
  alkBtn.addEventListener('click', railBtnClick('alkitab', alkBtn));
  kidBtn.addEventListener('click', railBtnClick('kidung', kidBtn));
  tatBtn.addEventListener('click', railBtnClick('tatib', tatBtn));

  function restoreCurrentPath(name) {
    if (root.dataset.read !== 'on' || stageSection() !== name) return;
    /* a phone has no contents level for a service: its rows jump within the
       page already on screen (spec 138, FR-018) */
    if (mqNarrow.matches && name === 'tatib') return;
    if (chList.children.length === 0) {
      /* a section switch wiped the lists: rebuild them from the stage's page */
      if (stageInfo.url) navigate(stageInfo.url, { kind: 'sync' });
      return;
    }
    var tile = null;
    panelBody.querySelectorAll('.book').forEach(function (row) {
      if (String(row.dataset.name) === String(stageInfo.tile)) tile = row;
    });
    if (!tile) return;
    if (tile.closest('.is-hidden')) {
      filter.value = '';
      applyFilter('');
    }
    if (name === 'alkitab') openChaptersInPlace(stageInfo.tile);
    else {
      markBookTile(stageInfo.tile);
      root.dataset.ch = 'open';
      markRailTile();
      syncState();
      updateChInds();
    }
    revealCurrent(stageAnchor());
    /* On narrow screens the child replaced its parent: hand focus to the
       exact reading destination, or the contents collapse control. */
    if (root.dataset.nav === 'closed') {
      var selected = chList.querySelector('[aria-current="true"]');
      if (selected) selected.focus({ preventScroll: true });
      else chCollapse.focus({ preventScroll: true });
    }
  }

  /* ---------- in-page navigation: fetch a page, swap the shell in place ----------
     Every click inside the shell loads its target page in the background and
     swaps the sidebar / list / stage fragments, so the push and wipe
     transitions run instead of a full reload. The links keep their real
     hrefs: without JS (or when a fetch fails) the browser navigates. */
  var stageRefreshToken = 0;
  var stageRefreshController = null;
  var navigationGeneration = 0;
  var SEARCH_LAST = 'gkps-search-last-tab';
  var TAB_KEY = 'gkps-search-tab-id';
  /* The shell owns in-page history, including restoring each search result's
     scroll position. Leave scroll restoration to the route renderer instead
     of letting the browser race it after popstate. */
  if ('scrollRestoration' in history) history.scrollRestoration = 'manual';
  function searchId() {
    return window.crypto && crypto.randomUUID ? crypto.randomUUID()
      : Date.now() + '-' + Math.random().toString(36).slice(2);
  }
  (function establishTabIdentity() {
    try {
      var known = sessionStorage.getItem(TAB_KEY);
      if (known && (window.name === 'gkps-tab:' + known
                    || history.state && history.state.gkpsTab === known)) {
        window.name = 'gkps-tab:' + known;
        return;
      }
      /* A new opener-created tab can inherit a copy of sessionStorage. Its window
         name is distinct, so drop only search memories, never the shared library. */
      Object.keys(sessionStorage).filter(function (key) {
        return key === SEARCH_LAST || key.indexOf('gkps-search-entry:') === 0;
      }).forEach(function (key) { sessionStorage.removeItem(key); });
      known = searchId();
      sessionStorage.setItem(TAB_KEY, known);
      window.name = 'gkps-tab:' + known;
    } catch (error) { /* private mode still allows current-page search */ }
  })();
  function readSearchSnapshot(id) {
    try { return JSON.parse(sessionStorage.getItem('gkps-search-entry:' + id) || 'null'); }
    catch (error) { return null; }
  }
  function saveSearchSnapshot() {
    if (root.dataset.home !== 'results') return;
    var state = history.state || {};
    if (!state.searchId) {
      state.searchId = searchId();
      history.replaceState(state, '', location.href);
    }
    var results = document.getElementById('searchResults');
    var input = document.getElementById('searchQuery');
    try { sessionStorage.setItem('gkps-search-entry:' + state.searchId, JSON.stringify({
      url: location.pathname + location.search,
      html: results ? results.innerHTML : '',
      input: input ? input.value : '', scroll: window.scrollY
    })); } catch (error) { /* private mode or storage quota */ }
  }
  function restoreSearchSnapshot(id) {
    var snapshot = id && readSearchSnapshot(id);
    if (!snapshot) return false;
    var results = document.getElementById('searchResults');
    var input = document.getElementById('searchQuery');
    if (results) {
      var snapshotTemplate = document.createElement('template');
      snapshotTemplate.innerHTML = snapshot.html;
      reconcileChildren(results, snapshotTemplate.content);
    }
    if (input) input.value = snapshot.input;
    bindStageExtras();
    window.scrollTo({top: snapshot.scroll || 0, behavior: 'auto'});
    return true;
  }

  /* ---------- spec 220: only the empty search landing takes focus ---------- */
  /* The landing is a state, not a route: `/`, `/search` and the three section
     indexes paint the same stage, and a reading page paints none of it. Keying on
     the state keeps the surface consistent whichever rail section is selected. */
  function onLanding() {
    return root.dataset.home === 'landing' && root.dataset.read !== 'on';
  }
  function focusLandingSearch() {
    if (!onLanding()) return;
    var input = document.getElementById('searchQuery');
    if (!input) return;
    /* preventScroll: the landing is exactly one window tall (R15) and the field is
       already centred, so focus must not nudge the page. */
    input.focus({preventScroll: true});
  }
  /* The search form is reconciled through the stage swap rather than replaced, so
     the field keeps the focus a submission gave it; results have to hand it back. */
  function handFocusBackFromLanding() {
    var input = document.getElementById('searchQuery');
    if (!input || document.activeElement !== input) return;
    input.blur();
  }
  document.addEventListener('input', function (event) {
    if (event.target.id === 'searchQuery') saveSearchSnapshot();
  });
  window.addEventListener('scroll', function () {
    if (root.dataset.home === 'results') window.requestAnimationFrame(saveSearchSnapshot);
  }, {passive: true});
  window.addEventListener('pagehide', saveSearchSnapshot);

  /* ---------- spec 243: pending state owned by navigate() --------------- */
  var activeFetches = [];
  var STAGE_KINDS = ['chapter', 'song', 'service', 'result', 'more',
                     'search', 'results', 'refresh', 'media-library'];
  function writesStage(kind) { return STAGE_KINDS.indexOf(kind) >= 0; }
  function sectionsFor(kind) {
    if (kind === 'rail') return ['panel', 'chapters'];
    if (writesStage(kind)) return ['stage'];
    return ['chapters'];
  }
  function liveRegion() {
    var live = document.querySelector('.gkps-nav-live');
    if (!live) {
      live = document.createElement('div');
      live.className = 'gkps-nav-live pv-sr';
      live.setAttribute('role', 'status');
      live.setAttribute('aria-live', 'polite');
      live.setAttribute('aria-atomic', 'true');
      document.body.appendChild(live);
    }
    return live;
  }
  function announce(message) {
    var live = liveRegion();
    live.textContent = '';
    window.setTimeout(function () { live.textContent = message; }, 0);
  }
  function seedFrom(source, kind) {
    var data = {name: '', no: '', eyebrow: '', query: ''};
    if (!source) return data;
    if (kind === 'results') {
      var last = lastSearchSnapshot();
      data.query = last
        ? (new window.URL(last.snapshot.url, window.location.href).searchParams.get('q') || '') : '';
      data.name = data.query || 'Search';
      return data;
    }
    if (kind === 'media-library') {
      data.name = 'Media Library';
      return data;
    }
    if (source.classList && source.classList.contains('result-row')) {
      var title = source.querySelector('.result-row__title');
      var meta = source.querySelector('.result-row__meta');
      data.name = title ? title.textContent.trim() : '';
      data.eyebrow = meta ? meta.textContent.trim() : '';
      if (kind === 'service') data.eyebrow = 'Tata Ibadah';
      if (kind === 'chapter') {
        var match = data.name.match(/^(.*?)\s+(\d+):(\d+)(?::(\d+))?$/);
        if (match) {
          data.name = match[1].trim();
          data.no = match[2];
          data.eyebrow = match[4] ? 'vv ' + match[3] + '-' + match[4] : '';
        }
      }
      return data;
    }
    if (source.classList && source.classList.contains('rail__btn')) {
      var railName = source.querySelector('.rail__name');
      data.name = railName ? railName.textContent.trim() : source.getAttribute('aria-label') || '';
      data.eyebrow = 'section';
    } else if (source.classList && source.classList.contains('ch-num')) {
      var current = document.querySelector('.book[aria-current="true"]');
      data.name = current ? current.dataset.name || '' : '';
      data.no = source.textContent.trim();
    } else if (source.classList && source.classList.contains('songrow')) {
      var shown = source.querySelector('.songrow__t');
      var code = source.querySelector('.songrow__c');
      data.name = shown ? shown.textContent.trim() : '';
      data.eyebrow = code ? code.textContent.trim() : source.dataset.num || '';
      if (!data.eyebrow) {
        var songbook = document.querySelector('#panelBody .book[aria-current="true"] .book__n');
        data.eyebrow = songbook ? songbook.textContent.trim() : '';
      }
    } else {
      if (kind === 'service') {
        var serviceName = source.querySelector('.book__n');
        data.name = serviceName ? serviceName.textContent.trim() : source.dataset.name || '';
        data.eyebrow = 'Tata Ibadah';
      } else {
        data.name = source.dataset.name || '';
      }
      if (!data.name) {
        var label = source.querySelector('.book__n, .rail__name');
        data.name = label ? label.textContent.trim() : '';
      }
      var shortCode = source.querySelector('.book__a');
      data.no = shortCode ? shortCode.textContent.trim() : '';
    }
    return data;
  }
  /* The seed for an in-place refresh: the open page itself, not a generic bible. */
  function refreshSeed() {
    var read = document.getElementById('read');
    var kind = read ? read.getAttribute('data-kind') : '';
    function text(id) {
      var el = document.getElementById(id);
      return el ? el.textContent.trim() : '';
    }
    var name = text('readName');
    var eyebrow = text('readEyebrow');
    var no = text('readNo');
    if (kind === 'song') return {kind: 'song', data: {name: name, eyebrow: eyebrow, no: no}};
    if (kind === 'tatib') return {kind: 'service', data: {name: name, eyebrow: eyebrow, no: no}};
    if (kind === 'bible') return {kind: 'chapter', data: {name: name, no: no, eyebrow: ''}};
    if (kind === 'media-library') return {kind: 'media-library', data: {name: 'Media Library'}};
    if (kind === 'results') return {kind: 'results', data: {name: name || 'Search', query: name}};
    var path = window.location.pathname;
    if (/\/search(\/|$)/.test(path)) {
      var query = new window.URL(window.location.href).searchParams.get('q') || '';
      return {kind: 'results', data: {name: query || 'Search', query: query}};
    }
    if (/\/media-library(\/|$)/.test(path)) {
      return {kind: 'media-library', data: {name: 'Media Library'}};
    }
    return {kind: 'chapter', data: {name: name, no: no, eyebrow: eyebrow}};
  }
  function placeholderFor(kind, data) {
    var ph = document.createElement('div');
    ph.className = (kind === 'results' || kind === 'media-library')
      ? 'pv-placeholder pv-placeholder--destination' : 'pv-placeholder';
    if (kind === 'results') {
      var home = !data.query;
      ph.id = home ? 'pvPh-search-home' : 'pvPh-results';
      if (home) {
        ph.innerHTML = '<section class="search-home" aria-label="Search GKPS Klender">'
          + '<div class="search-home__inner"><span class="search-home__logo pv-ph-logo" '
          + 'aria-hidden="true"></span><form class="search-home__form" role="search" action="#">'
          + '<input class="search-home__input" type="search" value="" placeholder="" readonly>'
          + '<span class="pv-ph-bar pv-ph-bar--input" aria-hidden="true"></span>'
          + '<button class="search-home__submit" type="button" aria-label="Search">'
          + '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
          + 'stroke-linecap="round" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5"/>'
          + '<path d="m15.5 15.5 5 5"/></svg></button></form></div></section>';
      } else {
        var phType = (data && data.type) || 'all';
        var typeLabels = { all: 'All', bible: 'Alkitab', songs: 'Kidung', tatib: 'Tata Ibadah' };
        var activeLabel = typeLabels[phType] || 'All';
        var filteredAttr = phType !== 'all' ? 'true' : 'false';
        var skelRow = function (titleCls, withExcerpt) {
          return '<li><div class="result-row">'
            + '<span class="result-row__title"><span class="pv-ph-bar ' + titleCls + '" aria-hidden="true"></span></span>'
            + '<span class="result-row__meta"><span class="pv-ph-bar pv-ph-bar--sub" aria-hidden="true"></span></span>'
            + (withExcerpt
                ? '<span class="result-row__excerpt">'
                  + '<span class="pv-ph-bar pv-ph-bar--verse" aria-hidden="true"></span>'
                  + '<span class="pv-ph-bar pv-ph-bar--line" aria-hidden="true"></span>'
                  + '</span>'
                : '')
            + '</div></li>';
        };
        var asideOpt = function (k, label) {
          var pressed = k === phType ? 'true' : 'false';
          return '<button type="button" class="search-aside__opt" data-corpus-filter="' + k
            + '" aria-pressed="' + pressed + '" disabled>'
            + '<span>' + label + '</span>'
            + '<span class="pv-ph-bar pv-ph-bar--aside-count" aria-hidden="true"></span>'
            + '</button>';
        };
        var groupsHtml = phType === 'all'
          ? '<section class="result-group"><div class="result-group__head">'
            + '<h2 class="result-group__title"><span class="pv-ph-bar pv-ph-bar--group-title" aria-hidden="true"></span></h2>'
            + '<span class="result-group__count"><span class="pv-ph-bar pv-ph-bar--group-count" aria-hidden="true"></span></span>'
            + '</div><ul class="result-list">'
            + skelRow('pv-ph-bar--result-title', true)
            + skelRow('pv-ph-bar--result-title pv-ph-bar--w-wide', true)
            + skelRow('pv-ph-bar--result-title pv-ph-bar--w-mid', true)
            + '</ul></section>'
            + '<section class="result-group"><div class="result-group__head">'
            + '<h2 class="result-group__title"><span class="pv-ph-bar pv-ph-bar--group-title pv-ph-bar--group-title-short" aria-hidden="true"></span></h2>'
            + '<span class="result-group__count"><span class="pv-ph-bar pv-ph-bar--group-count" aria-hidden="true"></span></span>'
            + '</div><ul class="result-list">'
            + skelRow('pv-ph-bar--result-title pv-ph-bar--w-wide', false)
            + skelRow('pv-ph-bar--result-title pv-ph-bar--w-mid', false)
            + '</ul><a class="result-more" href="#" tabindex="-1" aria-hidden="true">Show more</a></section>'
          : '<section class="result-group"><div class="result-group__head">'
            + '<h2 class="result-group__title"><span class="pv-ph-bar pv-ph-bar--group-title" aria-hidden="true"></span></h2>'
            + '<span class="result-group__count"><span class="pv-ph-bar pv-ph-bar--group-count" aria-hidden="true"></span></span>'
            + '</div><ul class="result-list">'
            + skelRow('pv-ph-bar--result-title', phType === 'bible')
            + skelRow('pv-ph-bar--result-title pv-ph-bar--w-wide', phType === 'bible')
            + skelRow('pv-ph-bar--result-title pv-ph-bar--w-mid', phType === 'bible')
            + '</ul><a class="result-more" href="#" tabindex="-1" aria-hidden="true">Show more</a></section>';

        ph.innerHTML = '<div class="search-region"><div class="search-layout"><div class="search-main">'
          + '<section class="search-home" aria-label="Search GKPS Klender">'
          + '<div class="search-home__inner">'
          + '<form class="search-home__form" data-placeholder-search role="search" action="/search" method="get">'
          + '<label class="sr" for="pvSearchQuery">Search Alkitab, Kidung, and Tata Ibadah</label>'
          + '<input class="search-home__input" id="pvSearchQuery" type="search" name="q"'
          + ' value="" placeholder="Search Alkitab, Kidung, Tata Ibadah..." autocomplete="off" spellcheck="false">'
          + '<button class="field-clear" type="button" aria-label="Clear search">'
          + '<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true">'
          + '<path d="M5.5 5.5l9 9M14.5 5.5l-9 9"/></svg></button>'
          + '<button class="search-home__submit" type="submit" aria-label="Search">'
          + '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true">'
          + '<circle cx="10.5" cy="10.5" r="6.5"/><path d="m15.5 15.5 5 5"/></svg></button>'
          + '</form></div></section>'
          + '<div class="search-results">'
          + '<div class="search-results__bar">'
          + '<p class="search-results__intro">Results for “<span class="pv-ph-query"></span>”</p>'
          + '<button type="button" class="search-filter__trigger" data-filtered="' + filteredAttr + '" disabled>'
          + '<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
          + '<path d="M3 5h14M6 10h8M9 15h2"/></svg>'
          + '<span>Filter: ' + activeLabel + '</span></button></div>'
          + groupsHtml
          + '</div></div>'
          + '<aside class="search-aside" aria-label="Search controls"><div class="search-aside__card">'
          + '<h2 class="search-aside__title">Filter by section</h2>'
          + '<div class="search-aside__list" role="radiogroup" aria-label="Filter results by section">'
          + asideOpt('all', 'All') + asideOpt('bible', 'Alkitab') + asideOpt('songs', 'Kidung') + asideOpt('tatib', 'Tata Ibadah')
          + '</div></div></aside></div></div>';

        var phInput = ph.querySelector('.search-home__input');
        var phClear = ph.querySelector('.field-clear');
        if (phInput) phInput.value = data.query || '';
        ph.querySelector('.pv-ph-query').textContent = data.query || '';
        if (phClear && phInput) {
          phClear.hidden = !phInput.value;
          phInput.addEventListener('input', function () { phClear.hidden = !phInput.value; });
          phClear.addEventListener('click', function () {
            phInput.value = '';
            phClear.hidden = true;
            phInput.focus();
          });
        }
      }
      return ph;
    }
    if (kind === 'media-library') {
      ph.id = 'pvPh-media-library';
      var mediaIcon = '<span class="pv-ph-bar pv-ph-bar--icon"></span>';
      function mediaSub() { return '<span class="pv-ph-bar pv-ph-bar--sub"></span>'; }
      function mediaTitle() { return '<span class="pv-ph-bar pv-ph-bar--title"></span>'; }
      var fileRow = function () {
        return '<div class="media-library__file">'
          + '<div class="media-library__file-icon">' + mediaIcon + '</div>'
          + '<div class="media-library__file-main">'
          + '<div class="media-library__filename">' + mediaTitle() + '</div>'
          + '<div class="media-library__meta">' + mediaSub() + '</div>'
          + '<div class="media-library__unused">' + unusedBar + '</div></div>'
          + '<div class="media-library__cloud"><span class="pv-ph-bar pv-ph-bar--button" '
          + 'aria-hidden="true"></span></div>'
          + '<span class="pv-ph-bar pv-ph-bar--button" aria-hidden="true"></span>'
          + '</div>';
      };
      var unusedBar = '<span class="pv-ph-bar pv-ph-bar--unused"></span>';
      var actionButtons = '<div class="media-library__head-actions">'
        + '<button type="button" class="media-library__icon-btn"></button>'
        + '<button type="button" class="media-library__icon-btn"></button>'
        + '<button type="button" class="media-library__icon-btn"></button></div>';
      ph.innerHTML = '<article class="read" data-kind="media-library">'
        + '<header class="read__head"><div class="read__head-top">' + actionButtons + '</div>'
        + '<div class="read__row"><h1 class="read__title">Media Library</h1></div></header>'
        + '<div class="read__body"><div class="media-library">'
        + '<p class="media-library__intro">Files available on this computer. '
        + 'Add a file while editing a Tata Ibadah entry, or choose one already in this library.</p>'
        + '<div class="media-library__filters"><div class="media-library__chips" role="group" '
        + 'aria-label="File type filters">'
        + '<button type="button" aria-pressed="false">Images</button>'
        + '<button type="button" aria-pressed="false">Audio</button>'
        + '<button type="button" aria-pressed="false">Video</button>'
        + '<button type="button" aria-pressed="false">PDF</button>'
        + '<button type="button" aria-pressed="false">Slides</button>'
        + '<span aria-hidden="true">·</span>'
        + '<button type="button" aria-pressed="false">Unused</button></div>'
        + '<p class="pv-media-count">Loading files…</p>'
        + '<div class="media-library__sort"><button type="button" '
        + 'aria-label="Sort files: Upload date, newest" aria-expanded="false">'
        + '<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.7" '
        + 'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
        + '<path d="M5.5 3.5v13m0-13-2.5 2.5m2.5-2.5L8 6m6.5 10.5v-13m0 13-2.5-2.5m2.5 2.5L17 14"/>'
        + '</svg><span>Upload date · newest</span></button></div></div>'
        + fileRow() + fileRow() + fileRow()
        + '</div></div></article>';
      return ph;
    }
    var articleKind = kind === 'song' ? 'song' : kind === 'service' ? 'tatib' : 'bible';
    ph.id = 'pvPh-' + articleKind;
    var rows = articleKind === 'song' ? 3 : 5;
    var bar = '<span class="pv-ph-bar pv-ph-bar--line"></span>';
    var body = '';
    if (articleKind === 'tatib') {
      body = '<div class="entry__start"><span class="entry__start-inner">'
        + '<button type="button" class="entry__add-btn">+ Text</button>'
        + '<button type="button" class="entry__add-btn">+ Song</button>'
        + '<button type="button" class="entry__add-btn">+ Passage</button>'
        + '</span></div>'
        + '<section class="tatib__item"><h2 class="read__sec">'
        + '<span class="pv-ph-bar pv-ph-bar--entry"></span></h2>'
        + '<p class="read__sub"><span class="pv-ph-bar pv-ph-bar--sub"></span></p></section>'
        + '<section class="tatib__item"><h2 class="read__sec">'
        + '<span class="pv-ph-bar pv-ph-bar--mid"></span></h2></section>'
        + '<section class="tatib__item"><h2 class="read__sec">'
        + '<span class="pv-ph-bar pv-ph-bar--short"></span></h2></section>';
    } else {
      var verse = '';
      for (var n = 1; n <= rows; n++) {
        verse += '<p class="v"><span class="v__n">' + n + '</span>'
          + '<span class="v__text">' + (articleKind === 'song' ? bar + bar + bar : bar)
          + '</span></p>';
      }
      body = (articleKind === 'bible'
        ? '<h2 class="read__sec"><span class="pv-ph-bar pv-ph-bar--sec"></span></h2>' : '')
        + verse;
    }
    ph.innerHTML = '<article class="read" data-kind="' + articleKind + '">'
      + '<header class="read__head"><div class="read__head-top">'
      + '<p class="read__eyebrow pv-ph-eyebrow" hidden></p></div>'
      + '<div class="read__row"><h1 class="read__title">'
      + '<span class="pv-ph-name"></span> <span class="read__no pv-ph-no" hidden></span>'
      + '</h1></div></header><div class="read__body">' + body + '</div></article>';
    ph.querySelector('.pv-ph-name').textContent = data.name || 'Loading…';
    var no = ph.querySelector('.pv-ph-no');
    if (data.no) { no.textContent = data.no; no.hidden = false; }
    var eyebrow = ph.querySelector('.pv-ph-eyebrow');
    if (data.eyebrow) { eyebrow.textContent = data.eyebrow; eyebrow.hidden = false; }
    return ph;
  }
  function barFor(section) {
    var host = section === 'panel' ? panel : section === 'chapters' ? chaptersEl : stage;
    var cls = section === 'stage' ? 'pv-stagebar' : 'pv-section-bar';
    var existing = host.querySelector(':scope > .' + cls);
    if (existing) return existing;
    var bar = document.createElement('div');
    bar.className = cls;
    if (section === 'panel') bar.id = 'pvPanelBar';
    if (section === 'chapters') bar.id = 'pvChBar';
    bar.setAttribute('aria-hidden', 'true');
    host.insertBefore(bar, host.firstChild);
    return bar;
  }
  function clearBars(sections) {
    sections.forEach(function (section) {
      var host = section === 'panel' ? panel : section === 'chapters' ? chaptersEl : stage;
      var cls = section === 'stage' ? '.pv-stagebar' : '.pv-section-bar';
      var bar = host.querySelector(':scope > ' + cls);
      if (bar && !activeFetches.some(function (f) {
        return !f.done && f.bars.indexOf(section) >= 0;
      })) bar.remove();
    });
  }
  function clearStageFor(record) {
    if (activeFetches.some(function (f) {
      return f !== record && !f.done && f.writes;
    })) return;
    stage.removeAttribute('aria-busy');
    stage.classList.remove('stage--destination-placeholder');
    var ph = stage.querySelector(':scope > .pv-placeholder');
    if (ph) ph.remove();
  }
  var PENDING_CONTROLS = '.row-edit, .row-delete, [data-editor-open], '
    + '[data-editor-delete], .entry__ctrl, .entry__add-btn, .verse-add__btn';
  function setRowControls(source, disabled) {
    var row = source && source.closest ? source.closest('li') : null;
    if (!row) return;
    if (disabled) row.classList.add('gkps-pending-row');
    else row.classList.remove('gkps-pending-row');
    row.querySelectorAll(PENDING_CONTROLS).forEach(function (control) {
      if (disabled) {
        if (control.hasAttribute('data-gkps-pending-disabled')) return;
        control.setAttribute('data-gkps-pending-disabled', '1');
        control.setAttribute('aria-disabled', 'true');
        if (control.tagName === 'BUTTON' || control.tagName === 'INPUT') {
          if (!control.hasAttribute('disabled')) control.setAttribute('disabled', '');
        } else if (control.hasAttribute('tabindex')) {
          control.setAttribute('data-gkps-pending-tabindex', control.getAttribute('tabindex'));
          control.setAttribute('tabindex', '-1');
        } else {
          control.setAttribute('tabindex', '-1');
        }
      } else if (control.hasAttribute('data-gkps-pending-disabled')) {
        control.removeAttribute('data-gkps-pending-disabled');
        control.removeAttribute('aria-disabled');
        if (control.hasAttribute('disabled')) control.removeAttribute('disabled');
        if (control.hasAttribute('data-gkps-pending-tabindex')) {
          control.setAttribute('tabindex', control.getAttribute('data-gkps-pending-tabindex'));
          control.removeAttribute('data-gkps-pending-tabindex');
        } else {
          control.removeAttribute('tabindex');
        }
      }
    });
  }
  function lockItem(source) {
    if (!source || !source.setAttribute) return;
    source.setAttribute('aria-disabled', 'true');
    source.classList.add('gkps-pending-item');
    setRowControls(source, true);
  }
  function unlockItem(source) {
    if (!source || !source.removeAttribute) return;
    source.removeAttribute('aria-disabled');
    source.classList.remove('gkps-pending-item');
    setRowControls(source, false);
  }
  function cancelFetch(record) {
    record.cancelled = true;
    if (record.controller) record.controller.abort();
    record.finish(false);
  }

  function navigate(url, opts) {
    if (!url) return Promise.resolve(false);
    opts = opts || {};
    var kind = opts.kind || 'lists';
    var writes = writesStage(kind);
    if (opts.source && opts.source.getAttribute
        && opts.source.getAttribute('aria-disabled') === 'true') {
      return Promise.resolve(false);
    }
    /* The swap inside applyPage runs syncState with the drawer opening or
       closing as a side effect; that must not arm/pop the Back sentinel —
       this navigation's own history write supersedes it instead. */
    drawerNavSuppressed = true;
    if (!opts.historyTraversal) saveSearchSnapshot();

    if (writes && stageRefreshController) {
      stageRefreshController.abort();
      stageRefreshController = null;
      stageRefreshToken++;
    }
    activeFetches.slice().forEach(function (fetch) {
      if (fetch.done) return;
      /* Cancel by default. Keep the live fetch only when it writes to the
         reading page and the new click does not. */
      if (!(fetch.writes && !writes)) cancelFetch(fetch);
    });

    var resolveCompletion;
    var completion = new Promise(function (resolve) { resolveCompletion = resolve; });
    /* Spec 290: a quiet navigation is a same-page save refresh -- it fetches
       and reconciles exactly like any other, but shows no pending state. */
    var quiet = !!opts.quiet;
    var sections = quiet ? [] : sectionsFor(kind);
    var record = {
      source: opts.source, kind: kind, writes: writes, bars: sections,
      controller: typeof AbortController === 'function' ? new AbortController() : null,
      cancelled: false, done: false,
      finish: null
    };
    var resolved = kind === 'refresh' ? refreshSeed() : null;
    var seed = resolved ? resolved.data : seedFrom(opts.source, kind);
    var placeholderKind = resolved ? resolved.kind : kind;
    sections.forEach(function (section) { barFor(section); });
    if (writes && !quiet) {
      stage.setAttribute('aria-busy', 'true');
      stage.appendChild(placeholderFor(placeholderKind, seed));
      stage.classList.add('stage--destination-placeholder');
    }
    if (!quiet) lockItem(opts.source);
    activeFetches.push(record);
    if (!quiet) announce('Opening ' + (seed.name || 'page'));
    navigationGeneration++;
    var generation = navigationGeneration;

    function finish(success) {
      if (record.done) return;
      record.done = true;
      drawerNavSuppressed = false;
      /* Levels the swap opened were tracked without sentinel entries;
         arm them now that the arrived page is the current entry. A
         history traversal must not push (it would truncate Forward). */
      if (!opts.skipHistory && !opts.historyTraversal) {
        drawerStack.forEach(function (entry) {
          if (!entry.armed && drawerPrevOpen[entry.level]) {
            entry.armed = true;
            entry.url = location.pathname + location.search;
            history.pushState({gkps: true, gkpsDrawer: true, drawerLevel: entry.level,
                               url: entry.url}, '', location.href);
          }
        });
      }
      unlockItem(record.source);
      clearBars(record.bars);
      clearStageFor(record);
      activeFetches = activeFetches.filter(function (f) { return f !== record; });
      if (success && !quiet) announce((seed.name || 'Page') + ' opened');
      resolveCompletion(!!success);
    }
    record.finish = finish;
    function fail(error) {
      if (record.cancelled) { finish(false); return; }
      if (window.console && console.error) console.error('in-page navigation failed:', error);
      if (navigator.onLine && !opts.noLocationFallback) {
        finish(false);
        window.location.href = url;
        return;
      }
      finish(false);
    }
    function applyFresh(doc, freshKind) {
      if (record.cancelled || generation !== navigationGeneration) { finish(false); return false; }
      try {
        applyPage(doc, url, Object.assign({}, opts, freshKind ? {kind: freshKind} : {}));
        finish(true);
        return true;
      } catch (error) {
        fail(error);
        return false;
      }
    }
    function fromServer() {
      var init = { credentials: 'same-origin', cache: 'no-store', headers: { 'X-Requested-With': 'fetch' } };
      if (record.controller) init.signal = record.controller.signal;
      return fetch(url, init)
        .then(function (response) {
          if (!response.ok) throw new Error('HTTP ' + response.status);
          return response.text();
        })
        .then(function (html) {
          applyFresh(new window.DOMParser().parseFromString(html, 'text/html'));
        });
    }
    fromServer().catch(fail);
    return completion;
  }

  function txt(doc, sel) {
    var el = doc.querySelector(sel);
    return el ? el.textContent : '';
  }

  function restoreRequestedFocus(opts) {
    if (!opts.focusKind) return;
    var focusTarget = null;
    var scroller = panelBody;
    if (opts.focusKind === 'songbook' || opts.focusKind === 'song'
        || opts.focusKind === 'tatib') {
      var editor = '[data-editor-open="' + opts.focusKind + '"][data-editor-id="' + opts.what + '"]';
      var opener = chList.querySelector(editor) || panelBody.querySelector(editor);
      var row = opener && opener.closest('li');
      focusTarget = row && row.querySelector('a.book, a.songrow');
      if (focusTarget && chList.contains(focusTarget)) scroller = chBody;
    } else if (opts.focusKind === 'entry') {
      focusTarget = readBody.querySelector('[data-entry-pk="' + opts.what + '"]');
    } else if (opts.focusKind === 'old-item') {
      focusTarget = readBody.querySelector('[data-old-item-pk="' + opts.what + '"]');
    } else if (opts.focusKind === 'read') {
      focusTarget = document.getElementById('read');
    }
    if (!focusTarget) return;
    if (focusTarget.classList.contains('book') || focusTarget.classList.contains('songrow')) {
      revealRow(focusTarget, scroller);
      focusTarget.classList.add('row-flash');
    }
    if (focusTarget.tabIndex < 0 && !focusTarget.hasAttribute('tabindex')) {
      focusTarget.setAttribute('tabindex', '-1');
    }
    if (opts.entryKeyboardFocus
        && (opts.focusKind === 'entry' || opts.focusKind === 'old-item')) {
      focusTarget = focusTarget.querySelector('.entry__ctrl:not([disabled])') || focusTarget;
      focusTarget.classList.remove('focus-restore-quiet');
      focusTarget.focus({ preventScroll: true });
    } else if (window.gkpsFocus) window.gkpsFocus.restoreQuietly(focusTarget);
    else focusTarget.focus({ preventScroll: true });
  }

  function applyPage(doc, url, opts) {
    opts = opts || {};
    /* The arriving page is reconciled in this same task; reveal the old search
       sections before focusLandingSearch() runs, so the incoming field can take
       focus instead of being hidden by the pending-state rule. */
    stage.classList.remove('stage--destination-placeholder');
    /* Spec 290: a quiet refresh cues what changed once the reconcile settles. */
    var quietSnap = opts.quiet ? snapshotQuietRows() : null;
    var fresh = doc.documentElement.dataset;
    /* spec 220: the state being left. The landing taking focus, and handing it back
       when results open, are both transitions rather than destinations. */
    var previousHome = root.dataset.home;
    var freshMediaLibrary = doc.getElementById('railMediaLibrary');
    if (railMediaLibrary && freshMediaLibrary) {
      if (freshMediaLibrary.getAttribute('aria-current') === 'page') {
        railMediaLibrary.setAttribute('aria-current', 'page');
      } else {
        railMediaLibrary.removeAttribute('aria-current');
      }
    }
    var kind = opts.kind || 'lists';
    /* A page that has already opened a sidebar keeps those live shell controls
       while its content is replaced. */
    var bootNavState = root.dataset.nav;
    var bootChState = root.dataset.ch;
    var bootPanelFilter = opts.directBoot ? filter.value : null;
    var bootSongFilter = opts.directBoot ? songFilterEl.value : null;
    var bootPanelScroll = opts.directBoot ? panelBody.scrollTop : null;
    var bootChScroll = opts.directBoot ? chBody.scrollTop : null;
    var bootSearchValue = opts.directBoot && searchQuery ? searchQuery.value : null;
    var bootFocusId = opts.directBoot && document.activeElement
      ? document.activeElement.id : '';
    var changingMainMenu = (kind === 'rail' && opts.section !== activeSection)
      || (!opts.directBoot && kind === 'results'
          && (root.dataset.read === 'on' || root.dataset.nav !== 'closed'));
    var previousChState = root.dataset.ch;
    var previousChScroll = chBody.scrollTop;
    var currentPanelScroll = panelBody.scrollTop;
    var currentChScroll = chBody.scrollTop;
    var swapsStage = kind === 'chapter' || kind === 'song' || kind === 'service'
      || kind === 'result' || kind === 'more' || kind === 'search' || kind === 'results'
      || kind === 'refresh' || kind === 'media-library';
    /* A page opened from a second-level list -- and the in-place refresh that follows a save --
       updates the reading stage while keeping the operator's first-panel open/mini choice.
       Every server reading page is rendered with nav="open", so copying that value over a
       live collapsed state is what sprang the panel open (spec 080). */
    var stageOnly = kind === 'chapter' || kind === 'song' || kind === 'service'
      || kind === 'refresh';

    /* shared first column: books / songbooks / services */
    setTextIfChanged(panelTitleEl, txt(doc, '#panelTitle'));
    setTextIfChanged(panelFilterLabel, txt(doc, 'label[for="bookFilter"]'));
    var freshFilter = doc.querySelector('#bookFilter');
    if (freshFilter) filter.placeholder = freshFilter.getAttribute('placeholder') || '';
    reconcileChildren(panelBody, doc.querySelector('#panelBody'));
    var freshEmpty = doc.querySelector('#panelEmpty');
    if (freshEmpty) reconcileNode(panelEmpty, freshEmpty);
    var freshPanelCollapse = doc.querySelector('#panelCollapse');
    if (freshPanelCollapse) panelCollapse.setAttribute('aria-label', freshPanelCollapse.getAttribute('aria-label'));
    /* the Tata Ibadah mode switch lives in the filter strip */
    var oldMode = panel.querySelector('.panel__filter .panel__mode');
    var newMode = doc.querySelector('.panel__filter .panel__mode');
    if (newMode) {
      if (oldMode) reconcileNode(oldMode, newMode);
      else panel.querySelector('.panel__filter').appendChild(document.importNode(newMode, true));
    } else if (oldMode) {
      oldMode.parentNode.removeChild(oldMode);
    }

    /* shared second column: chapters / song list / service contents */
    setTextIfChanged(chTitleEl, txt(doc, '#chTitle'));
    setTextIfChanged(chFilterLabel, txt(doc, 'label[for="songFilter"]'));
    var freshSongFilter = doc.querySelector('#songFilter');
    if (freshSongFilter) songFilterEl.placeholder = freshSongFilter.getAttribute('placeholder') || '';
    var freshChSearch = doc.querySelector('.ch__search');
    if (freshChSearch) chSearchEl.hidden = freshChSearch.hidden;
    songEmpty.hidden = true;
    var freshChEmpty = doc.querySelector('#chEmpty');
    if (freshChEmpty) reconcileNode(songEmpty, freshChEmpty);
    var freshChCollapse = doc.querySelector('#chCollapse');
    if (freshChCollapse) chCollapse.setAttribute('aria-label', freshChCollapse.getAttribute('aria-label'));
    var freshSort = doc.querySelector('#songSort');
    if (freshSort) songSortBtn.hidden = freshSort.hidden;
    reconcileChildren(chList, doc.querySelector('#chList'));
    /* A refreshed list arrives in the server's last-modified order. Re-apply the
       operator's chosen order so a create, edit or delete cannot silently reset it. */
    applySongOrder();

    /* state */
    activeSection = fresh.section || activeSection;
    root.dataset.section = activeSection;
    if (fresh.chMode) root.dataset.chMode = fresh.chMode;

    if (changingMainMenu) {
      /* Clear only after the destination loaded and its lists were swapped in.
         The input events reapply each filter and hide its clear control. */
      [filter, songFilterEl].forEach(function (input) {
        input.value = '';
        input.dispatchEvent(new window.Event('input', { bubbles: true }));
      });
    }

    if (swapsStage) {
      root.dataset.read = fresh.read;
      root.dataset.home = fresh.home;
      if (!stageOnly) {
        root.dataset.nav = opts.directBoot ? bootNavState : fresh.nav;
      }
      /* The second-level pane still follows the arriving page: a service opened from the
         first-level panel has to bring its contents with it, and for a chapter or song
         opened from the list the arriving value already matches the live one (spec 088). */
      root.dataset.ch = opts.directBoot ? bootChState : fresh.ch;
      /* Spec 320: a stage swap replaces the nodes, so a cue on the old stage
         node must go with it. A stage-only refresh (refreshStageOnly) keeps
         the running cue; a swap releases it. */
      releaseTargetCue();
      reconcileChildren(stage, doc.querySelector('.stage'));
      refreshStageRefs();
      if (kind === 'results' && fresh.home !== 'results' && searchQuery) {
        var freshSearch = doc.querySelector('#searchQuery');
        searchQuery.value = freshSearch ? freshSearch.value : '';
      }
      rebindStageControls();
    } else if (kind === 'rail') {
      /* section switch: the lists move to the target section; the stage keeps
         whatever it shows (mockup: setSection + openPanel) */
      if (root.dataset.ch === 'open') closeChapters();
      reconcileChildren(chList, document.createDocumentFragment());
      root.dataset.ch = 'closed';
      root.dataset.nav = fresh.nav || 'open';
    } else if (kind === 'mode') {
      /* Only the first list changes modes. Keep the entry pane as it was,
         including a deliberately closed pane, its filter, and its scroll. */
      root.dataset.nav = fresh.nav || root.dataset.nav;
      root.dataset.ch = previousChState;
      applySongFilter(songFilterEl.value);
      chBody.scrollTop = previousChScroll;
      applyFilter(filter.value);
      var currentService = panelBody.querySelector('.book[aria-current="true"]');
      if (currentService && currentService.closest('.is-hidden')) {
        filter.value = '';
        filter.dispatchEvent(new window.Event('input', { bubbles: true }));
      }
    } else if (kind === 'sync') {
      root.dataset.nav = fresh.nav || 'open';
      root.dataset.ch = fresh.ch || root.dataset.ch;
    } else if (kind === 'bible-book') {
      /* Changing books replaces the chapter list, not the operator's mini/open panel choice. */
      root.dataset.ch = fresh.ch || root.dataset.ch;
    } else {
      root.dataset.nav = fresh.nav || root.dataset.nav;
      root.dataset.ch = fresh.ch || root.dataset.ch;
    }
    if (opts.backgroundRefresh) {
      root.dataset.nav = bootNavState;
      root.dataset.ch = bootChState;
    }

    /* On a phone the drawers cover the page, so arriving somewhere closes them;
       a rail switch is the exception — the menu stays under its section list. */
    if (mqNarrow.matches) {
      if (kind === 'rail') {
        root.dataset.rail = 'open';
        root.dataset.ch = 'closed';     /* a service offers no contents level here */
      } else if (swapsStage) {
        root.dataset.rail = 'closed';
        root.dataset.nav = 'closed';
        root.dataset.ch = 'closed';
      }
      syncState();
    }

    /* Sidebar add controls sit outside the scrollable row containers. Reconcile
       them in their fixed toolbars, inserting only when the destination adds one
       and removing only when its section has none. */
    /* The mode toggle belongs to the Tata Ibadah toolbar only. Syncing the toolbar's
       labels was not enough: on the home -> section path the button itself was absent,
       so the section's toggle never appeared and the collapse sat in its place. */
    (function () {
      var toolbarEl = document.querySelector('.panel__filter');
      if (!toolbarEl) return;
      var live = document.getElementById('tatibMode');
      var fresh = doc.querySelector('#tatibMode');
      if (fresh && !live) {
        toolbarEl.insertBefore(fresh.cloneNode(true), toolbarEl.firstChild);
        live = document.getElementById('tatibMode');
      } else if (live && !fresh) {
        live.parentNode.removeChild(live);
        live = null;
      } else if (live && fresh) {
        ['href', 'aria-label', 'title', 'hidden'].forEach(function (attr) {
          if (fresh.hasAttribute(attr)) live.setAttribute(attr, fresh.getAttribute(attr));
          else live.removeAttribute(attr);
        });
        reconcileNode(live, fresh);
      }
      /* One deterministic order, whatever the swap left behind: the mockup's
         [field, toggle, collapse]. Appending each in turn re-parents them. */
      [toolbarEl.querySelector('.filter-box'), live,
       document.getElementById('panelCollapse')].forEach(function (el) {
        if (el && el.parentNode) el.parentNode.appendChild(el);
      });
    })();
    var panelEl = document.getElementById('panel');
    var panelFilter = panelEl && panelEl.querySelector('.panel__filter');
    var oldPanelAdd = document.getElementById('panelAdd');
    var freshPanelAdd = doc.querySelector('#panelAdd');
    if (oldPanelAdd && !freshPanelAdd) oldPanelAdd.remove();
    else if (freshPanelAdd && panelFilter && panelFilter.parentNode) {
      var panelAdd = oldPanelAdd
        ? reconcileNode(oldPanelAdd, freshPanelAdd)
        : document.importNode(freshPanelAdd, true);
      var panelAddBefore = panelFilter.nextSibling;
      if (panelAdd !== panelAddBefore) panelFilter.parentNode.insertBefore(panelAdd, panelAddBefore);
    }
    var chTop = document.querySelector('.ch__top');
    var oldChAdd = document.querySelector('.ch__add');
    var freshChAdd = doc.querySelector('.ch__add');
    if (oldChAdd && !freshChAdd) oldChAdd.remove();
    else if (freshChAdd && chTop && chTop.parentNode) {
      var chAdd = oldChAdd ? reconcileNode(oldChAdd, freshChAdd)
        : document.importNode(freshChAdd, true);
      var chAddBefore = chTop.nextSibling;
      if (chAdd !== chAddBefore) chTop.parentNode.insertBefore(chAdd, chAddBefore);
    }
    /* the Tata Ibadah reorder strip: created and dropped with the section that owns it,
       right below the filter where the sidebar does not scroll */
    var oldChOrder = document.querySelector('.ch__reorder');
    var freshChOrder = doc.querySelector('.ch__reorder');
    if (oldChOrder && !freshChOrder) oldChOrder.remove();
    else if (freshChOrder && chTop && chTop.parentNode) {
      var chOrder = oldChOrder ? reconcileNode(oldChOrder, freshChOrder)
        : document.importNode(freshChOrder, true);
      var chOrderBefore = chTop.nextSibling;
      if (chOrder !== chOrderBefore) chTop.parentNode.insertBefore(chOrder, chOrderBefore);
    }

    syncBibleSidebar();
    bindPanelTiles();
    bindPanelTips();
    bindChRows();
    if (opts.directBoot) {
      filter.value = bootPanelFilter;
      songFilterEl.value = bootSongFilter;
      filter.dispatchEvent(new window.Event('input', {bubbles: true}));
      songFilterEl.dispatchEvent(new window.Event('input', {bubbles: true}));
      panelBody.scrollTop = bootPanelScroll;
      chBody.scrollTop = bootChScroll;
      if (bootFocusId) {
        var bootFocusTarget = document.getElementById(bootFocusId);
        if (bootFocusTarget) bootFocusTarget.focus({preventScroll: true});
      }
    }

    if (!changingMainMenu) {
      applyFilter(filter.value);
      applySongFilter(songFilterEl.value);
    }
    panelBody.scrollTop = currentPanelScroll;
    chBody.scrollTop = currentChScroll;
    if (quietSnap) applyQuietChanges(quietSnap);
    /* A reorder flashes only the grabbed row on the stage; survive a quiet
       refresh that would otherwise strip the cue from the unchanged entry. */
    if (quietSnap && window.__reorderFlashPk != null) {
      var reorderPk = window.__reorderFlashPk;
      window.__reorderFlashPk = null;
      var reorderBody = document.getElementById('readBody') || readBody;
      var reorderSection = reorderBody
        .querySelector('.tatib__item--entry[data-entry-pk="' + reorderPk + '"]');
      if (!reorderSection) reorderSection = reorderBody
        .querySelector('[data-entry-pk="' + reorderPk + '"]');
      if (reorderSection) {
        reorderSection.classList.remove('tatib__flash');
        void reorderSection.offsetWidth;
        reorderSection.classList.add('tatib__flash');
      }
    }

    pageState = readPageState();
    if (swapsStage) {
      stageInfo = { tile: pageState.tileName, chapter: pageState.chapter,
                    song: pageState.songId, url: url };
    }
    decorateChapters();
    markRailTile();
    syncState();
    updateChInds();
    /* spec 220: the landing takes focus wherever it is painted, and hands it back as
       soon as results open. A background refresh is left alone: the operator may be
       typing into a sidebar filter, and a save must not take the caret from them. */
    if (!opts.backgroundRefresh) {
      if (fresh.home === 'landing' && previousHome !== 'landing') focusLandingSearch();
      else if (fresh.home === 'results' && previousHome === 'landing') handFocusBackFromLanding();
    }
    window.requestAnimationFrame(updateChInds);

    if (fresh.home === 'results') railSearch.setAttribute('href', url);
    document.title = doc.title;
    syncVisibleBibleTitle();
    /* Only a write that actually lands supersedes the drawer sentinels:
       Back from the arrived page then goes to the page before the drawer,
       never to a sentinel. Kinds that write nothing (rail switches,
       bible-book, sync) keep the stack — levels their swap opened are
       tracked in it and armed when the navigation finishes. */
    var drawerClearStack = function () {
      drawerStack = [];
      drawerInertTop = 0;
      drawerInertUrl = null;
    };
    if (opts.replaceUrl) {
      history.replaceState({gkps: true, url: url, kind: kind}, '', url);
      drawerClearStack();
    } else if (!opts.skipHistory) {
      var pushes = ['chapter', 'song', 'service', 'result', 'search', 'results',
                    'media-library'];
      if (pushes.indexOf(kind) !== -1) {
        history.pushState({gkps: true, url: url, kind: kind,
          searchId: fresh.home === 'results' ? searchId() : null}, '', url);
        drawerClearStack();
      } else if (kind === 'more') {
        history.replaceState({gkps: true, url: url, kind: 'search',
          searchId: history.state && history.state.searchId || searchId()}, '', url);
        drawerClearStack();
      }
    }
    if (fresh.home === 'results' && (kind === 'search' || kind === 'results')
        && !opts.skipHistory) {
      try { sessionStorage.setItem(SEARCH_LAST, history.state.searchId); } catch (error) {}
    }
    if (fresh.home === 'results' && opts.directBoot) {
      if (!history.state || !history.state.searchId) {
        history.replaceState({gkps: true, url: url, kind: 'search',
          searchId: searchId()}, '', url);
      }
      try { sessionStorage.setItem(SEARCH_LAST, history.state.searchId); } catch (error) {}
    }

    /* Anything the arriving page carries and another script owns -- the project
       button, for one -- needs its hook run again: the swap replaced the node the
       earlier binding sat on, which is how a control can be present on a deep link
       and dead on the path a person actually clicks through. */
    document.dispatchEvent(new CustomEvent('shell:page', {detail: {url: url, kind: kind}}));
    scheduleIdleCollapse();

    /* per-kind endings */
    if (kind === 'rail') {
      restoreCurrentPath(opts.section);
    }
    if (kind === 'mode') {
      var modeCurrent = panelBody.querySelector('.book[aria-current="true"]');
      if (modeCurrent) window.requestAnimationFrame(function () {
        if (document.contains(modeCurrent)) ensureVisible(modeCurrent, panelBody, 8);
      });
    }
    if (kind === 'sync') {
      revealCurrent(stageAnchor());
      if (root.dataset.nav === 'closed') {
        var syncRow = chList.querySelector('[aria-current="true"]');
        if (syncRow) syncRow.focus({ preventScroll: true });
        else chCollapse.focus({ preventScroll: true });
      }
    }
    if (kind === 'chapter' || kind === 'song' || kind === 'service') {
      if (kind === 'song' && mqNarrow.matches) closeChapters(false);
      var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
      window.scrollTo({ top: 0, behavior: reduce ? 'auto' : 'smooth' });
      if (kind === 'service') {
        /* An item-level Tata Ibadah result opens the service at its anchor
           (#ti-<anchor>). The contents row is a quicklink that is never selected:
           centre it in its list, then cue the stage entry it points at (spec 320). */
        var itemAnchor = anchorFromUrl(url);
        if (itemAnchor) {
          revealCurrent(itemAnchor);
          if (isNewTargetArrival(targetArrivalKey(itemAnchor))) {
            jumpTatibItem('ti-' + itemAnchor);
          }
        }
      }
      if (kind === 'chapter' || kind === 'song') {
        if (isNewTargetArrival(targetArrivalKey(null))) revealVerseTargets();
      }
    }
    if (kind === 'result') {
      var resultAnchor = anchorFromUrl(url);
      revealCurrent(resultAnchor || stageAnchor());
      if (resultAnchor) {
        /* An item-level Tata Ibadah result carries #ti-<anchor>: cue the stage
           entry it names, never its contents quicklink (spec 320 FR-006). */
        if (isNewTargetArrival(targetArrivalKey(resultAnchor))) {
          jumpTatibItem('ti-' + resultAnchor);
        }
      } else if (isNewTargetArrival(targetArrivalKey(null))) {
        revealVerseTargets();
      }
    }
    /* A deleted row hands focus to its neighbour itself (entries.js), so the
       restore here stays out of that path: deferFocus marks it. */
    if ((kind === 'lists' || kind === 'refresh') && opts.focusKind
        && !(kind === 'refresh' && opts.deferFocus)) {
      restoreRequestedFocus(opts);
    }
    if (kind === 'search') {
      window.scrollTo({ top: 0, behavior: 'auto' });
    }
    if (fresh.home === 'results') {
      var restoreId = opts.restoreSearchId || opts.skipHistory
        && history.state && history.state.searchId;
      if (!opts.backgroundRefresh && !restoreSearchSnapshot(restoreId)) {
        window.scrollTo({top: kind === 'more' ? window.scrollY : 0, behavior: 'auto'});
      }
      if (opts.directBoot && bootSearchValue !== null && searchQuery) {
        searchQuery.value = bootSearchValue;
        searchQuery.dispatchEvent(new window.Event('input', {bubbles: true}));
      }
      saveSearchSnapshot();
    }
    return true;
  }

  /* results and "Show more" open in place too */
  function bindStageExtras() {
    if (!stage || stage.dataset.stageClicksBound) return;
    stage.dataset.stageClicksBound = 'true';
    stage.addEventListener('click', function (event) {
      var more = event.target.closest('.result-more');
      if (more && stage.contains(more)) {
        event.preventDefault();
        more.setAttribute('aria-disabled', 'true');
        more.classList.add('gkps-pending-item');
        navigate(more.href, { kind: 'more' });
        return;
      }
      var filterTrig = event.target.closest('#searchFilterTrigger');
      if (filterTrig && stage.contains(filterTrig)) {
        var sheet = document.getElementById('searchFilterSheet');
        if (sheet && typeof sheet.showModal === 'function') sheet.showModal();
        return;
      }
      var corpusBtn = event.target.closest('[data-corpus-filter]');
      if (corpusBtn && stage.contains(corpusBtn) && !corpusBtn.disabled) {
        var nextType = corpusBtn.dataset.corpusFilter || 'all';
        var curQ = (searchQuery && searchQuery.value.trim()) || new URLSearchParams(location.search).get('q') || '';
        if (curQ) {
          var nextUrl = '/search?q=' + encodeURIComponent(curQ) + (nextType !== 'all' ? '&type=' + encodeURIComponent(nextType) : '');
          navigate(nextUrl, { kind: 'results' });
        }
        return;
      }
      var row = event.target.closest('.result-row');
      if (row && stage.contains(row)) {
        event.preventDefault();
        var rowKind = row.dataset.kind === 'songs' ? 'song'
          : row.dataset.kind === 'tatib' ? 'service'
          : row.dataset.kind === 'bible' || row.dataset.kind === 'passage' ? 'chapter'
          : 'result';
        navigate(row.href, { kind: rowKind, source: row });
      }
    });
    var filterSheet = document.getElementById('searchFilterSheet');
    if (filterSheet) {
      filterSheet.addEventListener('click', function (event) {
        if (event.target === filterSheet || event.target.closest('#searchFilterSheetClose')) {
          filterSheet.close();
          return;
        }
        var opt = event.target.closest('[data-corpus-filter]');
        if (opt && !opt.disabled) {
          var nextType = opt.dataset.corpusFilter || 'all';
          var curQ = (searchQuery && searchQuery.value.trim()) || new URLSearchParams(location.search).get('q') || '';
          filterSheet.close();
          if (curQ) {
            var nextUrl = '/search?q=' + encodeURIComponent(curQ) + (nextType !== 'all' ? '&type=' + encodeURIComponent(nextType) : '');
            navigate(nextUrl, { kind: 'results' });
          }
        }
      });
    }
    stage.addEventListener('submit', function (event) {
      var form = event.target.closest('#globalSearch, [data-placeholder-search]');
      if (!form || !stage.contains(form)) return;
      var input = form.querySelector('.search-home__input') || searchQuery;
      var query = input ? input.value.trim() : '';
      if (!query) {
        event.preventDefault();
        navigate('/', {kind: 'results'});
        return;
      }
      input.value = query;
      event.preventDefault();
      var action = form.getAttribute('action') || '/search';
      var curType = new URLSearchParams(location.search).get('type')
        || (document.getElementById('searchResults') && document.getElementById('searchResults').dataset.activeType)
        || 'all';
      var qs = '?q=' + encodeURIComponent(query) + (curType && curType !== 'all' ? '&type=' + encodeURIComponent(curType) : '');
      navigate(action + qs, { kind: 'search' });
    });
  }
  bindStageExtras();

  /* A phone boots into the page, not into a drawer: the server rendered the
     desktop's open panel, and at this width that is a drawer over everything. */
  if (mqNarrow.matches) {
    root.dataset.rail = 'closed';
    root.dataset.nav = 'closed';
    root.dataset.ch = 'closed';
    syncState();
  }

  /* ---------- Escape closes the sidebar that holds keyboard focus ---------- */
  function focusedSidebar() {
    var active = document.activeElement;
    if (!active || !active.closest) return null;
    if (active.closest('#chapters')) return 'chapters';
    if (active.closest('#panel')) return 'panel';
    return null;
  }

  document.addEventListener('keydown', function (event) {
    if (event.key !== 'Escape') return;
    /* an open modal (the editors' <dialog>) is the innermost layer: the browser
       closes it and the keypress must stop there, or Esc also closes the sidebar
       behind it (review report) */
    if (document.querySelector('dialog[open]')) return;
    if (mqOverlay.matches) {
      /* below 1272px the drawer stack is one layer: Escape takes all of it
         (spec 138 / R14), however many levels it is. */
      closeAllPanels();
      closeRail();
      panelOwner().focus();
      return;
    }
    /* above 1272px the two sidebars are two levels and only the focused one
       closes (spec 290); the page keeps its other sidebar. A rail tile, the
       stage or the body are navigation, not a sidebar.
       The Bible's book sidebar minimizes instead: Escape backs out one state,
       open -> mini (spec 319), the same way its collapse chevron does. Other
       sections' first lists have no mini state and still close. From mini the
       next Escape closes it. */
    var sidebar = focusedSidebar();
    if (sidebar === 'chapters') {
      closeChapters(false);
      panelOwner().focus();
    } else if (sidebar === 'panel') {
      if (activeSection === 'alkitab' && root.dataset.nav === 'open') {
        miniPanel();
      } else {
        closePanel();
      }
      panelOwner().focus();
    }
  });

  /* ---------- Ctrl+A in a sidebar filter selects the reading stage (spec 318) ----------
     The sidebar filters (#bookFilter, #songFilter) select text only by hand inside
     them: a drag selects and copies the dragged span, typing replaces it. Ctrl+A /
     Cmd+A pressed while one of them holds focus leaves the field and takes the
     reading stage's text instead — the same selection as Ctrl+A from the stage. */
  document.addEventListener('keydown', function (event) {
    if (!(event.ctrlKey || event.metaKey) || event.altKey || event.shiftKey) return;
    if ((event.key || '').toLowerCase() !== 'a') return;
    var target = event.target;
    if (!target || !target.matches || !target.matches('input, textarea')) return;
    if (!target.closest('#panel, #chapters')) return;
    event.preventDefault();
    target.blur();
    var sel = window.getSelection ? window.getSelection() : null;
    if (sel) sel.removeAllRanges();
    document.execCommand('selectAll');
  });

  /* ---------- search: any non-empty query runs, in place ---------- */
  /* ---------- clear controls: one per search / filter field ----------
     Shown only while the field holds something; clearing fires the field's own
     input event (so a filter re-applies) and leaves focus in the field. */
  function bindFieldClear(box) {
    var input = box.querySelector('input');
    var clear = box.querySelector('.field-clear');
    if (!input || !clear || clear.dataset.bound) return;
    clear.dataset.bound = 'true';
    var label = input.id ? document.querySelector('label[for="' + input.id + '"]') : null;
    var text = label ? label.textContent.trim() : '';
    text = text.replace(/^Filter\s+/i, '').replace(/^Search\b.*$/i, 'search');
    clear.setAttribute('aria-label', text ? 'Clear ' + text : 'Clear this field');
    function sync() { clear.hidden = input.value === ''; }
    clear.addEventListener('click', function () {
      if (input.value === '') return;
      input.value = '';
      sync();
      input.dispatchEvent(new window.Event('input', { bubbles: true }));
      input.focus();
    });
    ['input', 'change', 'search'].forEach(function (ev) { input.addEventListener(ev, sync); });
    sync();
  }
  function bindFieldClears() {
    document.querySelectorAll('.filter-box, .search-home__form').forEach(bindFieldClear);
  }
  bindFieldClears();

  function bindSearchForm() {
    /* The stable stage owns submit handling, so a reconciled form cannot retain
       stale closures or accumulate one listener per navigation. */
    bindStageExtras();
  }
  bindSearchForm();
  /* The result snapshot belongs to this tab. A direct search URL replaces its
     latest search; the logo deliberately does not erase it. */
  if (root.dataset.home === 'results') {
    if (!history.state || !history.state.searchId) {
      history.replaceState({gkps: true, url: location.pathname + location.search,
        kind: 'search', searchId: searchId()}, '', location.href);
    }
    saveSearchSnapshot();
    try { sessionStorage.setItem(SEARCH_LAST, history.state.searchId); } catch (error) {}
  }
  function lastSearchSnapshot() {
    var id = null;
    try { id = sessionStorage.getItem(SEARCH_LAST); } catch (error) {}
    var snapshot = id && readSearchSnapshot(id);
    return snapshot && /^\/search\/?\?q=/.test(snapshot.url)
      ? {id: id, snapshot: snapshot} : null;
  }
  var initialLast = lastSearchSnapshot();
  railSearch.setAttribute('href', initialLast ? initialLast.snapshot.url : '/');

  function openSearch(event) {
    event.preventDefault();
    var last = lastSearchSnapshot();
    navigate(last ? last.snapshot.url : '/', {kind: 'results', source: railSearch,
      restoreSearchId: last && last.id});
  }
  railSearch.addEventListener('click', openSearch);
  if (railMediaLibrary) railMediaLibrary.addEventListener('click', function (event) {
    event.preventDefault();
    navigate(railMediaLibrary.getAttribute('href'),
             {kind: 'media-library', source: railMediaLibrary});
  });
  var railLogo = document.querySelector('.rail__logo');
  if (railLogo) railLogo.addEventListener('click', function (event) {
    event.preventDefault();
    navigate('/', {kind: 'results', replaceUrl: true});
  });

  function rebindStageControls() {
    restoreSelectedEdition();
    bindLangLinks();
    bindSearchForm();
    bindFieldClears();
    bindStageExtras();
  }

  function refreshStageOnly(targetUrl) {
    if (stageRefreshController) stageRefreshController.abort();
    stageRefreshController = typeof AbortController === 'function' ? new AbortController() : null;
    var controller = stageRefreshController;
    var token = ++stageRefreshToken;
    var navGen = navigationGeneration;
    var init = {
      credentials: 'same-origin',
      cache: 'no-store',
      headers: { 'X-Requested-With': 'fetch' }
    };
    if (controller) init.signal = controller.signal;
    return fetch(targetUrl, init).then(function (response) {
      if (!response.ok) throw new Error('HTTP ' + response.status);
      return response.text();
    }).then(function (html) {
      if (controller && stageRefreshController === controller) stageRefreshController = null;
      if (token !== stageRefreshToken || navGen !== navigationGeneration) return false;
      if (activeFetches.some(function (f) { return !f.done && f.writes; })) return false;
      if (!stageInfo || stageInfo.url !== targetUrl || stageSection() !== 'tatib') return false;
      var doc = new window.DOMParser().parseFromString(html, 'text/html');
      var freshStage = doc.querySelector('.stage');
      if (!freshStage) return false;
      var quietSnap = snapshotQuietRows();
      /* Spec 320: a stage refresh keeps any target cue running; the target
         controller, not the reconciler, owns it. */
      reconcileChildren(stage, freshStage);
      refreshStageRefs();
      if (quietSnap) applyQuietChanges(quietSnap);
      rebindStageControls();
      document.dispatchEvent(new CustomEvent('shell:page', {
        detail: { url: targetUrl, kind: 'refresh', preserveSidebar: true }
      }));
      return true;
    }).catch(function () {
      if (controller && stageRefreshController === controller) stageRefreshController = null;
      return false;
    });
  }

  /* A sidebar editor saved something: re-render the page's regions in place, so
     every list, the panel selection and the reading stage agree again. */
  document.addEventListener('editor:saved', function (event) {
    /* Spec 323 FR-015: a saved change here reaches the same-browser surfaces at once —
       the update message the reorder drag already sends (dock/R13, spec 195). */
    if (window.gkpsDisplay && window.gkpsDisplay.changed) {
      try { window.gkpsDisplay.changed(); } catch (e) { /* no display module on this page */ }
    }
    /* A generate slot is validated, not saved (spec 167): nothing on the page changed,
       and re-reading it would replace the modal the operator is working in. */
    if (event.detail && event.detail.slotEntry) return;
    /* Specs 209/234: a newly created Tata Ibadah is the destination, dated or template.
       Both open through the shell's own navigation -- one fetch, no document reload. The
       arriving page supplies the child pane; `service` keeps the operator's panel choice.
       A template carries ?mode=template so its own list and mode button agree. */
    if (event.detail && event.detail.kind === 'tatib' && event.detail.created
        && (event.detail.record_kind === 0 || event.detail.record_kind === 1)) {
      var bornUrl = '/tatib/' + event.detail.id + '/'
        + (event.detail.record_kind === 1 ? '?mode=template' : '');
      var tatibCreateUpdate = navigate(bornUrl, {kind: 'service', forceServer: true})
        .then(function (ok) {
          /* The restored focus belongs to the lists/refresh kinds only; a create opens with
             `service`, so restore it here the same way the refresh path does (spec 025). */
          if (ok) restoreRequestedFocus({focusKind: 'tatib', what: event.detail.id});
          return ok;
        });
      event.detail.viewUpdate = tatibCreateUpdate;
      return;
    }
    /* Spec 225: a newly created songbook or song opens as its row would -- the
       songbook becomes current with its song list open, the song goes on the
       reading stage. Both use the shell's own navigation, so neither reloads. */
    if (event.detail && event.detail.created
        && (event.detail.kind === 'songbook' || event.detail.kind === 'song')) {
      var bornHref = event.detail.kind === 'songbook'
        ? '/songs/book/' + event.detail.id + '/'
        : '/songs/' + event.detail.id + '/';
      var songCreateUpdate = navigate(bornHref, {
        kind: event.detail.kind === 'songbook' ? 'lists' : 'song',
        forceServer: true
      }).then(function (ok) {
        /* The saved row keeps the quiet focus a normal save restores (spec 025);
           a stage-opening kind does not do that on its own (as in spec 209). */
        if (ok) restoreRequestedFocus({
          focusKind: event.detail.kind, what: event.detail.id
        });
        return ok;
      });
      event.detail.viewUpdate = songCreateUpdate;
      return;
    }
    /* In-page navigation does not change location. Refresh the section that
       supplied the visible sidebar; if the reader is in another section, keep
       its stage by swapping only the lists (and silently refresh an open service/template
       stage in place after a same-tab song edit so its lyrics and version stay current). */
    var searchResultsOpen = root.dataset.home === 'results';
    var stageMatchesSection = readKind() && stageSection() === activeSection;
    var currentSongbook = activeSection === 'kidung' && root.dataset.ch === 'open'
      ? panelBody.querySelector('.book[aria-current="true"]') : null;
    var url = searchResultsOpen ? location.pathname + location.search
      : stageMatchesSection ? stageInfo.url
      : currentSongbook ? currentSongbook.getAttribute('href')
        : panelOwner().getAttribute('href');
    var refreshOptions = {
      kind: searchResultsOpen || stageMatchesSection ? 'refresh' : 'lists',
      what: event.detail && (event.detail.focusId || event.detail.id),
      focusKind: event.detail && (event.detail.focusKind || event.detail.kind),
      entryKeyboardFocus: !!(event.detail && event.detail.entryKeyboardFocus),
      deferFocus: !!(event.detail && event.detail.deferFocus),
      backgroundRefresh: true,
      /* Spec 290: the save refreshed in place -- no destination pending state. */
      quiet: true,
      skipHistory: true
    };
    /* Show the just-saved server state immediately: waiting for a second read here
       delayed editor feedback and could leave the pane showing the previous page. */
    var viewUpdate = navigate(url, Object.assign({}, refreshOptions, {
      forceServer: true,
      noLocationFallback: !!(event.detail && event.detail.noLocationFallback)
    }));
    var stageRead = document.getElementById('read');
    var stagePageKind = stageRead && stageRead.dataset.pageKind;
    if (!searchResultsOpen && !stageMatchesSection
        && event.detail && event.detail.kind === 'song'
        && stageSection() === 'tatib' && stageInfo && stageInfo.url
        && (stagePageKind === 'service' || stagePageKind === 'template' || stagePageKind === 'tatib')) {
      viewUpdate = Promise.all([viewUpdate, refreshStageOnly(stageInfo.url)])
        .then(function (results) { return results[0] === true && results[1] === true; });
    }
    if (event.detail) event.detail.viewUpdate = viewUpdate;
  });

  /* Sidebar deletes (spec 190, 221): the editor flow asks the shell where the
     stage is and, when the deleted record was the one on stage, swaps to the
     parent list in the nothing-open state, replacing the history entry. */
  window.gkpsStage = function () {
    return { section: stageSection(), tile: stageInfo.tile,
             song: stageInfo.song, url: stageInfo.url };
  };
  window.gkpsNavigate = function (url, opts) { return navigate(url, opts); };
  document.addEventListener('shell:sidebar-delete', function () {
    var books = panelBody.querySelectorAll('.book').length;
    paintListEmpty(panelEmpty, books > 0, books);
    if (activeSection !== 'alkitab') {
      var rows = chList.querySelectorAll('.songrow').length;
      paintListEmpty(songEmpty, rows > 0 || chList.querySelectorAll('.toc__eos').length > 0,
                     rows);
    }
  });

  /* The target verses of the stage: the edition block on screen for a chapter,
     the lyric body for a song. A hidden edition has no visible target. */
  function visibleTargets() {
    if (!readBody) return [];
    var scope = readBody;
    var blocks = readBody.querySelectorAll('.read__ed');
    if (blocks.length) {
      scope = null;
      [].forEach.call(blocks, function (block) {
        if (!scope && !block.hidden) scope = block;
      });
      if (!scope) return [];
    }
    return [].slice.call(scope.querySelectorAll('[data-search-target="true"]'));
  }
  /* Bring a target range into view, then cue every visible target together. */
  function revealVerseTargets() {
    var targets = visibleTargets();
    if (!targets.length) return;
    revealSearchTarget(targets[0]);
    startTargetCue(targets);
  }

  /* ---------- reveal search targets ---------- */
  function revealSearchTarget(target) {
    target.scrollIntoView({ block: 'start', behavior: 'instant' });
    /* sidebars push the reading width while their transition runs; re-anchor
       after wrapping settles, or a verse can drift offscreen */
    window.setTimeout(function () {
      if (root.dataset.read === 'on' && document.contains(target)) {
        target.scrollIntoView({ block: 'start', behavior: 'instant' });
      }
    }, transitionDurationMs() + 60);
  }

  /* Spec 136: a browser that still holds the retired library drops it here — the service
     worker with its shell cache, and the IndexedDB store nothing reads any more. */
  function retireOfflineLibrary() {
    if (navigator.serviceWorker && navigator.serviceWorker.getRegistrations) {
      navigator.serviceWorker.getRegistrations().then(function (registrations) {
        registrations.forEach(function (registration) { registration.unregister(); });
      }).catch(function () { /* nothing to retire */ });
    }
    if (window.caches && caches.keys) {
      caches.keys().then(function (keys) {
        keys.filter(function (key) { return key.indexOf('gkps-public-shell-') === 0; })
          .forEach(function (key) { caches.delete(key); });
      }).catch(function () { /* no cache storage */ });
    }
    if (window.indexedDB && indexedDB.deleteDatabase) {
      try { indexedDB.deleteDatabase('gkps-public-library'); } catch (error) { /* none */ }
    }
  }
  retireOfflineLibrary();

  /* ---------- the backdrop sheet + hold (spec 296) ------------------------
     One bottom sheet for phone row actions. A hold (500 ms, coarse pointers
     only) arms it; meaningful movement cancels into scroll, and the release
     after a fired hold never also triggers the row's tap. Actions run the
     row's own existing buttons, so editor/delete/preview flows are reused. */
  var sheetEl = document.getElementById('actionSheet');
  var sheetTitleEl = document.getElementById('sheetTitle');
  var sheetSubEl = document.getElementById('sheetSub');
  var sheetActionsEl = document.getElementById('sheetActions');
  var mqCoarse = window.matchMedia('(pointer: coarse)');
  var sheetOpener = null;
  var suppressNextClick = false;
  var suppressTimer = null;
  function armClickSuppression(ms) {
    suppressNextClick = true;
    if (suppressTimer) clearTimeout(suppressTimer);
    /* The events being swallowed follow their pointerup within a frame or
       two — or, on the owner's phone, after a synthesized-click delay of
       a few hundred ms. Time-boxing matters: if a browser eats them
       outright (the first-click-after-dialog behaviour), an unbounded
       flag stays armed and swallows the user's next deliberate tap. A
       fresh pointerdown also disarms (see the document handler below), so
       a longer window here only ever eats synthesized events. */
    suppressTimer = setTimeout(function () { suppressNextClick = false; },
                               typeof ms === 'number' ? ms : 250);
  }

  /* Animated close (owner review): play the exit motion, then close for
     real. The token invalidates a pending exit if the sheet reopens
     mid-close; reduced-motion users get the instant close. */
  var sheetCloseToken = 0;
  var sheetReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
  function closeSheet() {
    if (!sheetEl || !sheetEl.open) return;
    if (sheetReducedMotion.matches || sheetEl.classList.contains('closing')) {
      if (sheetReducedMotion.matches) sheetEl.close();
      return;
    }
    sheetEl.classList.add('closing');
    var token = ++sheetCloseToken;
    setTimeout(function () {
      if (token !== sheetCloseToken) return;
      sheetEl.classList.remove('closing');
      if (sheetEl.open) sheetEl.close();
    }, 200);
  }
  function openSheet(spec) {
    if (!sheetEl || !spec) return;
    sheetCloseToken++;
    sheetEl.classList.remove('closing');
    sheetTitleEl.textContent = spec.title || '';
    if (spec.sub) { sheetSubEl.textContent = spec.sub; sheetSubEl.hidden = false; }
    else sheetSubEl.hidden = true;
    sheetActionsEl.textContent = '';
    (spec.actions || []).forEach(function (action) {
      var btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'sheet__action' + (action.danger ? ' sheet__action--danger' : '');
      btn.setAttribute('data-sheet-action', action.kind || '');
      if (action.disabled) btn.disabled = true;
      if (action.iconSvg) btn.innerHTML = action.iconSvg;
      var label = document.createElement('span');
      label.textContent = action.label;
      btn.appendChild(label);
      var firedAction = false;
      function fireAction() {
        if (firedAction || btn.disabled) return;
        firedAction = true;
        /* A deliberate press supersedes any pending release-click
           suppression: run() clicks a source button, and the capture-phase
           swallow would otherwise eat that synthetic click too. */
        suppressNextClick = false;
        if (suppressTimer) { clearTimeout(suppressTimer); suppressTimer = null; }
        var run = action.run;
        closeSheet();
        if (run) run();
      }
      btn.addEventListener('click', fireAction);
      btn._fireAction = fireAction;
      /* Some mobile browsers spend the first tap after a modal dialog
         opens on dialog focus and deliver no click for it — the same
         behaviour behind the backdrop needing two taps. A clean touch
         press (down and up on this button, without scrolling) fires the
         action on the press itself; firedAction makes the click that
         follows a normally delivered tap a no-op. Mouse and keyboard
         activation keep the plain click path. */
      var pressX = 0, pressY = 0, pressed = false;
      btn.addEventListener('pointerdown', function (event) {
        if (event.pointerType === 'mouse') return;
        /* Cancel the gesture's compatibility mouse events at the source:
           the press itself (pointerup) is the trigger, and a synthesized
           click dispatched after the sheet closes would otherwise be
           hit-tested against whatever now sits under the finger — entry
           editors could be raced or closed by it on the owner's phone. */
        event.preventDefault();
        pressed = true;
        pressX = event.clientX;
        pressY = event.clientY;
      });
      btn.addEventListener('pointermove', function (event) {
        if (pressed && (Math.abs(event.clientX - pressX) > 10 ||
                        Math.abs(event.clientY - pressY) > 10)) pressed = false;
      });
      btn.addEventListener('pointerup', function (event) {
        if (event.pointerType === 'mouse' || !pressed) return;
        pressed = false;
        if (Math.abs(event.clientX - pressX) > 10 ||
            Math.abs(event.clientY - pressY) > 10) return;
        fireAction();
        /* The synthesized mouse sequence for this tap is dispatched after
           the press — on the owner's phone slowly enough that an editor
           opened by run() is already on top when its click lands on the
           editor backdrop and closes it. Swallow that sequence (armed
           after run()'s own synthetic click has passed); a deliberate
           next press clears the arm. */
        armClickSuppression(1000);
      });
      btn.addEventListener('pointercancel', function () { pressed = false; });
      sheetActionsEl.appendChild(btn);
    });
    sheetOpener = spec.opener || null;
    if (!sheetEl.open) sheetEl.showModal();
    var first = sheetActionsEl.querySelector('.sheet__action:not(:disabled)');
    if (first) first.focus();
  }
  if (sheetEl) {
    sheetEl.addEventListener('click', function (event) {
      if (event.target === sheetEl) closeSheet();
    });
    /* Some mobile browsers spend the first backdrop tap on dialog focus and
       deliver no click; a clean press (down+up both on the backdrop itself)
       closes on that first tap regardless (owner device review). */
    var sheetPressOnBackdrop = false;
    var sheetPressBtn = null, sheetPressX = 0, sheetPressY = 0;
    sheetEl.addEventListener('pointerdown', function (event) {
      sheetPressOnBackdrop = event.target === sheetEl;
      if (sheetPressOnBackdrop) {
        /* Cancel this gesture's compatibility mouse events: closing on
           pointerup would otherwise let the browser hit-test the
           synthesized mousedown/click against the control the backdrop
           covered — its pressed wash showed, and its click could fire
           (owner's phone). The pointerup handler below still closes. */
        event.preventDefault();
        sheetPressBtn = null;
      } else {
        sheetPressBtn = (event.target.closest &&
          event.target.closest('[data-sheet-action]')) || null;
        sheetPressX = event.clientX;
        sheetPressY = event.clientY;
      }
    });
    sheetEl.addEventListener('pointermove', function (event) {
      if (sheetPressBtn && (Math.abs(event.clientX - sheetPressX) > 10 ||
                            Math.abs(event.clientY - sheetPressY) > 10)) {
        sheetPressBtn = null;  /* scrolling the sheet, not pressing */
      }
    });
    /* Touch cancellation for backdrop presses: some browsers ignore a
       canceled pointerdown yet still synthesize the compat mouse sequence
       after the dialog closes, hit-testing it against the covered control
       (its pressed wash showed on the owner's phone). Canceling the touch
       events themselves stops that synthesis at the source. */
    ['touchstart', 'touchend'].forEach(function (name) {
      sheetEl.addEventListener(name, function (event) {
        if (event.target === sheetEl) event.preventDefault();
      }, {passive: false});
    });
    sheetEl.addEventListener('pointerup', function (event) {
      if (sheetPressOnBackdrop && event.target === sheetEl) {
        /* Belt and braces for browsers that synthesize the click anyway:
           arm the time-boxed swallow so it is eaten, not delivered below.
           A fresh pointerdown clears it (see the document handler). The
           close itself defers to the next frame: compat events for this
           tap are hit-tested right after pointerup, and while the dialog
           is still open they land on it instead of the covered control.
           A delivered click closes sooner via the click handler above;
           this covers the click the browser spends on dialog focus. */
        armClickSuppression(1000);
        if (window.requestAnimationFrame) {
          window.requestAnimationFrame(function () { closeSheet(); });
        } else {
          closeSheet();
        }
        setTimeout(function () { closeSheet(); }, 120);
      } else if (sheetPressBtn && event.pointerType !== 'mouse') {
        /* Fallback for browsers that retarget the release to the dialog
           when it closes mid-press: resolve the button at the lift point
           and fire it if it is the one that was pressed. The button's own
           pointerup handler normally beats this; the once-only guard in
           fireAction makes a second arrival harmless. */
        var btn = event.target.closest &&
          event.target.closest('[data-sheet-action]');
        if (!btn) {
          var atPoint = document.elementFromPoint(event.clientX, event.clientY);
          btn = atPoint && atPoint.closest &&
            atPoint.closest('[data-sheet-action]');
        }
        if (btn === sheetPressBtn && btn._fireAction) {
          btn._fireAction();
          armClickSuppression(1000);  /* as in the button's own pointerup */
        }
      }
      sheetPressOnBackdrop = false;
      sheetPressBtn = null;
    });
    sheetEl.addEventListener('pointercancel', function () {
      sheetPressOnBackdrop = false;
      sheetPressBtn = null;
    });
    sheetEl.addEventListener('cancel', function (event) {
      /* Route Escape through the animated close instead of the native one. */
      event.preventDefault();
      closeSheet();
    });
    sheetEl.addEventListener('close', function () {
      sheetCloseToken++;
      sheetEl.classList.remove('closing');
      var opener = sheetOpener;
      sheetOpener = null;
      if (!opener || !opener.isConnected || !opener.focus) return;
      /* The browser restores pre-dialog focus around the close event; deferring
         one frame makes the return to the row the last focus move. */
      window.requestAnimationFrame(function () {
        try { opener.focus({preventScroll: true}); } catch (err) { opener.focus(); }
      });
    });
  }
  /* While armed, swallow synthesized mouse sequences in capture.
     Swallowing the mousedown is what stops the pressed wash on whatever
     now sits under the finger after a dialog closes mid-gesture. The arm
     is not spent by the first synthesized click: on the owner's phone
     that click can arrive late, after an editor it raced is already open,
     so the arm lives until expiry or the next deliberate press
     (pointerdown handler below). */
  ['mousedown', 'mouseup', 'click'].forEach(function (name) {
    document.addEventListener(name, function (event) {
      if (!suppressNextClick) return;
      event.preventDefault();
      event.stopPropagation();
    }, true);
  });
  /* A fresh press is always deliberate: clear any armed swallow when one
     lands, so it can only ever eat the pending synthesized click from the
     gesture that armed it (dispatched before any new press), never the
     tap the user actually means next. */
  document.addEventListener('pointerdown', function () {
    if (suppressNextClick) {
      suppressNextClick = false;
      if (suppressTimer) { clearTimeout(suppressTimer); suppressTimer = null; }
    }
  }, true);

  /* resolver(eventTarget) -> sheet spec or null. */
  function bindHold(container, resolver) {
    if (!container) return;
    var timer = null, startX = 0, startY = 0, pendingSpec = null, fired = false;
    function clear() {
      if (timer) { clearTimeout(timer); timer = null; }
      pendingSpec = null;
      fired = false;
    }
    container.addEventListener('pointerdown', function (event) {
      if (!mqCoarse.matches || event.pointerType === 'mouse') return;
      var spec = resolver(event.target);
      if (!spec) return;
      pendingSpec = spec;
      fired = false;
      startX = event.clientX; startY = event.clientY;
      clearTimeout(timer);
      timer = setTimeout(function () {
        timer = null;
        fired = true;
        openSheet(pendingSpec);
        pendingSpec = null;
      }, 500);
    });
    container.addEventListener('pointermove', function (event) {
      if (!timer) return;
      if (Math.abs(event.clientX - startX) > 10 || Math.abs(event.clientY - startY) > 10) clear();
    });
    container.addEventListener('pointerup', function () {
      /* The release click that follows a fired hold is the one to swallow.
         It may land on the row, the dialog, or a sheet button depending on
         how the browser retargets it after the modal opens mid-press, so
         the swallow stays document-global — but time-boxed (see
         armClickSuppression), and a deliberate sheet-button press clears
         it before running its action. */
      if (fired) armClickSuppression();
      clear();
    });
    container.addEventListener('pointercancel', clear);
    container.addEventListener('contextmenu', function (event) {
      if (mqCoarse.matches) event.preventDefault();
    });
  }

  var SHEET_NOUNS = {songbook: 'songbook', song: 'song', tatib: 'Tata Ibadah', template: 'Tata Ibadah'};
  function sheetFromRowButtons(target) {
    var li = target.closest ? target.closest('li') : null;
    if (!li || li.classList.contains('gkps-pending-row')) return null;
    var editBtn = li.querySelector(':scope > .row-edit');
    var deleteBtn = li.querySelector(':scope > .row-delete');
    if (!editBtn && !deleteBtn) return null;
    var link = li.querySelector('a.book, a.songrow');
    var nameEl = li.querySelector('.book__n, .songrow__t');
    var title = nameEl ? nameEl.textContent.trim() : (link ? link.textContent.trim() : '');
    var subEl = li.querySelector('.book__s');
    var sub = subEl ? subEl.textContent.trim() : '';
    if (!sub && link && link.classList.contains('songrow')) {
      /* Song rows carry no sub of their own: the sheet subheader is the
         songbook they live in (owner review) — the active panel row's
         name, else the list heading after its dash. */
      var activeBook = document.querySelector(
        '#panelBody a.book[aria-current="true"] .book__n');
      if (activeBook) sub = activeBook.textContent.trim();
      if (!sub) {
        var chTitleEl = document.getElementById('chTitle');
        var parts = chTitleEl ? chTitleEl.textContent.split('—') : [];
        if (parts.length > 1) sub = parts.slice(1).join('—').trim();
      }
    }
    var actions = [];
    function btnIcon(btn) {
      var svg = btn && btn.querySelector('svg');
      return svg ? svg.outerHTML : '';
    }
    if (editBtn) {
      var kind = editBtn.getAttribute('data-editor-open') || '';
      actions.push({
        kind: 'edit', label: 'Edit ' + (SHEET_NOUNS[kind] || 'item'), iconSvg: btnIcon(editBtn),
        run: function () { editBtn.click(); }
      });
    }
    if (deleteBtn) {
      var dkind = deleteBtn.getAttribute('data-editor-delete') || '';
      actions.push({
        kind: 'delete', danger: true, label: 'Delete ' + (SHEET_NOUNS[dkind] || 'item'),
        iconSvg: btnIcon(deleteBtn),
        run: function () { deleteBtn.click(); }
      });
    }
    return {title: title, sub: sub, actions: actions,
            opener: link || li};
  }
  bindHold(panelBody, sheetFromRowButtons);
  bindHold(chList, sheetFromRowButtons);
  window.gkpsSheet = {open: openSheet, close: closeSheet, bindHold: bindHold,
                      suppressClick: armClickSuppression,
                      clearSuppression: function () {
                        suppressNextClick = false;
                        if (suppressTimer) { clearTimeout(suppressTimer); suppressTimer = null; }
                      }};

  /* ---------- toolbar identity (spec 296, US1) ----------------------------
     At phone width the reading identity lives in the top toolbar: the
     name/sub text is copied and the translation code button is labelled.
     The Use template button stays in the stage head (owner review): it is
     the template page's one action, drawn full width there on phone. */
  var topbarIdEl = document.getElementById('topbarId');
  var topbarNameEl = document.getElementById('topbarName');
  var topbarSubEl = document.getElementById('topbarSub');
  function syncTopbarIdentity() {
    /* Swaps may replace the topbar subtree; never trust cached references. */
    topbarIdEl = document.getElementById('topbarId');
    topbarNameEl = document.getElementById('topbarName');
    topbarSubEl = document.getElementById('topbarSub');
    if (!topbarNameEl || !readEl) return;
    var narrow = mqNarrow.matches;
    var kind = readEl.getAttribute('data-page-kind') || '';
    var nameElPage = document.getElementById('readName');
    var noEl = document.getElementById('readNo');
    var eyebrowEl = document.getElementById('readEyebrow');
    var pageName = nameElPage ? nameElPage.textContent.trim() : '';
    var pageNo = noEl ? noEl.textContent.trim() : '';
    var eyebrow = eyebrowEl ? eyebrowEl.textContent.trim() : '';
    var isIdentity = narrow && root.dataset.read === 'on'
      && (kind === 'bible' || kind === 'song' || kind === 'tatib'
          || kind === 'service' || kind === 'template') && pageName;
    if (isIdentity) {
      var header = kind === 'bible' ? (pageName + (pageNo ? ' ' + pageNo : '')) : pageName;
      var sub = kind === 'bible' ? '' : eyebrow;
      topbarNameEl.textContent = header;
      topbarSubEl.textContent = sub;
      topbarIdEl.hidden = false;
      root.dataset.topbar = sub ? 'stacked' : 'single';
    } else {
      topbarIdEl.hidden = true;
      delete root.dataset.topbar;
    }
    /* The segmented control stays in the stage (hidden at phone width): its
       click handler only fires inside the stage, so relocating the node
       would turn an edition switch into a full reload — server-rendered
       open drawers would flash before the narrow boot-close (review fix). */
    var lang = readEl.querySelector('.read__lang');
    /* The toolbar code button (spec 296 review): a plain rail button like
       the theme toggle, labelled with the current code; tapping it clicks
       the other edition's anchor in the hidden segmented control. */
    var codeBtn = document.getElementById('topbarLangBtn');
    if (lang && codeBtn) {
      var langParts = [].slice.call(lang.querySelectorAll('[aria-pressed]'));
      var langActive = langParts.filter(function (n) {
        return n.getAttribute('aria-pressed') === 'true';
      })[0];
      var langOther = langParts.filter(function (n) {
        return n.getAttribute('aria-pressed') === 'false' && n.getAttribute('aria-disabled') !== 'true';
      })[0];
      var showCode = narrow && isIdentity && kind === 'bible' && langActive;
      codeBtn.hidden = !showCode;
      if (showCode) {
        codeBtn.textContent = langActive.textContent.trim();
        codeBtn.setAttribute('aria-label', langOther
          ? 'Switch to ' + langOther.textContent.trim() + ' translation'
          : langActive.textContent.trim() + ' translation');
      }
    } else if (codeBtn) {
      codeBtn.hidden = true;
    }
  }
  if (mqNarrow.addEventListener) mqNarrow.addEventListener('change', syncTopbarIdentity);
  else if (mqNarrow.addListener) mqNarrow.addListener(syncTopbarIdentity);
  /* Delegated, not bound to the button node: swaps may replace it. */
  document.addEventListener('click', function (event) {
    if (!event.target.closest || !event.target.closest('#topbarLangBtn')) return;
    var langNow = document.querySelector('.read__lang');
    var other = langNow && langNow.querySelector('[aria-pressed="false"]:not([aria-disabled="true"])');
    if (other) other.click();
  });

  /* ---------- init ---------- */
  syncState();
  scheduleIdleCollapse();
  decorateChapters();
  markRailTile();
  /* The markup ships #panelEmpty hidden; run the filter once so a first load
     with no visible rows shows the empty view (spec 128, FR-008). */
  applyFilter('');
  revealCurrent(stageAnchor() || anchorFromUrl(window.location.hash));
  /* spec 220: a full document load of the landing is ready for typing. */
  focusLandingSearch();
  updateChInds();
  window.requestAnimationFrame(updateChInds);
  if (root.dataset.read === 'on' && isNewTargetArrival(targetArrivalKey(null))) {
    revealVerseTargets();
  }
  if (window.location.hash.indexOf('#ti-') === 0) {
    jumpTatibItem(window.location.hash.slice(1));
  }
  function historyKind(path) {
    if (/^\/bible\/\d+\/\d+\/$/.test(path)) return 'chapter';
    if (/^\/songs\/\d+\/$/.test(path)) return 'song';
    if (/^\/tatib\/\d+\/$/.test(path)) return 'service';
    if (path === '/search' || path === '/search/') return 'search';
    return 'results';
  }
  if (!history.state || !history.state.gkps) {
    history.replaceState({gkps: true, url: location.pathname + location.search,
      kind: historyKind(location.pathname)}, '', location.href);
  }
  drawerHistoryReady = true;
  window.addEventListener('popstate', function (event) {
    var state = event.state;
    if (drawerPopExpected) {
      /* Our own sentinel pop after a UI close of that level: stay. */
      drawerPopExpected--;
      return;
    }
    var landedUrl = state && state.gkps ? state.url : location.pathname + location.search;
    var drawerTop = drawerStack[drawerStack.length - 1];
    if (drawerTop && landedUrl === drawerTop.url) {
      /* Back spent a sentinel above this page: close only the last
         opened level. A stranded inert sentinel spends the same press
         on the topmost open level beneath it. */
      drawerStack.pop();
      if (drawerInertTop) drawerInertTop--;
      closeDrawerLevel(drawerTop.level);
      return;
    }
    if (!drawerTop && drawerInertTop && landedUrl === drawerInertUrl) {
      drawerInertTop--;
      return;
    }
    /* Landed on a different page (or a superseded sentinel of one):
       the tracked stack belonged to the page left behind. */
    drawerStack = [];
    drawerInertTop = 0;
    drawerInertUrl = null;
    var url = state && state.gkps ? state.url : location.pathname + location.search;
    navigate(url, {kind: state && state.kind || historyKind(location.pathname),
                   skipHistory: true, historyTraversal: true,
                   restoreSearchId: state && state.searchId});
  });
})();
