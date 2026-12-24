/* Reading-stage undo/redo (spec 310): a per-page, in-memory stack of the
 * operator's own successful stage saves. Save sites report through
 * `history:record`; this module owns the stack, the floating cluster in the
 * stage head, replay through the same editor endpoints, and the lifetime
 * rules (identity-keyed clearing, freshness-badge hiding). Nothing here
 * persists: the stack dies with the document (spec 310, research D6/D9).
 */
(function () {
  'use strict';

  var entries = [];
  var pointer = 0;
  var key = null;
  var idMap = {};
  var applying = false;
  var hideTimer = null;
  var boundButtons = typeof WeakSet === 'function' ? new WeakSet() : null;

  function clusterEl() { return document.getElementById('readingHistory'); }
  function undoEl() { return document.getElementById('histUndo'); }
  function redoEl() { return document.getElementById('histRedo'); }
  function badgeEl() { return document.getElementById('freshnessBadge'); }
  function badgeVisible() { var b = badgeEl(); return !!(b && !b.hidden); }
  function reducedMotion() {
    return !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  }
  function csrf() {
    var match = (document.cookie || '').match(/(?:^|;\s*)csrftoken=([^;]+)/);
    return match ? decodeURIComponent(match[1]) : '';
  }

  /* ---------- page identity (research D5/D6) ---------- */

  function normalizeKind(kind) {
    return kind === 'tatib' ? 'service' : (kind || '');
  }
  function liveRead() {
    var el = document.getElementById('read');
    return el && el.isConnected !== false ? el : null;
  }
  function liveIdentity() {
    var read = liveRead();
    if (!read) return null;
    var kind = normalizeKind(read.dataset.pageKind);
    var id = read.dataset.pageId ? String(read.dataset.pageId).trim() : '';
    if (!kind || !id) return null;
    return { kind: kind, id: id, key: kind + ':' + id };
  }
  function pageVersion() {
    var read = liveRead();
    if (!read) return null;
    var v = Number(read.dataset.pageVersion);
    return Number.isFinite(v) && v > 0 ? v : null;
  }
  function clearStack() {
    entries = [];
    pointer = 0;
    key = null;
    idMap = {};
  }
  function recheckIdentity() {
    if (!key) return;
    var live = liveIdentity();
    if (!live || live.key !== key) {
      clearStack();
      render();
    }
  }
  document.addEventListener('shell:page', function () {
    recheckIdentity();
    render();
    if (typeof queueMicrotask === 'function') queueMicrotask(recheckIdentity);
    else Promise.resolve().then(recheckIdentity);
  });

  /* ---------- cluster render + morph (spec UI/UX) ---------- */

  function morphShow(el) {
    if (hideTimer) { clearTimeout(hideTimer); hideTimer = null; }
    el.classList.remove('is-hiding');
    el.classList.remove('is-hiding-fast');
    if (el.hidden) {
      el.hidden = false;
      el.style.animation = 'none';
      void el.offsetWidth;
      el.style.animation = '';
    }
  }
  function morphHide(el, fast) {
    if (el.hidden) return;
    if (hideTimer) clearTimeout(hideTimer);
    el.classList.add('is-hiding');
    el.classList.toggle('is-hiding-fast', !!fast);
    var delay = reducedMotion() ? 0 : (fast ? 120 : 180);
    hideTimer = setTimeout(function () {
      hideTimer = null;
      var cur = clusterEl();
      if (cur && entries.length === 0 || (cur && badgeVisible())) {
        cur.hidden = true;
        cur.classList.remove('is-hiding');
        cur.classList.remove('is-hiding-fast');
      }
    }, delay);
  }
  function nameFor(dir, entry) {
    var verb = dir === 'undo' ? 'Undo ' : 'Redo ';
    return entry ? verb + entry.label : verb.trim();
  }
  function bindButtons() {
    /* The shell swaps #read (and the cluster inside it) on navigation, so
       bind each fresh button pair as render() meets it; the document-level
       delegation below covers any pair render has not met yet. */
    [['histUndo', 'undo'], ['histRedo', 'redo']].forEach(function (pair) {
      var btn = document.getElementById(pair[0]);
      if (!btn || !boundButtons || boundButtons.has(btn)) return;
      boundButtons.add(btn);
      btn.addEventListener('click', function () { replay(pair[1]); });
    });
  }
  function render() {
    var el = clusterEl();
    if (!el) return;
    bindButtons();
    var undoBtn = undoEl();
    var redoBtn = redoEl();
    var undoEntry = pointer > 0 ? entries[pointer - 1] : null;
    var redoEntry = pointer < entries.length ? entries[pointer] : null;
    if (undoBtn) {
      undoBtn.disabled = !undoEntry;
      undoBtn.setAttribute('aria-label', nameFor('undo', undoEntry));
      undoBtn.setAttribute('title', nameFor('undo', undoEntry));
    }
    if (redoBtn) {
      redoBtn.disabled = !redoEntry;
      redoBtn.setAttribute('aria-label', nameFor('redo', redoEntry));
      redoBtn.setAttribute('title', nameFor('redo', redoEntry));
    }
    if (entries.length > 0 && !badgeVisible()) morphShow(el);
    else morphHide(el, badgeVisible());
  }

  /* The freshness badge is the shell's one top-centre pill; while it shows,
   * the cluster hides (FR-006). The badge element itself is body-level and
   * stable across shell swaps, so observing it directly is safe. */
  if (typeof MutationObserver === 'function' && badgeEl()) {
    new MutationObserver(function () { render(); })
      .observe(badgeEl(), { attributes: true, attributeFilter: ['hidden'] });
  }

  function resolveId(id) {
    var cur = String(id);
    var seen = {};
    while (idMap[cur] !== undefined && !seen[cur]) {
      seen[cur] = true;
      cur = String(idMap[cur]);
    }
    return cur;
  }
  function resolveSeam(seam) {
    if (!seam || seam === 'start') return seam || '';
    var m = /^([el])(\d+)$/.exec(seam);
    return m ? m[1] + resolveId(m[2]) : seam;
  }
  function remapUrlId(url, oldId) {
    if (!url || oldId == null) return url;
    var from = String(oldId);
    var to = resolveId(from);
    if (from === to) return url;
    return url.split('/').map(function (seg) { return seg === from ? to : seg; }).join('/');
  }
  function resolveUrl(url, entry) {
    var out = remapUrlId(url, entry && entry.targetId);
    if (entry && entry.parentId != null) {
      out = out.replace(/([?&]parent=)\d+/, '$1' + resolveId(entry.parentId));
    }
    return out;
  }

  /* ---------- recording (research D1/D5) ---------- */

  function identityMatchesRecord(detail) {
    var live = liveIdentity();
    if (!live) return false;
    var kind = normalizeKind(detail.responseKind);
    if (kind === 'songbook') return live.kind === 'book' && String(detail.responseId) === live.id;
    return kind === live.kind && String(detail.responseId) === live.id;
  }
  function recordLabelFor(detail) {
    var kind = detail.responseKind || detail.targetKind || '';
    if (detail.op === 'create') return kind === 'verse' ? 'add verse' : 'add entry';
    if (detail.op === 'delete') {
      if (kind === 'verse') return 'delete verse';
      return kind === 'old-item' ? 'delete row' : 'delete entry';
    }
    if (kind === 'verse') return 'edit verse';
    if (kind === 'old-item') return 'edit row';
    if (kind === 'song') return 'edit song';
    if (kind === 'songbook') return 'edit songbook';
    if (kind === 'template') return 'edit template';
    if (kind === 'tatib' || kind === 'service') return 'edit Tata Ibadah';
    return 'edit entry';
  }
  function normalize(detail) {
    if (!detail || detail.failed) return null;
    if (detail.source === 'form') {
      var response = detail.response || {};
      if (response.id == null) return null;
      var kind = response.kind || 'entry';
      var isCreate = /\/new\/save\//.test(detail.saveUrl || '') || response.created === true;
      var recordKinds = { song: 1, songbook: 1, tatib: 1, template: 1 };
      if (recordKinds[kind]) {
        detail.responseKind = kind;
        detail.responseId = response.id;
        if (!identityMatchesRecord(detail)) return null;
      }
      return {
        op: isCreate ? 'create' : 'edit',
        label: recordLabelFor({ op: isCreate ? 'create' : 'edit', responseKind: kind }),
        targetKind: kind,
        targetId: response.id,
        saveUrl: detail.saveUrl,
        getUrl: detail.getUrl || null,
        deleteUrl: detail.deleteUrl || null,
        before: isCreate ? null : (detail.initial || []),
        after: detail.submitted || [],
        savedKind: kind,
      };
    }
    if (detail.source === 'reorder') {
      return {
        op: 'reorder',
        label: detail.targetKind === 'verse' ? 'reorder verses' : 'reorder entries',
        targetKind: detail.targetKind,
        targetId: detail.tatibId || detail.songId,
        songId: detail.songId || null,
        tatibId: detail.tatibId || null,
        beforeOrder: detail.before || [],
        afterOrder: detail.after || [],
        savedKind: detail.targetKind === 'verse' ? 'verse' : 'entry',
      };
    }
    if (detail.source === 'verse') {
      return {
        op: detail.op,
        label: detail.op === 'create' ? 'add verse' : 'edit verse',
        targetKind: 'verse',
        targetId: detail.targetId,
        songId: detail.songId,
        lyricBefore: detail.lyricBefore != null ? detail.lyricBefore : null,
        lyricAfter: detail.lyricAfter != null ? detail.lyricAfter : null,
        savedKind: 'verse',
      };
    }
    if (detail.source === 'verse-delete') {
      return {
        op: 'delete',
        label: 'delete verse',
        targetKind: 'verse',
        targetId: detail.targetId,
        songId: detail.songId,
        lyricBefore: detail.lyricBefore,
        verseOrder: detail.order || [],
        verseIndex: detail.index,
        savedKind: 'verse',
      };
    }
    if (detail.source === 'screen-breaks') {
      return {
        op: 'screen-breaks',
        label: 'change screen breaks',
        targetKind: 'entry',
        targetId: detail.targetId,
        anchor: detail.anchor,
        saveUrl: detail.saveUrl,
        previewUrl: detail.previewUrl || null,
        before: detail.before,
        after: detail.after,
        savedKind: 'entry',
      };
    }
    /* entries.js delete captures arrive pre-shaped. */
    if (detail.op === 'delete') {
      return {
        op: 'delete',
        label: detail.label || recordLabelFor(detail),
        targetKind: detail.targetKind || 'entry',
        targetId: detail.targetId,
        saveUrl: detail.saveUrl,
        getUrl: detail.getUrl || null,
        deleteUrl: detail.deleteUrl,
        before: detail.before || [],
        seam: detail.seam || '',
        members: detail.members || null,
        savedKind: detail.targetKind || 'entry',
      };
    }
    return null;
  }
  document.addEventListener('history:record', function (event) {
    if (applying) return;
    var entry = normalize(event.detail);
    if (!entry) return;
    var live = liveIdentity();
    if (!live) return;
    if (key && key !== live.key) clearStack();
    key = live.key;
    entries = entries.slice(0, pointer);
    entries.push(entry);
    pointer = entries.length;
    render();
  });

  /* ---------- replay plumbing (research D2) ---------- */

  function failWith(data) {
    var err = new Error('write refused');
    if (data && (data.message || data.error)) err.userMessage = data.message || data.error;
    return err;
  }
  function parseJson(response) {
    return response.json().then(function (data) { return { response: response, data: data || {} }; },
      function () { return { response: response, data: {} }; });
  }
  function postForm(url, fd) {
    return fetch(url, {
      method: 'POST', body: fd, credentials: 'same-origin',
      headers: { 'X-Requested-With': 'fetch', 'X-CSRFToken': csrf() },
    }).then(parseJson).then(function (out) {
      if (!out.response.ok) throw failWith(out.data);
      return out.data;
    });
  }
  function postJson(url, obj) {
    return fetch(url, {
      method: 'POST', credentials: 'same-origin',
      headers: { 'Content-Type': 'application/json', 'X-Requested-With': 'fetch', 'X-CSRFToken': csrf() },
      body: JSON.stringify(obj),
    }).then(parseJson).then(function (out) {
      if (!out.response.ok) throw failWith(out.data);
      return out.data;
    });
  }
  function postEmpty(url) {
    return fetch(url, {
      method: 'POST', credentials: 'same-origin',
      headers: { 'X-Requested-With': 'fetch', 'X-CSRFToken': csrf() },
    }).then(parseJson).then(function (out) {
      if (!out.response.ok) throw failWith(out.data);
      return out.data;
    });
  }
  function freshGuards(getUrl) {
    var guards = {};
    if (!getUrl) {
      var pv = pageVersion();
      if (pv != null) guards.expected_parent_version = pv;
      return Promise.resolve(guards);
    }
    return fetch(getUrl, { credentials: 'same-origin', headers: { 'X-Requested-With': 'fetch' } })
      .then(function (response) {
        if (!response.ok) throw failWith(null);
        return response.text();
      })
      .then(function (html) {
        var doc = new DOMParser().parseFromString(html, 'text/html');
        var form = doc.querySelector('form');
        if (form) {
          var ev = form.querySelector('[name="expected_version"]');
          var pvInput = form.querySelector('[name="expected_parent_version"]');
          if (ev && ev.value) guards.expected_version = ev.value;
          if (pvInput && pvInput.value) guards.expected_parent_version = pvInput.value;
        }
        if (guards.expected_parent_version == null) {
          var pv = pageVersion();
          if (pv != null) guards.expected_parent_version = pv;
        }
        return guards;
      });
  }
  function buildFormData(fields, guards, opts) {
    var fd = new FormData();
    (fields || []).forEach(function (pair) {
      if (pair[0] === 'expected_version' || pair[0] === 'expected_parent_version') return;
      /* An untouched file input captures as an empty File; resubmitting it
         with a create makes the server read an upload that never happened. */
      if (typeof File !== 'undefined' && pair[1] instanceof File && pair[1].size === 0) return;
      fd.append(pair[0], pair[1]);
    });
    if (guards) {
      if (guards.expected_version != null) fd.set('expected_version', String(guards.expected_version));
      if (guards.expected_parent_version != null) {
        fd.set('expected_parent_version', String(guards.expected_parent_version));
      }
    }
    if (opts && opts.seam) fd.set('after', resolveSeam(opts.seam));
    if (opts && opts.parentId != null) fd.set('parent', resolveId(opts.parentId));
    return fd;
  }
  function execForm(entry, fields, url, getUrl, opts) {
    var guardsPromise = opts && opts.guards ? Promise.resolve(opts.guards) : freshGuards(getUrl);
    return guardsPromise.then(function (guards) {
      return postForm(resolveUrl(url, entry), buildFormData(fields, guards, opts));
    });
  }
  function execDelete(entry) {
    var url = resolveUrl(entry.deleteUrl, entry);
    if (entry.targetKind === 'verse') return postEmpty(url);
    return postEmpty(url);
  }
  function verseNewId(entry, lyric) {
    return postJson('/editor/verse/new/save/', { song: Number(entry.songId), lyric: lyric })
      .then(function (data) { return data.verse; });
  }
  function verseReorder(entry, order) {
    return postJson('/editor/verse/reorder/', {
      song: Number(entry.songId),
      ordered_ids: order.map(function (id) { return Number(resolveId(id)); }),
    });
  }
  function freshSignatures(entry) {
    function fromDoc(doc) {
      var split = doc.querySelector('.preview__split');
      if (!split) return null;
      var text = split.getAttribute('data-text-signature');
      var screen = split.getAttribute('data-screen-state-signature');
      return text && screen ? { text: text, screen: screen } : null;
    }
    var src = entry.anchor
      ? document.querySelector('.entry__preview-src[data-preview-for="' + entry.anchor + '"]')
      : null;
    if (src) {
      var parsed = fromDoc(new DOMParser().parseFromString(src.textContent, 'text/html'));
      if (parsed) return Promise.resolve(parsed);
    }
    if (entry.previewUrl) {
      return fetch(entry.previewUrl, { credentials: 'same-origin', headers: { 'X-Requested-With': 'fetch' } })
        .then(function (r) { if (!r.ok) throw failWith(null); return r.text(); })
        .then(function (html) {
          var got = fromDoc(new DOMParser().parseFromString(html, 'text/html'));
          if (!got) throw failWith(null);
          return got;
        });
    }
    return Promise.reject(failWith(null));
  }
  function execScreenBreaks(entry, dir) {
    var payload = dir === 'undo' ? entry.before : entry.after;
    return freshSignatures(entry).then(function (sig) {
      return postJson(entry.saveUrl, {
        breaks: payload.breaks,
        default_screen_mode: payload.default_screen_mode,
        text_signature: sig.text,
        screen_state_signature: sig.screen,
      });
    });
  }
  function execGroupCreate(entry) {
    var chain = Promise.resolve(null);
    (entry.members || []).forEach(function (member, index) {
      chain = chain.then(function () {
        /* Later members omit the parent guard: the first create already
           bumped the service version, so the replay-start value is stale
           by construction (409 observed in E2E). Sequential same-tab
           writes need no guard between their own steps. */
        var opts = index === 0
          ? { seam: entry.seam }
          : { parentId: entry.members[0].targetId, guards: {} };
        var memberEntry = {
          targetId: index === 0 ? entry.targetId : member.targetId,
        };
        return execForm(memberEntry, member.fields, entry.saveUrl, null, opts)
          .then(function (data) {
            if (data && data.id != null) idMap[String(member.targetId)] = data.id;
            return data;
          });
      });
    });
    return chain;
  }
  function execute(entry, dir) {
    var undoing = dir === 'undo';
    if (entry.op === 'screen-breaks') return execScreenBreaks(entry, dir);
    if (entry.op === 'reorder') {
      var order = undoing ? entry.beforeOrder : entry.afterOrder;
      if (entry.targetKind === 'verse') return verseReorder(entry, order);
      return postJson('/editor/entry/reorder/', {
        tatib: Number(entry.tatibId),
        entries: order.map(function (id) { return { entry: Number(resolveId(id)) }; }),
        expected_parent_version: pageVersion(),
      });
    }
    if (entry.targetKind === 'verse') {
      if (entry.op === 'edit') {
        return postJson('/editor/verse/' + resolveId(entry.targetId) + '/save/',
          { lyric: undoing ? entry.lyricBefore : entry.lyricAfter });
      }
      if (entry.op === 'create') {
        if (undoing) return postEmpty('/editor/verse/' + resolveId(entry.targetId) + '/delete/');
        return verseNewId(entry, entry.lyricAfter).then(function (newId) {
          if (newId != null) idMap[String(entry.targetId)] = newId;
          return { id: newId };
        });
      }
      if (entry.op === 'delete') {
        if (!undoing) return postEmpty('/editor/verse/' + resolveId(entry.targetId) + '/delete/');
        return verseNewId(entry, entry.lyricBefore).then(function (newId) {
          if (newId == null) throw failWith(null);
          idMap[String(entry.targetId)] = newId;
          var order = (entry.verseOrder || []).map(function (id) {
            return String(id) === String(entry.targetId) ? newId : resolveId(id);
          });
          return verseReorder(entry, order);
        });
      }
    }
    if (entry.op === 'edit') {
      return execForm(entry, undoing ? entry.before : entry.after,
        entry.saveUrl, entry.getUrl, null);
    }
    if (entry.op === 'create') {
      if (undoing) return execDelete(entry);
      return execForm(entry, entry.after, entry.saveUrl, null, null).then(function (data) {
        if (data && data.id != null) idMap[String(entry.targetId)] = data.id;
        return data;
      });
    }
    if (entry.op === 'delete') {
      if (!undoing) return execDelete(entry);
      if (entry.members && entry.members.length) return execGroupCreate(entry);
      return execForm(entry, entry.before, entry.saveUrl, null, { seam: entry.seam })
        .then(function (data) {
          if (data && data.id != null) idMap[String(entry.targetId)] = data.id;
          return data;
        });
    }
    return Promise.reject(failWith(null));
  }

  function refreshStage(entry) {
    var detail = { kind: entry.savedKind || 'entry' };
    detail.id = entry.targetId != null ? Number(resolveId(entry.targetId)) : undefined;
    if (entry.savedKind === 'verse') detail.id = Number(entry.songId);
    var ev = new CustomEvent('editor:saved', { detail: detail });
    document.dispatchEvent(ev);
    var viewUpdate = detail.viewUpdate;
    return Promise.resolve(viewUpdate).then(function () { return true; },
      function () { return false; });
  }

  function replay(dir) {
    if (applying) return;
    var entry = dir === 'undo' ? entries[pointer - 1] : entries[pointer];
    if (!entry) return;
    applying = true;
    var feedback = window.gkpsEditFeedback;
    var action = feedback && feedback.beginAction({
      pendingTitle: (dir === 'undo' ? 'Undoing ' : 'Redoing ') + entry.label + '…',
      successTitle: (dir === 'undo' ? 'Undid ' : 'Redid ') + entry.label,
      failureTitle: 'Could not ' + (dir === 'undo' ? 'undo ' : 'redo ') + entry.label,
      failureMessage: 'Your change was not saved. Try again.',
    });
    execute(entry, dir).then(function () {
      pointer += dir === 'undo' ? -1 : 1;
      applying = false;
      if (action) action.success();
      return refreshStage(entry);
    }, function (err) {
      applying = false;
      if (action) action.failure(err && err.userMessage ? err.userMessage : undefined);
      return refreshStage(entry);
    }).then(function () { render(); });
  }

  document.addEventListener('click', function (event) {
    var target = event.target;
    if (!target || !target.closest) return;
    if (target.closest('#histUndo')) replay('undo');
    else if (target.closest('#histRedo')) replay('redo');
  });

  render();
})();
