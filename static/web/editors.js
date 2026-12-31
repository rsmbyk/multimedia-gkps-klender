/* Sidebar editors (spec 005).
 *
 * One modal, three record kinds. The form is fetched from the server (empty for a
 * new record, prefilled when editing) and posted back with fetch; a 400 answer is
 * the server's re-rendered form -- errors included -- so the validation lives in
 * one place. A successful save refreshes the shell's regions in place, so the
 * lists, panel selection and reading stage agree without a reload.
 */
(function () {
  'use strict';

  var modal = document.getElementById('editorModal');
  if (!modal || typeof modal.showModal !== 'function') return;
  var content = document.getElementById('editorContent');
  var status = document.getElementById('editorStatus');
  var feedback = window.gkpsEditFeedback;
  if (feedback) feedback.guardDialog(modal);
  var trigger = null;
  /* A create has no opener to restore to: the shell's refresh focuses the new
     row, but the dialog's delayed close would hand focus back to the add button
     (the browser's native dialog restore). Record the born record so the close
     listener can re-assert its row, as entries.js does for a created entry. */
  var createdRecord = null;
  var pendingFormLoad = null;
  var focusTools = window.gkpsFocus || {
    restoreQuietly: function (target) {
      if (!target) return;
      target.classList.add('focus-restore-quiet');
      target.focus({ preventScroll: true });
    }
  };

  function canOpenEditor() {
    return !pendingFormLoad && !modal.open;
  }

  function invalidateFormLoad() {
    if (!pendingFormLoad) return;
    var request = pendingFormLoad;
    pendingFormLoad = null;
    modal.classList.remove('is-loading');
    if (request.controller) {
      try { request.controller.abort(); } catch (error) { /* The request identity is enough. */ }
    }
  }

  function renderLoading(title) {
    var body = document.createElement('div');
    body.className = 'editor__body editor__body--loading';

    var heading = document.createElement('h2');
    heading.className = 'editor__title editor__loading-title';
    heading.id = 'editorTitle';
    heading.textContent = title;

    var loading = document.createElement('div');
    loading.className = 'editor__loading';
    loading.setAttribute('role', 'status');
    loading.setAttribute('aria-live', 'polite');

    var spinner = document.createElement('span');
    spinner.className = 'editor__loading-spinner';
    spinner.setAttribute('aria-hidden', 'true');

    var label = document.createElement('span');
    label.className = 'editor__loading-label';
    label.textContent = 'Loading editor…';
    loading.append(spinner, label);

    var actions = document.createElement('div');
    actions.className = 'editor__actions';
    var cancel = document.createElement('button');
    cancel.className = 'editor__cancel';
    cancel.type = 'button';
    cancel.dataset.editorClose = '';
    cancel.textContent = 'Cancel';
    actions.appendChild(cancel);

    body.append(heading, loading, actions);
    content.replaceChildren(body);
    return cancel;
  }

  /* ---------- dirty-form guard (spec 266 P4) -------------------------------- */
  /* The modal's editable form. Every editor variant (entry, sidebar, slot, old
     item) renders a form.editor__form; the delete confirmation is a
     confirmation, not an edit, and is excluded so closing it never asks to save.
     An edit form is clean as loaded; the snapshot is taken when it is fetched, so
     a validation re-render keeps the user's edits flagged instead of resetting
     them. */
  var cleanSnapshot = null;
  /* Spec 310: the opened form's submitted-shape fields, kept so a successful
     save can report its before-values to history.js. Guard fields are
     stripped here and refreshed fresh at replay time. */
  var historyInitial = null;
  var historyLoadUrl = null;

  function pairsFromFormData(fd) {
    var pairs = [];
    if (!fd || !fd.forEach) return pairs;
    fd.forEach(function (value, name) {
      if (name === 'expected_version' || name === 'expected_parent_version') return;
      if (typeof File !== 'undefined' && value instanceof File && value.size === 0) return;
      pairs.push([name, value]);
    });
    return pairs;
  }
  function pairsFromForm(form) {
    if (!form || typeof FormData === 'undefined') return [];
    var pairs = [];
    try { pairs = pairsFromFormData(new FormData(form)); } catch (error) { return []; }
    /* Disabled kind inputs (media) are absent from FormData but needed to
       replay a create (spec 310). */
    var kindEl = form.querySelector && form.querySelector('[name="kind"]');
    if (kindEl && kindEl.value && !pairs.some(function (p) { return p[0] === 'kind'; })) {
      pairs.push(['kind', kindEl.value]);
    }
    return pairs;
  }
  function historyDeleteUrl(data) {
    if (!data || data.id == null) return null;
    try {
      if (data.kind === 'entry' && modal.dataset.entryDeleteUrl) {
        return modal.dataset.entryDeleteUrl.replace('/0/', '/' + data.id + '/');
      }
      if (data.kind === 'old-item' && modal.dataset.oldItemDeleteUrl) {
        return modal.dataset.oldItemDeleteUrl.replace('/0/', '/' + data.id + '/');
      }
      if (modal.dataset.editorDeleteUrl) {
        return modal.dataset.editorDeleteUrl.replace('KIND', data.kind).replace('/0/', '/' + data.id + '/');
      }
    } catch (error) { /* the record simply carries no delete URL */ }
    return null;
  }

  function editableForm() {
    var form = modal.querySelector('form.editor__form');
    return form && !form.hasAttribute('data-editor-delete-form') ? form : null;
  }

  function formSnapshot(form) {
    if (!form) return [];
    var snapshot = [];
    Array.prototype.forEach.call(form.elements, function (el) {
      if (!el.name || el.disabled) return;
      if (el.type === 'file') {
        var files = Array.prototype.map.call(el.files || [], function (file) {
          return file.name + ':' + file.size;
        });
        snapshot.push({ name: el.name, value: files.join('|') });
      } else if (el.type === 'checkbox' || el.type === 'radio') {
        snapshot.push({ name: el.name, value: el.checked ? '1' : '0' });
      } else {
        snapshot.push({ name: el.name, value: el.value });
      }
    });
    return snapshot;
  }

  function formDirty() {
    var form = editableForm();
    if (!form || !cleanSnapshot) return false;
    var current = formSnapshot(form);
    if (current.length !== cleanSnapshot.length) return true;
    for (var i = 0; i < current.length; i++) {
      if (current[i].name !== cleanSnapshot[i].name
          || current[i].value !== cleanSnapshot[i].value) return true;
    }
    return false;
  }

  function leaveLayer() { return document.getElementById('editorLeaveDialog'); }

  /* The last form control the user focused inside the editor. The leave prompt is
     a modal over the editor; cancelling it must hand focus back to the field they
     were editing — not leave it on the hidden dialog, and not on whatever control
     last took focus (e.g. the close button that raised the prompt). */
  var lastEditorField = null;

  modal.addEventListener('focusin', function (event) {
    var el = event.target;
    if (el && el.matches && el.matches('input, select, textarea')) lastEditorField = el;
  });

  var leaveReturnFocus = null;

  function showLeave() {
    var layer = leaveLayer();
    if (!layer) return;
    if (!layer.open) {
      leaveReturnFocus = lastEditorField && document.contains(lastEditorField)
        ? lastEditorField
        : document.activeElement;
      layer.showModal();
    }
    var accept = layer.querySelector('[data-leave-accept]');
    if (accept) accept.focus();
  }

  /* Cancel the prompt. When restoreFocus is true the user changed their mind and
     focus returns to the field they were editing; when false the editor is
     closing anyway, so there is nothing to return to. */
  function hideLeave(restoreFocus) {
    var layer = leaveLayer();
    if (!layer || !layer.open) return;
    layer.close();
    var target = leaveReturnFocus;
    leaveReturnFocus = null;
    if (restoreFocus && target && document.contains(target)
        && typeof target.focus === 'function') {
      target.classList.remove('focus-restore-quiet');
      target.focus({ preventScroll: true });
    }
  }

  function requestClose() {
    if (feedback && feedback.isDialogBusy(modal)) return;
    if (formDirty()) { showLeave(); return; }
    close();
  }

  /* The sidebar editors (spec 005): their required fields are Django-required, so
     the browser's own constraint validation is the rule -- the primary action is
     disabled until the form is valid. The entry forms gate their fields in
     entries.js, which reads the picker values (the pickers write hidden selects)
     rather than relying on constraint validation over disabled controls. */
  function isSidebarForm(form) {
    if (!form || form.dataset.entryForm || form.dataset.oldItemForm) return false;
    var body = form.closest('.editor__body');
    var kind = body && body.dataset.kind;
    return kind === 'songbook' || kind === 'song' || kind === 'tatib' || kind === 'verse';
  }

  function refreshSidebarSave(form) {
    var save = form && form.querySelector('.editor__save');
    if (!save) return;
    save.disabled = !form.checkValidity();
  }

  function wireSidebarRequired(scope) {
    var form = scope && scope.querySelector && scope.querySelector('form.editor__form');
    if (!form || !isSidebarForm(form)) return;
    refreshSidebarSave(form);
    form.addEventListener('input', function () { refreshSidebarSave(form); });
    form.addEventListener('change', function () { refreshSidebarSave(form); });
  }

  function loadEditorForm(options) {
    if (!canOpenEditor()) return false;

    var controller = typeof AbortController === 'function' ? new AbortController() : null;
    var request = { controller: controller, onLoad: options.onLoad, onFailure: options.onFailure };
    pendingFormLoad = request;
    modal.classList.add('is-loading');
    var cancel = renderLoading(options.title);
    modal.showModal();
    cancel.focus();

    var fetchOptions = {
      credentials: 'same-origin',
      headers: { 'X-Requested-With': 'fetch' }
    };
    /* A settled slot reopening for editing posts its values so the server can
       render the form bound to them (see entries.js openSlotForm); every other
       form load stays a plain GET. */
    if (options.method && options.method !== 'GET') {
      fetchOptions.method = options.method;
      if (options.body) fetchOptions.body = options.body;
      var token = csrfToken();
      if (token) fetchOptions.headers['X-CSRFToken'] = token;
    }
    if (controller) fetchOptions.signal = controller.signal;

    fetch(options.url, fetchOptions).then(function (response) {
      if (response.status === 403) throw new Error('forbidden');
      if (!response.ok) throw new Error('HTTP ' + response.status);
      return response.text().then(function (html) {
        if (!html.trim()) throw new Error('empty');
        return html;
      });
    }).then(function (html) {
      if (pendingFormLoad !== request || !modal.open) return;
      pendingFormLoad = null;
      modal.classList.remove('is-loading');
      try {
        request.onLoad(html);
        cleanSnapshot = formSnapshot(editableForm());
        historyInitial = pairsFromForm(editableForm());
        historyLoadUrl = options.url || null;
        wireSidebarRequired(content);
      } catch (error) {
        if (modal.open) modal.close();
        request.onFailure(error);
      }
    }).catch(function (error) {
      if (pendingFormLoad !== request) return;
      pendingFormLoad = null;
      modal.classList.remove('is-loading');
      if (modal.open) modal.close();
      request.onFailure(error);
    });
    return true;
  }

  /* Sidebar and entry editors share one dialog, so they also share one request
     identity. Publish this before entries.js is loaded. */
  window.gkpsEditorLoadForm = {
    canOpen: canOpenEditor,
    open: loadEditorForm
  };
  modal.addEventListener('cancel', invalidateFormLoad);
  modal.addEventListener('close', function () {
    invalidateFormLoad();
    /* A sidebar row's delete opener stays disabled while its confirmation is
       up; the dialog's close is the one signal every dismissal shares. The
       trigger is NOT nulled here: the focus-restore listener below (registered
       later, same event) still needs it, and owns nulling it after restoring. */
    if (trigger && trigger.isConnected) trigger.disabled = false;
  });
  /* A 400 re-renders the form; re-apply the sidebar required-field gate to the fresh one. */
  document.addEventListener('editor:rendered', function () { wireSidebarRequired(content); });
  /* Escape is handled on the keydown, not on the dialog's `cancel` event: a
     modal `cancel` can arrive non-cancelable (observed after the leave dialog
     has opened and closed), where preventDefault() no longer stops the browser
     from closing the editor modal while the leave dialog reopens underneath it.
     Intercepting the keydown keeps the modal open and lets us drive the leave
     dialog explicitly. Only the editor modal and its leave dialog own Escape
     here; if any other dialog (copy confirmation, media) is open, Escape is
     left to that dialog. */
  document.addEventListener('keydown', function (event) {
    if (event.key !== 'Escape' || event.repeat) return;
    var leaveEl = leaveLayer();
    var openDialogs = document.querySelectorAll('dialog[open]');
    for (var i = 0; i < openDialogs.length; i++) {
      var other = openDialogs[i];
      if (other !== modal && other !== leaveEl) return; /* another dialog owns Escape */
    }
    if (!modal.open && !(leaveEl && leaveEl.open)) return;
    event.preventDefault();
    event.stopPropagation();
    /* Escape closes an open picker menu, not the dialog. */
    if (content.querySelector('.editor__picker-menu:not([hidden])')) {
      if (window.gkpsEntry && window.gkpsEntry.closeMenus) window.gkpsEntry.closeMenus(content);
      return;
    }
    if (leaveEl && leaveEl.open) { hideLeave(true); return; } /* Escape cancels the prompt */
    if (formDirty()) { showLeave(); return; }
    close();
  });
  modal.addEventListener('click', function (event) {
    if (pendingFormLoad && (event.target === modal
        || event.target.closest('[data-editor-close]'))) invalidateFormLoad();
  }, true);

  function urlFor(kind, id, book) {
    var pattern = modal.dataset.editorNew;
    if (id) pattern = modal.dataset.editorEdit.replace('/0/', '/' + id + '/');
    var url = pattern.replace('KIND', kind);
    if (!id && book) url += '?book=' + encodeURIComponent(book);
    return url;
  }

  function csrfToken() {
    var match = document.cookie.match(/(?:^|;\s*)csrftoken=([^;]+)/);
    return match ? decodeURIComponent(match[1]) : '';
  }

  function announce(message) {
    if (status) status.textContent = message || '';
  }

  function close() {
    if (feedback && feedback.isDialogBusy(modal)) return;
    if (!modal.open) return;
    if (modal.querySelector('form[data-entry-form="media"]')) { modal.close(); return; }
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) { modal.close(); return; }
    modal.classList.add('closing');
    window.setTimeout(function () {
      modal.close();
      modal.classList.remove('closing');
    }, 150);
  }

  function open(kind, id, book) {
    announce('');
    var nouns = { songbook: 'songbook', song: 'song', tatib: 'Tata Ibadah' };
    return window.gkpsEditorLoadForm.open({
      url: urlFor(kind, id, book),
      title: (id ? 'Edit ' : 'New ') + (nouns[kind] || 'editor'),
      onLoad: function (html) {
        document.dispatchEvent(new CustomEvent('date-picker:cleanup'));
        content.innerHTML = html;
        document.dispatchEvent(new CustomEvent('date-picker:initialize'));
        var first = content.querySelector('input:not([type=hidden]), select, textarea');
        if (first) first.focus();
      },
      onFailure: function (error) {
        announce('');
        if (feedback) feedback.showFailure('Could not load editor',
          error.message === 'forbidden'
            ? 'Editing is restricted to signed-in staff.'
            : 'The editor could not be loaded. Try again.');
      }
    });
  }

  /* A 403 has two honest readings: the server's own "Editing is restricted."
     body means permission; anything else -- a refused CSRF check, say -- must
     not wear that message. The response body tells them apart. */
  function forbiddenFrom(text) {
    var error = new Error('forbidden');
    error.userMessage = /restricted/i.test(text)
      ? 'Editing is restricted to signed-in staff.'
      : 'The change was refused. Reload the page and try again.';
    return error;
  }

  /* Spec 324 FR-012: a save refused as a conflict (409) keeps the operator's
     typed text and re-opens the entry with the fresh content, so one more Save
     applies it. The fresh form carries the entry's new expected_version. */
  function captureTypedValues(form) {
    var values = {};
    Array.prototype.forEach.call(form.elements, function (el) {
      /* the dialog is busy during the save: its fields are disabled right now,
         but their values are exactly what the operator typed */
      if (!el.name) return;
      if (el.name === 'expected_version' || el.name === 'expected_parent_version'
          || el.name === 'csrfmiddlewaretoken') return;
      if (el.type === 'hidden' || el.type === 'file' || el.type === 'submit'
          || el.type === 'button') return;
      if (el.type === 'checkbox' || el.type === 'radio') {
        if (!values[el.name]) values[el.name] = [];
        if (el.checked) values[el.name].push(el.value);
        return;
      }
      values[el.name] = el.value;
    });
    return values;
  }

  function restoreTypedValues(scope, values) {
    Object.keys(values).forEach(function (name) {
      var wanted = values[name];
      var fields = scope.querySelectorAll('[name="' + name + '"]');
      Array.prototype.forEach.call(fields, function (el) {
        if (el.type === 'checkbox' || el.type === 'radio') {
          el.checked = wanted.indexOf(el.value) !== -1;
        } else if (el.type !== 'hidden') {
          el.value = wanted;
        }
        el.dispatchEvent(new Event('input', { bubbles: true }));
        el.dispatchEvent(new Event('change', { bubbles: true }));
      });
    });
  }

  function reopenAfterConflict(form, data, action) {
    var message = (data && data.message) || 'This record changed. Reopen it and try again.';
    var entryId = form.dataset && form.dataset.entryId ? String(form.dataset.entryId) : '';
    var pattern = modal.dataset && modal.dataset.entryEditUrl;
    if (!entryId || !pattern || form.dataset.entryMode === 'new') {
      var conflict = new Error('conflict');
      conflict.userMessage = message;
      throw conflict;
    }
    var url = pattern.replace('/0/', '/' + entryId + '/');
    var typed = captureTypedValues(form);
    return fetch(url, {credentials: 'same-origin', cache: 'no-store',
                       headers: {'X-Requested-With': 'fetch'}})
      .then(function (response) {
        if (!response.ok) throw new Error('request-failed');
        return response.text();
      })
      .then(function (html) {
        if (!html.trim()) throw new Error('unexpected');
        document.dispatchEvent(new CustomEvent('date-picker:cleanup'));
        content.innerHTML = html;
        announce('');
        document.dispatchEvent(new CustomEvent('date-picker:initialize'));
        document.dispatchEvent(new CustomEvent('editor:rendered'));
        restoreTypedValues(content, typed);
        if (action) action.failure(message);
      });
  }

  function submit(form) {
    if (feedback && feedback.isDialogBusy(modal)) return;
    var body = new FormData(form);
    announce('');
    var resource = /\/songbook\//.test(form.action) ? 'songbook'
      : /\/tatib\//.test(form.action) ? 'Tata Ibadah'
        : /\/song\//.test(form.action) ? 'song' : 'changes';
    var action = feedback && feedback.beginAction({
      pendingTitle: 'Saving ' + resource + '…',
      successTitle: resource.charAt(0).toUpperCase() + resource.slice(1) + ' saved',
      failureTitle: 'Could not save ' + resource,
      failureMessage: 'Your changes were not saved. Try again.'
    });
    var release = feedback ? feedback.setDialogBusy(modal) : null;
    var invalid = null;
    fetch(form.action, {
      method: 'POST', body: body, credentials: 'same-origin',
      headers: { 'X-Requested-With': 'fetch' }
    }).then(function (response) {
      if (response.status === 400) {
        return response.text().then(function (html) {
          if (!html.trim()) throw new Error('unexpected');
          document.dispatchEvent(new CustomEvent('date-picker:cleanup'));
          content.innerHTML = html;
          announce('');
          document.dispatchEvent(new CustomEvent('date-picker:initialize'));
          invalid = content.querySelector('.is-invalid input, .is-invalid select, .is-invalid textarea');
          /* the entry modals re-wire their own controls onto the fresh fragment */
          document.dispatchEvent(new CustomEvent('editor:rendered'));
          if (action) action.failure('Please check the highlighted fields.');
        });
      }
      if (response.status === 403) {
        return response.text().then(function (text) { throw forbiddenFrom(text); });
      }
      if (response.status === 409) {
        return response.json().then(function (data) {
          if (!data || data.error !== 'conflict') throw new Error('request-failed');
          return reopenAfterConflict(form, data, action);
        }, function () { throw new Error('request-failed'); });
      }
      if (!response.ok) {
        throw new Error('request-failed');
      }
      return response.json().then(function (data) {
        if (!data || typeof data !== 'object' || Array.isArray(data)) {
          throw new Error('unexpected');
        }
        if (release) { release(); release = null; }
        /* An edit keeps the trigger so the close handler restores focus quietly to the
           row link (no ring left on the pencil). A create drops it so the create
           flow's own focus-to-created-row is not overridden. `editor_save` marks a
           create with `created`, which is the authoritative signal. */
        if (data.created !== false) {
          trigger = null;
          if (data.kind === 'songbook' || data.kind === 'song' || data.kind === 'tatib') {
            createdRecord = {kind: data.kind, id: data.id};
          }
        }
        var slotEntry = form.dataset && form.dataset.slotEntry;
        if (slotEntry) data.slotEntry = slotEntry;
        /* Spec 310: report the successful save (slot validations are not
           saves and stay unreported). history.js decides recordability. */
        if (!slotEntry) {
          document.dispatchEvent(new CustomEvent('history:record', { detail: {
            source: 'form', initial: historyInitial, submitted: pairsFromForm(form),
            saveUrl: form.action, getUrl: historyLoadUrl, response: data,
            deleteUrl: historyDeleteUrl(data),
          } }));
        }
        close();
        document.dispatchEvent(new CustomEvent('editor:saved', { detail: data }));
        if (action) action.success();
      });
    }).catch(function (error) {
      announce('');
      if (action) action.failure(error.userMessage
        || (error.message === 'unexpected'
          ? 'The server returned an unexpected response.'
          : 'Your changes were not saved. Try again.'));
    }).finally(function () {
      if (release) release();
      if (invalid && invalid.isConnected) invalid.focus();
    });
  }

  /* ---------- delete a sidebar record (spec 190) ------------------------------ */
  var DELETE_NOUNS = { songbook: 'songbook', song: 'song',
                       tatib: 'Tata Ibadah', template: 'template' };
  function nounFor(kind) { return DELETE_NOUNS[kind] || 'record'; }
  function deleteUrl(dataset, kind, id) {
    return dataset.replace('KIND', kind).replace('/0/', '/' + id + '/');
  }
  function openDeleteConfirm(kind, id) {
    announce('');
    return window.gkpsEditorLoadForm.open({
      url: deleteUrl(modal.dataset.editorDeleteConfirm, kind, id),
      title: 'Delete ' + nounFor(kind),
      onLoad: function (html) {
        document.dispatchEvent(new CustomEvent('date-picker:cleanup'));
        content.innerHTML = html;
        document.dispatchEvent(new CustomEvent('date-picker:initialize'));
        var accept = content.querySelector('.editor__danger');
        if (accept) accept.focus();
      },
      onFailure: function (error) {
        announce('');
        if (feedback) feedback.showFailure('Could not open delete confirmation',
          error.message === 'forbidden'
            ? 'Editing is restricted to signed-in staff.'
            : 'The confirmation could not be loaded. Try again.');
      }
    });
  }
  /* The row lives in the song list (songs) or the section panel (everything
     else). It leaves the list, and its neighbour quietly takes the focus. */
  function applyDelete(kind, id, settled) {
    var scope = document.getElementById(kind === 'song' ? 'chList' : 'panelBody');
    if (!scope) { if (settled) settled(null); return; }
    var link = scope.querySelector(kind === 'song'
      ? '.songrow[data-i="' + id + '"]' : '.book[data-name="' + id + '"]');
    var row = link && link.closest('li');
    if (!row || !row.parentNode) { if (settled) settled(null); return; }
    var neighbourLink = null;
    var candidate = row.previousElementSibling;
    while (candidate && !neighbourLink) {
      neighbourLink = candidate.querySelector('a.book, a.songrow');
      candidate = neighbourLink ? null : candidate.previousElementSibling;
    }
    candidate = row.nextElementSibling;
    while (candidate && !neighbourLink) {
      neighbourLink = candidate.querySelector('a.book, a.songrow');
      candidate = neighbourLink ? null : candidate.nextElementSibling;
    }
    var section = row.closest('section.group');
    var finish = function () {
      if (row.parentNode) row.parentNode.removeChild(row);
      /* A bucket is a section, not just a heading. Retire it when its last row
         goes; under a filter, hide it while every surviving row is filtered out
         so clearing the filter can bring the group back (spec 252). */
      if (section && section.parentNode) {
        var remaining = section.querySelectorAll('.book');
        if (!remaining.length) {
          section.parentNode.removeChild(section);
        } else {
          var visible = Array.prototype.some.call(remaining, function (remainingLink) {
            return !remainingLink.closest('.is-hidden');
          });
          section.classList.toggle('is-hidden', !visible);
        }
      }
      if (settled) settled(neighbourLink);
    };
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) { finish(); return; }
    /* Spec 290: the row exits before it is removed. The confirmation dialog is
       still closing over the list, so let its own leave run first -- otherwise
       the row's exit would play out entirely behind the backdrop. */
    window.setTimeout(function () {
      if (!document.contains(row)) { finish(); return; }
      row.classList.add('row-exit');
      var done = false;
      var finalise = function () {
        if (done) return;
        done = true;
        row.removeEventListener('animationend', onEnd);
        finish();
      };
      var onEnd = function (event) {
        if (event.animationName === 'modal-out') finalise();
      };
      row.addEventListener('animationend', onEnd);
      window.setTimeout(finalise, 220);
    }, modal && modal.open ? 160 : 0);
  }
  /* Reading what you are deleting? The stage's section, tile and song say so. */
  function wasOnStage(kind, id) {
    var stage = window.gkpsStage ? window.gkpsStage() : null;
    if (!stage || !stage.section) return false;
    if (kind === 'song') return stage.section === 'kidung' && String(stage.song) === String(id);
    if (kind === 'songbook') return stage.section === 'kidung' && String(stage.tile) === String(id);
    return stage.section === 'tatib' && String(stage.tile) === String(id);
  }
  /* Where a deleted-on-stage reader lands: the list the record belonged to. */
  function parentListUrl(kind) {
    if (kind === 'song') {
      var tile = document.querySelector('#panelBody .book[aria-current="true"]');
      if (tile) return tile.getAttribute('href');
      return '/songs/';
    }
    if (kind === 'template') return '/tatib/?mode=template';
    if (kind === 'tatib') return '/tatib/';
    return '/songs/';
  }
  function submitDelete(form) {
    var kind = form.dataset.editorDeleteKind;
    var id = form.dataset.editorDeleteId;
    var noun = nounFor(kind);
    announce('');
    var body = new FormData(form);   /* before setDialogBusy: it disables the
                                        fields, and FormData skips disabled ones
                                        -- the CSRF input must be read first */
    var action = feedback && feedback.beginAction({
      pendingTitle: 'Deleting ' + noun + '…',
      successTitle: noun.charAt(0).toUpperCase() + noun.slice(1) + ' deleted',
      failureTitle: 'Could not delete the ' + noun,
      failureMessage: 'It was not deleted. Try again.'
    });
    var release = feedback ? feedback.setDialogBusy(modal) : null;
    fetch(form.action, {
      method: 'POST', body: body, credentials: 'same-origin',
      headers: { 'X-Requested-With': 'fetch' }
    }).then(function (response) {
      if (response.status === 403) {
        return response.text().then(function (text) { throw forbiddenFrom(text); });
      }
      if (!response.ok) throw new Error('request-failed');
      return response.json();
    }).then(function (data) {
      if (!data || !data.ok) throw new Error('unexpected');
      if (release) { release(); release = null; }
      trigger = null;
      var onStage = wasOnStage(kind, id);
      /* Off stage, the leaving row exits first (spec 290); focus and the empty
         paint settle only once the row is actually gone. */
      if (!onStage) {
        applyDelete(kind, id, function (neighbourLink) {
          if (neighbourLink && document.contains(neighbourLink)
              && !neighbourLink.closest('.is-hidden')) {
            focusTools.restoreQuietly(neighbourLink);
          }
          document.dispatchEvent(new CustomEvent('shell:sidebar-delete'));
        });
      }
      close();
      if (action) action.success();
      if (onStage && window.gkpsNavigate) {
        /* The stage was showing what was just deleted: swap to the parent list
           with the nothing-open state, and replace the history entry so Back
           never revisits the removal (spec 221). */
        var listUrl = parentListUrl(kind);
        listUrl += (listUrl.indexOf('?') === -1 ? '?' : '&') + 'stage=empty';
        window.gkpsNavigate(listUrl, { kind: 'refresh', replaceUrl: true, quiet: true });
      }
    }).catch(function (error) {
      announce('');
      if (action) action.failure(error.userMessage
        || (error.message === 'unexpected'
          ? 'The server returned an unexpected response.'
          : 'It was not deleted. Try again.'));
    }).finally(function () {
      if (release) release();
      // Spec 291 FR-003: a failed delete leaves the confirmation open but the
      // accept stays disabled until the dialog is closed/reopened.
      if (modal.open) {
        var accept = modal.querySelector('[data-confirm-delete],[data-enter-delete]');
        if (accept) accept.disabled = true;
      }
    });
  }

  /* One delegated listener each: the shells replace their rows on every swap. */
  document.addEventListener('click', function (event) {
    var closeButton = event.target.closest('[data-editor-close]');
    if (closeButton && modal.contains(closeButton)) { requestClose(); return; }
    var deleteOpener = event.target.closest('[data-editor-delete]');
    if (deleteOpener && !deleteOpener.disabled && window.gkpsEditorLoadForm.canOpen()) {
      event.preventDefault();
      trigger = deleteOpener;
      deleteOpener.disabled = true;
      openDeleteConfirm(deleteOpener.dataset.editorDelete, deleteOpener.dataset.editorId);
      return;
    }
    var opener = event.target.closest('[data-editor-open]');
    if (!opener || opener.disabled || !window.gkpsEditorLoadForm.canOpen()) return;
    event.preventDefault();
    trigger = opener;
    open(opener.dataset.editorOpen, opener.dataset.editorId, opener.dataset.editorBook);
  });

  content.addEventListener('submit', function (event) {
    var form = event.target;
    if (!form.classList.contains('editor__form')) return;
    event.preventDefault();
    if (feedback && feedback.isDialogBusy(modal)) return;
    if (form.dataset.editorDeleteForm) { submitDelete(form); return; }
    submit(form);
  });

  modal.addEventListener('click', function (event) {
    if (event.target !== modal) return;
    /* A dropdown open inside the modal takes the outside click: it closes, the
       dialog stays. The entries.js closeMenus resets the triggers' aria-expanded. */
    if (content.querySelector('.editor__picker-menu:not([hidden])')) {
      if (window.gkpsEntry && window.gkpsEntry.closeMenus) window.gkpsEntry.closeMenus(content);
      return;
    }
    requestClose();          /* the backdrop */
  });

  /* The leave dialog: Stay closes it, Leave discards and closes, the backdrop stays. */
  var leaveLayerEl = leaveLayer();
  if (leaveLayerEl) {
    leaveLayerEl.addEventListener('click', function (event) {
      if (event.target === leaveLayerEl) { hideLeave(true); return; } /* the backdrop */
      if (event.target.closest('[data-leave-stay]')) { hideLeave(true); return; }
      if (event.target.closest('[data-leave-accept]')) { hideLeave(); close(); return; }
    });
  }

  modal.addEventListener('close', function () {
    delete modal.dataset.focusRestorePending;
    document.dispatchEvent(new CustomEvent('date-picker:cleanup'));
    content.innerHTML = '';
    announce('');
    var born = createdRecord;
    createdRecord = null;
    if (born) {
      /* Specs 209/225/234 and R46: a created record's row takes the quiet focus
         the shell's refresh asked for. If the refresh has not painted the row
         yet, its own restore will focus it later; nothing to re-assert here. */
      var bornOpener = document.querySelector(
        '[data-editor-open="' + born.kind + '"][data-editor-id="' + born.id + '"]');
      var bornRow = bornOpener && bornOpener.closest('li');
      var bornLink = bornRow && bornRow.querySelector('a.book, a.songrow');
      if (bornLink && document.contains(bornLink)) {
        focusTools.restoreQuietly(bornLink);
      }
    }
    if (trigger && document.contains(trigger)) {
      var focusTarget = trigger;
      if (trigger.classList.contains('row-edit')
          || trigger.classList.contains('row-delete')) {
        var row = trigger.closest('li');
        focusTarget = row && row.querySelector('a.book, a.songrow') || trigger;
      }
      focusTools.restoreQuietly(focusTarget);
    }
    trigger = null;
  });

  /* ---------- the Tata Ibadah type chips (spec 167) ---------------------------
     Normal carries a date; Template carries none, so the field and its picker are
     removed rather than emptied -- the server refuses either disagreement anyway. */
  modal.addEventListener('click', function (event) {
    var chip = event.target.closest('[data-tatib-kind]');
    if (!chip) return;
    var group = chip.closest('[data-tatib-kinds]');
    Array.prototype.forEach.call(group.querySelectorAll('[data-tatib-kind]'), function (button) {
      button.setAttribute('aria-pressed', String(button === chip));
    });
    // the thumb slides on the wrapper's own state, not on a class per button
    group.dataset.selected = chip.dataset.tatibKind === '1' ? 'template' : 'normal';
    var form = group.closest('form');
    var field = form.querySelector('input[name="kind"]');
    if (field) field.value = chip.dataset.tatibKind;
    var template = chip.dataset.tatibKind === '1';
    var dateField = form.querySelector('.editor__date-field');
    if (dateField) dateField.hidden = template;
    var dateInput = form.querySelector('input[name="date"]');
    var dateLabel = form.querySelector('[data-date-picker-label]');
    if (template) {
      /* The picker pre-fills the nearest Sunday on load; a template carries no date at
         all, so the field is emptied rather than left holding one the server refuses.
         What it held is kept, so a switch back does not silently move the date. */
      if (dateInput) {
        group.dataset.savedDate = dateInput.value;
        dateInput.value = '';
      }
      if (dateLabel) dateLabel.textContent = 'Choose a date';
    } else if (dateInput && !dateInput.value) {
      group.dataset.savedDate = group.dataset.savedDate
        || dateInput.dataset.initialValue || '';
      if (!group.dataset.savedDate) {
        var today = new Date();
        var sunday = new Date(today.getTime());
        sunday.setDate(today.getDate() + ((7 - today.getDay()) % 7));
        group.dataset.savedDate = sunday.toISOString().slice(0, 10);
      }
      dateInput.value = group.dataset.savedDate;
      /* the trigger names the date, never the rule that chose it */
      if (dateLabel) {
        dateLabel.textContent = new Intl.DateTimeFormat('id-ID', {
          day: 'numeric', month: 'long', year: 'numeric'
        }).format(new Date(dateInput.value + 'T00:00:00'));
      }
    }
    /* the switch is a decision made before typing, so the caret goes to the name --
       with whatever was already typed kept, and the caret after it. */
    var nameInput = form.querySelector('input[name="name"]');
    if (nameInput) {
      nameInput.focus();
      var end = (nameInput.value || '').length;
      if (nameInput.setSelectionRange) nameInput.setSelectionRange(end, end);
    }
  });

  /* ---------- Copy as template (spec 167, spec 215) -------------------------- */

  /* The confirmation is a dialog of its own, shown above the edit dialog: its ::backdrop
     covers the window and the edit dialog stays open, dimmed, behind it. Everything below
     is delegated, because the layer is re-rendered with the rest of the fragment. */
  function copyLayer() { return modal.querySelector('[data-copy-confirm]'); }

  function copyField(node) {
    return node && node.closest ? node.closest('[data-copy-name]') : null;
  }

  function copyNameField(layer) {
    return layer ? layer.querySelector('[data-copy-name]') : null;
  }

  function copyNameDirty(layer) {
    var field = copyNameField(layer);
    return !!field && field.value !== field.defaultValue;
  }

  function copyLeaveLayer() { return modal.querySelector('[data-copy-leave]'); }

  function showCopyLeaveGuard() {
    var layer = copyLayer();
    var guard = copyLeaveLayer();
    if (!layer || !guard) return;
    if (!guard.open) guard.showModal();
    var stay = guard.querySelector('[data-copy-leave-stay]');
    if (stay) stay.focus();
  }

  /* Closing the copy dialog with a typed name asks the same Leave/Stay guard as a
     dirty form: Leave discards the copy and returns to the edit dialog, Stay
     returns to it. Escape/scrim on the guard stays. */
  function closeCopyOrGuard() {
    var layer = copyLayer();
    if (!layer) return;
    if (copyNameDirty(layer)) { showCopyLeaveGuard(); return; }
    layer.close();
  }

  /* Clicking the name selects all of it, so the first click is immediately replaceable.
     The mouseup that follows would collapse the selection again, hence the guard; a later
     click inside the field places a caret as usual (FR-004). */
  var copySelectOnFocus = false;

  modal.addEventListener('focusin', function (event) {
    var field = copyField(event.target);
    if (field && copySelectOnFocus) field.select();
  });
  modal.addEventListener('mouseup', function (event) {
    if (!copyField(event.target) || !copySelectOnFocus) return;
    event.preventDefault();
    copySelectOnFocus = false;
  });
  modal.addEventListener('focusout', function (event) {
    if (copyField(event.target)) copySelectOnFocus = false;
  });
  /* A blank name cannot be accepted (FR-006); the endpoint refuses it too.
     Once an accept has failed, the name gate does not unlock it for that
     opening -- the dialog closes first (FR-003). */
  modal.addEventListener('input', function (event) {
    if (!copyField(event.target)) return;
    var layer = copyLayer();
    if (layer && layer.dataset.acceptLocked === '1') return;
    var accept = modal.querySelector('[data-copy-accept]');
    if (accept) accept.disabled = event.target.value.trim() === '';
  });

  /* The copy dialog is fetched with the editor form, after this script has run, so its
     listeners are attached when it appears (and by an observer for later loads). */
  function attachCopyDialog() {
    var layer = copyLayer();
    if (!layer || layer.getAttribute('data-copy-guard') === '1') return;
    layer.setAttribute('data-copy-guard', '1');
    layer.addEventListener('cancel', function (event) {
      event.preventDefault();
      closeCopyOrGuard();
    });
    /* The header button stays disabled while the confirmation is up -- under its
       Leave guard too -- and the dialog's own close is the one signal that every
       dismissal (Cancel, Escape, scrim, Leave) finishes. */
    layer.addEventListener('close', function () {
      delete layer.dataset.acceptLocked;
      var opener = modal.querySelector('[data-copy-open]');
      if (opener) opener.disabled = false;
    });
  }
  attachCopyDialog();
  var editorContent = document.getElementById('editorContent');
  if (editorContent && window.MutationObserver) {
    new MutationObserver(attachCopyDialog).observe(editorContent, { childList: true, subtree: true });
  }

  /* The app intercepts Escape at the keydown like the leave guards do: the dialog's
     own cancel can arrive non-cancelable after a click, and the browser's default
     would close the copy dialog (or the editor modal) behind an orphaned guard.
     First Escape raises the guard, second Escape dismisses it, the copy dialog and
     the modal stay. */
  modal.addEventListener('keydown', function (event) {
    if (event.key !== 'Escape') return;
    var layer = copyLayer();
    if (!layer || !layer.open) return;
    /* The copy dialog owns Escape while it is open: stop it here so the
       document-level dirty-form handler (entries.js) does not also close the
       edit modal behind a cleanly-closed copy dialog. */
    event.stopPropagation();
    var guard = copyLeaveLayer();
    if (guard && guard.open) {
      event.preventDefault();
      guard.close();
      return;
    }
    event.preventDefault();
    if (copyNameDirty(layer)) {
      showCopyLeaveGuard();
      return;
    }
    layer.close();
  });

  modal.addEventListener('click', function (event) {
    /* The copy leave dialog is also fetched with the form; the modal's click
       delegation is what works for it, since it did not exist at page load. */
    var copyLeave = copyLeaveLayer();
    if (copyLeave && copyLeave.open) {
      if (event.target === copyLeave || event.target.closest('[data-copy-leave-stay]')) {
        copyLeave.close();
        return;
      }
      if (event.target.closest('[data-copy-leave-accept]')) {
        var layer = copyLayer();
        if (layer) layer.close();
        copyLeave.close();
        return;
      }
      return;
    }
    var openCopy = event.target.closest('[data-copy-open]');
    if (openCopy) {
      var layer = copyLayer();
      if (!layer) return;
      delete layer.dataset.acceptLocked;
      openCopy.disabled = true;
      if (!layer.open) layer.showModal();
      copySelectOnFocus = true;
      var field = layer.querySelector('[data-copy-name]');
      var accept = layer.querySelector('[data-copy-accept]');
      if (accept) accept.disabled = !field || field.value.trim() === '';
      /* the field is an option, not the point: the caret does not go into it on open */
      if (accept && !accept.disabled) accept.focus();
      return;
    }
    var cancelCopy = event.target.closest('[data-copy-cancel]');
    if (cancelCopy) {
      closeCopyOrGuard();
      return;
    }
    /* a click on the scrim dismisses it, as Cancel does (FR-011) -- or asks the
       copy leave guard when the name has been typed */
    var current = copyLayer();
    if (current && event.target === current) { closeCopyOrGuard(); return; }
    var acceptCopy = event.target.closest('[data-copy-accept]');
    if (!acceptCopy) return;
    var triggerOpen = modal.querySelector('[data-copy-open]');
    if (!triggerOpen) return;
    var nameField = current && current.querySelector('[data-copy-name]');
    var name = nameField ? nameField.value.trim() : '';
    if (!name) return;
    acceptCopy.disabled = true;
    fetch(triggerOpen.dataset.copyUrl, {
      method: 'POST', credentials: 'same-origin',
      headers: { 'X-Requested-With': 'fetch', 'X-CSRFToken': csrfToken(),
                 'Content-Type': 'application/json' },
      body: JSON.stringify({ name: name })
    }).then(function (response) {
      return response.json().then(function (data) { return { ok: response.ok, data: data }; });
    }).then(function (result) {
      if (!result.ok) {
        if (current) current.dataset.acceptLocked = '1';
        announce((result.data && result.data.error) || 'The copy failed.');
        return;
      }
      window.location.href = result.data.url;
    }).catch(function () {
      if (current) current.dataset.acceptLocked = '1';
      announce('The copy failed.');
    });
  });
})();
