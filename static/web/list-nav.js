/* The sidebars are one stop per list, and one more for the row's actions
 * (spec 273, US2).
 *
 * A service list of 278 rows cost 839 Tab presses: the row link, then the
 * hover-revealed Edit and Delete of every row, plus the list container itself.
 * The operator reads a list the way they read the rail -- arrive once, then
 * arrow -- so each list is one stop, Arrow Up/Down walks its rows, and the row
 * the ring is on lends its Edit/Delete pair the next stop, walked with Arrow
 * Left/Right. Every other row's actions leave the Tab order entirely.
 *
 * The lists are re-rendered in place (filters, freshness polls, stage swaps), so
 * the holders are re-applied on every mutation rather than wired once per row.
 *
 * The service order's own entries list joins them, with one exception: an
 * entry's reorder grip keeps the arrow keys for moving the row (reorder.js), so
 * on a grip Up and Down reorder, and the ring waits on the row's link.
 */
(function () {
  'use strict';

  var LISTS = '#panelBody, #chBody';

  function painted(el) {
    if (!el) return false;
    for (var n = el; n && n !== document.documentElement; n = n.parentElement) {
      var style = window.getComputedStyle(n);
      if (style.display === 'none' || style.visibility === 'hidden') return false;
    }
    return !!(el.offsetWidth || el.offsetHeight || el.getClientRects().length);
  }

  function boxes() {
    return Array.prototype.slice.call(document.querySelectorAll(LISTS));
  }

  /* A row of the ring is one that has something to focus: every list row is a
     link, but a section break in a service order is a grip and nothing else. */
  function rows(box) {
    return Array.prototype.slice.call(box.querySelectorAll('li')).filter(function (row) {
      return painted(row) && !!rowTarget(row);
    });
  }

  function rowLink(row) {
    if (!row) return null;
    var link = row.querySelector('a[href]');
    return link && painted(link) ? link : null;
  }

  /* The row's own actions, in DOM order: Edit then Delete, or the reorder grip. */
  function rowButtons(row) {
    if (!row) return [];
    return Array.prototype.slice.call(row.querySelectorAll('button')).filter(painted);
  }

  /* What the ring lands on for a row: its link, else the only control it has. */
  function rowTarget(row) {
    return rowLink(row) || rowButtons(row)[0] || null;
  }

  function holderRow(box) {
    var list = rows(box);
    for (var i = 0; i < list.length; i += 1) {
      var target = rowTarget(list[i]);
      if (target && target.getAttribute('tabindex') === '0') return list[i];
    }
    return null;
  }

  function rowOf(el) {
    return el && el.closest ? el.closest('li') : null;
  }

  /* A value written only when it differs: the observer below watches
     `tabindex`, so writing what is already there would feed it its own tail. */
  function setTab(element, value) {
    if (element && element.getAttribute('tabindex') !== value) {
      element.setAttribute('tabindex', value);
    }
  }

  /* One row holds the list's stop; in that row one action holds the next. */
  function sync(box, keep) {
    var list = rows(box);
    if (!list.length) {
      setTab(box, '-1');
      return;
    }
    var target = keep && list.indexOf(keep) >= 0 ? keep : holderRow(box);
    if (!target) {
      target = list.filter(function (row) {
        return !!row.querySelector('[aria-current]');
      })[0] || list[0];
    }
    list.forEach(function (row) {
      var here = row === target;
      var link = rowLink(row);
      if (link) setTab(link, here ? '0' : '-1');
      rowButtons(row).forEach(function (button, index) {
        /* An action-less row's only control is its ring target; setting it
           again is a no-op, and the pair case keeps the first action as the
           group's stop. */
        setTab(button, here && (index === 0 || !link) ? '0' : '-1');
      });
    });
    /* The box itself was a stop so its list could be scrolled; the rows scroll
       it now, and a second stop here would double every arrival. */
    setTab(box, '-1');
  }

  function syncAll(keep) {
    boxes().forEach(function (box) {
      sync(box, keep && box.contains(keep) ? keep : null);
    });
  }

  function focusRow(box, from, step) {
    var list = rows(box);
    var at = list.indexOf(rowOf(from));
    if (at < 0) return false;
    var to = Math.max(0, Math.min(list.length - 1, at + step));
    if (to === at) return false;
    var target = rowTarget(list[to]) || list[to];
    sync(box, list[to]);
    if (target.focus) target.focus();
    return true;
  }

  function focusAction(box, from, step) {
    var row = rowOf(from);
    var list = rowButtons(row);
    var at = list.indexOf(from);
    if (at < 0 || list.length < 2) return false;
    var to = Math.max(0, Math.min(list.length - 1, at + step));
    if (to === at) return false;
    list.forEach(function (button, index) {
      button.setAttribute('tabindex', index === to ? '0' : '-1');
    });
    list[to].focus();
    return true;
  }

  document.addEventListener('keydown', function (event) {
    if (event.altKey || event.ctrlKey || event.metaKey) return;
    var box = event.target.closest ? event.target.closest(LISTS) : null;
    if (!box) return;
    var key = event.key;
    if (key !== 'ArrowUp' && key !== 'ArrowDown' && key !== 'ArrowLeft'
        && key !== 'ArrowRight' && key !== 'Home' && key !== 'End') return;
    var row = rowOf(event.target);
    if (!row) return;
    var moved = false;
    if (key === 'ArrowUp' || key === 'ArrowDown') {
      /* On a grip the arrows move the row itself: reorder.js owns them there. */
      if (event.target.closest && event.target.closest('[data-move-grip]')) return;
      moved = focusRow(box, event.target, key === 'ArrowDown' ? 1 : -1);
    } else if (key === 'Home' || key === 'End') {
      var list = rows(box);
      var to = key === 'Home' ? 0 : list.length - 1;
      var target = list[to] && (rowTarget(list[to]) || list[to]);
      if (target && list[to] !== row) {
        sync(box, list[to]);
        target.focus();
        moved = true;
      }
    } else {
      moved = focusAction(box, event.target, key === 'ArrowRight' ? 1 : -1);
    }
    if (moved) event.preventDefault();
  }, true);

  /* A pointer lands somewhere: that row lends the actions from then on. */
  document.addEventListener('focusin', function (event) {
    var box = event.target.closest ? event.target.closest(LISTS) : null;
    if (!box) return;
    var row = rowOf(event.target);
    if (row) sync(box, row);
  }, true);

  /* Lists are re-rendered in place: a filter, a freshness poll, a stage swap.
     The shell's own reconcile mirrors each fresh node's attributes onto the live
     one and drops what the fresh markup lacks (reading.js `reconcileNode`), which
     strips the `tabindex` this file wrote -- so the observer watches `tabindex`
     as well as the row set, and re-applies the holders whenever one changes. */
  function observe(box) {
    if (box.dataset.listNav === 'on') return;
    box.dataset.listNav = 'on';
    sync(box);
    var pending = null;
    var observer = new window.MutationObserver(function () {
      if (pending) return;
      pending = window.requestAnimationFrame(function () {
        pending = null;
        sync(box, holderRow(box));
      });
    });
    observer.observe(box, { childList: true, subtree: true, attributes: true,
                            attributeFilter: ['hidden', 'tabindex'] });
  }

  /* A list can also arrive as a whole node (a section swap replaces the panel
     the list sits in). Re-attach to anything that has not been wired yet. */
  function watchForNewLists() {
    var pending = null;
    new window.MutationObserver(function () {
      if (pending) return;
      pending = window.requestAnimationFrame(function () {
        pending = null;
        boot();
      });
    }).observe(document.body, { childList: true, subtree: true });
  }

  function boot() {
    boxes().forEach(observe);
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', function () {
      boot();
      watchForNewLists();
    });
  } else {
    boot();
    watchForNewLists();
  }

  document.addEventListener('shell:page', boot);
})();