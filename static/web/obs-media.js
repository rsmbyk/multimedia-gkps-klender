/* The OBS media source (spec 276).
 *
 * A listen-only browser source for service media, placed only in media
 * scenes. It follows the last media entry the dock pointed at and holds it
 * across songs and text (which it knows nothing about), remembering each
 * entry's page, video position, fit and pan in this browser profile.
 * Returning to an entry restores its frozen frame; playback resumes only
 * on the dock's play press — except scene entry (preview or program),
 * which restarts a held video from the beginning. Bytes come from the
 * local companion by verified identity, through the same loaders the
 * projector uses; unavailable bytes paint transparent, never an error.
 */
(function () {
  'use strict';

  var DISPLAY_CHANNEL = 'gkps-service-display';
  var MEDIA_CHANNEL = 'gkps-media-channel';
  var CMD_KEY = 'gkps-media';
  var INFO_KEY = 'gkps-media-info';
  var MEM_KEY = 'gkps-media-memory';
  var SCREEN_KEYS = [
    ['image_sha256', 'image'],
    ['video_sha256', 'video'],
    ['pdf_sha256', 'pdf'],
    ['slides_sha256', 'slides']
  ];

  var stage = document.getElementById('mediaStage');
  var placeholderEl = document.getElementById('mediaPlaceholder');
  var phIcon = document.getElementById('mediaPlaceholderIcon');
  var phTitle = document.getElementById('mediaPlaceholderTitle');
  var phMsg = document.getElementById('mediaPlaceholderMsg');
  var phSpinner = document.getElementById('mediaSpinner');
  var phLogo = document.getElementById('mediaPlaceholderLogo');
  var PH_ICONS = {
    empty: '<svg width="56" height="56" viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="7" y="9" width="34" height="29" rx="3"/><circle cx="17" cy="19" r="2.5"/><path d="m10 34 9-9 6 6 5-5 9 9"/></svg>',
    error: '<svg width="56" height="56" viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M24 7 43 40H5z"/><path d="M24 19v9"/><circle cx="24" cy="33.5" r="1.4" fill="currentColor" stroke="none"/></svg>'
  };
  var phKind = null;
  /* Fullscreen placeholders (FR-020): empty / loading / error morph in and
     out over the stage instead of leaving a blank page. */
  function showPlaceholder(kind, msg) {
    if (!placeholderEl) return;
    if (kind === 'none') {
      if (phKind === null) return;
      placeholderEl.classList.remove('is-shown'); phKind = null; return;
    }
    /* Already showing this state: the 10 s poll re-asserts it every cycle,
       and remove+re-add would restart the fade into a visible blink. */
    if (phKind === kind && placeholderEl.classList.contains('is-shown') &&
        phMsg.textContent === (msg || '')) return;
    placeholderEl.dataset.kind = kind;
    phIcon.innerHTML = kind === 'error' ? PH_ICONS.error : PH_ICONS.empty;
    phIcon.style.display = (kind === 'loading' || kind === 'empty') ? 'none' : '';
    /* Empty state is branding only: the washed GKPS logo, no text. */
    if (phLogo) phLogo.hidden = kind !== 'empty';
    phTitle.hidden = kind === 'empty';
    phMsg.hidden = kind === 'empty';
    phSpinner.hidden = kind !== 'loading';
    phTitle.textContent = kind === 'loading' ? 'Loading media'
      : kind === 'error' ? 'Media unavailable' : 'No media';
    phMsg.textContent = msg || '';
    placeholderEl.classList.remove('is-shown');
    void placeholderEl.offsetWidth;
    placeholderEl.classList.add('is-shown');
    phKind = kind;
  }
  function errorMessage(err, fallback) {
    if (err && err.name === 'TypeError') {
      return 'Local library unavailable — check the Media Library companion is running.';
    }
    if (err && err.message) return err.message;
    return fallback || 'This media could not be shown on this computer.';
  }
  var cache = {};            /* service id -> {screens, entries} */
  var lastPaint = null;      /* the payload the stage was last painted from (spec 323 FR-013) */
  var lastIndex = null;      /* the resolved screen index of that paint {service, index} */
  var pending = {};          /* service id -> callbacks */
  var held = null;           /* {key, sha, family} currently painted */
  var host = null;           /* .media-host element */
  var el = null;             /* the painted img/video/canvas */
  var own = null;            /* natural size {w, h} of the painted content */
  var doc = null;            /* loaded PDF document (pdf/slides) */
  var pageCount = null;
  var pageNow = 1;
  var fitNow = 'contain';
  var pan = {x: 0, y: 0};
  var overflow = {x: 0, y: 0};
  var videoCtl = null;
  var videoReady = false;
  var heldUrls = [];
  var controller = null;
  var loadToken = 0;
  var activeNow = false;
  var panRate = {x: 0, y: 0};
  var panRaf = null;
  var panLast = 0;
  var panSavedAt = 0;
  var lastInfoAt = 0;
  var loadFailed = false;

  /* ---------- profile records ------------------------------------------- */

  function readJSON(key) {
    try { return JSON.parse(localStorage.getItem(key) || 'null'); }
    catch (e) { return null; }
  }
  function writeJSON(key, value) {
    try { localStorage.setItem(key, JSON.stringify(value)); } catch (e) { /* private mode */ }
  }

  var memory = readJSON(MEM_KEY) || {entries: {}};
  if (!memory.entries) memory = {entries: {}};

  function memOf(key) { return memory.entries[key] || null; }
  function memSave() { writeJSON(MEM_KEY, memory); }
  function memSet(key, patch) {
    var m = memory.entries[key] || {};
    Object.keys(patch).forEach(function (k) { m[k] = patch[k]; });
    memory.entries[key] = m;
    memSave();
    return m;
  }

  var cmd = {entry_key: null, page: 1, fit: 'contain', intent: null, seq: 0, seek_s: null, seek_seq: 0};
  var lastIntentSeq = 0;
  var lastSeekSeq = 0;
  function readCmd() {
    var raw = readJSON(CMD_KEY);
    if (raw && typeof raw === 'object') {
      cmd = {
        entry_key: raw.entry_key || null,
        page: Math.max(1, Number(raw.page) || 1),
        fit: raw.fit === 'width' || raw.fit === 'height' ? raw.fit : 'contain',
        intent: raw.intent === 'play' || raw.intent === 'pause' || raw.intent === 'stop'
          ? raw.intent : null,
        seq: Number(raw.seq) || 0,
        seek_s: raw.seek_s != null ? Number(raw.seek_s) : null,
        seek_seq: Number(raw.seek_seq) || 0
      };
    }
    return cmd;
  }

  var info = {entry_key: null, sha256: null, page_count: null, page: 1,
              fit: 'contain', playing: false, duration_s: 0,
              position_s: 0, overflow: {x: 0, y: 0}};
  function publish(force) {
    var now = Date.now();
    if (!force && now - lastInfoAt < 800) return;
    lastInfoAt = now;
    info.entry_key = held ? held.key : null;
    info.sha256 = held ? held.sha : null;
    info.page_count = pageCount;
    info.page = pageNow;
    info.fit = fitNow;
    info.duration_s = (videoCtl && videoCtl.video && isFinite(videoCtl.video.duration))
      ? videoCtl.video.duration : 0;
    info.overflow = {x: Math.round(overflow.x), y: Math.round(overflow.y)};
    info.pan = {x: Math.round(pan.x), y: Math.round(pan.y)};
    if (videoCtl && videoCtl.video) info.position_s = Number(videoCtl.video.currentTime) || 0;
    writeJSON(INFO_KEY, info);
  }

  function readState() {
    try {
      var stored = readJSON('gkps-display');
      if (stored && typeof stored === 'object' &&
          window.GKPSDisplaySession && window.GKPSDisplaySession.owns(stored)) {
        return {service: stored.service == null ? null : Number(stored.service),
                screen: Number(stored.screen) || 0,
                on: stored.on === true,
                goto: stored.goto || null};
      }
    } catch (e) { /* no stored state */ }
    return {service: null, screen: 0, on: false, goto: null};
  }

  /* ---------- the service islands (the overlay's own fetch pattern) ------ */

  function ensure(service, done) {
    if (cache[service]) { done(cache[service]); return; }
    if (pending[service]) { pending[service].push(done); return; }
    pending[service] = [done];
    fetch('/projector?service=' + encodeURIComponent(service),
          {credentials: 'same-origin', cache: 'no-store'})
      .then(function (response) { return response.ok ? response.text() : ''; })
      .then(function (html) {
        var callbacks = pending[service] || [];
        delete pending[service];
        if (!html) { callbacks.forEach(function (fn) { fn(null); }); return; }
        var parsed = new DOMParser().parseFromString(html, 'text/html');
        var screens = parsed.getElementById('projectorScreenData');
        var entries = parsed.getElementById('projectorEntryData');
        if (!screens) { callbacks.forEach(function (fn) { fn(null); }); return; }
        var data = {
          screens: JSON.parse(screens.textContent) || [],
          entries: entries ? JSON.parse(entries.textContent) || [] : []
        };
        cache[service] = data;
        callbacks.forEach(function (fn) { fn(data); });
      })
      .catch(function () {
        var callbacks = pending[service] || [];
        delete pending[service];
        callbacks.forEach(function (fn) { fn(null); });
      });
  }

  function mediaOf(screen) {
    if (!screen || screen.blank) return null;
    for (var i = 0; i < SCREEN_KEYS.length; i++) {
      var sha = screen[SCREEN_KEYS[i][0]];
      if (sha) return {family: SCREEN_KEYS[i][1], sha: sha};
    }
    return null;
  }

  /* ---------- painting ------------------------------------------------------ */

  function box() {
    var r = stage.getBoundingClientRect();
    return {width: r.width, height: r.height};
  }

  function applyPan() {
    if (!el || !own) return;
    var b = box();
    var size = (held && (held.family === 'pdf' || held.family === 'slides'))
      ? {w: el.getBoundingClientRect().width, h: el.getBoundingClientRect().height}
      : window.GKPSMediaFit.sizeFor(b, own, fitNow);
    overflow = window.GKPSMediaFit.overflowFor(size, b);
    pan = window.GKPSMediaFit.clampPan(pan, overflow);
    if (held && held.family !== 'pdf' && held.family !== 'slides') {
      el.style.width = size.w + 'px';
      el.style.height = size.h + 'px';
    }
    el.style.transform = 'translate(-50%,-50%) translate(' +
      Math.round(pan.x) + 'px,' + Math.round(pan.y) + 'px)';
    publish(false);
  }

  function paintPage() {
    if (!doc || !el || !held) return;
    var b = box();
    var token = loadToken;
    var signal = controller ? controller.signal : undefined;
    window.GKPSMediaPDF.paint(doc, pageNow, el, b.width, b.height, signal,
                              {fit: fitNow, upscale: true})
      .then(function (r) {
        if (token !== loadToken) return;
        own = r.own;
        applyPan();
        sync();                /* the operator may have moved on while painting */
        publish(true);
      })
      .catch(function () { /* missing/broken bytes paint nothing */ });
  }

  function teardown() {
    loadToken++;
    if (controller) { try { controller.abort(); } catch (e) { /* already done */ } controller = null; }
    if (videoCtl) { try { videoCtl.stop(); } catch (e) { /* already stopped */ } videoCtl = null; }
    heldUrls.forEach(function (u) { URL.revokeObjectURL(u); });
    heldUrls = [];
    doc = null; pageCount = null; own = null; videoReady = false;
    host = null; el = null;
    stage.replaceChildren(placeholderEl);
  }

  function loadCandidate(candidate, entry) {
    teardown();
    loadFailed = false;
    held = candidate;
    var mem = memOf(candidate.key);
    if (mem && mem.sha256 && mem.sha256 !== candidate.sha) {
      delete memory.entries[candidate.key];
      memSave();
      mem = null;
    }
    var forThis = cmd.entry_key === candidate.key;
    pageNow = forThis && cmd.page ? cmd.page : (mem && mem.page) || 1;
    if (candidate.family === 'image' || candidate.family === 'pdf') {
      fitNow = forThis && cmd.fit ? cmd.fit : (mem && mem.fit) || 'contain';
    } else {
      fitNow = 'contain';
    }
    pan = (mem && mem.page === pageNow && mem.pan) ? {x: mem.pan.x || 0, y: mem.pan.y || 0} : {x: 0, y: 0};
    controller = ('AbortController' in window) ? new AbortController() : null;
    var signal = controller ? controller.signal : undefined;
    var token = loadToken;

    host = document.createElement('div');
    host.className = 'media-host';
    stage.appendChild(host);
    showPlaceholder('loading');

    function stillOn(candidate) {
      var st = readState();
      if (st.goto || !st.on || !st.service) return false;
      var data = cache[st.service];
      if (!data) return true;              /* not resolved yet: assume still on it */
      var at = lastIndex && lastIndex.service === st.service ? lastIndex.index : st.screen;
      var screen = data.screens[at] || null;
      var entry = screen && screen.entry_index != null
        ? data.entries[screen.entry_index] || null : null;
      var media = mediaOf(screen);
      if (!entry || entry.type !== 'media' || !media) return false;
      var id = entry.pk != null ? 'entry-' + entry.pk : entry.key;
      return id === candidate.key && media.sha === candidate.sha;
    }
    function fail(err) {
      if (token !== loadToken) return;
      loadFailed = true;
      host.replaceChildren();
      el = null; own = null;
      info.playing = false;
      if (!stillOn(candidate)) { sync(); publish(true); return; }
      var fallback = candidate.family === 'video' ? 'Video unavailable on this computer.'
        : candidate.family === 'image' ? 'Image unavailable on this computer.'
        : 'This media could not be shown on this computer.';
      showPlaceholder('error', errorMessage(err, fallback));
      publish(true);
    }

    if (candidate.family === 'image') {
      el = document.createElement('img');
      el.className = 'media-el';
      el.alt = '';
      host.appendChild(el);
      window.GKPSMediaImage.load(candidate.sha, signal).then(function (r) {
        if (token !== loadToken) { URL.revokeObjectURL(r.url); return; }
        heldUrls.push(r.url);
        el.src = r.url;
        own = {w: r.width, h: r.height};
        applyPan();
        sync();
        publish(true);
      }).catch(fail);
    } else if (candidate.family === 'video') {
      el = document.createElement('video');
      el.className = 'media-el';
      el.playsInline = true;
      el.preload = 'auto';
      host.appendChild(el);
      /* Blob-load by identity, like the projector: a direct <video src> to
         the companion URL is refused by Chromium's media pipeline (its
         application/octet-stream + nosniff response), however fast the
         download is. The fetch completes during standby preparation, and a
         play pressed meanwhile is honoured on ready (onReady below). */
      window.GKPSMediaVideo.load(candidate.sha, signal).then(function (url) {
        if (token !== loadToken) { URL.revokeObjectURL(url); return; }
        heldUrls.push(url);
        videoCtl = window.GKPSMediaVideo.attach(host, {
          onReady: function () {
            if (token !== loadToken) return;
            videoReady = true;
            own = {w: el.videoWidth || 16, h: el.videoHeight || 9};
            var pos = (mem && Number(mem.position_s)) || 0;
            if (pos > 0) { try { el.currentTime = pos; } catch (e) { /* not seekable yet */ } }
            applyPan();
            sync();
            publish(true);
            if (cmd.intent === 'play') playVideo();
          },
          onError: fail,
          onPlayback: function (playingNow) {
            info.playing = playingNow;
            if (!playingNow) savePosition();
            publish(true);
          },
          onEnded: function () {
            info.playing = false;
            savePosition();
            publish(true);
          }
        });
        videoCtl.setUrl(url);
      }).catch(fail);
    } else {
      el = document.createElement('canvas');
      el.className = 'media-el';
      host.appendChild(el);
      var loader = candidate.family === 'slides'
        ? window.GKPSMediaPDF.loadSlides : window.GKPSMediaPDF.load;
      loader(candidate.sha, signal).then(function (loaded) {
        if (token !== loadToken) { loaded.destroy(); return; }
        doc = loaded;
        pageCount = doc.numPages;
        pageNow = Math.min(Math.max(1, pageNow), pageCount);
        publish(true);
        paintPage();
      }).catch(fail);
    }
    publish(true);
  }

  /* ---------- playback ------------------------------------------------------ */

  function savePosition() {
    if (!held || !videoCtl || !videoCtl.video) return;
    var pos = Number(videoCtl.video.currentTime) || 0;
    info.position_s = pos;
    memSet(held.key, {sha256: held.sha, position_s: pos});
  }

  function playVideo() {
    if (!videoCtl || !videoCtl.video) return;
    var v = videoCtl.video;
    if (!v.paused) return;
    var mem = held ? memOf(held.key) : null;
    var pos = mem ? Number(mem.position_s) || 0 : 0;
    if (pos > 0 && Math.abs((Number(v.currentTime) || 0) - pos) > 0.05) {
      try { v.currentTime = pos; } catch (e) { /* before metadata */ }
    }
    var p = v.play();
    if (p && p.catch) p.catch(function (err) {
      if (err && err.name === 'AbortError') return;   /* interrupted by a newer command */
      /* NotAllowedError in a plain browser tab: Chrome requires activation
         in THIS document, and a dock press in another tab carries none —
         and unmuting a muted start is policed too (the element is paused
         instead), so there is no script workaround. Stay paused rather
         than ever play silently on air; OBS's browser allows the play. */
      info.playing = false; publish(true);
    });
  }

  function pauseVideo() {
    if (videoCtl && videoCtl.video) videoCtl.video.pause();
    savePosition();
  }

  function stopVideo() {
    if (!videoCtl || !videoCtl.video) return;
    videoCtl.video.pause();
    try { videoCtl.video.currentTime = 0; } catch (e) { /* no metadata yet */ }
    if (held) memSet(held.key, {position_s: 0});
    info.playing = false;
    info.position_s = 0;
    publish(true);
  }

  function restartVideo() {
    if (!held || held.family !== 'video' || !videoCtl || !videoCtl.video) return;
    try { videoCtl.video.currentTime = 0; } catch (e) { /* no metadata yet */ }
    if (held) memSet(held.key, {position_s: 0});
    videoCtl.video.pause();
    playVideo();
  }

  /* Scene signals (D001): becoming active restarts; reaching program
     restarts again; leaving everywhere pauses and rewinds. */
  window.addEventListener('obsSourceActiveChanged', function (event) {
    activeNow = !!(event.detail && event.detail.active);
    if (activeNow) restartVideo();
    else stopVideo();
  });
  window.addEventListener('obsSceneChanged', function () {
    if (activeNow) restartVideo();
  });

  /* ---------- commands from the dock --------------------------------------- */

  function applyCmd() {
    if (!held) return;
    if ((held.family === 'pdf' || held.family === 'slides') && doc) {
      var wantPage = Math.min(Math.max(1, cmd.page || 1), pageCount || 1);
      if (wantPage !== pageNow) {
        pageNow = wantPage;
        pan = {x: 0, y: 0};
        if (held) memSet(held.key, {page: pageNow, pan: {x: 0, y: 0}});
        paintPage();
        publish(true);
      }
    }
    if ((held.family === 'image' || held.family === 'pdf') && cmd.fit && cmd.fit !== fitNow) {
      fitNow = cmd.fit;
      pan = {x: 0, y: 0};
      if (held) memSet(held.key, {fit: fitNow, pan: {x: 0, y: 0}});
      if (held.family === 'pdf' && doc) paintPage();
      else applyPan();
      publish(true);
    }
    /* Intents are edges, not levels: the dock stamps every press with a
       sequence number, so a repeated play after the clip ended (or was
       rewound by a scene exit, which never touches this record) still acts. */
    if (cmd.intent && cmd.seq !== lastIntentSeq) {
      lastIntentSeq = cmd.seq;
      if (held.family === 'video') {
        if (cmd.intent === 'play') playVideo();
        else if (cmd.intent === 'pause') pauseVideo();
        else if (cmd.intent === 'stop') stopVideo();
      }
    }
    if (cmd.seek_seq && cmd.seek_seq !== lastSeekSeq) {
      lastSeekSeq = cmd.seek_seq;
      if (held.family === 'video' && cmd.seek_s != null && isFinite(cmd.seek_s)) {
        memSet(held.key, {position_s: cmd.seek_s});
        if (videoCtl && videoCtl.video && videoReady) {
          try { videoCtl.video.currentTime = cmd.seek_s; } catch (e) { /* not seekable yet */ }
        }
        publish(true);
      }
    }
  }

  /* Pan rate loop: displacement is velocity (D007); stop dead on release. */
  function pumpPan(now) {
    var dt = Math.min(50, now - panLast) / 1000;
    panLast = now;
    if ((panRate.x || panRate.y) && held) {
      /* Dragging the nub toward an edge scrolls the content that way:
         down reveals the bottom, right reveals the right — the content
         itself moves opposite the nub, as in every scroll surface. */
      pan.x -= (panRate.x || 0) * (overflow.x || 0) * 0.5 * dt;
      pan.y -= (panRate.y || 0) * (overflow.y || 0) * 0.5 * dt;
      applyPan();
      if (now - panSavedAt > 100) {
        panSavedAt = now;
        memSet(held.key, {pan: {x: Math.round(pan.x), y: Math.round(pan.y)}});
      }
      panRaf = requestAnimationFrame(pumpPan);
    } else {
      panRaf = null;
      if (held) memSet(held.key, {pan: {x: Math.round(pan.x), y: Math.round(pan.y)}});
      publish(true);
    }
  }
  function setPanRate(x, y) {
    var wasMoving = !!(panRate.x || panRate.y);
    panRate = {x: x || 0, y: y || 0};
    if ((panRate.x || panRate.y) && !panRaf) {
      panLast = performance.now();
      panRaf = requestAnimationFrame(pumpPan);
    } else if (!(panRate.x || panRate.y) && wasMoving && !panRaf) {
      /* loop already ended on its next frame and saved */
    }
  }

  /* ---------- sync ---------------------------------------------------------- */

  function sync() {
    readCmd();
    var state = readState();
    if (state.goto) {                          /* a detour never moves the held media */
      if (!held) showPlaceholder('empty');
      return;
    }
    if (!state.service) {
      if (!held) showPlaceholder('empty');
      return;
    }
    if (!state.on) {                           /* hidden: placeholder over the hold */
      if (held && held.family === 'video') pauseVideo();
      showPlaceholder('empty');
      return;
    }
    ensure(state.service, function (data) {
      if (!data) return;
      var latest = readState();
      if (latest.goto || latest.service !== state.service) return;
      var index = Math.max(0, Number(latest.screen) || 0);
      /* Spec 323 FR-013: resolve through the shared decision against the payload the
         stage was last painted from — never the raw stored number into a fresh set. */
      if (lastPaint && lastPaint.service === state.service && window.GKPSDisplayTransitions) {
        index = Math.max(0, Number(window.GKPSDisplayTransitions.decide(
          lastPaint, {entries: data.entries, screens: data.screens}, index)) || 0);
      }
      lastPaint = {service: state.service, entries: data.entries, screens: data.screens};
      lastIndex = {service: state.service, index: index};
      var screen = data.screens[index] || null;
      var entry = screen && screen.entry_index != null
        ? data.entries[screen.entry_index] || null : null;
      var media = mediaOf(screen);
      var entryId = entry ? (entry.pk != null ? 'entry-' + entry.pk : entry.key) : null;
      if (entry && entry.type === 'media' && media) {
        var candidate = {key: entryId, sha: media.sha, family: media.family};
        if (!held || held.key !== candidate.key || held.sha !== candidate.sha || loadFailed) {
          if (held && held.family === 'video' && candidate.key !== held.key) pauseVideo();
          loadCandidate(candidate, entry);
          applyCmd();
          return;
        }
        applyCmd();
        if (el && own) showPlaceholder('none');
        else if (!loadFailed) showPlaceholder('loading');
        return;
      }
      if (entry && entry.type === 'media' && !media && held && entryId === held.key) {
        pauseVideo();                          /* the entry's trailing rest */
        showPlaceholder('empty');
        return;
      }
      /* A non-media entry (or a break): hold, paused. */
      if (held && held.family === 'video' && videoCtl && !videoCtl.video.paused) pauseVideo();
      if (!held) showPlaceholder('empty');
      else if (el && own) showPlaceholder('none');
    });
  }

  var channel = null;
  try { channel = new BroadcastChannel(DISPLAY_CHANNEL); } catch (e) { channel = null; }
  if (channel) {
    channel.addEventListener('message', function (event) {
      var message = event.data || {};
      if (message.type === 'update') cache = {};
      if (message.type && message.type !== 'state') sync();
    });
  }
  var mediaChannel = null;
  try { mediaChannel = new BroadcastChannel(MEDIA_CHANNEL); } catch (e) { mediaChannel = null; }
  if (mediaChannel) {
    mediaChannel.addEventListener('message', function (event) {
      var m = event.data || {};
      if (m.type === 'pan-rate') setPanRate(m.x, m.y);
      else if (m.type === 'cmd') { readCmd(); applyCmd(); }
    });
  }
  window.addEventListener('storage', function (event) {
    if (event.key === 'gkps-display') sync();
    else if (event.key === CMD_KEY) { readCmd(); applyCmd(); }
  });
  document.addEventListener('visibilitychange', sync);
  window.addEventListener('focus', sync);
  window.addEventListener('resize', function () {
    if (held && (held.family === 'pdf' || held.family === 'slides') && doc) paintPage();
    else applyPan();
    publish(true);
  });
  /* OBS is its own browser: discover changes by re-reading, as the overlay does. */
  window.setInterval(function () {
    if (document.hidden) return;
    var state = readState();
    if (!state.service || state.goto) return;
    delete cache[state.service];
    sync();
  }, Number(window.GKPS_MEDIA_POLL_MS) || 10000);
  /* Position facts for the dock while playing (throttled by publish itself). */
  window.setInterval(function () {
    if (info.playing) { savePosition(); publish(true); }
  }, 1000);

  showPlaceholder('empty');
  readCmd();
  sync();
  publish(true);
})();
