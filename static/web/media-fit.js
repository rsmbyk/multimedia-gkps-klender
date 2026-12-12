/* Fit mathematics shared by the OBS media source (spec 276, D007).
 *
 * The pure half of the projector's spec 158 fit: a scale for the requested
 * mode, the resulting size, the centred overflow, and pan clamping. The
 * projector keeps its own DOM-bound copy; this module serves the media
 * source, whose hosts and fit rules (decks always contain) differ. */
(function () {
  'use strict';

  function scaleFor(box, own, fit) {
    if (!box || !own || !own.w || !own.h) return 1;
    var byWidth = box.width / own.w;
    var byHeight = box.height / own.h;
    return fit === 'width' ? byWidth : fit === 'height' ? byHeight
      : Math.min(byWidth, byHeight);
  }

  function sizeFor(box, own, fit) {
    var scale = scaleFor(box, own, fit);
    return {w: Math.floor(own.w * scale), h: Math.floor(own.h * scale)};
  }

  /* Half the overflow each way: the content starts centred, so this is the
     travel that brings either edge to the box edge, and no further. */
  function overflowFor(size, box) {
    return {
      x: Math.max(0, Math.floor((size.w - box.width) / 2)),
      y: Math.max(0, Math.floor((size.h - box.height) / 2))
    };
  }

  function clampPan(pan, overflow) {
    return {
      x: Math.min(overflow.x, Math.max(-overflow.x, pan.x || 0)),
      y: Math.min(overflow.y, Math.max(-overflow.y, pan.y || 0))
    };
  }

  window.GKPSMediaFit = {
    scaleFor: scaleFor,
    sizeFor: sizeFor,
    overflowFor: overflowFor,
    clampPan: clampPan
  };
})();
