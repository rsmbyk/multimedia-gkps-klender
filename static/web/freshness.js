/* Spec 258: poll versions, invalidate a stale page, reconcile sidebars in place. */
(function () {
  var INTERVAL = Number(window.GKPS_FRESHNESS_INTERVAL || 10000);
  var badge = document.getElementById('freshnessBadge');
  var STAGE_RESET_KINDS = {
    refresh: true, service: true, song: true, chapter: true, result: true,
    more: true, search: true, results: true, 'media-library': true,
    tatib: true, template: true
  };
  var TRACKABLE_KINDS = { service: true, template: true, song: true };
  var inFlight = {};
  var baselines = {};
  var pageGeneration = 0;
  var pendingRefreshes = 0;
  var pendingWrites = 0;
  var pollInFlight = false;

  function liveRead() {
    var el = document.getElementById('read');
    return el && el.isConnected !== false ? el : null;
  }

  function normalizePageKind(kind) {
    return kind === 'tatib' ? 'service' : (kind || '');
  }

  function liveTarget() {
    var read = liveRead();
    if (!read) return null;
    var kind = normalizePageKind(read.dataset.pageKind);
    if (!TRACKABLE_KINDS[kind]) return null;
    var id = read.dataset.pageId ? String(read.dataset.pageId).trim() : '';
    var rawVersion = read.dataset.pageVersion != null ? String(read.dataset.pageVersion).trim() : '';
    if (!id || rawVersion === '') return null;
    var version = Number(rawVersion);
    if (!Number.isFinite(version) || version <= 0) return null;
    return { read: read, kind: kind, id: id, version: version };
  }

  function getJSON(url) {
    return fetch(url, {credentials: 'same-origin', cache: 'no-store'})
      .then(function (response) { return response.ok ? response.json() : null; })
      .catch(function () { return null; });
  }

  function once(name, work) {
    if (inFlight[name]) return;
    inFlight[name] = true;
    Promise.resolve(work()).then(function () { inFlight[name] = false; },
                                 function () { inFlight[name] = false; });
  }

  function visible() { return document.visibilityState !== 'hidden'; }

  function clearStale() {
    var read = liveRead();
    delete document.documentElement.dataset.pageStale;
    if (read) {
      read.querySelectorAll('button[data-freshness-disabled="1"]').forEach(function (button) {
        delete button.dataset.freshnessDisabled;
        button.disabled = false;
      });
    }
    if (badge) badge.hidden = true;
  }

  function invalidate() {
    var read = liveRead();
    if (!read || document.documentElement.dataset.pageStale === 'true') return;
    document.documentElement.dataset.pageStale = 'true';
    document.querySelectorAll('dialog[open]').forEach(function (dialog) { dialog.close(); });
    read.querySelectorAll('button').forEach(function (button) {
      if (!button.disabled) {
        button.dataset.freshnessDisabled = '1';
        button.disabled = true;
      }
    });
    if (badge) badge.hidden = false;
  }

  function trackRefresh(promise) {
    pageGeneration += 1;
    if (!promise || typeof promise.then !== 'function') return Promise.resolve(promise);
    pendingRefreshes += 1;
    function done() {
      pendingRefreshes = Math.max(0, pendingRefreshes - 1);
      pageGeneration += 1;
    }
    return promise.then(function (val) { done(); return val; }, function () { done(); return false; });
  }

  document.addEventListener('shell:page', function (event) {
    var kind = event && event.detail && event.detail.kind;
    if (STAGE_RESET_KINDS[kind]) {
      clearStale();
      pageGeneration += 1;
    }
  });

  document.addEventListener('editor:saved', function (event) {
    var detail = event && event.detail;
    if (detail && detail.viewUpdate) {
      trackRefresh(detail.viewUpdate);
    } else {
      pageGeneration += 1;
    }
  });

  document.addEventListener('freshness:write', function (event) {
    var pending = Boolean(event && event.detail && event.detail.pending);
    if (pending) {
      pendingWrites += 1;
    } else {
      pendingWrites = Math.max(0, pendingWrites - 1);
    }
    pageGeneration += 1;
  });

  document.addEventListener('freshness:baseline', function (event) {
    var detail = event && event.detail;
    if (!detail) return;
    var version = Number(detail.version);
    if (typeof detail.version !== 'number' || !Number.isFinite(version) || version <= 0) return;
    var read = liveRead();
    if (!read) return;
    var currentKind = normalizePageKind(read.dataset.pageKind);
    var incomingKind = normalizePageKind(detail.kind);
    if (!TRACKABLE_KINDS[currentKind] || currentKind !== incomingKind) return;
    var currentId = read.dataset.pageId ? String(read.dataset.pageId).trim() : '';
    var incomingId = detail.id != null ? String(detail.id).trim() : '';
    if (!currentId || currentId !== incomingId) return;
    var prevVersion = Number(read.dataset.pageVersion);
    if (Number.isFinite(prevVersion) && prevVersion > 0 && version < prevVersion) return;
    read.dataset.pageVersion = String(version);
    clearStale();
    pageGeneration += 1;
  });

  window.addEventListener('pageshow', function (event) {
    if (!event || !event.persisted) return;
    if (!liveTarget()) return;
    pageGeneration += 1;
    if (window.gkpsNavigate) {
      trackRefresh(window.gkpsNavigate(
        window.location.pathname + window.location.search,
        { kind: 'refresh', quiet: true, skipHistory: true, forceServer: true }
      )).then(function (ok) {
        if (ok !== false) clearStale();
      });
    } else {
      window.location.reload();
    }
  });

  if (badge) {
    var reloadBtn = badge.querySelector('[data-freshness-reload]');
    if (reloadBtn) {
      reloadBtn.addEventListener('click', function () {
        if (window.gkpsNavigate) {
          trackRefresh(window.gkpsNavigate(
            window.location.pathname + window.location.search,
            {kind: 'refresh'}
          ));
        } else {
          window.location.reload();
        }
      });
    }
  }

  function pollPage() {
    if (pollInFlight || pendingRefreshes > 0 || pendingWrites > 0
        || document.documentElement.dataset.pageStale === 'true') return;
    var target = liveTarget();
    if (!target) return;
    pollInFlight = true;
    var pollGen = pageGeneration;
    function release() { pollInFlight = false; }
    getJSON('/freshness/page/?kind=' + encodeURIComponent(target.kind)
            + '&id=' + encodeURIComponent(target.id)).then(function (data) {
      if (!data || typeof data.version !== 'number' || !Number.isFinite(data.version)) return;
      if (pollGen !== pageGeneration || pendingRefreshes > 0 || pendingWrites > 0) return;
      var current = liveTarget();
      if (!current || current.kind !== target.kind || current.id !== target.id
          || current.version !== target.version) return;
      if (data.version !== target.version) invalidate();
    }).then(release, release);
  }

  function rowKey(li) {
    var link = li.querySelector('a[href]');
    return link ? link.getAttribute('href') : '';
  }

  function reconcile(container, fresh) {
    if (!container || !fresh) return;
    var scroll = container.scrollTop;
    var filter = container.querySelector('input[type="search"]');
    var filterValue = filter ? filter.value : null;
    var liveRows = Array.prototype.slice.call(container.querySelectorAll('li'))
      .filter(function (li) { return rowKey(li); });
    var freshRows = Array.prototype.slice.call(fresh.querySelectorAll('li'))
      .filter(function (li) { return rowKey(li); });
    var freshByKey = {};
    freshRows.forEach(function (li) { freshByKey[rowKey(li)] = li; });
    liveRows.forEach(function (li) {
      var match = freshByKey[rowKey(li)];
      if (!match) { li.remove(); return; }
      if (li.outerHTML === match.outerHTML) return;
      li.replaceWith(match.cloneNode(true));
    });
    freshRows.forEach(function (li) {
      var key = rowKey(li);
      if (!container.querySelector('li a[href="' + key + '"]')) {
        var clone = li.cloneNode(true);
        clone.classList.add('freshness-row-enter');
        var parent = container.querySelector('ul') || container;
        parent.appendChild(clone);
      }
    });
    container.scrollTop = scroll;
    if (filter && filterValue !== null) filter.value = filterValue;
  }

  function watchList(name, endpoint, selector) {
    var container = document.querySelector(selector);
    if (!container) return;
    once('baseline-' + name, function () {
      return getJSON(endpoint).then(function (data) {
        if (data) baselines[name] = data.fingerprint;
      });
    });
    setInterval(function () {
      if (!visible() || baselines[name] === undefined) return;
      once('list-' + name, function () {
        return getJSON(endpoint).then(function (data) {
          if (!data || data.fingerprint === baselines[name]) return;
          baselines[name] = data.fingerprint;
          return fetch(window.location.href, {credentials: 'same-origin', cache: 'no-store'})
            .then(function (response) { return response.text(); })
            .then(function (html) {
              var fresh = new DOMParser().parseFromString(html, 'text/html');
              reconcile(container, fresh.querySelector(selector));
            });
        });
      });
    }, INTERVAL);
  }

  setInterval(function () { if (visible()) pollPage(); }, INTERVAL);

  var section = document.documentElement.dataset.section;
  if (section === 'tatib') {
    var mode = new URLSearchParams(window.location.search).get('mode') === 'template'
      ? 'template' : 'service';
    watchList('services', '/freshness/services/?mode=' + mode, '#panelBody');
  } else if (section === 'kidung') {
    watchList('songbooks', '/freshness/songbooks/', '#panelBody');
    var book = document.getElementById('chBody').dataset.bookId;
    if (book) watchList('songs', '/freshness/songs/?book=' + encodeURIComponent(book), '#chBody');
  }
})();
