/* A stage group is one Tab stop, walked with the arrows (spec 273, US4).
 *
 * The stage's controls arrive in clusters: the Bible's TB/SIM toggle, a service's
 * four add tiles, an entry's Preview/Edit/Delete, the Media Library's filter
 * pills, a file row's own buttons. Each cluster was one stop per button, so the
 * stage read as a wall of presses (27 stops on a three-entry service) even
 * though the eye sees a group. A cluster marked `role="group"` or
 * `data-nav-group` now answers Tab once; Arrow Left/Right (and Home/End) move
 * the ring inside it, and the stop follows the ring.
 *
 * Dialogs keep their own treatment for now: everything here is scoped to the
 * reading stage outside a `<dialog>`, so the entry forms are untouched.
 */
(function () {
  'use strict';

  var GROUPS = '[role="group"], [data-nav-group]';
  var MEMBER = 'a[href], button:not([disabled]), input:not([disabled]),' +
    ' select:not([disabled]), textarea:not([disabled])';

  function painted(el) {
    if (!el) return false;
    for (var n = el; n && n !== document.documentElement; n = n.parentElement) {
      var style = window.getComputedStyle(n);
      if (style.display === 'none' || style.visibility === 'hidden') return false;
    }
    return !!(el.offsetWidth || el.offsetHeight || el.getClientRects().length);
  }

  /* The stage, not a dialog: the modals' own groups are specified separately. */
  function inScope(box) {
    return !!box.closest('#read') && !box.closest('dialog');
  }

  function groups() {
    return Array.prototype.slice.call(document.querySelectorAll(GROUPS)).filter(inScope);
  }

  /* A group's members are its links, buttons and fields -- what the app's
     clusters are made of. `tabindex` is ignored so this file's own `-1` writes
     do not shrink the set. */
  function members(box) {
    return Array.prototype.slice.call(box.querySelectorAll(MEMBER)).filter(painted);
  }

  /* A value written only when it differs, so the observer cannot be fed its own
     writes as an endless tail. */
  function setTab(element, value) {
    if (element && element.getAttribute('tabindex') !== value) {
      element.setAttribute('tabindex', value);
    }
  }

  function holder(box) {
    var list = members(box);
    var held = list.filter(function (el) { return el.getAttribute('tabindex') === '0'; });
    if (held.length === 1) return held[0];
    /* A toggle opens on the choice it is showing, not on its first button. */
    return list.filter(function (el) {
      return el.getAttribute('aria-pressed') === 'true'
        || el.getAttribute('aria-checked') === 'true';
    })[0] || list[0] || null;
  }

  function sync(box, keep) {
    var list = members(box);
    if (!list.length) return;
    var target = keep && list.indexOf(keep) >= 0 ? keep : holder(box);
    list.forEach(function (el) { setTab(el, el === target ? '0' : '-1'); });
  }

  function move(box, from, key) {
    var list = members(box);
    var at = list.indexOf(from);
    if (at < 0) return false;
    var to = at;
    if (key === 'ArrowRight') to = Math.min(list.length - 1, at + 1);
    else if (key === 'ArrowLeft') to = Math.max(0, at - 1);
    else if (key === 'Home') to = 0;
    else to = list.length - 1;
    if (to === at) return false;
    sync(box, list[to]);
    list[to].focus();
    return true;
  }

  document.addEventListener('keydown', function (event) {
    if (event.altKey || event.ctrlKey || event.metaKey) return;
    var key = event.key;
    if (key !== 'ArrowLeft' && key !== 'ArrowRight' && key !== 'Home' && key !== 'End') return;
    var box = event.target.closest ? event.target.closest(GROUPS) : null;
    if (!box || !inScope(box)) return;
    if (move(box, event.target, key)) event.preventDefault();
  }, true);

  document.addEventListener('focusin', function (event) {
    var box = event.target.closest ? event.target.closest(GROUPS) : null;
    if (box && inScope(box)) sync(box, event.target);
  }, true);

  function observe(box) {
    if (box.dataset.navGroup === 'on') return;
    box.dataset.navGroup = 'on';
    sync(box);
    var pending = null;
    var observer = new window.MutationObserver(function () {
      if (pending) return;
      pending = window.requestAnimationFrame(function () {
        pending = null;
        sync(box, box.contains(document.activeElement) ? document.activeElement : null);
      });
    });
    observer.observe(box, { childList: true, subtree: true, attributes: true,
                            attributeFilter: ['hidden', 'tabindex', 'aria-pressed',
                                              'aria-checked', 'disabled'] });
  }

  function boot() {
    groups().forEach(observe);
  }

  /* A stage swap replaces whole clusters: re-attach to whatever is unwired. */
  function watchForNewGroups() {
    var pending = null;
    new window.MutationObserver(function () {
      if (pending) return;
      pending = window.requestAnimationFrame(function () {
        pending = null;
        boot();
      });
    }).observe(document.body, { childList: true, subtree: true });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', function () {
      boot();
      watchForNewGroups();
    });
  } else {
    boot();
    watchForNewGroups();
  }

  document.addEventListener('shell:page', boot);
})();