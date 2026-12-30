/* Media entry creation: binary bytes go to the loopback companion — or, when\n   it cannot be reached, to the temporary online store — metadata to Django. */
(function () {
  'use strict';
  var helper = 'http://127.0.0.1:63174/v1';
  var names = { image: 'Image', audio: 'Audio', video: 'Video', pdf: 'PDF', slides: 'PowerPoint' };
  var error = document.getElementById('mediaErrorDialog');
  var editorDialog = document.getElementById('editorModal');
  var cancelConfirmDialog = document.getElementById('mediaCancelUploadDialog');
  var cancelConfirmed = false;
  function askCancelUpload() {
    if (!cancelConfirmDialog || !editorDialog || !editorDialog._gkpsMediaBusyUpload ||
        !editorDialog._gkpsMediaBusyUpload()) return false;
    /* spec 321: a media entry save is not cancellable — no confirmation opens for it. */
    if (editorDialog._gkpsMediaSaving && editorDialog._gkpsMediaSaving()) return false;
    if (!cancelConfirmDialog.open) cancelConfirmDialog.showModal();
    return true;
  }
  if (editorDialog) {
    var nativeClose = editorDialog.close.bind(editorDialog);
    editorDialog.close = function (returnValue) {
      if (!editorDialog.querySelector('form[data-entry-form="media"]')) {
        nativeClose(returnValue); return;
      }
      if (editorDialog._gkpsMediaSaving && editorDialog._gkpsMediaSaving()) return;
      if (!cancelConfirmed && askCancelUpload()) return;
      cancelConfirmed = false;
      if (matchMedia('(prefers-reduced-motion: reduce)').matches) {
        nativeClose(returnValue); return;
      }
      if (editorDialog.classList.contains('media-closing')) return;
      editorDialog.classList.add('media-closing');
      setTimeout(function () { nativeClose(returnValue); editorDialog.classList.remove('media-closing'); }, 150);
    };
    /* Escape is intercepted here (capture) while a media transfer runs, so\n       the editor's own Escape handler never closes the dialog under the\n       confirmation; with the confirmation open, Escape is left to it. While a\n       media entry is saving (spec 321) Escape does nothing at all. */
    editorDialog.addEventListener('keydown', function (event) {
      if (event.key !== 'Escape') return;
      if (cancelConfirmDialog && cancelConfirmDialog.open) return;
      if (editorDialog._gkpsMediaSaving && editorDialog._gkpsMediaSaving()) {
        event.preventDefault(); event.stopPropagation(); return;
      }
      if (askCancelUpload()) { event.preventDefault(); event.stopPropagation(); }
    }, true);
    /* spec 321: while a media entry saves, the Cancel button and the modal's
       backdrop do nothing — no leave prompt, no cancel confirmation. */
    editorDialog.addEventListener('click', function (event) {
      if (!editorDialog._gkpsMediaSaving || !editorDialog._gkpsMediaSaving()) return;
      var target = event.target;
      if (target === editorDialog ||
          (target && target.closest && target.closest('[data-editor-close]'))) {
        event.preventDefault();
        event.stopPropagation();
      }
    }, true);
  }
  if (cancelConfirmDialog) {
    document.getElementById('mediaCancelUploadKeep').addEventListener('click', function () {
      cancelConfirmDialog.close();
    });
    document.getElementById('mediaCancelUploadYes').addEventListener('click', function () {
      cancelConfirmDialog.close();
      if (editorDialog) {
        if (editorDialog._gkpsMediaCancelUpload) editorDialog._gkpsMediaCancelUpload();
        cancelConfirmed = true;
        editorDialog.close();
      }
    });
  }
  if (editorDialog && !editorDialog._gkpsMediaCancelWired) {
    editorDialog._gkpsMediaCancelWired = true;
    editorDialog.addEventListener('close', function () {
      if (editorDialog._gkpsMediaCancelUpload) editorDialog._gkpsMediaCancelUpload();
    });
  }
  function showError(title, message) {
    if (!error) return;
    error.querySelector('#mediaErrorTitle').textContent = title;
    error.querySelector('#mediaErrorMessage').textContent = message;
    if (!error.open) error.showModal();
  }
  function closeError() {
    if (!error || !error.open) return;
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) { error.close(); return; }
    error.classList.add('closing');
    setTimeout(function () { error.close(); error.classList.remove('closing'); }, 150);
  }
  if (error) {
    error.querySelector('#mediaErrorClose').onclick = closeError;
    error.addEventListener('click', function (event) { if (event.target === error) closeError(); });
  }
  function csrf() {
    var found = document.cookie.match(/(^|;\s*)csrftoken=([^;]+)/);
    return found ? decodeURIComponent(found[2]) : '';
  }
  function formatSize(bytes) { return window.gkpsFormatSize(bytes); }
  function formatDate(value) {
    var date = new Date(value);
    return date.toLocaleDateString('id-ID', { day: 'numeric', month: 'long', year: 'numeric' });
  }
  /* As in media-handoff.js (spec 285): a refusal below the view arrives as HTML;
     name its status instead of surfacing the JSON parser's complaint. */
  async function responseJson(response) {
    var text = await response.text();
    var body = null;
    try { body = text ? JSON.parse(text) : null; } catch (ignored) { body = null; }
    if (!response.ok) throw new Error((body && body.error) || ('The local library could not complete the request (HTTP ' + response.status + ').'));
    if (!body) throw new Error('The local library could not complete the request.');
    return body;
  }
  async function status() {
    var response = await fetch(helper + '/status', { mode: 'cors', cache: 'no-store' });
    return responseJson(response);
  }
  function wire(scope) {
    var edit = scope.querySelector('[data-media-edit-hash]');
    if (edit) {
      fetch(helper + '/files', { mode: 'cors', cache: 'no-store' })
        .then(responseJson)
        .then(function (result) {
          if (!edit.isConnected) return;
          var found = (result.files || []).some(function (file) { return file.sha256 === edit.dataset.mediaEditHash; });
          edit.querySelector('[data-media-edit-availability]').textContent = found ? 'Available on this computer' : 'File missing on this computer';
          edit.classList.toggle('is-available', found);
          edit.classList.toggle('is-missing', !found);
          edit.classList.toggle('is-unavailable', false);
        }).catch(function () {
          if (!edit.isConnected) return;
          edit.querySelector('[data-media-edit-availability]').textContent = 'Local library unavailable';
          edit.classList.remove('is-available', 'is-missing');
          edit.classList.add('is-unavailable');
        });
    }
    var form = scope.querySelector('form[data-media-create], form[data-media-edit]');
    if (!form || form.dataset.mediaWired) return;
    form.dataset.mediaWired = 'true';
    var isEdit = form.hasAttribute('data-media-edit');
    var currentStrip = form.querySelector('[data-media-edit-hash]');
    var currentHash = isEdit ? (form.dataset.mediaCurrentHash || (currentStrip && currentStrip.dataset.mediaEditHash) || '') : '';
    var tabs = form.querySelector('.media-entry__tabs');
    var panels = form.querySelectorAll('[data-media-panel]');
    var drop = form.querySelector('[data-media-drop]');
    var input = form.querySelector('[data-media-file]');
    var libraryList = form.querySelector('[data-media-library-list]');
    var save = form.querySelector('.editor__save');
    var selected = { upload: null, library: null };
    var active = 'upload';
    var files = [];
    var uploadState = { xhr: null, cancelled: false, busy: false, saving: false, checking: '', check: null };
    /* spec 321: the server's answer whether it can share online, read only when the
       companion cannot be reached (null until then). */
    var onlineConfig = null;
    /* A settled fill-in reopened for editing arrives with its file already
       chosen: the hidden fields hold it and the form posts to the validate
       endpoint, never to a save. It starts as the library selection — its real
       library record replaces it when the companion answers — and re-saving it
       unchanged settles again without re-registering bytes already registered. */
    var mediaField = form.querySelector('[name="media"]');
    var filenameField = form.querySelector('[name="media_filename"]');
    var isSlotForm = !!form.dataset.slotEntry
      || (form.action || '').indexOf('/entry/validate') !== -1;
    var prefilled = (!isEdit && isSlotForm && mediaField && mediaField.value)
      ? { sha256: mediaField.value,
          name: filenameField ? filenameField.value : '', initial: true }
      : null;
    if (prefilled) selected.library = prefilled;
    function cancelUpload() {
      uploadState.cancelled = true;
      uploadState.check = null;
      uploadState.checking = '';
      uploadState.busy = false;
      if (uploadState.xhr) {
        var xhr = uploadState.xhr;
        uploadState.xhr = null;
        xhr.abort();
      }
      save.textContent = 'Save';
    }
    /* spec 321: the Save button's own label carries the save's progress. */
    function setSaveLabel(text) { save.textContent = text; }
    function setCancelDisabled(disabled) {
      var cancel = form.querySelector('.editor__cancel');
      if (cancel) cancel.disabled = disabled;
    }
    function lockFileControls(locked) {
      Array.prototype.forEach.call(form.querySelectorAll('[data-media-choose]'), function (button) { button.disabled = locked; });
      if (input) input.disabled = locked;
      Array.prototype.forEach.call(libraryList.querySelectorAll('[data-media-hash]'), function (button) { button.disabled = locked; });
    }
    function beginSaving() {
      uploadState.cancelled = false;
      uploadState.busy = true;
      uploadState.saving = true;
      uploadState.checking = '';
      uploadState.check = null;
      save.disabled = true;
      setSaveLabel('Saving\u2026');
      setCancelDisabled(true);
      lockFileControls(true);
    }
    function endSaving() {
      uploadState.saving = false;
      uploadState.busy = false;
      setCancelDisabled(false);
      lockFileControls(false);
      save.textContent = 'Save';
      sync();
    }

    function sync() {
      var item = selected[active] || (isEdit ? selected.library : null);
      var checking = !!uploadState.checking;
      save.disabled = uploadState.saving || checking || !item;
      form.dispatchEvent(new Event('change', {bubbles: true}));
      var showSelected = !!selected.upload;
      if (isEdit && selected.library && active !== 'library' && selected.library.sha256 !== currentHash) showSelected = true;
      var checkingBox = form.querySelector('[data-media-checking]');
      if (checkingBox) {
        checkingBox.hidden = !checking;
        if (checking) form.querySelector('[data-media-checking-name]').textContent = uploadState.checking;
      }
      form.querySelector('[data-media-prompt]').hidden = showSelected || checking;
      form.querySelector('[data-media-selected]').hidden = !showSelected || checking;
      if (selected.upload) {
        var uploaded = selected.upload;
        form.querySelector('[data-media-selected-icon]').innerHTML = window.gkpsMediaIcon(uploaded.family);
        form.querySelector('[data-media-selected-name]').textContent = uploaded.chosenName;
        form.querySelector('[data-media-selected-meta]').textContent = names[uploaded.family] + ' · ' + formatSize(uploaded.size);
        form.querySelector('[data-media-existing]').hidden = !(uploaded.reused || uploaded.library);
        var filename = form.querySelector('[data-media-library-name]');
        filename.hidden = !(uploaded.reused || uploaded.library);
        filename.textContent = (uploaded.reused || uploaded.library) ? 'Library filename: ' + uploaded.name : '';
        form.querySelector('[data-media-note]').textContent = uploaded.reused
          ? 'This entry will use ' + uploaded.name + '. No second file copy will be made.'
          : uploaded.library
            ? "This file is in this computer's Media Library."
            : uploaded.online
              ? (onlineConfig === false
                ? 'Online sharing is not configured on this server, so this file cannot be added while this computer\u2019s Media Library is unavailable.'
                : 'The local library is unavailable, so this file will be shared online for seven days instead of copied to this computer.')
              : "The file will be copied to this computer's Media Library when the entry is saved.";
        if (isEdit) form.querySelector('[data-media-note]').textContent += ' The current file stays in the library.';
      } else if (isEdit && selected.library && selected.library.sha256 !== currentHash) {
        var libraryItem = selected.library;
        form.querySelector('[data-media-selected-icon]').innerHTML = window.gkpsMediaIcon(libraryItem.family);
        form.querySelector('[data-media-selected-name]').textContent = libraryItem.name;
        form.querySelector('[data-media-selected-meta]').textContent = names[libraryItem.family] + ' · ' + formatSize(libraryItem.size) + ' · Library filename: ' + libraryItem.name;
        form.querySelector('[data-media-existing]').hidden = false;
        var libraryName = form.querySelector('[data-media-library-name]');
        libraryName.hidden = false;
        libraryName.textContent = 'Library filename: ' + libraryItem.name;
        var replacing = form.querySelector('[data-media-replacing]');
        if (replacing) {
          replacing.hidden = false;
          replacing.textContent = 'This entry will use ' + libraryItem.name + '. The current file stays in the library.';
        }
        form.querySelector('[data-media-note]').textContent = 'This entry will use ' + libraryItem.name + '. The current file stays in the library.';
      } else if (isEdit && selected.library && selected.library.sha256 === currentHash && active !== 'library') {
        form.querySelector('[data-media-note]').textContent = 'Currently in use. Choose another file to replace it.';
      } else if (isEdit && !selected.upload && !selected.library && active !== 'library') {
        form.querySelector('[data-media-note]').textContent = 'Choose a file from the Media Library or upload one to replace the current file.';
      }
      Array.prototype.forEach.call(libraryList.querySelectorAll('[data-media-hash]'), function (button) {
        button.setAttribute('aria-selected', selected.library && button.dataset.mediaHash === selected.library.sha256 ? 'true' : 'false');
      });
    }
    function selectTab(tab) {
      active = tab;
      tabs.dataset.mediaTab = tab;
      Array.prototype.forEach.call(tabs.querySelectorAll('[data-media-tab-button]'), function (button) {
        button.setAttribute('aria-selected', button.dataset.mediaTabButton === tab ? 'true' : 'false');
      });
      Array.prototype.forEach.call(panels, function (panel) { panel.hidden = panel.dataset.mediaPanel !== tab; });
      sync();
      if (tab === 'library' && selected.library) {
        var row = Array.prototype.find.call(libraryList.querySelectorAll('[data-media-hash]'), function (button) {
          return button.dataset.mediaHash === selected.library.sha256;
        });
        if (row) row.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth', block: 'center' });
      }
    }
    function renderLibrary() {
      libraryList.replaceChildren();
      libraryList.classList.remove('is-empty');
      var previous = '';
      files.slice().sort(function (a, b) { return b.uploaded_at.localeCompare(a.uploaded_at); }).forEach(function (item) {
        var day = formatDate(item.uploaded_at);
        if (day !== previous) {
          var heading = document.createElement('h3');
          heading.textContent = day;
          libraryList.appendChild(heading);
          previous = day;
        }
        var button = document.createElement('button');
        button.type = 'button';
        button.dataset.mediaHash = item.sha256;
        var icon = document.createElement('span');
        icon.className = 'media-entry__file-icon';
        icon.innerHTML = window.gkpsMediaIcon(item.family);
        var text = document.createElement('span');
        var title = document.createElement('strong');
        title.textContent = item.name;
        var meta = document.createElement('small');
        meta.textContent = names[item.family] + ' · ' + formatSize(item.size);
        text.append(title, meta);
        button.append(icon, text);
        button.onclick = function () { if (uploadState.saving) return; selected.library = item; sync(); };
        libraryList.appendChild(button);
      });
      if (!files.length) {
        libraryList.classList.add('is-empty');
        var empty = document.createElement('div');
        empty.className = 'media-entry__empty';
        empty.setAttribute('role', 'status');
        empty.setAttribute('aria-live', 'polite');
        var icon = document.createElement('span');
        icon.className = 'media-entry__empty-icon';
        icon.setAttribute('aria-hidden', 'true');
        icon.innerHTML = '<svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="5" y="5" width="38" height="38" rx="4"/><circle cx="17" cy="16" r="3.5"/><path d="m6 36 12-12 8 8 7-7 9 9"/></svg>';
        var heading = document.createElement('h3');
        heading.textContent = 'No media in this library yet';
        var helper = document.createElement('p');
        helper.textContent = 'Upload a file to add it to this computer’s Media Library.';
        empty.append(icon, heading, helper);
        libraryList.appendChild(empty);
      }
      sync();
      lockFileControls(uploadState.saving);
    }
    async function refreshLibrary() {
      try {
        var result = await responseJson(await fetch(helper + '/files', { mode: 'cors', cache: 'no-store' }));
        files = result.files || [];
        if (isEdit) selected.library = files.find(function (file) { return file.sha256 === currentHash; }) || null;
        else if (prefilled) {
          var found = files.find(function (file) { return file.sha256 === prefilled.sha256; });
          if (found) selected.library = Object.assign({}, found, { initial: true });
        }
        if (form.isConnected) renderLibrary();
      } catch (problem) {
        if (form.isConnected) {
          libraryList.replaceChildren();
          libraryList.classList.add('is-empty');
          var unavailable = document.createElement('div');
          unavailable.className = 'media-entry__empty';
          unavailable.setAttribute('role', 'status');
          var unavailableHeading = document.createElement('h3');
          unavailableHeading.textContent = 'Local library unavailable';
          var unavailableHelper = document.createElement('p');
          unavailableHelper.textContent = 'Local library unavailable on this computer. Upload a file instead — it will be shared online for seven days.';
          unavailable.append(unavailableHeading, unavailableHelper);
          libraryList.appendChild(unavailable);
          /* spec 321: the library is gone — ask the server whether online sharing is
             configured, and say so before a file is chosen when it is not. */
          fetch('/media-library/cloud/config/', { credentials: 'same-origin', cache: 'no-store' })
            .then(function (response) { return response.json(); })
            .then(function (answer) {
              if (!form.isConnected) return;
              onlineConfig = !!(answer && answer.configured);
              if (onlineConfig || uploadState.checking) return;
              unavailableHelper.textContent = 'Local library unavailable on this computer, and online sharing is not configured on this server. A file can only be added while this computer\u2019s Media Library is available.';
              form.querySelector('[data-media-note]').textContent = 'Online sharing is not configured on this server. A file can only be added while this computer\u2019s Media Library is available.';
              sync();
            })
            .catch(function () { /* unanswered: the server\u2019s own refusal stays the only word */ });
        }
      }
    }
    async function choose(file) {
      if (!file) return;
      if (uploadState.saving) return;   /* spec 321: the file cannot be replaced while saving */
      if (file.size > 200000000) return showError('File too large', 'The maximum file size is 200 MB. Choose a smaller file.');
      if (!file.size) return showError('File not supported', 'Choose a non-empty image, audio, video, PDF, or PPT/PPTX file.');
      cancelUpload();
      var ticket = {};
      uploadState.check = ticket;
      uploadState.cancelled = false;
      uploadState.busy = true;
      uploadState.checking = file.name;
      save.disabled = true;
      sync();                          /* spec 321: the drop area shows Checking… at once */
      try {
        var local = await status();
        if (uploadState.check !== ticket) return;
        var result = await responseJson(await fetch(helper + '/inspect', {
          method: 'POST', mode: 'cors', body: file,
          headers: { 'X-GKPS-Media-Token': local.write_token, 'X-GKPS-Filename': file.name }
        }));
        if (!form.isConnected || uploadState.check !== ticket) return;
        uploadState.checking = '';
        uploadState.check = null;
        if (uploadState.cancelled) { uploadState.busy = false; sync(); return; }
        uploadState.busy = false;
        selected.upload = Object.assign({ chosenName: file.name, sourceFile: file }, result);
        selectTab('upload');
      } catch (problem) {
        if (uploadState.check !== ticket) return;
        uploadState.busy = false;
        uploadState.checking = '';
        if (problem.cancelled) { uploadState.check = null; sync(); return; }
        if (problem instanceof TypeError && form.isConnected) {
          /* The companion cannot be reached (a network failure, as opposed\n             to its refusal of the file): identify the file in the page and\n             share it online on save instead (spec 273). */
          try {
            var identified = await identifyLocal(file);
            if (!form.isConnected || uploadState.check !== ticket) return;
            uploadState.check = null;
            uploadState.busy = false;
            selected.upload = Object.assign({ chosenName: file.name, sourceFile: file, online: true }, identified);
            selectTab('upload');
            return;
          } catch (localProblem) {
            problem = localProblem;
          }
        }
        uploadState.check = null;
        if (uploadState.cancelled || problem.cancelled) { sync(); return; }
        var unsupported = /not supported|malformed|file ended|plain filename/i.test(problem.message || '');
        showError(unsupported ? 'File not supported' : 'Could not add file',
                  problem.message || 'The local library is unavailable.');
        sync();
      }
    }
    async function identifyLocal(file) {
      return window.gkpsMediaIdentify.identify(file, function () { return uploadState.cancelled; });
    }
    /* spec 321: the companion import as an XHR, so the browser reports the bytes it sends. */
    function putImport(token, file) {
      return new Promise(function (resolve, reject) {
        var xhr = new XMLHttpRequest();
        uploadState.xhr = xhr;
        xhr.open('POST', helper + '/import');
        xhr.setRequestHeader('X-GKPS-Media-Token', token);
        xhr.setRequestHeader('X-GKPS-Filename', file.name);
        xhr.upload.onprogress = function (event) {
          if (event.lengthComputable && event.total) {
            setSaveLabel('Uploading\u2026 ' + Math.round(event.loaded / event.total * 100) + '%');
          }
        };
        xhr.onload = function () {
          uploadState.xhr = null;
          var body = null;
          try { body = xhr.responseText ? JSON.parse(xhr.responseText) : null; } catch (ignored) { body = null; }
          if (xhr.status >= 200 && xhr.status < 300 && body) { resolve(body); return; }
          reject(new Error((body && body.error) || ('The local library could not complete the request (HTTP ' + xhr.status + ').')));
        };
        xhr.onerror = function () {
          uploadState.xhr = null;
          reject(new TypeError('Failed to fetch'));
        };
        xhr.onabort = function () {
          uploadState.xhr = null;
          var aborted = new Error('Upload cancelled.');
          aborted.cancelled = true;
          reject(aborted);
        };
        xhr.send(file);
      });
    }
    function putOnline(url, file) {
      return new Promise(function (resolve, reject) {
        var xhr = new XMLHttpRequest();
        uploadState.xhr = xhr;
        xhr.open('PUT', url);
        xhr.setRequestHeader('Content-Type', 'application/octet-stream');
        xhr.upload.onprogress = function (event) {
          if (event.lengthComputable && event.total) {
            setSaveLabel('Uploading\u2026 ' + Math.round(event.loaded / event.total * 100) + '%');
          }
        };
        xhr.onload = function () {
          uploadState.xhr = null;
          if (xhr.status >= 200 && xhr.status < 300) resolve();
          else reject(new Error('The online upload could not be completed. Try again.'));
        };
        xhr.onerror = function () {
          uploadState.xhr = null;
          reject(new Error('The online upload could not be completed. Try again.'));
        };
        xhr.onabort = function () {
          uploadState.xhr = null;
          var err = new Error('Upload cancelled.');
          err.cancelled = true;
          reject(err);
        };
        xhr.send(file);
      });
    }
    async function uploadOnline(item) {
      setSaveLabel('Saving\u2026');
      await responseJson(await fetch(form.dataset.mediaRegisterUrl, {
        method: 'POST', credentials: 'same-origin',
        headers: { 'Content-Type': 'application/json', 'X-CSRFToken': csrf() },
        body: JSON.stringify({ sha256: item.sha256, size: item.size,
                               family: item.family, name: item.name })
      }));
      setSaveLabel('Saving\u2026');
      var beginResponse = await fetch('/media-library/cloud/' + item.sha256 + '/begin/', {
        method: 'POST', credentials: 'same-origin',
        headers: { 'X-CSRFToken': csrf() }
      });
      var begin;
      try {
        begin = await responseJson(beginResponse);
      } catch (problem) {
        if (beginResponse.status === 503) problem.unconfigured = true;
        throw problem;
      }
      if (!begin.online) {
        await putOnline(begin.url, item.sourceFile);
        setSaveLabel('Saving\u2026');
        var completed = await responseJson(await fetch(begin.complete_url, {
          method: 'POST',
          headers: { 'Authorization': 'Bearer ' + begin.completion_token }
        }));
        if (!completed.online) throw new Error('The online upload could not be verified. Try again.');
      }
      return { sha256: item.sha256, size: item.size, family: item.family, name: item.name };
    }
    if (editorDialog) {
      editorDialog._gkpsMediaCancelUpload = cancelUpload;
      editorDialog._gkpsMediaBusyUpload = function () { return uploadState.busy; };
      editorDialog._gkpsMediaSaving = function () { return uploadState.saving; };
    }
    tabs.onclick = function (event) {
      var button = event.target.closest('[data-media-tab-button]');
      if (button) selectTab(button.dataset.mediaTabButton);
    };
    form.querySelectorAll('[data-media-choose]').forEach(function (button) { button.onclick = function () { input.value = ''; input.click(); }; });
    input.onchange = function () { choose(input.files[0]); };
    drop.ondragover = function (event) { event.preventDefault(); drop.classList.add('is-dragging'); };
    drop.ondragleave = function () { drop.classList.remove('is-dragging'); };
    drop.ondrop = function (event) { event.preventDefault(); drop.classList.remove('is-dragging'); choose(event.dataTransfer.files[0]); };
    function label(family) { return names[family] || family; }
    /* The identity behind the form's current media: a file chosen but not saved is a
       blob URL (the browser's copy), a library file is its sha256. Preview reads it
       directly instead of waiting for the save. */
    function source() {
      var item = selected[active] || (isEdit ? selected.library : null);
      if (!item) return null;
      var file = item.sourceFile || null;
      return {
        mode: file ? 'blob' : 'sha',
        source: file ? URL.createObjectURL(file) : item.sha256,
        filename: (file && file.name) || item.name || '',
        title: item.name || (file && file.name) || '',
        family: item.family || '',
        size: item.size || 0
      };
    }
    async function ensureInLibrary(file) {
      try {
        var local = await status();
        return await responseJson(await fetch(helper + '/import', {
          method: 'POST', mode: 'cors', body: file,
          headers: { 'X-GKPS-Media-Token': local.write_token, 'X-GKPS-Filename': file.name }
        }));
      } catch (problem) { return null; }
    }
    async function previewEntry(form) {
      var entry = source(form);
      var item = selected[active] || (isEdit ? selected.library : null);
      if (entry && entry.family === 'slides' && item && item.sourceFile) {
        var imported = await ensureInLibrary(item.sourceFile);
        if (imported) {
          imported.library = true;
          selected.upload = imported;
          sync();
          entry = source(form);
        }
      }
      return entry;
    }
    window.gkpsMediaEntry = {wire: wire, label: label, source: source, previewEntry: previewEntry};

    if (prefilled) selectTab('library');
    refreshLibrary();
    sync();

    form.addEventListener('submit', async function (event) {
      if (form.dataset.mediaReady) return;
      event.preventDefault();
      event.stopImmediatePropagation();
      var item = selected[active] || (isEdit ? selected.library : null);
      if (!item) return;
      /* The fill-in's settled file, unchanged: the hidden fields already carry
         it to the validate endpoint, so there is nothing to upload or register. */
      if (item.initial && !item.sourceFile) {
        form.dataset.mediaReady = 'true';
        save.textContent = 'Save';
        save.disabled = false;
        form.dispatchEvent(new Event('submit', { bubbles: true, cancelable: true }));
        return;
      }
      beginSaving();
      try {
        var registeredOnline = false;
        if (item.sourceFile) {
          if (item.online) {
            if (onlineConfig === false) {
              /* spec 321: the server cannot share online — refuse at once, no request. */
              var unconfigured = new Error('Online sharing is not configured.');
              unconfigured.unconfigured = true;
              throw unconfigured;
            }
            item = await uploadOnline(item);
            registeredOnline = true;
          } else {
            try {
              var local = await status();
              var imported = await putImport(local.write_token, item.sourceFile);
              if (imported.sha256 !== item.sha256 || imported.family !== item.family) {
                throw new Error('The selected file changed since inspection. Choose it again.');
              }
              item = imported;
            } catch (problem) {
              if (!(problem instanceof TypeError)) throw problem;
              /* The companion went away after inspection: identify the file\n                 again here, compare, and share it online instead (spec 273). */
              var identified = await identifyLocal(item.sourceFile);
              if (identified.sha256 !== item.sha256 || identified.family !== item.family) {
                throw new Error('The selected file changed since inspection. Choose it again.');
              }
              item = await uploadOnline(Object.assign({}, item, identified, { sourceFile: item.sourceFile }));
              registeredOnline = true;
            }
          }
        }
        if (uploadState.cancelled) { endSaving(); return; }
        var registered = item;
        if (!registeredOnline) {
          setSaveLabel('Saving\u2026');
          registered = await responseJson(await fetch(form.dataset.mediaRegisterUrl, {
            method: 'POST', credentials: 'same-origin',
            headers: { 'Content-Type': 'application/json', 'X-CSRFToken': csrf() },
            body: JSON.stringify({ sha256: item.sha256, size: item.size,
                                   family: item.family, name: item.name })
          }));
        }
        if (!form.isConnected || uploadState.cancelled) { endSaving(); return; }
        uploadState.saving = false;
        uploadState.busy = false;
        setCancelDisabled(false);
        lockFileControls(false);
        form.querySelector('[name="media"]').value = registered.sha256;
        form.querySelector('[name="media_filename"]').value = item.name;
        form.dataset.mediaReady = 'true';
        save.textContent = 'Save';
        save.disabled = false;
        form.dispatchEvent(new Event('submit', { bubbles: true, cancelable: true }));
      } catch (problem) {
        endSaving();
        if (problem.cancelled || uploadState.cancelled) { sync(); return; }
        showError(problem.unconfigured ? 'Online sharing is not configured' : 'Could not save media',
                  problem.message || 'Try again.');
        sync();
      }
    }, true);
  }
  window.gkpsMediaEntry = { wire: wire };
})();
