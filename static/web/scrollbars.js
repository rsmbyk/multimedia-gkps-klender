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

  /* Grab assist (spec 270 revision 10, owner: the 3px thumb cannot be grabbed reliably, and
     a press beside it track-clicks a page-jump — the snappy friction reported on the live
     preview). A primary-button press in the 10px strip at a scroller's right edge, level
     with its thumb and not on interactive content, drags proportionally: pointer captured
     on the scroller, scrollTop mapped from the thumb's travel. Presses on the painted lane
     itself are left to the native drag untouched, as are touch presses and RTL panes.
     The strip sits in padding on padded panes (content and its row buttons end further
     left), and the interactive-descendant check keeps rows safe elsewhere. */
  var GRAB_STRIP_PX = 10;
  var grab = null;

  function scrollableAncestor(node) {
    var el = node instanceof Element ? node : null;
    while (el && el !== document.documentElement) {
      var style = getComputedStyle(el);
      if ((style.overflowY === 'auto' || style.overflowY === 'scroll') &&
          el.scrollHeight > el.clientHeight + 1) return el;
      el = el.parentElement;
    }
    return null;
  }

  function thumbGeometry(el) {
    var thumbH = Math.max(10, el.clientHeight * el.clientHeight / el.scrollHeight);
    var range = el.scrollHeight - el.clientHeight;
    var travel = el.clientHeight - thumbH;
    var top = range > 0 ? (el.scrollTop / range) * travel : 0;
    return { thumbH: thumbH, travel: travel, top: top, range: range };
  }

  /* Snap while dragging (revision 11, owner: the 200ms colour morph trails the grab and
     reads as friction even though measured tracking lag is ~0px). A pointerdown on the
     painted lane (native drag, untouched) or an assisted grab marks the scroller
     `is-scrolldragging`, whose CSS zeroes the morph duration for the drag's length; release,
     cancel or window blur clears it and the normal morph resumes. */
  var nativeDrag = null;

  document.addEventListener('pointerdown', function (event) {
    if (grab || nativeDrag || event.button !== 0 || event.pointerType === 'touch') return;
    var scroller = scrollableAncestor(event.target);
    if (!scroller) return;
    var style = getComputedStyle(scroller);
    if (style.direction === 'rtl') return;
    var interactive = event.target instanceof Element &&
      event.target.closest('button, a, input, select, textarea, [role="button"]');
    if (interactive && scroller.contains(interactive)) return;
    var rect = scroller.getBoundingClientRect();
    var borderR = parseFloat(style.borderRightWidth) || 0;
    var borderT = parseFloat(style.borderTopWidth) || 0;
    var fromRight = (rect.right - borderR) - event.clientX;
    var laneW = parseFloat(getComputedStyle(scroller, '::-webkit-scrollbar').width) || 3;
    var geo = thumbGeometry(scroller);
    var relY = event.clientY - rect.top - borderT;
    if (relY < geo.top || relY > geo.top + geo.thumbH) return;  // level with the thumb only
    if (fromRight < laneW) {
      nativeDrag = { el: scroller, id: event.pointerId };
      scroller.classList.add('is-scrolldragging');
      return;
    }
    if (fromRight > GRAB_STRIP_PX) return;
    grab = {
      el: scroller, id: event.pointerId, offset: relY - geo.top,
      top0: rect.top + borderT, startScrollTop: scroller.scrollTop
    };
    scroller.classList.add('is-scrolldragging');
    try { scroller.setPointerCapture(event.pointerId); }
    catch (err) { grab = null; scroller.classList.remove('is-scrolldragging'); return; }
    event.preventDefault();
  }, true);

  // keep a native track-click (page jump) from firing under an assisted grab
  document.addEventListener('mousedown', function (event) {
    if (grab) event.preventDefault();
  }, true);

  document.addEventListener('pointermove', function (event) {
    if (!grab || event.pointerId !== grab.id) return;
    var el = grab.el;
    var geo = thumbGeometry(el);
    var top = event.clientY - grab.top0 - grab.offset;
    if (top < 0) top = 0;
    if (top > geo.travel) top = geo.travel;
    el.scrollTop = geo.travel > 0 ? (top / geo.travel) * geo.range : grab.startScrollTop;
    event.preventDefault();
  });

  function clearDragging() {
    if (grab) {
      try { grab.el.releasePointerCapture(grab.id); } catch (err) { /* already gone */ }
      grab.el.classList.remove('is-scrolldragging');
      grab = null;
    }
    if (nativeDrag) {
      nativeDrag.el.classList.remove('is-scrolldragging');
      nativeDrag = null;
    }
  }

  function endGrab(event) {
    if ((grab && event.pointerId === grab.id) ||
        (nativeDrag && event.pointerId === nativeDrag.id)) clearDragging();
  }
  document.addEventListener('pointerup', endGrab);
  document.addEventListener('pointercancel', endGrab);
  window.addEventListener('blur', clearDragging);
})();
