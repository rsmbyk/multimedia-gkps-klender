/* The rail is one Tab stop (spec 273, US1).
 *
 * Every tile in the rail used to be its own stop -- seven presses to cross a
 * nav the operator never types in, on a page whose service list already costs
 * three stops a row. The rail now answers Tab once: exactly one of its tiles
 * holds the page's order, and Arrow Up/Down move the ring inside it, Home/End
 * take its ends, and Enter/Space open the tile under the ring exactly as a
 * pointer click does. Nothing here activates a tile -- the arrows only move.
 *
 * The stop follows the ring, so a Tab away and back returns to the tile the
 * operator left. A tile with nothing to show (the transfer tile until a
 * transfer runs) takes no place in the ring.
 */
(function () {
  'use strict';

  var rail = document.querySelector('.rail');
  if (!rail) return;

  var TILE = 'a[href], button:not([disabled])';

  function tiles() {
    return Array.prototype.slice.call(rail.querySelectorAll(TILE)).filter(function (tile) {
      return !!(tile.offsetWidth || tile.offsetHeight || tile.getClientRects().length);
    });
  }

  /* A value written only when it differs, so the observer below cannot be fed
     its own writes as an endless tail. */
  function setTab(tile, value) {
    if (tile && tile.getAttribute('tabindex') !== value) tile.setAttribute('tabindex', value);
  }

  /* One tile holds the stop; the rest are reached by the arrows. */
  function hold(active) {
    tiles().forEach(function (tile) {
      setTab(tile, tile === active ? '0' : '-1');
    });
  }

  function ring() {
    var list = tiles();
    var at = list.indexOf(document.activeElement);
    if (at < 0) at = list.indexOf(document.activeElement && document.activeElement.closest
      ? document.activeElement.closest(TILE) : null);
    return { list: list, at: at };
  }

  /* The tile the page marks current is where the operator is, so it holds the
     stop; with none marked -- a reading page shows its section through the
     panel, not `aria-current` -- the rail's first tile does. */
  function settle() {
    var list = tiles();
    var focused = list.filter(function (tile) { return tile === document.activeElement; })[0];
    var held = list.filter(function (tile) { return tile.getAttribute('tabindex') === '0'; })[0];
    var marked = rail.querySelector('[aria-current="page"]');
    hold(focused || held || (list.indexOf(marked) >= 0 ? marked : list[0]));
  }

  settle();

  /* The shell reconciles a swapped page's markup onto the live nodes and drops
     the attributes the fresh markup lacks (reading.js `reconcileNode`), which
     can strip the stop from every tile at once -- so the rail watches its own
     `tabindex` and settles again, the way the sidebars' lists do. */
  (function watch() {
    var pending = null;
    new window.MutationObserver(function () {
      if (pending) return;
      pending = window.requestAnimationFrame(function () {
        pending = null;
        settle();
      });
    }).observe(rail, { childList: true, attributes: true, attributeFilter: ['tabindex', 'hidden'] });
  })();

  rail.addEventListener('focusin', function (event) {
    var tile = event.target.closest ? event.target.closest(TILE) : null;
    if (tile && rail.contains(tile)) hold(tile);
  });

  rail.addEventListener('keydown', function (event) {
    if (event.altKey || event.ctrlKey || event.metaKey) return;
    var key = event.key;
    if (key !== 'ArrowDown' && key !== 'ArrowUp' && key !== 'Home' && key !== 'End') return;
    var here = ring();
    if (here.at < 0) return;
    var to = here.at;
    if (key === 'ArrowDown') to = Math.min(here.list.length - 1, here.at + 1);
    else if (key === 'ArrowUp') to = Math.max(0, here.at - 1);
    else if (key === 'Home') to = 0;
    else to = here.list.length - 1;
    /* The ring holds at the ends rather than wrapping: a rail is a place, not
       a cycle, and wrapping a 7-tile list costs the operator their bearings. */
    event.preventDefault();
    hold(here.list[to]);
    here.list[to].focus();
  }, true);
})();
