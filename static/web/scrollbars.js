/* Scroll-activity brightening (spec 270): while a pane scrolls — and for 100ms after its
   last scroll event (revisions 6–7: shortened 1s → 300ms → 100ms at the owner's request,
   so the thumb pulses bright and is dim again within ~300ms) — it carries `is-scrolling`,
   and its scrollbar thumb morphs
   to the active tone instead of resting dim (the morph itself is CSS: the registered
   --scroll-dim transitioned on the scroller). Pointer-over-pane brightening is CSS alone;
   this script only covers movement.

   One delegated listener on `document` in the capture phase: `scroll` does not bubble,
   but capture listeners on ancestors still receive every pane's scroll (measured in
   Chromium). That keeps one wiring for panels swapped in by fetch — no per-panel init,
   and a pane that has left the document simply never scrolls again. The document's own
   scroll arrives with `document` as target and marks the root element instead. */
(function () {
  'use strict';

  var IDLE_MS = 100;
  var timers = new WeakMap();

  document.addEventListener('scroll', function (event) {
    var target = event.target === document ? document.documentElement : event.target;
    if (!(target instanceof Element)) return;
    target.classList.add('is-scrolling');
    var pending = timers.get(target);
    if (pending) clearTimeout(pending);
    timers.set(target, setTimeout(function () {
      target.classList.remove('is-scrolling');
      timers.delete(target);
    }, IDLE_MS));
  }, true);
})();
