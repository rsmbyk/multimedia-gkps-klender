/* Per-computer library view: service references come from Django, bytes from the loopback companion. */
(function () {
  'use strict';
  function init() {
  var page = document.getElementById('mediaLibrary');
  if (!page || page.dataset.mediaInitialized) return;
  page.dataset.mediaInitialized = 'true';
  var endpoint = 'http://127.0.0.1:63174/v1';
  var familyNames = { image: 'Image', audio: 'Audio', video: 'Video', pdf: 'PDF', slides: 'PowerPoint' };
  var files = [], uses = null, protectedFiles = new Set(), cloud = {}, jobs = [], token = '', retention = '30', connected = false, refusal = '', loaded = false;
  /* spec 321: a Share online click before the transfer appears, and a cancelled upload
     the companion has acknowledged (its row shows Share online at once). */
  var sharing = {}, dismissed = {};
  var types = new Set(), unusedOnly = false, sort = 'date-desc', pendingRemove = null,
      pendingRemoveButton = null;
  function lockRemoveButton(file) {
    pendingRemoveButton = Array.prototype.find.call(
      document.querySelectorAll('.media-library__file .media-library__remove'),
      function (button) {
        var row = button.closest('.media-library__file');
        return row && row.dataset.sha === file.sha256;
      }) || null;
    if (pendingRemoveButton) pendingRemoveButton.disabled = true;
  }
  /* Spec 293: layout tops (by sha) taken before a render reconciles, so rows
     that move -- neighbours of an entered or leaving file -- can FLIP. */
  var beforeTops = {};
  var $ = function (id) { return document.getElementById(id); };
  var fmtSize = function (bytes) { return window.gkpsFormatSize(bytes); };
  var date = function (value) { return new Intl.DateTimeFormat('id-ID', { day: 'numeric', month: 'long', year: 'numeric' }).format(new Date(value)); };
  /* the congregation's day, from the one rule this page shares with the transfer history (spec 146) */
  var todayJakarta = function () { return window.gkpsAgeBuckets.todayIso(); };
  function request(path, options) {
    return fetch(endpoint + path, Object.assign({ mode: 'cors', cache: 'no-store' }, options || {})).then(function (response) {
      return response.json().then(function (data) { if (!response.ok) throw new Error(data.error || 'Local library unavailable'); return data; });
    });
  }
  function write(path, method, body) {
    return request(path, { method: method, headers: { 'Content-Type': 'application/json', 'X-GKPS-Media-Token': token }, body: body === undefined ? undefined : JSON.stringify(body) });
  }
  function node(tag, className, content) {
    var el = document.createElement(tag); if (className) el.className = className;
    if (content !== undefined) el.textContent = content; return el;
  }
  function setStatus(status, reason) {
    connected = !!status;
    refusal = (connected ? '' : (reason || ''));
    $('mediaSettingsButton').disabled = !connected;
    $('mediaLinkButton').disabled = !connected;
    $('mediaStatusDot').classList.toggle('is-connected', connected);
    $('mediaStatusPopup').classList.toggle('is-unavailable', !connected);
    $('mediaConnection').dataset.state = connected ? 'connected' : 'unavailable';
    $('mediaConnectionLabel').textContent = connected ? 'Connected' : 'Unavailable';
    var reasonText = $('mediaStatusReasonText');
    var reasonRow = $('mediaStatusReason');
    if (reasonText) reasonText.textContent = refusal;
    if (reasonRow) reasonRow.hidden = connected || !refusal;
    document.querySelectorAll('[data-media-connected]').forEach(function (el) { el.hidden = !connected; });
    if (connected) {
      token = status.write_token; retention = status.retention;
      $('mediaCount').textContent = String(files.length);
      $('mediaTotalSize').textContent = fmtSize(files.reduce(function (sum, file) { return sum + file.size; }, 0));
    }
  }
  function unusedLabel(file) {
    if (file.delete_at) {
      var days = Math.max(1, Math.ceil((new Date(file.delete_at) - new Date()) / 86400000));
      return days === 1 ? 'Unused · Deletes tomorrow' : 'Unused · Deletes in ' + days + ' days';
    }
    return 'Unused · Kept on this computer';
  }
  function escHtml(value) {
    return String(value).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }
  /* The entry Preview dialog's payload for one library file (spec 282): the same media
     branches reading/_preview_src.html draws for a service entry, with the filename as its
     title, so preview.js and its loaders serve a row click exactly as an entry preview. */
  function previewMarkup(file) {
    var title = escHtml(file.name), sha = file.sha256;
    if (file.family === 'image') return '<p class="preview__ref">' + title + '</p>'
      + '<div class="preview__image" data-preview-image="' + sha + '"><img alt="' + title + '" hidden>'
      + '<div class="preview__image-unavailable" role="status"><svg viewBox="0 0 48 48" aria-hidden="true"><rect x="7" y="9" width="34" height="29" rx="3"/><circle cx="17" cy="19" r="2.5"/><path d="m10 34 9-9 6 6 5-5 9 9M12 5l24 38"/></svg><span>Image unavailable on this computer</span></div></div>';
    if (file.family === 'audio') return '<p class="preview__ref">' + title + '</p>'
      + '<div class="preview__audio" data-preview-audio="' + sha + '"><div class="audio-player" hidden>'
      + '<button type="button" class="audio-player__play" data-audio-play aria-label="Play audio"></button>'
      + '<div class="audio-player__timeline"><div class="audio-player__filename">' + title + '</div>'
      + '<input class="audio-player__seek" data-audio-seek type="range" min="0" max="1" value="0" step="0.1" aria-label="Seek audio">'
      + '<div class="audio-player__times"><span data-audio-elapsed>0:00</span><span class="audio-player__separator">/</span><span data-audio-total>0:00</span></div></div></div>'
      + '<div class="preview__audio-unavailable" role="status" hidden><svg viewBox="0 0 48 48" aria-hidden="true"><rect x="7" y="9" width="34" height="29" rx="3"/><path d="m12 5 24 38M19 18v13m0-13 12-3v13m-12 3c-6 0-6 7 0 7s6-7 0-7m12-3c-6 0-6 7 0 7s6-7 0-7"/></svg><span>Audio unavailable on this computer</span></div></div>';
    if (file.family === 'video') return '<p class="preview__ref">' + title + '</p>'
      + '<div class="preview__video" data-preview-video="' + sha + '"><div class="preview__video-frame">'
      + '<video class="preview__video-element" playsinline preload="metadata" hidden></video>'
      + '<button type="button" class="preview__video-overlay-play" data-video-play aria-label="Play video"></button></div>'
      + '<div class="preview__video-controls"><button type="button" class="preview__video-play" data-video-play aria-label="Play video"></button>'
      + '<input class="preview__video-seek" data-video-seek type="range" min="0" max="1" value="0" step="0.1" aria-label="Seek video"></div>'
      + '<div class="preview__video-meta"><span class="preview__video-filename">' + title + '</span><span><span data-video-elapsed>0:00</span> / <span data-video-total>0:00</span></span></div></div>'
      + '<div class="preview__video-unavailable" role="status" hidden><svg viewBox="0 0 48 48" aria-hidden="true"><path d="m20 17 12 7-12 7zM12 5l24 38"/></svg><span>Video unavailable on this computer</span></div>';
    if (file.family === 'pdf') return '<p class="preview__ref">' + title + '</p>'
      + '<div class="preview__pdf" data-preview-pdf="' + sha + '"><div class="preview__pdf-page"><canvas aria-label="PDF page"></canvas></div>'
      + '<div class="preview__pdf-controls" hidden><button type="button" data-pdf-prev aria-label="Previous PDF page">←</button><span data-pdf-count aria-live="polite"></span><button type="button" data-pdf-next aria-label="Next PDF page">→</button></div>'
      + '<div class="preview__pdf-unavailable" role="status" hidden><svg viewBox="0 0 48 48" aria-hidden="true"><path d="M11 4h17l9 9v27H11a3 3 0 0 1-3-3V7a3 3 0 0 1 3-3zM28 4v9h9M15 23h15M12 6l27 36"/></svg><span>PDF unavailable on this computer</span></div></div>';
    if (file.family === 'slides') return '<p class="preview__ref">' + title + '</p>'
      + '<div class="preview__pdf" data-preview-slides="' + sha + '"><div class="preview__pdf-preparing" role="status">Preparing slides…</div>'
      + '<div class="preview__pdf-page"><canvas aria-label="PowerPoint slide"></canvas></div>'
      + '<div class="preview__pdf-controls" hidden><button type="button" data-pdf-prev aria-label="Previous slide">←</button><span data-pdf-count aria-live="polite"></span><button type="button" data-pdf-next aria-label="Next slide">→</button></div>'
      + '<div class="preview__pdf-unavailable" role="status" hidden><svg viewBox="0 0 48 48" aria-hidden="true"><rect x="7" y="7" width="34" height="34" rx="3"/><path d="M13 15h22M13 33h22M17 25l5-5 4 4 5-5M12 5l27 38"/></svg><span>PowerPoint unavailable on this computer</span></div></div>';
    return '<p class="preview__ref">' + title + '</p>';
  }
  /* spec 321: Share online answers at once — the pending ring shows until the transfer
     appears in jobs (the determinate ring) or the share settles. */
  function startShare(file) {
    if (!window.gkpsMediaHandoff || sharing[file.sha256]) return;
    sharing[file.sha256] = { jobId: null };
    render();
    window.gkpsMediaHandoff.share(file.sha256, file).then(function (started) {
      var entry = sharing[file.sha256];
      if (!entry) return;
      if (started && started.online) delete sharing[file.sha256];
      else if (started && started.jobId != null) entry.jobId = started.jobId;
      else delete sharing[file.sha256];
      render();
    }).catch(function (error) {
      delete sharing[file.sha256];
      render();
      window.alert(error.message);
    });
  }
  function cancelUpload(job, button, file, percent) {
    if (button.disabled) return;
    button.disabled = true;
    button.classList.add('media-handoff__ring--cancelling');
    button.title = 'Cancelling upload';
    button.setAttribute('aria-label', 'Cancelling upload of ' + file.name);
    write('/transfers/' + job.id, 'DELETE').then(function () {
      /* spec 321: the companion acknowledged the cancel — the row shows Share online now. */
      dismissed[job.id] = true;
      render();
      if (window.gkpsMediaHandoff && window.gkpsMediaHandoff.poll) window.gkpsMediaHandoff.poll();
    }).catch(function (error) {
      button.disabled = false;
      button.classList.remove('media-handoff__ring--cancelling');
      button.title = 'Cancel upload';
      button.setAttribute('aria-label', 'Cancel upload of ' + file.name + ', ' + percent + '% complete');
      window.alert(error.message);
    });
  }
  /* A poll that only advanced bytes_done keeps the live row: its ring moves in place. */
  function applyUploadRing(rowEl) {
    var job = jobs.find(function (candidate) {
      return candidate.sha256 === rowEl.dataset.sha && candidate.direction === 'upload' && candidate.status === 'active';
    });
    if (!job || dismissed[job.id]) return;
    var ring = rowEl.querySelector('.media-handoff__ring');
    if (!ring) return;
    var file = files.find(function (candidate) { return candidate.sha256 === rowEl.dataset.sha; });
    var name = file ? file.name : (job.name || '');
    var percent = Math.min(100, 100 * job.bytes_done / Math.max(1, job.size));
    ring.style.setProperty('--progress', percent + '%');
    ring.setAttribute('aria-label', 'Cancel upload of ' + name + ', ' + Math.round(percent) + '% complete');
  }
  function reconcileSharing() {
    Object.keys(sharing).forEach(function (sha) {
      var entry = sharing[sha];
      if (!entry || entry.jobId == null) return;
      if (jobs.some(function (job) { return job.id === entry.jobId; })) delete sharing[sha];
    });
  }
  function reconcileDismissed() {
    Object.keys(dismissed).forEach(function (id) {
      var job = jobs.find(function (candidate) { return String(candidate.id) === String(id); });
      if (!job || job.status !== 'active') delete dismissed[id];
    });
  }
  function row(file) {
    var el = node('div', 'media-library__file' + (uses && !(uses[file.sha256] || []).length ? ' is-unused' : ''));
    var icon = node('div', 'media-library__file-icon'); icon.innerHTML = window.gkpsMediaIcon ? window.gkpsMediaIcon(file.family) : ''; el.appendChild(icon);
    var main = node('div', 'media-library__file-main');
    main.appendChild(node('div', 'media-library__filename', file.name));
    main.appendChild(node('div', 'media-library__meta', (familyNames[file.family] || 'File') + ' · ' + date(file.uploaded_at) + ' · ' + fmtSize(file.size)));
    var refs = uses && uses[file.sha256] || [];
    if (refs.length) {
      var links = node('div', 'media-library__uses');
      refs.forEach(function (ref) {
        var line = node('div'); var shortDate = ref.date ? new Intl.DateTimeFormat('id-ID', { day: 'numeric', month: 'short', year: 'numeric' }).format(new Date(ref.date + 'T12:00:00')) : '';
        var a = node('a', '', ref.service + (shortDate ? ' (' + shortDate + ')' : ''));
        a.appendChild(node('span', '', ' · ' + (ref.title || ref.filename || file.name)));
        a.href = ref.url;
        if (!ref.date || ref.date < todayJakarta()) a.classList.add('is-past');
        line.appendChild(a); links.appendChild(line);
      }); main.appendChild(links);
    } else if (uses) main.appendChild(node('div', 'media-library__unused', unusedLabel(file)));
    else main.appendChild(node('div', 'media-library__unused', 'Service uses unavailable'));
    /* The row itself is the list's one keyboard stop (spec 282): arrows move between rows,
       Tab enters the focused row's buttons, whose own arrows walk left/right. The cells are
       appended icon, actions, main so that Tab order; the grid columns place them. The
       actions group deliberately carries no stage-nav group marking: stage-nav would keep a
       holder stop in every row, and this list keeps exactly one. */
    el.dataset.sha = file.sha256;
    var acts = node('div', 'media-library__acts');
    acts.setAttribute('aria-label', 'File actions');
    var cloudControl = node('div', 'media-library__cloud');
    var upload = jobs.find(function (job) { return job.sha256 === file.sha256 && job.direction === 'upload' && job.status === 'active'; });
    if (upload && !dismissed[upload.id]) {
      var percent = Math.round(100 * upload.bytes_done / Math.max(1, upload.size));
      var cancel = node('button', 'media-library__cloud-button media-handoff__ring', '×'); cancel.type = 'button';
      cancel.style.setProperty('--progress', Math.min(100, 100 * upload.bytes_done / Math.max(1, upload.size)) + '%');
      cancel.title = 'Cancel upload'; cancel.setAttribute('aria-label', 'Cancel upload of ' + file.name + ', ' + percent + '% complete');
      cancel.addEventListener('click', function () { cancelUpload(upload, cancel, file, percent); }); cloudControl.appendChild(cancel);
    } else if (sharing[file.sha256]) {
      /* spec 321: the share was clicked and the transfer has not appeared yet. */
      var pending = node('button', 'media-library__cloud-button media-handoff__ring media-handoff__ring--pending');
      pending.type = 'button'; pending.disabled = true;
      pending.title = 'Sharing online…';
      pending.setAttribute('aria-label', 'Sharing ' + file.name + ' online…');
      cloudControl.appendChild(pending);
    } else if (cloud[file.sha256]) {
      var available = node('span', 'media-library__cloud-available'); available.innerHTML = window.gkpsMediaHandoff ? window.gkpsMediaHandoff.glyph('cloudCheck') : '☁'; available.title = 'Available online'; available.setAttribute('role', 'img'); available.setAttribute('aria-label', 'Available online'); cloudControl.appendChild(available);
      var remaining = Math.max(1, Math.ceil((new Date(cloud[file.sha256]) - new Date()) / 86400000));
      cloudControl.appendChild(node('small', '', remaining + (remaining === 1 ? ' day' : ' days')));
    } else {
      var share = node('button', 'media-library__cloud-button'); share.type = 'button'; share.innerHTML = window.gkpsMediaHandoff ? window.gkpsMediaHandoff.glyph('cloudUp') : '↑'; share.title = 'Share online'; share.setAttribute('aria-label', 'Share ' + file.name + ' online');
      share.addEventListener('click', function () { startShare(file); });
      cloudControl.appendChild(share);
    }
    acts.appendChild(cloudControl);
    el.appendChild(acts);
    el.appendChild(main);
    var remove = node('button', 'media-library__remove'); remove.type = 'button';
    remove.setAttribute('aria-label', 'Remove ' + file.name); remove.title = 'Remove file';
    remove.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 7h16M10 4h4m-8 3 1 14h10l1-14M10 11v6m4-6v6"/></svg>';
    if (protectedFiles.has(file.sha256)) { remove.style.visibility = 'hidden'; remove.disabled = true; }
    remove.addEventListener('click', function () { refresh().then(function (ready) {
      if (!ready || protectedFiles.has(file.sha256)) return;
      pendingRemove = file;
      /* refresh() replaces the clicked button; lock the fresh one that is
         visible behind the dialog, not the detached node. */
      lockRemoveButton(file);
      $('mediaRemoveCopy').textContent = 'Remove “' + file.name + '” from this computer? Tata Ibadah entries that use it will remain.';
      $('mediaConfirmRemove').disabled = false;
      openDialog($('mediaRemoveDialog'));
    }); });
    acts.appendChild(remove);
    /* Clicking the row itself — never its buttons or service-use links — opens the file's
       preview through the entry Preview dialog's own opener (spec 282). */
    var src = document.createElement('script'); src.type = 'text/template';
    src.className = 'entry__preview-src'; src.dataset.previewFor = file.sha256;
    src.textContent = previewMarkup(file); el.appendChild(src);
    var opener = node('button'); opener.type = 'button'; opener.hidden = true; opener.tabIndex = -1;
    opener.setAttribute('data-preview-open', ''); opener.dataset.previewFor = file.sha256; opener.dataset.rowOpener = '';
    el.appendChild(opener);
    el.addEventListener('click', function (event) {
      if (event.target.closest('a, button')) return;
      /* Phone rows open the shared sheet instead of previewing directly
         (spec 296, US6); the cloud control stays on the row either way. */
      if (window.matchMedia('(max-width: 720px)').matches && window.gkpsSheet) {
        /* The poll rebuild can replace this row while the sheet is open —
           or be mid-rebuild, with no row in the DOM at all. Re-resolve the
           live buttons by sha at tap time, retrying briefly until the
           rebuild lands, instead of clicking nodes captured at open
           (detached clicks go nowhere). */
        function liveRowButton(sel) {
          return document.querySelector(
            '.media-library__file[data-sha="' + file.sha256 + '"] ' + sel);
        }
        function clickLiveButton(sel, fallback) {
          var tries = 0;
          (function attempt() {
            var live = liveRowButton(sel);
            if (live || tries >= 20) {
              /* Clear the sheet tap's suppression arm so it cannot eat this
                 programmatic click, then re-arm to still swallow the tap's
                 own delayed synthesized sequence wherever it lands. */
              if (window.gkpsSheet && window.gkpsSheet.clearSuppression) {
                window.gkpsSheet.clearSuppression();
              }
              (live || fallback).click();
              if (window.gkpsSheet && window.gkpsSheet.suppressClick) {
                window.gkpsSheet.suppressClick(1000);
              }
              return;
            }
            tries++;
            setTimeout(attempt, 100);
          })();
        }
        var sheetActions = [{
          kind: 'preview', label: 'Preview file',
          iconSvg: '<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" ' +
            'stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' +
            '<path d="M2.6 10s2.8-4.6 7.4-4.6S17.4 10 17.4 10s-2.8 4.6-7.4 4.6S2.6 10 2.6 10z"/>' +
            '<circle cx="10" cy="10" r="2.1"/></svg>',
          run: function () {
            clickLiveButton('[data-preview-open]', opener);
          }
        }];
        if (!protectedFiles.has(file.sha256)) {
          sheetActions.push({
            kind: 'remove', danger: true, label: 'Remove from this computer',
            iconSvg: remove.querySelector('svg') ? remove.querySelector('svg').outerHTML : '',
            run: function () {
              clickLiveButton('.media-library__remove', remove);
            }
          });
        }
        window.gkpsSheet.open({title: file.name, actions: sheetActions, opener: el});
        return;
      }
      opener.dispatchEvent(new MouseEvent('click', { bubbles: true, cancelable: true, detail: 1 }));
    });
    /* The render reconciler (spec 290) keeps this node only while everything
       row() drew from is unchanged; the signature is the proof, stored on the
       element itself so no second map can drift from the DOM. */
    el._gkpsSignature = JSON.stringify([
      file.name, file.family, file.size, file.uploaded_at, file.delete_at,
      uses && uses[file.sha256] || [], protectedFiles.has(file.sha256),
      cloud[file.sha256] || null,
      upload ? [upload.id, upload.size, upload.status, dismissed[upload.id] ? 1 : 0] : null,
      sharing[file.sha256] ? 1 : 0
    ]);
    return el;
  }
  function reducedMotion() {
    return window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  }
  /* Layout position inside the list, immune to transforms and scrolling --
     the FLIP measure (spec 290). */
  function layoutTop(el, list) {
    var top = 0, current = el;
    while (current && current !== list) { top += current.offsetTop || 0; current = current.offsetParent; }
    return top;
  }
  function flipLibraryRow(el, delta) {
    var prevTransition = el.style.getPropertyValue('transition');
    var prevTransitionPriority = el.style.getPropertyPriority('transition');
    el.style.setProperty('transition', 'none', 'important');
    el.style.setProperty('transform', 'translateY(' + delta + 'px)');
    void el.offsetHeight;
    window.requestAnimationFrame(function () {
      if (!document.contains(el)) return;
      el.style.setProperty('transition', 'transform 200ms var(--ease-timing)', 'important');
      el.style.setProperty('transform', 'none');
      window.setTimeout(function () {
        el.style.removeProperty('transform');
        el.style.removeProperty('transition');
        if (prevTransition) el.style.setProperty('transition', prevTransition, prevTransitionPriority);
      }, 230);
    });
  }
  function flipMovedSurvivors() {
    if (reducedMotion()) { beforeTops = {}; return; }
    var list = $('mediaFileList');
    fileRows().forEach(function (rowEl) {
      var sha = rowEl.dataset.sha;
      if (!(sha in beforeTops)) return;
      var delta = beforeTops[sha] - layoutTop(rowEl, list);
      if (Math.abs(delta) > 1) {
        delete beforeTops[sha];
        flipLibraryRow(rowEl, delta);
      }
    });
  }
  /* A leaving row fades (150ms) before its node goes; neighbours FLIP when
     the space actually frees, not before. A row that comes back inside the
     exit cancels it (see render). */
  function scheduleRowExit(el) {
    if (reducedMotion()) { el.remove(); flipMovedSurvivors(); return; }
    if (el.classList.contains('row-exit')) return;
    el.classList.add('row-exit');
    var done = false;
    var finalise = function () {
      if (done) return;
      done = true;
      window.clearTimeout(el._gkpsExitTimer);
      el.removeEventListener('animationend', onEnd);
      el._gkpsExitCancel = null;
      el.remove();
      flipMovedSurvivors();
    };
    var onEnd = function (event) { if (event.animationName === 'modal-out') finalise(); };
    el._gkpsExitCancel = function () {
      done = true;
      window.clearTimeout(el._gkpsExitTimer);
      el.removeEventListener('animationend', onEnd);
      el.classList.remove('row-exit');
      el._gkpsExitCancel = null;
    };
    el.addEventListener('animationend', onEnd);
    el._gkpsExitTimer = window.setTimeout(finalise, 220);
  }
  function render() {
    reconcileSharing();
    reconcileDismissed();
    var list = $('mediaFileList');
    /* Keep the server's skeleton rows until the file refresh resolves; removing them
       on the first empty render flashed a blank list before the files arrived. */
    if (loaded) page.querySelectorAll('#mediaFileList [data-skeleton]').forEach(function (row) { row.remove(); });
    var shown = files.filter(function (file) { return (!types.size || types.has(file.family)) && (!unusedOnly || uses && !(uses[file.sha256] || []).length); });
    shown.sort(function (a, b) { return sort.startsWith('size') ? (sort.endsWith('desc') ? b.size - a.size : a.size - b.size) : (sort.endsWith('desc') ? b.uploaded_at.localeCompare(a.uploaded_at) : a.uploaded_at.localeCompare(b.uploaded_at)); });
    $('mediaResultCount').textContent = shown.length + ' of ' + files.length + ' files shown';
    $('mediaEmpty').hidden = !!shown.length;
    $('mediaEmpty').textContent = !connected ? 'Local library unavailable on this computer.' : unusedOnly && !uses ? 'Service uses unavailable.' : files.length ? 'No files match these filters.' : 'No files on this computer yet.';
    /* The desired heading/row sequence, built fresh exactly as the old
       replaceChildren render built it; reconciliation decides which fresh
       nodes are thrown away in favour of the live ones (spec 290). */
    var desired = [];
    if (sort.startsWith('date')) {
      /* Age, not the calendar day: the same buckets the Tata Ibadah list draws, in the direction the sort
         runs, so an ascending list still reads oldest first (spec 146, FR-005). */
      var buckets = window.gkpsAgeBuckets;
      var ladder = sort.endsWith('desc') ? buckets.FILE_BUCKETS : buckets.FILE_BUCKETS.slice().reverse();
      buckets.group(shown, function (file) { return buckets.fileKey(file); }, ladder).forEach(function (bucket) {
        var head = node('h2', 'media-library__group', bucket.label);
        head.dataset.bucket = bucket.key;
        desired.push({node: head, bucket: bucket.key});
        bucket.rows.forEach(function (file) { desired.push({node: row(file), sha: file.sha256}); });
      });
    } else {
      shown.forEach(function (file) { desired.push({node: row(file), sha: file.sha256}); });
    }
    /* Live rows by sha, with their pre-render layout tops for the FLIP. */
    var firstPaint = !list.querySelector('.media-library__file');
    var liveBySha = {}, liveHeadsByBucket = {};
    beforeTops = {};
    Array.prototype.forEach.call(list.querySelectorAll('.media-library__file'), function (el) {
      liveBySha[el.dataset.sha] = el;
      beforeTops[el.dataset.sha] = layoutTop(el, list);
    });
    Array.prototype.forEach.call(list.querySelectorAll('.media-library__group'), function (el) {
      liveHeadsByBucket[el.dataset.bucket] = el;
    });
    var desiredShas = {}, desiredBuckets = {}, focusRestores = [];
    var active = document.activeElement;
    var cursor = list.firstChild;
    desired.forEach(function (item) {
      var placed = item.node;
      if (item.sha) {
        desiredShas[item.sha] = true;
        var live = liveBySha[item.sha];
        if (live && live._gkpsExitCancel) live._gkpsExitCancel();
        if (live && live._gkpsSignature === item.node._gkpsSignature) {
          placed = live;
          applyUploadRing(live);
        } else if (live) {
          /* Changed row: rebuilt in place; focus it held is handed to the
             same stop on the replacement once placed. */
          if (active && live.contains(active)) {
            var buttons = actButtons(live), at = buttons.indexOf(active);
            focusRestores.push({sha: item.sha, button: at, isRow: active === live});
          }
          /* A changed row can be the cursor the next insertion was going to use;
             dropping it here detaches that node and insertBefore then throws. */
          if (cursor === live) cursor = live.nextSibling;
          live.remove();
        } else if (!firstPaint && !reducedMotion()) {
          item.node.classList.add('freshness-row-enter');
        }
      } else {
        desiredBuckets[item.bucket] = true;
        if (liveHeadsByBucket[item.bucket]) placed = liveHeadsByBucket[item.bucket];
      }
      if (cursor && cursor.parentNode !== list) cursor = null;
      if (placed !== cursor) list.insertBefore(placed, cursor);
      cursor = placed.nextSibling;
    });
    /* Rows and headings the desired sequence no longer has: rows exit first,
       headings go at once (a heading has no motion of its own). */
    Object.keys(liveBySha).forEach(function (sha) {
      if (!desiredShas[sha]) scheduleRowExit(liveBySha[sha]);
    });
    Object.keys(liveHeadsByBucket).forEach(function (bucket) {
      if (!desiredBuckets[bucket]) liveHeadsByBucket[bucket].remove();
    });
    focusRestores.forEach(function (restore) {
      var replacement = list.querySelector('.media-library__file[data-sha="' + restore.sha + '"]');
      if (!replacement) return;
      if (restore.isRow) replacement.focus();
      else {
        var target = actButtons(replacement)[restore.button];
        if (target) target.focus();
      }
    });
    if (connected) setStatus({ write_token: token, retention: retention });
    syncRowStops();
    flipMovedSurvivors();
  }
  /* One keyboard stop for the whole file list (spec 282): the focused row carries
     tabindex 0 and its actions' first button carries the stop Tab reaches next; every
     other row and button sits at -1 until the arrows bring it the ring. */
  var focusedSha = null;
  /* Rows on their way out (spec 290) are already gone as far as keyboard
     navigation and the one-stop model are concerned. */
  function fileRows() { return Array.prototype.slice.call($('mediaFileList').querySelectorAll('.media-library__file:not(.row-exit)')); }
  function actButtons(rowEl) {
    return Array.prototype.slice.call(rowEl.querySelectorAll('.media-library__acts button:not([disabled])'))
      .filter(function (b) { return b.offsetWidth || b.getClientRects().length; });
  }
  function syncRowStops() {
    var rows = fileRows(); if (!rows.length) return;
    var current = rows.filter(function (r) { return r.dataset.sha === focusedSha; })[0] || rows[0];
    rows.forEach(function (r) {
      r.tabIndex = r === current ? 0 : -1;
      actButtons(r).forEach(function (b, i) { b.tabIndex = (r === current && i === 0) ? 0 : -1; });
    });
  }
  $('mediaFileList').addEventListener('focusin', function (event) {
    var rowEl = event.target.closest ? event.target.closest('.media-library__file') : null;
    if (!rowEl) return;
    if (focusedSha !== rowEl.dataset.sha) { focusedSha = rowEl.dataset.sha; syncRowStops(); }
  });
  $('mediaFileList').addEventListener('keydown', function (event) {
    if (event.altKey || event.ctrlKey || event.metaKey) return;
    var rowEl = event.target.closest ? event.target.closest('.media-library__file') : null;
    if (!rowEl) return;
    if (event.target === rowEl) {
      var rows = fileRows(), at = rows.indexOf(rowEl), to = null;
      if (event.key === 'ArrowDown') to = rows[Math.min(rows.length - 1, at + 1)];
      else if (event.key === 'ArrowUp') to = rows[Math.max(0, at - 1)];
      else if (event.key === 'Home') to = rows[0];
      else if (event.key === 'End') to = rows[rows.length - 1];
      if (to) { event.preventDefault(); focusedSha = to.dataset.sha; syncRowStops(); to.focus(); return; }
      if (event.key === 'Enter' || event.key === ' ') {
        event.preventDefault();
        var openerBtn = rowEl.querySelector('[data-row-opener]');
        if (openerBtn) openerBtn.click();
      }
      return;
    }
    if (event.target.closest('.media-library__acts')) {
      var buttons = actButtons(rowEl), from = buttons.indexOf(event.target), toIndex = from;
      if (from < 0) return;
      if (event.key === 'ArrowRight') toIndex = Math.min(buttons.length - 1, from + 1);
      else if (event.key === 'ArrowLeft') toIndex = Math.max(0, from - 1);
      else if (event.key === 'Home') toIndex = 0;
      else if (event.key === 'End') toIndex = buttons.length - 1;
      else return;
      if (toIndex === from) return;
      event.preventDefault();
      buttons.forEach(function (b, i) { b.tabIndex = i === toIndex ? 0 : -1; });
      buttons[toIndex].focus();
    }
  });
  function openDialog(dialog) { dialog.showModal(); }
  function closeDialog(dialog) {
    if (!dialog.open) return;
    if (dialog.id === 'mediaRemoveDialog' && pendingRemoveButton) {
      pendingRemoveButton.disabled = false;
      pendingRemoveButton = null;
    }
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) { dialog.close(); return; }
    dialog.classList.add('closing'); setTimeout(function () { dialog.close(); dialog.classList.remove('closing'); }, 150);
  }
  document.querySelectorAll('.media-library__dialog').forEach(function (dialog) {
    dialog.addEventListener('click', function (event) { if (event.target === dialog) closeDialog(dialog); });
    dialog.addEventListener('cancel', function (event) { event.preventDefault(); closeDialog(dialog); });
    dialog.querySelectorAll('[data-media-close]').forEach(function (button) { button.addEventListener('click', function () { closeDialog(dialog); }); });
  });
  function hideStatus() {
    var popup = $('mediaStatusPopup');
    if (popup.hidden || popup.classList.contains('closing')) return;
    $('mediaStatusButton').setAttribute('aria-expanded', 'false');
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) { popup.hidden = true; return; }
    popup.classList.add('closing');
    setTimeout(function () { popup.hidden = true; popup.classList.remove('closing'); }, 150);
  }
  $('mediaStatusButton').addEventListener('click', function () {
    var popup = $('mediaStatusPopup');
    if (popup.hidden) { popup.classList.remove('closing'); popup.hidden = false; this.setAttribute('aria-expanded', 'true'); }
    else hideStatus();
  });
  document.addEventListener('click', function (event) { if (!page.isConnected) return; if (!$('mediaLibraryActions').contains(event.target)) hideStatus(); if (!$('mediaSortButton').parentElement.contains(event.target)) { $('mediaSortMenu').hidden = true; $('mediaSortButton').setAttribute('aria-expanded', 'false'); } });
  document.addEventListener('keydown', function (event) { if (!page.isConnected) return; if (event.key === 'Escape') { hideStatus(); $('mediaSortMenu').hidden = true; $('mediaSortButton').setAttribute('aria-expanded', 'false'); } });
  $('mediaSettingsButton').addEventListener('click', function () { document.querySelector('input[name="retention"][value="' + retention + '"]').checked = true; openDialog($('mediaSettingsDialog')); });
  $('mediaSettingsDialog').querySelector('form').addEventListener('submit', function (event) {
    event.preventDefault(); var value = this.querySelector('input[name="retention"]:checked').value;
    write('/settings', 'POST', { retention: value }).then(function (result) { retention = result.retention; closeDialog($('mediaSettingsDialog')); return refresh(); }).catch(function (error) { window.alert(error.message); });
  });
  /* Add from link (spec 284): parse first so the operator sees what will arrive, then begin.
     The download itself belongs to the companion and outlives this dialog; Transfers shows it. */
  var linkParsed = null;
  function linkError(message) {
    var el = $('mediaLinkError');
    el.hidden = !message;
    el.textContent = message || '';
  }
  function hideLinkPreview(instant) {
    var preview = $('mediaLinkPreview');
    preview.classList.remove('is-shown');
    clearTimeout(preview._hideTimer);
    if (instant || matchMedia('(prefers-reduced-motion: reduce)').matches) { preview.hidden = true; return; }
    preview._hideTimer = setTimeout(function () {
      if (!preview.classList.contains('is-shown')) preview.hidden = true;
    }, 230);
  }
  function resetLinkPreview(instant) {
    linkParsed = null;
    hideLinkPreview(instant);
    $('mediaLinkBegin').disabled = true;
    linkError('');
  }
  $('mediaLinkButton').addEventListener('click', function () {
    openDialog($('mediaLinkDialog'));
    setTimeout(function () { $('mediaLinkUrl').focus(); }, 0);
  });
  $('mediaLinkUrl').addEventListener('input', function () {
    resetLinkPreview();
    $('mediaLinkParse').disabled = !this.value.trim();
  });
  async function parseLink() {
    var url = $('mediaLinkUrl').value.trim();
    if (!url) return;
    var parseButton = $('mediaLinkParse');
    parseButton.disabled = true;
    parseButton.textContent = 'Getting info…';
    linkError('');
    try {
      var parsed = await write('/link-downloads/parse', 'POST', { url: url });
      linkParsed = parsed;
      $('mediaLinkService').textContent = parsed.service;
      $('mediaLinkName').textContent = parsed.name;
      var isYoutube = parsed.service === 'YouTube';
      $('mediaLinkTypeLabel').textContent = isYoutube ? 'Chosen format' : 'Declared type';
      $('mediaLinkType').textContent = parsed.declared_type || 'Unknown';
      $('mediaLinkSizeLabel').textContent = parsed.estimated ? 'Estimated size' : 'Declared size';
      $('mediaLinkSize').textContent = parsed.size === null || parsed.size === undefined
        ? 'Unknown' : (parsed.estimated ? '≈ ' : '') + fmtSize(parsed.size);
      var preview = $('mediaLinkPreview');
      clearTimeout(preview._hideTimer);
      preview.hidden = false;
      requestAnimationFrame(function () { requestAnimationFrame(function () { preview.classList.add('is-shown'); }); });
      var unsupported = parsed.supported === false;
      $('mediaLinkBegin').disabled = !parsed.fits || unsupported;
      var problems = [];
      if (!parsed.fits) problems.push('This file is larger than the 200 MB library limit.');
      if (unsupported) problems.push('This file type (' + (parsed.declared_type || 'unknown') + ') is not supported — images, audio, video, PDF, and PPT/PPTX only.');
      if (problems.length) linkError(problems.join(' '));
    } catch (error) {
      resetLinkPreview();
      linkError(error.message);
    } finally {
      parseButton.textContent = 'Get info';
      parseButton.disabled = !$('mediaLinkUrl').value.trim();
    }
  }
  $('mediaLinkParse').addEventListener('click', parseLink);
  $('mediaLinkForm').addEventListener('submit', async function (event) {
    event.preventDefault();
    if (!linkParsed || !linkParsed.fits || linkParsed.supported === false) {
      if (!linkParsed) parseLink();
      return;
    }
    var beginButton = $('mediaLinkBegin');
    beginButton.disabled = true;
    beginButton.textContent = 'Starting…';
    try {
      await write('/link-downloads', 'POST', { url: $('mediaLinkUrl').value.trim() });
      $('mediaLinkUrl').value = '';
      $('mediaLinkParse').disabled = true;
      resetLinkPreview(true);
      closeDialog($('mediaLinkDialog'));
      refresh();
      if (window.gkpsMediaHandoff) window.gkpsMediaHandoff.open('library');
    } catch (error) {
      linkError(error.message);
    } finally {
      beginButton.textContent = 'Begin download';
      beginButton.disabled = !(linkParsed && linkParsed.fits && linkParsed.supported !== false);
    }
  });
  $('mediaConfirmRemove').addEventListener('click', function () {
    if (!pendingRemove) return;
    $('mediaConfirmRemove').disabled = true;
    var file = pendingRemove;
    refresh().then(function (ready) {
      if (!ready || protectedFiles.has(file.sha256)) { closeDialog($('mediaRemoveDialog')); return; }
      lockRemoveButton(file);
      return write('/files/' + file.sha256, 'DELETE').then(function () {
        pendingRemove = null;
        closeDialog($('mediaRemoveDialog'));
        return refresh();
      });
    }).catch(function (error) {
      /* The accept stays disabled until this dialog is opened again. */
      window.alert(error.message);
    });
  });
  page.querySelectorAll('[data-media-type]').forEach(function (button) { button.addEventListener('click', function () { var type = button.dataset.mediaType; if (types.has(type)) types.delete(type); else types.add(type); button.setAttribute('aria-pressed', String(types.has(type))); render(); }); });
  $('mediaUnusedFilter').addEventListener('click', function () { unusedOnly = !unusedOnly; this.setAttribute('aria-pressed', String(unusedOnly)); render(); });
  $('mediaSortButton').addEventListener('click', function () { $('mediaSortMenu').hidden = !$('mediaSortMenu').hidden; this.setAttribute('aria-expanded', String(!$('mediaSortMenu').hidden)); });
  page.querySelectorAll('[data-media-sort]').forEach(function (button) { button.addEventListener('click', function () { sort = button.dataset.mediaSort; $('mediaSortLabel').textContent = button.textContent; $('mediaSortButton').setAttribute('aria-label', 'Sort files: ' + button.textContent); page.querySelectorAll('[data-media-sort]').forEach(function (option) { option.setAttribute('aria-checked', String(option === button)); }); $('mediaSortMenu').hidden = true; $('mediaSortButton').setAttribute('aria-expanded', 'false'); render(); }); });
  /* One refresh draws once: assemble the whole state first, then apply it with a
     single render, so no frame shows a file whose references are not known yet. */
  function refresh() {
    var next = { files: [], uses: null, protected: new Set(), status: null, ready: false };
    return Promise.all([request('/status'), request('/files')]).then(function (results) {
      next.status = results[0]; next.files = results[1].files || [];
      /* This refresh's own write must carry the token its own /status supplied. */
      if (next.status && next.status.write_token) token = next.status.write_token;
      return fetch(page.dataset.referencesUrl, { credentials: 'same-origin' }).then(function (response) {
        if (!response.ok) throw new Error('Cannot load service references');
        return response.json();
      }).then(function (references) {
        next.uses = references.uses || {}; next.protected = new Set(references.protected || []);
        return write('/references', 'POST', { hashes: Object.keys(next.uses), protected: references.protected || [] }).then(function (synced) {
          next.files = synced.files || []; next.ready = true;
        });
      }).catch(function () { next.uses = null; next.protected = new Set(); });
    }).catch(function (error) { next.files = []; next.uses = null; next.status = null; next.ready = false; next.reason = error && error.message || ''; }).then(function () {
      files = next.files; uses = next.uses; protectedFiles = next.protected;
      loaded = true; setStatus(next.status, next.reason); render();
      return next.ready;
    });
  }
  /* The server leaves the count and list empty; say what is happening until the
     companion's status/files and the service references have all arrived. */
  $('mediaResultCount').textContent = 'Loading files…';
  var empty = $('mediaEmpty');
  empty.hidden = true;
  empty.textContent = '';
  refresh();
  document.addEventListener('media:status', function (event) {
    if (!page.isConnected) return;
    /* The handoff polls every 2 seconds and dispatches whether or not anything changed;
       redraw only on a real change, or every idle poll rebuilds (and blinks) the whole
       list and takes hover/focus with it (spec 283). */
    var nextCloud = event.detail.online || {}, nextJobs = event.detail.transfers || [];
    var nextFiles = event.detail.files || files;
    if (JSON.stringify(nextCloud) === JSON.stringify(cloud)
        && JSON.stringify(nextJobs) === JSON.stringify(jobs)
        && JSON.stringify(nextFiles) === JSON.stringify(files)) return;
    cloud = nextCloud; jobs = nextJobs; files = nextFiles;
    if (connected && loaded) render();
  });
  }
  document.addEventListener('shell:page', init);
  init();
})();
