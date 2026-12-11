/* A dialog's choice groups are one Tab stop, walked with the arrows (spec 273, US5).
 *
 * The editor dialog's choice controls arrive as groups: the text form's screen-mode
 * pair, the media form's Upload / Media Library tabs, and the song form's verse
 * squares. Today every button and every checkbox is its own Tab stop, so a two-way
 * choice cost two presses and the verse squares cost one per verse. Inside a
 * dialog, each group answers Tab once; Arrow Left/Right (Home/End) move the ring
 * and activate the member it lands on the way a click would, and the verse squares
 * move in their grid — Left/Right along a row, Up/Down to the row above or below —
 * without toggling; Space or Enter toggles the square under the ring.
 *
 * Dialogs only: the reading surface's stage groups are US4's, and stay outside.
 */
(function () {
  'use strict';

  var HORIZONTAL = '[data-create-screen-mode], [role="tablist"]:has([data-media-tab-button])';
  var TILES = '[data-verse-tiles]';
  var ANY_GROUP = HORIZONTAL + ', ' + TILES;

  function painted(el) {
    if (!el) return false;
    for (var n = el; n && n !== document.documentElement; n = n.parentElement) {
      var style = window.getComputedStyle(n);
      if (style.display === 'none' || style.visibility === 'hidden') return false;
    }
    return !!(el.offsetWidth || el.offsetHeight || el.getClientRects().length);
  }

  function inOpenDialog(el) {
    return !!(el && el.closest && el.closest('dialog[open]'));
  }

  /* The members of a group: its buttons (the screen-mode pair, the media tabs)
     or its checkbox squares (the verse grid). `tabindex` is ignored so this
     file's own -1 writes cannot shrink the set. */
  function members(box) {
    var selector = box.matches(TILES) ? 'input[type="checkbox"]' : 'button, [role="tab"]';
    return Array.prototype.slice.call(box.querySelectorAll(selector)).filter(painted);
  }

  function setTab(element, value) {
    if (element && element.getAttribute('tabindex') !== value) {
      element.setAttribute('tabindex', value);
    }
  }

  function holder(box, list) {
    var chosen = list.filter(function (el) {
      return el.getAttribute('aria-pressed') === 'true'
        || el.getAttribute('aria-selected') === 'true'
        || (el.type === 'checkbox' && el.checked);
    });
    return chosen[0] || list[0] || null;
  }

  function sync(box, keep) {
    var list = members(box);
    if (!list.length) return;
    var target = keep && list.indexOf(keep) >= 0 ? keep : holder(box, list);
    list.forEach(function (el) { setTab(el, el === target ? '0' : '-1'); });
  }

  function apply(box) {
    if (!box || !inOpenDialog(box)) return;
    /* Keep the ring where it is: a re-render must not move it to another square. */
    var active = document.activeElement;
    sync(box, box.contains(active) ? active : null);
  }

  /* ---- horizontal groups: move, then activate the way a click does ---- */

  function moveHorizontal(box, from, key) {
    var list = members(box);
    var at = list.indexOf(from);
    if (at < 0) return false;
    var to = at;
    if (key === 'ArrowRight') to = Math.min(list.length - 1, at + 1);
    else if (key === 'ArrowLeft') to = Math.max(0, at - 1);
    else if (key === 'Home') to = 0;
    else to = list.length - 1;
    if (to === at) return false;
    var next = list[to];
    sync(box, next);
    if (next.type !== 'checkbox') next.click();
    next.focus();
    return true;
  }

  /* ---- the verse grid: two dimensions, no toggling ---- */

  function layout(box, list) {
    var boxRect = box.getBoundingClientRect();
    var cells = list.map(function (el) {
      var rect = el.getBoundingClientRect();
      return { el: el, top: Math.round(rect.top - boxRect.top), left: Math.round(rect.left - boxRect.left) };
    });
    var rows = [];
    cells.forEach(function (cell) {
      var row = rows.filter(function (r) { return Math.abs(r.top - cell.top) < 4; })[0];
      if (row) row.items.push(cell);
      else rows.push({ top: cell.top, items: [cell] });
    });
    rows.forEach(function (row) {
      row.items.sort(function (a, b) { return a.left - b.left; });
      row.items.forEach(function (cell, index) {
        cell.row = rows.indexOf(row);
        cell.col = index;
      });
    });
    return { cells: cells, rows: rows };
  }

  function moveTile(box, from, key) {
    var list = members(box);
    var laid = layout(box, list);
    var at = -1;
    laid.cells.forEach(function (cell, index) { if (cell.el === from) at = index; });
    if (at < 0) return false;
    var current = laid.cells[at];
    var target = null;
    if (key === 'Home') target = laid.cells[0];
    else if (key === 'End') target = laid.cells[laid.cells.length - 1];
    else if (key === 'ArrowRight' || key === 'ArrowLeft') {
      var row = laid.rows[current.row];
      var step = key === 'ArrowRight' ? 1 : -1;
      target = row.items[Math.max(0, Math.min(row.items.length - 1, row.items.indexOf(current) + step))];
    } else {
      var rowIndex = current.row + (key === 'ArrowDown' ? 1 : -1);
      if (laid.rows[rowIndex]) {
        var sameColumn = laid.rows[rowIndex].items.filter(function (c) { return c.col === current.col; })[0];
        target = sameColumn || laid.rows[rowIndex].items[0];
      }
    }
    if (!target || target.el === from) return false;
    sync(box, target.el);
    target.el.focus();
    return true;
  }

  /* ---- keys ---- */

  document.addEventListener('keydown', function (event) {
    if (event.altKey || event.ctrlKey || event.metaKey) return;
    var key = event.key;
    var box = event.target.closest ? event.target.closest(ANY_GROUP) : null;
    if (!box || !inOpenDialog(box)) return;

    if (box.matches(TILES)) {
      if (key === 'Enter' && event.target.type === 'checkbox') {
        event.preventDefault();
        event.target.click();
        return;
      }
      if (key !== 'ArrowLeft' && key !== 'ArrowRight' && key !== 'ArrowUp'
          && key !== 'ArrowDown' && key !== 'Home' && key !== 'End') return;
      event.preventDefault();
      moveTile(box, event.target, key);
      return;
    }

    if (key !== 'ArrowLeft' && key !== 'ArrowRight' && key !== 'Home' && key !== 'End') return;
    event.preventDefault();
    moveHorizontal(box, event.target, key);
  }, true);

  /* Keep the ring on the group when content arrives under the focus. */
  function applyAll(scope) {
    Array.prototype.forEach.call(scope.querySelectorAll(ANY_GROUP), apply);
  }

  function watch() {
    applyAll(document);
    var content = document.getElementById('editorContent');
    if (!content) return;
    var pending = null;
    new window.MutationObserver(function () {
      if (pending) return;
      pending = window.requestAnimationFrame(function () {
        pending = null;
        applyAll(document);
      });
    }).observe(content, { childList: true, subtree: true, attributes: true,
                          attributeFilter: ['hidden', 'tabindex', 'aria-pressed',
                                            'aria-selected', 'disabled'] });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', watch);
  } else {
    watch();
  }
  document.addEventListener('shell:page', watch);
})();