/* Verse reorder on the song page (spec 189): ghost + frozen midpoints,
   carried from static/web/reorder.js (Sidebar shape). */
(function () {
  'use strict';

  function body() { return document.getElementById('readBody'); }
  function verses() {
    var b = body();
    return b ? [].slice.call(b.querySelectorAll('.v')) : [];
  }

  var drag = null;
  var pointerY = 0;
  var inFlight = false;
  var queuedArgs = null;
  var writeEpoch = 0;
  var activeReleaseWrite = null;
  /* Phone verses (spec 296, US4): tap the row to edit, hold to reorder. */
  var mqCoarse = window.matchMedia('(pointer: coarse)');
  var holdTimer = null, holdRow = null, holdFired = false, holdX = 0, holdY = 0;
  function clearHold() {
    if (holdTimer) { clearTimeout(holdTimer); holdTimer = null; }
    holdRow = null;
    holdFired = false;
  }

  function csrf() {
    var match = document.cookie.match(/(^|;\s*)csrftoken=([^;]+)/);
    return match ? decodeURIComponent(match[2]) : '';
  }

  function snapshot() {
    var before = {};
    verses().forEach(function (row) { before[row.dataset.verse] = row.getBoundingClientRect().top; });
    return before;
  }

  function paintNumbers() {
    verses().forEach(function (row, index) {
      var n = row.querySelector('.v__n');
      if (n) n.textContent = String(index + 1);
    });
    if (!drag) return;
    var target = (drag.ghost && drag.ghost.querySelector('.v__n')) || drag.row.querySelector('.v__n');
    var index = verses().indexOf(drag.row);
    if (target && index >= 0) target.textContent = drag.from + '→' + (index + 1);
  }

  function makeGhost() {
    var rect = drag.row.getBoundingClientRect();
    var copy = document.createElement('div');
    copy.className = 'v verse__ghost';
    copy.setAttribute('aria-hidden', 'true');
    copy.inert = true;
    copy.innerHTML = drag.row.innerHTML;
    [].slice.call(copy.querySelectorAll('a, button, [id], [tabindex]'))
      .forEach(function (node) { node.removeAttribute('id'); node.removeAttribute('tabindex'); });
    copy.style.width = rect.width + 'px';
    copy.style.height = rect.height + 'px';
    copy.style.left = (drag.pointerX - drag.offsetX) + 'px';
    copy.style.top = (pointerY - drag.offsetY) + 'px';
    document.body.appendChild(copy);
    drag.ghost = copy;
  }

  function positionGhost() {
    if (!drag || !drag.ghost) return;
    drag.ghost.style.left = (drag.pointerX - drag.offsetX) + 'px';
    drag.ghost.style.top = (pointerY - drag.offsetY) + 'px';
  }

  function clearGhost(current) {
    if (!current) return;
    if (current.ghost) current.ghost.remove();
    current.row.classList.remove('is-dragging');
    document.body.classList.remove('is-arranging');
  }

  /* Abandon the gesture (spec 308): ghost gone, verses back in the order the
     grab found them, compact collapse undone, nothing posted -- the mirror of
     reorder.js's cancelDrag(). Verses are re-placed only into their own slots,
     so the add row and any other pane furniture keep their places. */
  function cancelDrag() {
    document.removeEventListener('touchmove', stopScrollTakeover);
    if (!drag) return;
    var current = drag;
    drag = null;
    clearGhost(current);
    document.body.style.userSelect = '';
    var b = body();
    if (b) b.classList.remove('is-dragging');
    if (b && current.order && current.order.length
        && current.order[0].parentNode === b) {
      var slotSet = new Set(verses());
      var cursor = 0;
      var children = [].slice.call(b.children).map(function (item) {
        return slotSet.has(item) ? current.order[cursor++] : item;
      });
      children.forEach(function (item, index) {
        if (b.children[index] !== item) b.insertBefore(item, b.children[index] || null);
      });
    }
    setCompact(false);
    paintNumbers();
  }

  /* Real fingers (spec 296 review): once a hold has armed the row drag,
     the browser must not take the gesture over for scrolling — it fires
     pointercancel and the drag dies. touch-action is judged at
     pointerdown, before any hold can be known, so while a drag is live we
     cancel touchmove instead (registered non-passive at drag start,
     removed at drag end, so ordinary scrolling is untouched). */
  function stopScrollTakeover(event) {
    if (drag) event.preventDefault();
  }

  function startDrag(event, row) {
    if (event.button !== 0) return;
    if (verses().length < 2) return;  /* one verse has nowhere to go (owner) */
    event.preventDefault();
    body().classList.add('is-dragging');
    if (row.setPointerCapture && event.pointerId != null) {
      try { row.setPointerCapture(event.pointerId); } catch (e) { /* preview */ }
    }
    /* B: collapse for the gesture. */
    setCompact(true);
    var rect = row.getBoundingClientRect();
    var mids = [];
    verses().forEach(function (other) {
      if (other === row) return;
      var r = other.getBoundingClientRect();
      mids.push({el: other, middle: r.top + r.height / 2});
    });
    drag = {
      row: row, mids: mids, order: verses(), startY: event.clientY, y: event.clientY,
      pointerX: event.clientX, moved: false, ghost: null,
      from: verses().indexOf(row) + 1,
      offsetX: event.clientX - rect.left,
      offsetY: Math.min(event.clientY - row.getBoundingClientRect().top, rect.height / 2),
      collapsed: true, pointerId: event.pointerId
    };
    /* recompute clamped offset after collapse (rect is compact now) */
    drag.offsetY = Math.min(event.clientY - rect.top, rect.height / 2);
    document.body.style.userSelect = 'none';
    /* A long press may already have started a text selection (Chrome
       Android starts it while the hold timer runs); arming the drag
       ends it instead of leaving select mode painted over the gesture. */
    var sel = window.getSelection && window.getSelection();
    if (sel) sel.removeAllRanges();
    document.addEventListener('touchmove', stopScrollTakeover, {passive: false});
    document.body.classList.add('is-arranging');
    pointerY = event.clientY;
    /* Sidebar's 3px dead zone is in pointermove; the first frame is a no-op until then. */
    paintNumbers();
  }

  function setCompact(on) {
    verses().forEach(function (row) {
      var text = row.querySelector('.v__text');
      if (text) {
        if (on) {
          if (!row.dataset.fullText) row.dataset.fullText = text.innerHTML;
          text.textContent = row.dataset.fullText.split(/<br\s*\/?>/i)[0].replace(/<[^>]+>/g, '');
        } else if (row.dataset.fullText) {
          text.innerHTML = row.dataset.fullText;
          delete row.dataset.fullText;
        }
      }
      row.classList.toggle('is-compact', on);
    });
    var add = document.querySelector('.verse-add');
    if (add) add.hidden = on;
  }

  function placeRowAt(y) {
    var others = verses().filter(function (item) { return item !== drag.row; });
    var target = drag.mids.length;
    for (var i = 0; i < drag.mids.length; i += 1) {
      if (y < drag.mids[i].middle) { target = i; break; }
    }
    target = Math.max(0, Math.min(others.length, target));
    /* The Add row lives after the last verse: an end-of-list drop goes
       just before it, not after it. */
    var endAnchor = document.querySelector('.verse-add') || body().querySelector('.entry__empty');
    var insertBefore = others[target] || endAnchor;
    var already = (insertBefore === drag.row.nextElementSibling) ||
      (insertBefore === null && drag.row.nextElementSibling === null);
    if (already) return;
    var before = snapshot();
    body().insertBefore(drag.row, insertBefore);
    paintNumbers();
    verses().forEach(function (item) {
      if (item === drag.row || item.classList.contains('is-dragging')) return;
      var was = before[item.dataset.verse];
      if (was == null) return;
      var delta = was - item.getBoundingClientRect().top;
      if (!delta) return;
      item.style.transition = 'none';
      item.style.transform = 'translateY(' + delta + 'px)';
      requestAnimationFrame(function () {
        item.style.transition = '';
        item.style.transform = '';
      });
    });
  }

  function queue() { requestAnimationFrame(frame); }
  var frameQueued = false;
  function queueOnce() {
    if (frameQueued) return;
    frameQueued = true;
    requestAnimationFrame(function () { frameQueued = false; frame(); });
  }

  function frame() {
    if (!drag || !drag.moved) return;
    placeRowAt(pointerY);
    positionGhost();
    var edge = 72;
    if (pointerY < edge) window.scrollBy(0, -14);
    else if (pointerY > window.innerHeight - edge) window.scrollBy(0, 14);
  }

  function dispatchFreshness(name, detail) {
    document.dispatchEvent(new CustomEvent(name, { detail: detail }));
  }

  function sendPersist(orderedIds, songPk, beforeOrder) {
    var epoch = writeEpoch;
    inFlight = true;
    var writeOpen = true;
    function releaseWrite() {
      if (!writeOpen) return;
      writeOpen = false;
      if (activeReleaseWrite === releaseWrite) activeReleaseWrite = null;
      dispatchFreshness('freshness:write', { pending: false });
    }
    activeReleaseWrite = releaseWrite;
    dispatchFreshness('freshness:write', { pending: true });
    var request;
    try {
      request = fetch('/editor/verse/reorder/', {
        method: 'POST', credentials: 'same-origin',
        headers: {'Content-Type': 'application/json', 'X-CSRFToken': csrf(), 'X-Requested-With': 'fetch'},
        body: JSON.stringify({song: songPk, ordered_ids: orderedIds})
      });
    } catch (syncErr) {
      request = Promise.reject(syncErr);
    }
    return request.then(function (r) {
      if (!r.ok) throw new Error('HTTP ' + r.status);
      return r.json();
    }).then(function (data) {
      releaseWrite();
      if (epoch !== writeEpoch) return data;
      inFlight = false;
      if (data && typeof data.version === 'number' && Number.isFinite(data.version)) {
        dispatchFreshness('freshness:baseline', {
          kind: 'song', id: songPk, version: data.version
        });
      }
      /* Spec 310: report the settled verse write (one entry per POST). */
      if (beforeOrder && beforeOrder.join(',') !== orderedIds.join(',')) {
        document.dispatchEvent(new CustomEvent('history:record', { detail: {
          source: 'reorder', targetKind: 'verse', songId: songPk,
          before: beforeOrder, after: orderedIds,
        } }));
      }
      if (queuedArgs) {
        var next = queuedArgs;
        queuedArgs = null;
        return sendPersist(next.orderedIds, next.songPk, next.beforeOrder);
      }
      return data;
    }, function (err) {
      releaseWrite();
      if (epoch !== writeEpoch) return null;
      inFlight = false;
      queuedArgs = null;
      throw err;
    });
  }

  function persist(orderedIds, songPk, beforeOrder) {
    if (inFlight) {
      queuedArgs = { orderedIds: orderedIds, songPk: songPk, beforeOrder: beforeOrder };
      return Promise.resolve(null);
    }
    return sendPersist(orderedIds, songPk, beforeOrder);
  }

  document.addEventListener('shell:page', function () {
    writeEpoch += 1;
    if (activeReleaseWrite) activeReleaseWrite();
    inFlight = false;
    queuedArgs = null;
    clearHold();
  });

  function endDrag(event) {
    document.removeEventListener('touchmove', stopScrollTakeover);
    if (!drag) return;
    var current = drag;
    var moved = drag.moved;
    if (moved) {
      if (event && typeof event.clientY === 'number') pointerY = event.clientY;
      placeRowAt(pointerY);
    }
    clearGhost(current);
    drag = null;
    document.body.style.userSelect = '';
    if (moved) {
      var orderedIds = verses().map(function (r) { return Number(r.dataset.verse); });
      /* No reload: renumber is already painted; write the order once. */
      var rowEl = current.row;
      var songEl = document.querySelector('[data-add-verse]');
      var songPk = songEl ? Number(songEl.dataset.song) : null;
      if (songPk && orderedIds.length) {
        persist(orderedIds, songPk, current.order.map(function (r) { return Number(r.dataset.verse); }))
          .catch(function () { location.reload(); });
      }
      setTimeout(function () { setCompact(false); paintNumbers(); }, 170);
    } else {
      setCompact(false);
      paintNumbers();
    }
  }

  document.addEventListener('pointermove', function (event) {
    if (holdTimer && (Math.abs(event.clientX - holdX) > 10 || Math.abs(event.clientY - holdY) > 10)) {
      clearHold();  /* moved: this is a scroll, not a hold */
    }
    if (!drag) return;
    /* Spec 308: a right-button press during a drag cancels it (delivered as a
       pointermove with button 2 in some browsers). */
    if (event && (event.button === 2 || (typeof event.buttons === 'number' && (event.buttons & 2)))) {
      if (event.preventDefault) event.preventDefault();
      cancelDrag();
      return;
    }
    pointerY = event.clientY;
    drag.pointerX = event.clientX;
    drag.y = event.clientY;
    if (!drag.moved && Math.abs(event.clientY - drag.startY) > 3) {
      drag.moved = true;
      makeGhost();
      drag.row.classList.add('is-dragging');
      paintNumbers();
    }
    if (!drag.moved) return;
    positionGhost();
    queueOnce();
  }, true);

  document.addEventListener('pointerup', function (event) {
    /* Releasing the right button is never a drop (spec 308). */
    if (drag && event.button === 2) { cancelDrag(); return; }
    if (holdFired && window.gkpsSheet) window.gkpsSheet.suppressClick();
    clearHold();
    endDrag(event);
  }, true);
  /* An abandoned drag restores instead of writing the partial order (spec 308,
     the rule the service entries already play by). */
  document.addEventListener('pointercancel', function () { clearHold(); if (drag) { cancelDrag(); } }, true);

  /* Long-press on a verse is the reorder hold, not the browser's
     context menu / selection callout (same guard as the row sheets). While a
     verse is grabbed the right button cancels (spec 308), menu included. */
  document.addEventListener('contextmenu', function (event) {
    if (drag) {
      event.preventDefault();
      cancelDrag();
      return;
    }
    if (mqCoarse.matches && event.target.closest && event.target.closest('.v')) {
      event.preventDefault();
    }
  });

  document.addEventListener('pointerdown', function (event) {
    /* Spec 308: a right-button press while a verse is grabbed cancels it. */
    if (drag && event.button === 2) {
      event.preventDefault();
      cancelDrag();
      return;
    }
    if (event.button !== 0) return;
    var grip = event.target.closest && event.target.closest('.v__grip');
    if (grip) {
      var gripRow = grip.closest('.v');
      if (!gripRow) return;
      /* Grip is hittable at rest (FR-006f) even though painted on hover. */
      startDrag(event, gripRow);
      return;
    }
    /* Phone row hold: arm reorder from the verse itself (spec 296 US4). */
    if (!mqCoarse.matches) return;
    var row = event.target.closest && event.target.closest('.v');
    if (!row || !row.querySelector('.v__acts') || verses().length < 2) return;
    holdRow = row;
    holdX = event.clientX; holdY = event.clientY;
    clearTimeout(holdTimer);
    holdTimer = setTimeout(function () {
      holdTimer = null;
      holdFired = true;
      startDrag({button: 0, clientX: holdX, clientY: holdY,
                 pointerId: event.pointerId, preventDefault: function () {}},
                row);
    }, 500);
  }, true);

  /* Escape while a verse is grabbed cancels the gesture and is consumed
     (spec 308); with no grab in hand it keeps its existing owners. */
  document.addEventListener('keydown', function (event) {
    if (!drag || event.key !== 'Escape') return;
    event.preventDefault();
    event.stopPropagation();
    cancelDrag();
  }, true);

  /* The same grip, from the keyboard (spec 273, US4): Arrow Up/Down moves the
     verse one row a press -- the service order's reorder grip works this way --
     and the order is written once, without a reload. */
  document.addEventListener('keydown', function (event) {
    var grip = event.target.closest && event.target.closest('.v__grip');
    if (!grip || grip.disabled) return;
    if (event.key !== 'ArrowUp' && event.key !== 'ArrowDown') return;
    var row = grip.closest('.v');
    var list = verses();
    var at = list.indexOf(row);
    var to = at + (event.key === 'ArrowUp' ? -1 : 1);
    if (at < 0 || to < 0 || to >= list.length) return;
    event.preventDefault();
    var beforeIds = list.map(function (item) { return Number(item.dataset.verse); });
    if (to < at) row.parentNode.insertBefore(row, list[to]);
    else row.parentNode.insertBefore(row, list[to].nextElementSibling);
    paintNumbers();
    var songEl = document.querySelector('[data-add-verse]');
    var songPk = songEl ? Number(songEl.dataset.song) : null;
    var orderedIds = verses().map(function (item) { return Number(item.dataset.verse); });
    if (songPk && orderedIds.length) {
      persist(orderedIds, songPk, beforeIds).catch(function () { location.reload(); });
    }
    grip.focus();
  }, true);

  /* The same grip, from the keyboard (spec 273, US4): Arrow Up/Down moves the
     verse one row a press -- the service order's reorder grip works this way --
     and the order is written once, without a reload. */
  document.addEventListener('keydown', function (event) {
    var grip = event.target.closest && event.target.closest('.v__grip');
    if (!grip || grip.disabled) return;
    if (event.key !== 'ArrowUp' && event.key !== 'ArrowDown') return;
    var row = grip.closest('.v');
    var list = verses();
    var at = list.indexOf(row);
    var to = at + (event.key === 'ArrowUp' ? -1 : 1);
    if (at < 0 || to < 0 || to >= list.length) return;
    event.preventDefault();
    if (to < at) row.parentNode.insertBefore(row, list[to]);
    else row.parentNode.insertBefore(row, list[to].nextElementSibling);
    paintNumbers();
    var songEl = document.querySelector('[data-add-verse]');
    var songPk = songEl ? Number(songEl.dataset.song) : null;
    var orderedIds = verses().map(function (item) { return Number(item.dataset.verse); });
    if (songPk && orderedIds.length) {
      persist(orderedIds, songPk).catch(function () { location.reload(); });
    }
    grip.focus();
  }, true);

  /* Add/Edit via the shared editor dialog. */
  document.addEventListener('click', function (event) {
    var add = event.target.closest && event.target.closest('[data-add-verse]');
    if (add) {
      var dialog = document.getElementById('editorModal');
      openEditor(dialog, '/editor/verse/new/?song=' + encodeURIComponent(add.dataset.song), 'New verse');
      return;
    }
    /* Phone tap on the verse itself opens the same editor (spec 296 US4). */
    if (mqCoarse.matches) {
      var tapRow = event.target.closest && event.target.closest('.v');
      if (tapRow && tapRow.querySelector('.v__acts')
          && !event.target.closest('.v__grip, .v__edit')) {
        openEditor(document.getElementById('editorModal'),
                   '/editor/verse/' + tapRow.dataset.verse + '/',
                   'Edit verse ' + (tapRow.dataset.verseNumber || ''));
        return;
      }
    }
    var edit = event.target.closest && event.target.closest('[data-verse-edit]');
    if (edit) {
      var row = edit.closest('.v');
      var n = row ? row.dataset.verseNumber : '';
      openEditor(document.getElementById('editorModal'),
                 '/editor/verse/' + edit.dataset.verseEdit + '/', 'Edit verse ' + n);
    }
  });

  function openEditor(dialog, url, title) {
    if (!dialog) return;
    fetch(url, {headers: {'X-Requested-With': 'fetch'}})
      .then(function (r) { return r.text(); })
      .then(function (html) {
        var content = document.getElementById('editorContent');
        content.innerHTML = html;
        if (!dialog.open) dialog.showModal();
        var t = content.querySelector('.editor__title, h2');
        if (t) t.textContent = title;
        var field = content.querySelector('textarea');
        if (field) { field.focus(); field.setSelectionRange(field.value.length, field.value.length); }
        /* Spec 310: the stored lyric as opened — later typing must not rewrite it. */
        var initialLyric = field ? field.value : '';
        var readEl = document.getElementById('read');
        var pageSongId = readEl ? Number(readEl.dataset.pageId) : null;
        /* Delete: one confirmation naming verse + song, then delete + reload. */
        content.addEventListener('click', function confirmWire(event) {
          var del = event.target.closest && event.target.closest('[data-verse-delete]');
          if (del && !del.disabled) {
            var number = (title.match(/\d+/) || [''])[0];
            content.innerHTML =
              '<div class="editor__confirm editor__confirm--entry"><h3 class="editor__confirm-title">Delete verse ' + number + '?</h3>' +
              '<p class="confirm__lead">It will be removed from this song, and the verses after it will be renumbered. Services using this song keep their verses — only the numbers here shift.</p>' +
              '<div class="editor__actions"><button type="button" class="editor__cancel" data-editor-close>Cancel</button>' +
              '<button type="button" class="editor__danger editor__danger--confirm" data-confirm-delete data-enter-delete data-verse-row="' + del.dataset.verseRow + '">Delete verse</button></div></div>';
            content.querySelector('[data-editor-close]').addEventListener('click', function () { dialog.close(); content.innerHTML = ''; });
            content.querySelector('[data-confirm-delete]').addEventListener('click', function () {
              fetch('/editor/verse/' + del.dataset.verseRow + '/delete/', {method: 'POST', credentials: 'same-origin',
                headers: {'X-CSRFToken': csrf(), 'X-Requested-With': 'fetch'}})
                .then(function (r) { if (!r.ok) throw new Error('delete failed'); return r.json().catch(function () { return {}; }); })
                .then(function () {
                  /* Spec 310: in-place refresh instead of a reload, so the
                     history survives (research D3). */
                  var order = verses().map(function (r) { return Number(r.dataset.verse); });
                  var pk = Number(del.dataset.verseRow);
                  document.dispatchEvent(new CustomEvent('history:record', { detail: {
                    source: 'verse-delete', targetId: pk, songId: pageSongId,
                    lyricBefore: initialLyric, order: order, index: order.indexOf(pk),
                  } }));
                  dialog.close();
                  content.innerHTML = '';
                  document.dispatchEvent(new CustomEvent('editor:saved', { detail: { kind: 'verse', id: pageSongId } }));
                })
                .catch(function () { location.reload(); });
            });
          }
        }, {once: true});
        var form = content.querySelector('form');
        if (form) form.addEventListener('submit', function (ev) {
          ev.preventDefault();
          var lyric = field ? field.value : '';
          var isNew = url.indexOf('/new/') !== -1;
          var body = isNew
            ? {song: Number(url.match(/song=(\d+)/)[1]), lyric: lyric}
            : {lyric: lyric};
          var endpoint = isNew ? '/editor/verse/new/save/' : url.split('?')[0] + 'save/';
          fetch(endpoint, {method: 'POST', credentials: 'same-origin',
            headers: {'Content-Type': 'application/json', 'X-CSRFToken': csrf(), 'X-Requested-With': 'fetch'},
            body: JSON.stringify(body)})
            .then(function (r) { if (!r.ok) throw new Error('save failed'); return r.json(); })
            .then(function (data) {
              /* Spec 310: record, then refresh in place — no reload (D3). */
              var songId = isNew ? Number(url.match(/song=(\d+)/)[1]) : pageSongId;
              var targetId = isNew ? data.verse : Number((url.match(/verse\/(\d+)\//) || [])[1]);
              document.dispatchEvent(new CustomEvent('history:record', { detail: {
                source: 'verse', op: isNew ? 'create' : 'edit', targetId: targetId,
                songId: songId, lyricBefore: isNew ? null : initialLyric, lyricAfter: lyric,
              } }));
              dialog.close();
              content.innerHTML = '';
              document.dispatchEvent(new CustomEvent('editor:saved', { detail: { kind: 'verse', id: songId } }));
            })
            .catch(function () { location.reload(); });
        });
      });
  }
})();
