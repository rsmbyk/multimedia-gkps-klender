/* GKPS day/night theme (spec 267). Loaded as a blocking script before the
 * stylesheets in reading/base.html; boots at parse time and wires the control
 * on DOMContentLoaded. Not loaded by the OBS dock or projector.
 *
 * Contract: specs/267-daynight-theme/contracts/theme-api.md
 */
(function () {
  'use strict';

  var MODES = ['daynight', 'system', 'dark', 'light'];
  var LABELS = {
    daynight: 'Day/night mode',
    light: 'Light mode',
    dark: 'Dark mode',
    system: 'System mode'
  };
  var THEME_KEY = 'gkps-theme';
  var WEEK_KEY = 'gkps-theme-week';
  var POS_KEY = 'gkps-position';
  var POS_MAX_AGE = 30 * 24 * 60 * 60 * 1000; // 30 days
  var DAYLIGHT_HORIZON = -0.833;

  function root() { return document.documentElement; }

  function safe(fn, fallback) {
    try { return fn(); } catch (e) { return fallback; }
  }

  function readStore(key) {
    return safe(function () { return localStorage.getItem(key); }, null);
  }

  function writeStore(key, value) {
    return safe(function () { localStorage.setItem(key, value); return true; }, false);
  }

  function validMode(value) {
    return MODES.indexOf(value) !== -1 ? value : null;
  }

  function finite(n) { return typeof n === 'number' && isFinite(n); }

  function round1(n) { return Math.round(n * 10) / 10; }

  function parsePosition(raw) {
    if (!raw) return null;
    return safe(function () {
      var obj = typeof raw === 'string' ? JSON.parse(raw) : raw;
      if (!obj || typeof obj !== 'object') return null;
      var lat = Number(obj.lat);
      var lon = Number(obj.lon);
      if (!finite(lat) || !finite(lon)) return null;
      if (lat < -90 || lat > 90 || lon < -180 || lon > 180) return null;
      var at = Number(obj.at);
      if (!finite(at)) return null;
      return {lat: round1(lat), lon: round1(lon), src: 'geo', at: at};
    }, null);
  }

  function readCachedFix(now) {
    var pos = parsePosition(readStore(POS_KEY));
    if (!pos) return null;
    if (now - pos.at > POS_MAX_AGE) return null;
    return pos;
  }

  function readIpPosition() {
    var el = root();
    if (!el || !el.dataset) return null;
    var lat = Number(el.dataset.ipLat);
    var lon = Number(el.dataset.ipLon);
    if (!finite(lat) || !finite(lon)) return null;
    if (lat < -90 || lat > 90 || lon < -180 || lon > 180) return null;
    return {lat: round1(lat), lon: round1(lon), source: 'ip'};
  }

  function timezoneOffsetMinutes(date) {
    // Current UTC offset in minutes, positive east of UTC.
    // getTimezoneOffset() returns minutes behind UTC (Jakarta = -420).
    return -date.getTimezoneOffset();
  }

  function standardOffsetMinutes(date) {
    // Approximate the timezone's standard (non-DST) UTC offset using the
    // smaller absolute offset seen around Jan/Jul of the same year.
    return safe(function () {
      var y = date.getFullYear();
      var jan = new Date(y, 0, 1, 12, 0, 0);
      var jul = new Date(y, 6, 1, 12, 0, 0);
      var offJan = -jan.getTimezoneOffset();
      var offJul = -jul.getTimezoneOffset();
      // Standard time is the smaller offset (closer to UTC) for most zones;
      // for southern-hemisphere DST the smaller absolute magnitude is also
      // the standard offset. Pick the one with smaller absolute value.
      return Math.abs(offJan) <= Math.abs(offJul) ? offJan : offJul;
    }, timezoneOffsetMinutes(date));
  }

  function timezoneBaseline(now) {
    // Latitude 0, longitude 15° × standard UTC offset (spec 267 FR-009/FR-014).
    var offsetMin = safe(function () {
      // Probe Intl availability; a broken Intl means we fall back.
      if (typeof Intl === 'undefined' || typeof Intl.DateTimeFormat !== 'function') {
        return timezoneOffsetMinutes(now);
      }
      // Touch resolvedOptions() to surface a broken Intl implementation.
      new Intl.DateTimeFormat().resolvedOptions();
      return standardOffsetMinutes(now);
    }, null);
    if (offsetMin === null) {
      offsetMin = safe(function () { return timezoneOffsetMinutes(now); }, 0);
    }
    if (!finite(offsetMin)) offsetMin = 0;
    var lon = round1((offsetMin / 60) * 15);
    if (lon < -180) lon = -180;
    if (lon > 180) lon = 180;
    return {lat: 0, lon: lon, source: 'baseline'};
  }

  function position(now) {
    var t = now instanceof Date ? now : new Date();
    var fix = readCachedFix(t.getTime());
    if (fix) return {lat: fix.lat, lon: fix.lon, source: 'geo'};
    var ip = readIpPosition();
    if (ip) return ip;
    return timezoneBaseline(t);
  }

  // --- sun ---------------------------------------------------------------

  function toRad(deg) { return deg * Math.PI / 180; }
  function toDeg(rad) { return rad * 180 / Math.PI; }

  function dayOfYear(date) {
    var start = Date.UTC(date.getUTCFullYear(), 0, 0);
    var now = Date.UTC(date.getUTCFullYear(), date.getUTCMonth(), date.getUTCDate());
    return (now - start) / 86400000;
  }

  function sunAltitude(ms, lat, lon) {
    // NOAA solar calculator (spec 267 D001): geometric altitude, degrees.
    var date = new Date(ms);
    var d = dayOfYear(date);
    var hour = date.getUTCHours() + date.getUTCMinutes() / 60 +
               date.getUTCSeconds() / 3600 + date.getUTCMilliseconds() / 3600000;
    var gamma = 2 * Math.PI / 365 * (d - 1 + (hour - 12) / 24);
    var eqtime = 229.18 * (0.000075 + 0.001868 * Math.cos(gamma) -
      0.032077 * Math.sin(gamma) - 0.014615 * Math.cos(2 * gamma) -
      0.040849 * Math.sin(2 * gamma));
    var decl = 0.006918 - 0.399912 * Math.cos(gamma) + 0.070257 * Math.sin(gamma) -
      0.006758 * Math.cos(2 * gamma) + 0.000907 * Math.sin(2 * gamma) -
      0.002697 * Math.cos(3 * gamma) + 0.00148 * Math.sin(3 * gamma);
    var timeOffset = eqtime + 4 * lon;
    var tst = hour * 60 + timeOffset;
    var ha = tst / 4 - 180;
    var cosZenith = Math.sin(toRad(lat)) * Math.sin(decl) +
      Math.cos(toRad(lat)) * Math.cos(decl) * Math.cos(toRad(ha));
    cosZenith = Math.max(-1, Math.min(1, cosZenith));
    return toDeg(Math.asin(cosZenith));
  }

  function isDaylight(ms, lat, lon) {
    return sunAltitude(ms, lat, lon) >= DAYLIGHT_HORIZON;
  }

  // --- week marker -------------------------------------------------------

  function pad2(n) { return (n < 10 ? '0' : '') + n; }

  function localDateParts(ms) {
    var d = new Date(ms);
    return {y: d.getFullYear(), m: d.getMonth() + 1, d: d.getDate(), wd: d.getDay()};
  }

  function weekKey(ms) {
    var p = localDateParts(ms);
    // Monday of this local week. JS getDay(): Sun=0..Sat=6.
    var delta = (p.wd + 6) % 7; // days since Monday
    var monday = new Date(p.y, p.m - 1, p.d - delta, 12, 0, 0);
    return monday.getFullYear() + '-' + pad2(monday.getMonth() + 1) + '-' + pad2(monday.getDate());
  }

  // --- state -------------------------------------------------------------

  var state = {mode: 'daynight', palette: 'light'};
  var started = false;

  function current() {
    var el = root();
    return {
      mode: (el && el.dataset && el.dataset.themeMode) || state.mode,
      palette: (el && el.dataset && el.dataset.theme) || state.palette
    };
  }

  function readMode() {
    var raw = readStore(THEME_KEY);
    return validMode(raw) || 'daynight';
  }

  function resolvePalette(mode, ms) {
    if (mode === 'light' || mode === 'dark') return mode;
    if (mode === 'system') {
      return safe(function () {
        return window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
      }, 'light');
    }
    var p = position(new Date(ms));
    return isDaylight(ms, p.lat, p.lon) ? 'light' : 'dark';
  }

  function writeRoot(mode, palette) {
    var el = root();
    if (!el || !el.dataset) return;
    el.dataset.themeMode = mode;
    el.dataset.theme = palette;
  }

  function labelFor(mode) {
    return LABELS[mode] || LABELS.daynight;
  }

  function labelButton(mode) {
    var btn = document.getElementById('themeBtn');
    if (!btn) return;
    var label = labelFor(mode);
    btn.setAttribute('aria-label', label);
    btn.setAttribute('data-tip', label);
  }

  function paint(mode, palette) {
    state = {mode: mode, palette: palette};
    writeRoot(mode, palette);
    labelButton(mode);
    return {mode: mode, palette: palette};
  }

  function readWeekMarker() {
    var raw = readStore(WEEK_KEY);
    if (typeof raw !== 'string' || !/^\d{4}-\d{2}-\d{2}$/.test(raw)) return null;
    return raw;
  }

  function writeWeekMarker(key) {
    writeStore(WEEK_KEY, key);
  }

  function applyWeekCheck(mode, nowMs, isBoot) {
    // Returns the mode to use after the Monday-reset check (spec 267 FR-006-008).
    // Absent -> record without reset. Older -> reset to daynight + record.
    // Newer -> re-base (record current). Equal -> no change.
    var current = weekKey(nowMs);
    var marker = readWeekMarker();
    if (marker === null) {
      writeWeekMarker(current);
      return mode;
    }
    if (marker === current) return mode;
    if (marker > current) {
      // Future marker (clock moved back): re-base, do not reset.
      writeWeekMarker(current);
      return mode;
    }
    // marker < current: a new local week has started.
    writeWeekMarker(current);
    writeStore(THEME_KEY, 'daynight');
    return 'daynight';
  }

  function boot() {
    var now = Date.now();
    var mode = readMode();
    mode = applyWeekCheck(mode, now, true);
    var palette = resolvePalette(mode, now);
    state = {mode: mode, palette: palette};
    writeRoot(mode, palette);
    return {mode: mode, palette: palette};
  }

  function readModeIfValid() {
    var raw;
    try { raw = localStorage.getItem(THEME_KEY); }
    catch (e) { return {ok: false, mode: null}; }
    var mode = validMode(raw);
    if (!mode) return {ok: false, mode: null};
    return {ok: true, mode: mode};
  }

  function applyWeekCheckFromStorage(mode, nowMs) {
    // Like applyWeekCheck but reads marker with guarded storage; on unreadable
    // storage it returns the mode unchanged (no-op reset, FR-013/US3/AC5).
    var current = weekKey(nowMs);
    var marker;
    try { marker = localStorage.getItem(WEEK_KEY); }
    catch (e) { return mode; }
    if (typeof marker !== 'string' || !/^\d{4}-\d{2}-\d{2}$/.test(marker)) {
      safe(function () { localStorage.setItem(WEEK_KEY, current); });
      return mode;
    }
    if (marker === current) return mode;
    if (marker > current) {
      safe(function () { localStorage.setItem(WEEK_KEY, current); });
      return mode;
    }
    // older marker: reset to daynight once for this local week.
    safe(function () { localStorage.setItem(WEEK_KEY, current); });
    safe(function () { localStorage.setItem(THEME_KEY, 'daynight'); });
    return 'daynight';
  }

  function sync() {
    // 60s / visibility / pageshow check (spec 267 D004): re-run the week-marker
    // check and adopt stored mode only when the read succeeds and is valid.
    var now = Date.now();
    var read = readModeIfValid();
    var mode = read.ok ? read.mode : state.mode;
    mode = applyWeekCheckFromStorage(mode, now);
    // If applyWeekCheckFromStorage reset to daynight it also wrote storage;
    // if storage was unreadable it returned the mode unchanged (no-op).
    var palette = resolvePalette(mode, now);
    return paint(mode, palette);
  }

  function tick() {
    sync();
  }

  function setMode(mode, persist) {
    if (persist === undefined) persist = true;
    var next = validMode(mode) || 'daynight';
    if (persist) writeStore(THEME_KEY, next);
    var palette = resolvePalette(next, Date.now());
    return paint(next, palette);
  }

  function cycle() {
    var idx = MODES.indexOf(state.mode);
    var next = MODES[(idx + 1) % MODES.length];
    return setMode(next, true);
  }

  function onSystemSchemeChange() {
    if (state.mode !== 'system') return;
    var palette = resolvePalette('system', Date.now());
    paint('system', palette);
  }

  // --- geolocation prompt (FR-020/FR-021) --------------------------------

  var geoAsked = false;

  function cacheGeoFix(lat, lon) {
    var obj = {lat: round1(lat), lon: round1(lon), src: 'geo', at: Date.now()};
    if (!finite(obj.lat) || !finite(obj.lon)) return;
    if (obj.lat < -90 || obj.lat > 90 || obj.lon < -180 || obj.lon > 180) return;
    writeStore(POS_KEY, JSON.stringify(obj));
  }

  function applyGeoFix(lat, lon) {
    if (!finite(lat) || !finite(lon)) return;
    if (lat < -90 || lat > 90 || lon < -180 || lon > 180) return;
    cacheGeoFix(lat, lon);
    // A late fix after the mode changed is cached but must not repaint.
    if (state.mode !== 'daynight') return;
    var palette = resolvePalette('daynight', Date.now());
    paint('daynight', palette);
  }

  function requestGeo() {
    if (geoAsked) return;
    if (state.mode !== 'daynight') return;
    if (typeof navigator === 'undefined' || !navigator.geolocation ||
        typeof navigator.geolocation.getCurrentPosition !== 'function') return;
    geoAsked = true;
    safe(function () {
      navigator.geolocation.getCurrentPosition(function (pos) {
        safe(function () {
          if (!pos || !pos.coords) return;
          applyGeoFix(Number(pos.coords.latitude), Number(pos.coords.longitude));
        });
      }, function () {
        // denial, timeout, unavailable: silent, no retry this page load.
      }, {timeout: 10000, maximumAge: 0});
    });
  }

  function maybeRequestGeo() {
    if (geoAsked) return;
    if (state.mode !== 'daynight') return;
    if (typeof document !== 'undefined' && document.visibilityState === 'hidden') {
      // Defer until the page becomes visible (FR-020).
      var onVisible = function () {
        if (document.visibilityState !== 'visible') return;
        document.removeEventListener('visibilitychange', onVisible);
        requestGeo();
      };
      document.addEventListener('visibilitychange', onVisible);
      return;
    }
    requestGeo();
  }

  function scheduleGeo() {
    if (typeof window === 'undefined') return;
    if (document.readyState === 'complete') {
      // Already loaded (e.g. start() ran late) - schedule after paint.
      setTimeout(maybeRequestGeo, 0);
    } else {
      window.addEventListener('load', function () { setTimeout(maybeRequestGeo, 0); }, {once: true});
    }
  }

  function start() {
    if (started) return;
    started = true;
    labelButton(state.mode);
    var btn = document.getElementById('themeBtn');
    if (!btn) return;
    btn.addEventListener('click', function () { cycle(); });
    safe(function () {
      var mql = window.matchMedia('(prefers-color-scheme: dark)');
      var handler = function () { onSystemSchemeChange(); };
      if (mql.addEventListener) mql.addEventListener('change', handler);
      else if (mql.addListener) mql.addListener(handler);
    });
    safe(function () {
      document.addEventListener('visibilitychange', function () {
        if (document.visibilityState === 'visible') sync();
      });
      window.addEventListener('pageshow', function () { sync(); });
      window.setInterval(tick, 60000);
    });
    scheduleGeo();
  }

  window.GKPSTheme = {
    MODES: MODES.slice(),
    LABELS: LABELS,
    boot: boot,
    start: start,
    sync: sync,
    setMode: setMode,
    cycle: cycle,
    current: current,
    position: function () { return position(new Date()); },
    sunAltitude: sunAltitude,
    isDaylight: isDaylight,
    weekKey: weekKey
  };

  // Boot at parse time (contract). Template wiring decides whether this is
  // loaded; T009 makes it the only boot path.
  boot();
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', start);
  } else {
    start();
  }
})();
