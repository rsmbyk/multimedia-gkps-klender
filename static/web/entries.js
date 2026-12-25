/* Service entry modals (spec 006, slice 2).
 *
 * The same dialog the sidebar editors use: a fragment is fetched, the form posts
 * back with fetch (editors.js owns the submit), a 400 answer is the server's
 * re-rendered form with its errors, and a save dispatches `editor:saved`, which
 * the shell turns into an in-place refresh of the whole page -- stage included,
 * since the entries live there.
 *
 * This file owns the entry-specific behaviour: which fragment to open, the delete
 * confirmation, the three dropdowns (book, song, and the verse checklist), the
 * scripture cascade, and the text form's Save guard.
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
  var keyboardOpened = false;
  var focusTools = window.gkpsFocus || {
    restoreQuietly: function (target) {
      if (!target) return;
      target.setAttribute('tabindex', '-1');
      target.classList.add('focus-restore-quiet');
      target.focus({ preventScroll: true });
    }
  };

  function focusTargetFor(opener) {
    if (!opener) return null;
    var entryId = opener.dataset.entryEdit || opener.dataset.entryDelete;
    var oldItemId = opener.dataset.oldItemEdit || opener.dataset.oldItemDelete;
    if (entryId) return document.querySelector('[data-entry-pk="' + entryId + '"]');
    if (oldItemId) return document.querySelector('[data-old-item-pk="' + oldItemId + '"]');
    if (opener.hasAttribute('data-entry-open')) {
      var addRow = opener.closest('[data-entry-after]');
      return (addRow && addRow.previousElementSibling) || document.getElementById('read');
    }
    return null;
  }

  function targetAfterDelete(id, oldItem) {
    var selector = oldItem ? '[data-old-item-pk="' : '[data-entry-pk="';
    var deleted = document.querySelector(selector + id + '"]');
    var items = Array.prototype.slice.call(document.querySelectorAll(
      '#readBody [data-entry-pk], #readBody [data-old-item-pk]'));
    var index = items.indexOf(deleted);
    var target = index < 0 ? null : items[index + 1] || items[index - 1];
    if (!target) return { kind: 'read', id: null };
    if (target.hasAttribute('data-entry-pk')) {
      return { kind: 'entry', id: target.dataset.entryPk };
    }
    return { kind: 'old-item', id: target.dataset.oldItemPk };
  }

  // The empty service is one row of square, icon-only buttons: the glyph is the
  // whole target, so the label rides in a screen-reader span (the accessible
  // name) and in the tooltip. Same markup as tatib.html.
  var EMPTY_ADD_ICONS = {
    scripture: '<path d="M12 9.6c-1.6-1.3-3.8-1.9-6.9-1.7v10.4c3.1-.2 5.3.4 6.9 1.7 1.6-1.3 3.8-1.9 6.9-1.7V7.9c-3.1-.2-5.3.4-6.9 1.7z"/><path d="M12 9.6v10.4"/><path d="M12 2.6v4.6M10.1 4.5h3.8"/>',
    song: '<path d="M9 17.4V5.6l10.2-2v11.6"/><circle cx="6.7" cy="17.4" r="2.4"/><circle cx="16.9" cy="15.2" r="2.4"/>',
    text: '<path d="M4.5 6.5h15M4.5 12h15M4.5 17.5h9"/>',
    media: '<rect x="3.2" y="5.2" width="17.6" height="13.6" rx="2.4"/><path d="M10.4 9.2v5.6l4.6-2.8z"/>',
    note: '<path d="M5 3.5h10.5L19 7v13.5H5z"/><path d="M15.3 3.5V7H19"/><path d="M8.2 11h7.6M8.2 14.8h5.2"/>',
    fill_in: '<rect x="3.4" y="3.4" width="17.2" height="17.2" rx="3" stroke-dasharray="3 2.4"/><path d="M12 8.2v7.6M8.2 12h7.6"/>',
    choice: '<rect x="3.4" y="3.4" width="17.2" height="17.2" rx="3" stroke-dasharray="3 2.4"/><circle cx="12" cy="12" r="3.4"/>'
  };
  var EMPTY_ADD_LABELS = {
    scripture: 'Add Passage', song: 'Add Song', text: 'Add Text',
    media: 'Add Media', note: 'Add Note', fill_in: 'Add Fill-in',
    choice: 'Add Choice'
  };

  function emptyAddButton(kind, serviceId) {
    var label = EMPTY_ADD_LABELS[kind];
    var button = document.createElement('button');
    button.type = 'button';
    button.className = 'entry__empty-btn'
      + (kind === 'fill_in' || kind === 'choice' ? ' entry__empty-btn--slot' : '');
    button.dataset.entryOpen = kind;
    if (serviceId) button.dataset.entryTatib = serviceId;
    button.title = label;
    button.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor"'
      + ' stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"'
      + ' aria-hidden="true">' + EMPTY_ADD_ICONS[kind] + '</svg>'
      + '<span class="sr">' + label + '</span>';
    return button;
  }

  function removeDeletedLocally(id, oldItem) {
    var selector = oldItem ? '[data-old-item-pk="' : '[data-entry-pk="';
    var deleted = document.querySelector(selector + id + '"]');
    if (!deleted) return;
    var anchor = deleted.dataset.anchor || (oldItem ? '' : 'e' + id);
    var afterMarker = oldItem ? 'l' + id : 'e' + id;
    var addRow = document.querySelector('.entry__add[data-entry-after="' + afterMarker + '"]');
    if (addRow) addRow.remove();
    var counted = !deleted.classList.contains('tatib__eos')
      || deleted.hasAttribute('data-entry-pk');
    deleted.remove();

    var tocRow = null;
    Array.prototype.some.call(document.querySelectorAll('#chList > li'), function (item) {
      if (item.dataset.i === anchor) { tocRow = item; return true; }
      var link = item.querySelector('a[data-i]');
      if (link && link.dataset.i === anchor) { tocRow = item; return true; }
      return false;
    });
    var deletedNumber = 0;
    if (tocRow) {
      var tocLink = tocRow.querySelector('.songrow');
      deletedNumber = Number(tocRow.dataset.num || tocLink && tocLink.dataset.num || 0);
      tocRow.remove();
    }
    if (counted && deletedNumber) {
      Array.prototype.forEach.call(document.querySelectorAll('#chList > li'), function (item) {
        var number = Number(item.dataset.num || 0);
        if (!number || number <= deletedNumber) return;
        item.dataset.num = String(number - 1);
        var link = item.querySelector('.songrow');
        if (link) {
          link.dataset.num = String(number - 1);
          var count = link.querySelector('.songrow__c');
          if (count) count.textContent = String(number - 1);
        }
      });
    }

    var readBody = document.getElementById('readBody');
    if (readBody && !readBody.querySelector('[data-entry-pk], [data-old-item-pk]')) {
      var start = readBody.querySelector('[data-entry-start]');
      var service = (document.querySelector('[data-project-service]') || {}).dataset;
      var serviceId = service && service.projectService;
      if (start) {
        var empty = document.createElement('div');
        empty.className = 'entry__empty';
        var title = document.createElement('p');
        title.className = 'entry__empty-title';
        title.textContent = 'This Tata Ibadah is empty.';
        var hint = document.createElement('p');
        hint.className = 'entry__empty-hint';
        hint.textContent = 'Add the first item to start preparing the service.';
        var actions = document.createElement('div');
        actions.className = 'entry__empty-actions';
        /* Same tile set the server paints (tatib.html): the five entry kinds,
           plus the two slot kinds on a template (read_page_kind). */
        var tileKinds = ['text', 'song', 'scripture', 'media', 'note'];
        var readEl = document.getElementById('read');
        if (readEl && readEl.dataset.pageKind === 'template') {
          tileKinds.push('fill_in', 'choice');
        }
        tileKinds.forEach(function (kind) {
          actions.appendChild(emptyAddButton(kind, serviceId));
        });
        empty.appendChild(title);
        empty.appendChild(hint);
        empty.appendChild(actions);
        start.replaceWith(empty);
      }
    }
    if (tocRow && !document.querySelector('#chList > li')) {
      var emptyStatus = document.getElementById('chEmpty');
      if (emptyStatus && window.shellListEmpty) window.shellListEmpty(emptyStatus, false, 0);
    }
    document.dispatchEvent(new CustomEvent('shell:local-entry-delete'));
  }

  function focusAfterDelete(target, keyboardFocus) {
    var element = null;
    if (target && target.kind === 'entry') {
      element = document.querySelector('[data-entry-pk="' + target.id + '"]');
    } else if (target && target.kind === 'old-item') {
      element = document.querySelector('[data-old-item-pk="' + target.id + '"]');
    }
    element = element || document.getElementById('read');
    if (!element) return;
    if (element.tabIndex < 0 && !element.hasAttribute('tabindex')) element.tabIndex = -1;
    if (keyboardFocus && element !== document.getElementById('read')) {
      var control = element.querySelector('.entry__ctrl:not([disabled])') || element;
      control.classList.remove('focus-restore-quiet');
      control.focus({ preventScroll: true });
    } else focusTools.restoreQuietly(element);
  }

  function announce(message) { if (status) status.textContent = message || ''; }

  /* The delete is a POST without a form, so it carries the token the way Django
     asks for it: in the header, read from the cookie. */
  function csrf() {
    var match = document.cookie.match(/(^|;\s*)csrftoken=([^;]+)/);
    return match ? decodeURIComponent(match[2]) : '';
  }
  function close() {
    if (feedback && feedback.isDialogBusy(modal)) return;
    if (modal.open) modal.close();
  }

  /* The entry that owns the opening control keeps its hover look while the modal is
     open (spec 065): the backdrop takes the hover and the dialog the focus. Marked
     only once the modal shows, so a failed load leaves nothing held. */
  var origin = null;
  function markOrigin() {
    releaseOrigin();
    origin = trigger && trigger.closest('.tatib__item, .tatib__eos');
    if (origin) origin.classList.add('is-modal-origin');
  }
  function releaseOrigin() {
    if (origin) origin.classList.remove('is-modal-origin');
    origin = null;
  }

  modal.addEventListener('close', function () {
    releaseOrigin();
    /* A saved create has no opener left to restore: the refresh replaced the tile
       or seam and focused the new row, and the browser's native dialog-close
       focus restoration can land back on body (or a removed control) after that.
       Re-assert the created row when the refresh has already painted it; if it
       has not, the shell's own restore will focus it when the swap lands. */
    if (savedCreate) {
      var born = savedCreate;
      savedCreate = null;
      var row = born.kind === 'old-item'
        ? document.querySelector('[data-old-item-pk="' + born.id + '"]')
        : document.querySelector('[data-entry-pk="' + born.id + '"]');
      if (row && document.contains(row)) {
        if (born.keyboard) {
          var ctrl = row.querySelector('.entry__ctrl:not([disabled])') || row;
          ctrl.classList.remove('focus-restore-quiet');
          ctrl.focus({preventScroll: true});
        } else {
          focusTools.restoreQuietly(row);
        }
      }
      keyboardOpened = false;
      trigger = null;
      return;
    }
    var target = keyboardOpened ? trigger : focusTargetFor(trigger);
    if (target && document.contains(target)) {
      if (keyboardOpened) {
        target.classList.remove('focus-restore-quiet');
        target.focus({ preventScroll: true });
      } else {
        focusTools.restoreQuietly(target);
      }
    }
    keyboardOpened = false;
    trigger = null;
  });

  var savedCreate = null;
  /* Capture before the shell handles the save: close fires asynchronously, and
     the refresh replaces the opener. Carry only entry keyboard intent (spec 058). */
  document.addEventListener('editor:saved', function (event) {
    var detail = event && event.detail;
    if (keyboardOpened && trigger && detail
        && (detail.kind === 'entry' || detail.kind === 'old-item')) {
      detail.entryKeyboardFocus = true;
    }
    /* entry_save/old_item_save omit `created`; the opener's own attribute says
       whether this form was an add or an edit. A create's opener is consumed by
       the refresh, so record the born row for the close listener; an edit keeps
       its opener and restores it through focusTargetFor(). */
    var created = !!detail && (detail.created === true
      || !!(trigger && (trigger.hasAttribute('data-entry-open')
                        || trigger.hasAttribute('data-add-option'))));
    if (created) {
      savedCreate = {
        kind: detail.kind,
        id: detail.focusId || detail.id,
        keyboard: keyboardOpened
      };
      trigger = null;
      keyboardOpened = false;
    }
  }, true);

  function focusFirst(scope) {
    /* A new passage opens on its Book field: the first control is the hidden book
       select, which cannot take focus, so the search field is the real first stop
       (spec 272). Edit keeps the stored book and does not move focus. */
    var scripture = scope.querySelector('form[data-entry-form="scripture"]');
    if (scripture && scripture.dataset.entryMode !== 'edit') {
      var bookSearch = scripture.querySelector('#entry-book-search');
      if (bookSearch) { bookSearch.focus(); return; }
    }
    var first = scope.querySelector(
      '.editor__picker-trigger:not([disabled]), input[type="text"]:not([disabled]), ' +
      'textarea:not([disabled]), select:not([disabled])');
    if (first) first.focus();
  }

  var slotTarget = null;          /* the generate row whose kind form is open (spec 167) */
  var slotValidateUrl = '';
  var slotInitial = false;        /* the form reopened with a settled slot's values */

  function load(url, title, request) {
    announce('');
    return window.gkpsEditorLoadForm.open({
      url: url,
      title: title,
      method: request && request.method,
      body: request && request.body,
      onLoad: function (html) {
        content.innerHTML = html;
        markOrigin();
        if (slotTarget) {
          /* A slot is validated, never saved: the form posts to the validate endpoint
             with the slot's id, and generate.js paints the row from the answer. The
             mark lands before wiring so the pickers read the form as a slot form —
             and a settled one as an edit, its book filter shut and its pickers
             resting on the values they hold (an ordinary edit's behaviour). */
          var form = content.querySelector('form');
          if (form) {
            form.action = slotValidateUrl + '?entry=' + encodeURIComponent(slotTarget);
            form.dataset.slotEntry = slotTarget;
            if (slotInitial) form.dataset.entryMode = 'edit';
          }
        }
        wire(content, { openBookFilter: true });
        focusFirst(content);
      },
      onFailure: function () {
        announce('');
        if (feedback) feedback.showFailure('Could not load editor',
          'The editor could not be loaded. Try again.');
      }
    });
  }

  window.gkpsEntry = {
    /* `initialData` is a settled slot's validated form data (generate.js holds it,
       as lists per field). Reopening with it posts it as `initial__<field>` pairs
       and the server renders the kind's form bound to those values; without it —
       the first Set — the form opens blank as a New form always has. */
    openSlotForm: function (kind, tatib, entryPk, validateUrl, initialData) {
      slotTarget = entryPk;
      slotValidateUrl = validateUrl;
      var url = newUrl(kind, tatib, '', '', entryPk);
      var data = initialData && Object.keys(initialData).length ? initialData : null;
      var title = data ? 'Edit fill-in'
        : (kind === 'choice' ? 'Add choice' : 'Add fill-in');
      slotInitial = !!data;
      if (!data) return load(url, title);
      var body = new URLSearchParams();
      body.append('csrfmiddlewaretoken', csrf());
      Object.keys(data).forEach(function (key) {
        if (key === 'csrfmiddlewaretoken' || key === 'expected_parent_version') return;
        var values = Array.isArray(data[key]) ? data[key] : [data[key]];
        values.forEach(function (value) { body.append('initial__' + key, value); });
      });
      return load(url, title, { method: 'POST', body: body });
    },
    closeMenus: closeMenus
  };

  modal.addEventListener('close', function () { slotTarget = null; slotInitial = false; });

  function newUrl(kind, tatib, after, parent, slot) {
    var url = (modal.dataset.entryNewUrl || '/editor/entry/new/')
      + '?kind=' + encodeURIComponent(kind) + '&tatib=' + encodeURIComponent(tatib);
    if (after) url += '&after=' + encodeURIComponent(after);
    if (parent) url += '&parent=' + encodeURIComponent(parent);
    if (slot) url += '&slot=' + encodeURIComponent(slot);
    return url;
  }

  function editUrl(id) {
    return (modal.dataset.entryEditUrl || '/editor/entry/0/edit/').replace('/0/', '/' + id + '/');
  }

  function oldItemEditUrl(id) {
    return (modal.dataset.oldItemEditUrl || '/editor/item/0/edit/').replace('/0/', '/' + id + '/');
  }


  /* ---------- the dropdowns -------------------------------------------------
     A picker is a trigger plus a menu. The book pick and the song pick filter
     their own options from inside; the verse pick is a checklist whose trigger
     reads what is still included. */

  /* Tab after typing commits the highlighted (or first visible) option, then leaves
     the field. Read the focus order after choosing: the menu closes and the next
     control (for example Chapter) may only become enabled on that choice. */
  function tabToNextField(event, input, commit) {
    if (commit) commit();
    var root = document.querySelector('dialog[open]') || document;
    var focusable = [].slice.call(root.querySelectorAll(
      'a[href], button:not([disabled]), input:not([disabled]):not([type="hidden"]),' +
      ' select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])'
    )).filter(function (el) {
      return !el.closest('[inert], .editor__picker-menu') &&
        (el.offsetWidth || el.offsetHeight || el.getClientRects().length);
    });
    var at = focusable.indexOf(input);
    var next;
    if (at >= 0) {
      next = focusable[at + (event.shiftKey ? -1 : 1)];
    } else {
      var following = focusable.length;
      for (var i = 0; i < focusable.length; i += 1) {
        if (input.compareDocumentPosition(focusable[i]) & 4) { following = i; break; }
      }
      next = event.shiftKey ? focusable[following - 1] : focusable[following];
    }
    event.preventDefault();
    if (next && next.focus) {
      /* The optional-verse wrapper is tabbable only to expose its hover note.
         Once its trigger is enabled, one Tab should land on the control itself. */
      if (next.classList && next.classList.contains('editor__end-wrap')) {
        var inner = next.querySelector('[data-picker-trigger], input, button');
        if (inner && !inner.disabled) next = inner;
      }
      next.focus();
    }
  }

  /* Keep the keyboard's active option inside the menu's own scroll box, without
     scrolling the dialog underneath it. */
  function scrollOptionIntoView(option, viewport) {
    var row = option.getBoundingClientRect();
    var view = viewport.getBoundingClientRect();
    if (row.top < view.top) viewport.scrollTop -= view.top - row.top;
    else if (row.bottom > view.bottom) viewport.scrollTop += row.bottom - view.bottom;
  }

  function visibleOptions(list) {
    return [].slice.call(list.querySelectorAll('[data-picker-option]')).filter(function (option) {
      return !option.hidden && !option.disabled;
    });
  }
  function activeOptionIndex(list) {
    var index = Number(list.dataset.activeIndex);
    return isNaN(index) || index < 0 ? 0 : index;
  }
  function setActiveOption(list, index) {
    var visible = visibleOptions(list);
    [].slice.call(list.querySelectorAll('[data-picker-option]')).forEach(function (option) {
      option.classList.remove('is-active');
    });
    if (!visible.length) { list.dataset.activeIndex = '-1'; return; }
    index = Math.max(0, Math.min(visible.length - 1, index));
    list.dataset.activeIndex = String(index);
    visible[index].classList.add('is-active');
    scrollOptionIntoView(visible[index], list);
  }

  function pickerOf(scope, name) {
    return scope.querySelector('[data-entry-picker="' + name + '"]');
  }

  function triggers(scope) {
    return [].slice.call(scope.querySelectorAll('[data-picker-trigger]'));
  }

  /* A picker menu is a popover: it renders in the top layer, above the modal dialog,
     and its fixed positioning resolves against the viewport instead of the dialog's
     box. That last part matters — nested inside the dialog, Firefox positions the
     fixed menu from the dialog's origin, so it lands offset from its trigger and
     behind the dialog and reads as "the dropdown never opened". The popover also
     sidesteps the dialog's clipping without abandoning the viewport placement. */
  /* Phone picker sheets (spec 296, US9): the field stays in the form and
     the sheet hangs below it to the viewport bottom (owner review: the
     field used to travel into the sheet, leaving an empty slot in the
     modal behind it whenever the sheet was short). */
  var mqNarrowPicker = window.matchMedia('(max-width: 720px)');

  function openMenu(menu) {
    if (!menu) return;
    menu.setAttribute('popover', 'manual');
    menu.hidden = false;
    if (menu.showPopover && !menu.matches(':popover-open')) {
      try { menu.showPopover(); } catch (err) { /* older browser: hidden is enough */ }
    }
    if (mqNarrowPicker.matches) {
      /* Give the sheet room below the field: when the space under the
         trigger is tight (keyboard up, field low in the modal), scroll
         the trigger to the top of the dialog's content first. */
      var picker = menu.closest('.editor__picker');
      var trigger = picker && picker.querySelector('[data-picker-trigger], [data-menu-anchor]');
      if (trigger) {
        var rect = trigger.getBoundingClientRect();
        if (window.innerHeight - rect.bottom < 220) {
          trigger.scrollIntoView({block: 'start'});
        }
      }
    }
    placeMenu(menu);
  }
  function closeMenu(menu, immediate) {
    if (!menu) return;
    if (menu.dataset.closing && !immediate) return;
    menu.classList.remove('closing');
    menu.dataset.closing = '';
    var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (immediate || !menu.hidePopover || !menu.matches(':popover-open') || reduce) {
      if (menu.hidePopover && menu.matches(':popover-open')) {
        try { menu.hidePopover(); } catch (err) { /* ignore */ }
      }
      menu.hidden = true;
      return;
    }
    menu.dataset.closing = 'true';
    menu.classList.add('closing');
    window.setTimeout(function () {
      menu.classList.remove('closing');
      menu.dataset.closing = '';
      if (menu.hidePopover && menu.matches(':popover-open')) {
        try { menu.hidePopover(); } catch (err) { /* ignore */ }
      }
      menu.hidden = true;
    }, 190);
  }
  function closeMenus(scope, immediate) {
    [].slice.call(scope.querySelectorAll('.editor__picker-menu')).forEach(function (menu) {
      closeMenu(menu, immediate);
    });
    var triggers = [].slice.call(scope.querySelectorAll('[data-picker-trigger], [data-menu-anchor]'));
    var finish = function () {
      triggers.forEach(function (trigger) {
        /* The delayed reset must not clear a picker that reopened in the
           meantime (Tab-through lands on the next trigger within 190 ms):
           only collapse triggers whose own menu is now closed. */
        var picker = trigger.closest('.editor__picker');
        var own = picker && picker.querySelector('.editor__picker-menu');
        if (own && !own.hidden) return;
        trigger.setAttribute('aria-expanded', 'false');
      });
    };
    if (immediate || window.matchMedia('(prefers-reduced-motion: reduce)').matches) finish();
    else window.setTimeout(finish, 190);
  }

  /* Keep a menu against the viewport, not the dialog (spec 040). The dialog's content
     scrolls, so an absolutely-positioned menu is CLIPPED at its box; instead the menu
     is fixed, anchored to its trigger's rectangle, capped to the room the window has
     on the chosen side, flipping up when below is tight. The options scroll inside.
     Re-checked whenever the menu's own content arrives and on scroll/resize. */
  function placeMenu(menu) {
    if (!menu || menu.hidden) return;
    var picker = menu.closest('.editor__picker');
    var trigger = picker && picker.querySelector('[data-picker-trigger], [data-menu-anchor]');
    if (!trigger) return;
    var box = trigger.getBoundingClientRect();
    var gap = 6;
    var edge = 8;
    var below = window.innerHeight - box.bottom - gap - edge;
    var above = box.top - gap - edge;
    var flip = below < 150 && above > below;
    menu.style.left = box.left + 'px';
    menu.style.width = box.width + 'px';
    menu.style.maxHeight = Math.max(84, flip ? above : below) + 'px';
    if (flip) {
      menu.setAttribute('data-flip', 'up');
      menu.style.top = 'auto';
      menu.style.bottom = (window.innerHeight - box.top + gap) + 'px';
    } else {
      menu.removeAttribute('data-flip');
      menu.style.top = (box.bottom + gap) + 'px';
      menu.style.bottom = 'auto';
    }
    /* The exit scales from the trigger, not the menu's own centre. */
    var menuBox = menu.getBoundingClientRect();
    menu.style.setProperty('--picker-origin-x', (box.left + box.width / 2 - menuBox.left) + 'px');
    menu.style.setProperty('--picker-origin-y', (box.top + box.height / 2 - menuBox.top) + 'px');
  }

  function placeOpenMenus(scope) {
    [].slice.call(scope.querySelectorAll('.editor__picker-menu')).forEach(function (menu) {
      if (!menu.hidden) placeMenu(menu);
    });
  }

  function wirePickerMenus(scope) {
    [].slice.call(scope.querySelectorAll('.editor__picker')).forEach(function (picker) {
      var trigger = picker.querySelector('[data-picker-trigger]');
      var menu = picker.querySelector('.editor__picker-menu');
      if (!trigger || !menu) return;
      trigger.addEventListener('click', function (event) {
        event.preventDefault();
        if (trigger.disabled) return;
        if (!menu.hidden) { closeMenus(scope, true); return; }
        showPicker(trigger);
        var field = menu.querySelector('input[type="search"]');
        if (field) field.focus();
      });
      /* The keyboard path: Tab lands on the trigger and opens the menu without
         moving the ring (spec 273, US5); ArrowDown/Up, Enter or Space then enter
         the list. Tab away closes it and commits nothing. */
      trigger.addEventListener('keydown', function (event) {
        if (event.key === 'ArrowDown' || event.key === 'ArrowUp'
            || event.key === 'Enter' || event.key === ' ') {
          event.preventDefault();
          enterPicker(trigger, event.key);
          return;
        }
        if (event.key === 'Tab') {
          /* Tab away closes the list and lets the browser move to the next
             control. Landing on the trigger is the focusin opener's job: it
             fires when the browser moves focus there, so this handler must
             not reopen a list the operator just closed (otherwise the first
             Tab after closing re-opens the same dropdown). Close immediately
             so the menu's filter is out of the tab order before the browser
             computes the next stop. */
          if (!menu.hidden) closeMenus(scope, true);
          return;
        }
        if (event.key === 'Escape' && !menu.hidden) {
          event.preventDefault();
          event.stopPropagation();
          closeMenus(scope);
        }
      });
    });
  }

  /* Open a picker's menu and leave the ring on its trigger. The list is built
     with its current choice active, the way a click leaves it. */
  function showPicker(trigger, keepFocus) {
    var picker = trigger.closest('.editor__picker');
    var menu = picker && picker.querySelector('.editor__picker-menu');
    if (!trigger || trigger.disabled || !menu) return false;
    closeMenus(trigger.closest('#editorContent') || document, true);
    openMenu(menu);
    trigger.setAttribute('aria-expanded', 'true');
    var list = picker.querySelector('[data-picker-options]');
    if (list) {
      var options = [].slice.call(list.querySelectorAll('[data-picker-option]'))
        .filter(function (option) { return !option.hidden && !option.disabled; });
      var chosen = options.findIndex(function (option) {
        return option.getAttribute('aria-selected') === 'true';
      });
      setActiveOption(list, chosen >= 0 ? chosen : 0);
    }
    /* Keep the ring on the trigger (spec 273 US5). Opening a popover can
       move focus to its first focusable control; the Tab-open path relies
       on focus staying on the trigger, while click/enter paths refocus
       the filter themselves after calling showPicker(). */
    if (keepFocus) {
      trigger.focus({preventScroll: true});
      setTimeout(function () {
        if (menu && !menu.hidden && menu.contains(document.activeElement)) {
          trigger.focus({preventScroll: true});
        }
      }, 0);
    }
    return true;
  }

  /* Move into the menu from its trigger: the filter takes the ring and the list
     lands on the first (ArrowDown) or last (ArrowUp) option when nothing is
     chosen, one past the current choice otherwise. */
  function enterPicker(trigger, key) {
    var picker = trigger.closest('.editor__picker');
    var menu = picker && picker.querySelector('.editor__picker-menu');
    var list = picker && picker.querySelector('[data-picker-options]');
    var filter = menu && menu.querySelector('input[type="search"]');
    if (!filter || !list) return false;
    if (menu.hidden) showPicker(trigger);
    var options = [].slice.call(list.querySelectorAll('[data-picker-option]'))
      .filter(function (option) { return !option.hidden && !option.disabled; });
    if (!options.length) { filter.focus(); return true; }
    var chosen = options.findIndex(function (option) {
      return option.getAttribute('aria-selected') === 'true';
    });
    var target;
    if (key === 'ArrowUp') target = chosen >= 0 ? Math.max(0, chosen - 1) : options.length - 1;
    else if (key === 'ArrowDown') target = chosen >= 0 ? Math.min(options.length - 1, chosen + 1) : 0;
    else target = chosen >= 0 ? chosen : 0;
    setActiveOption(list, target);
    filter.focus();
    return true;
  }

  /* Tab arriving at a trigger opens its menu (spec 273, US5). A mouse click or
     the dialog opening on its own must not: the click path keeps its own focus
     into the filter, and a programmatic focus opens nothing. */
  var lastTabAt = 0;
  document.addEventListener('keydown', function (event) {
    if (event.key === 'Tab') lastTabAt = Date.now();
  }, true);

  document.addEventListener('focusin', function (event) {
    var trigger = event.target.closest && event.target.closest('[data-picker-trigger]');
    if (!trigger || trigger.disabled) return;
    if (Date.now() - lastTabAt > 1200) return;
    var picker = trigger.closest('.editor__picker');
    var menu = picker && picker.querySelector('.editor__picker-menu');
    if (menu && !menu.hidden) return;  /* keepFocus retry re-focused trigger */
    showPicker(trigger, true);
  }, true);

  /* A click outside every picker closes what is open. The opening tap
     itself can retarget outside the picker (the search input is lifted
     into the menu and the keyboard shifts layout between down and up on
     Chrome Android), so a click whose press started inside a picker is
     never treated as an outside click. A *later* outside press must still
     close (spec 296 mobile sheet, but desktop unchanged per FR-017). */
  var lastPickerDownInside = false;
  var lastPickerDownAt = 0;
  document.addEventListener('pointerdown', function (event) {
    lastPickerDownInside = !!(event.target && event.target.closest &&
        event.target.closest('.editor__picker'));
    if (lastPickerDownInside) lastPickerDownAt = Date.now();
  }, true);
  document.addEventListener('click', function (event) {
    var target = event.target;
    if (!target || !target.closest || target.closest('.editor__picker')) return;
    if (lastPickerDownInside && Date.now() - lastPickerDownAt < 800) return;
    closeMenus(content, false);
  });
  /* A tap on the popover backdrop retargets to the menu element itself,
     which reads as "inside the picker" to the closer above — so the sheet
     stayed open on Chrome Android while the same tap went on to press the
     form field beneath the backdrop (the tap-through, owner review).
     Treat a press whose target is the menu element as an outside tap:
     close the menus and spend the whole tap (no focus, no click through). */
  var pickerBackdropTapAt = 0;
  document.addEventListener('pointerdown', function (event) {
    var target = event.target;
    if (!target || !target.classList || !target.classList.contains('editor__picker-menu')) return;
    if (target.hidden) return;
    pickerBackdropTapAt = Date.now();
    event.preventDefault();
    event.stopPropagation();
    closeMenus(content, false);
  }, true);
  document.addEventListener('click', function (event) {
    if (!pickerBackdropTapAt || Date.now() - pickerBackdropTapAt >= 800) return;
    pickerBackdropTapAt = 0;
    event.preventDefault();
    event.stopPropagation();
  }, true);
  /* The same spent-tap rule for the form field itself: at phone width the
     sheet hangs below its field, so a tap on the field lands on the patch
     of overlay above the sheet — and on Chrome Android it reaches the
     field (the cursor lands there) while the sheet stays open. That tap
     must close the sheet and be spent, not activate the field beneath it
     (owner review). The next tap, with the sheet closed, opens normally. */
  document.addEventListener('pointerdown', function (event) {
    if (!mqNarrowPicker.matches) return;
    var target = event.target;
    var anchor = target && target.closest && target.closest('[data-menu-anchor]');
    if (!anchor) return;
    var picker = anchor.closest('.editor__picker');
    var menu = picker && picker.querySelector('.editor__picker-menu');
    if (!menu || menu.hidden) return;
    pickerBackdropTapAt = Date.now();
    event.preventDefault();
    event.stopPropagation();
    closeMenus(content, false);
  }, true);
  /* Escape closes an open menu, not the whole dialog. */
  content.addEventListener('keydown', function (event) {
    if (event.key !== 'Escape') return;
    if (!content.querySelector('.editor__picker-menu:not([hidden])')) return;
    event.preventDefault();
    event.stopPropagation();
    closeMenus(content, false);
  });
  /* Escape from the editor modal: dirty-form guard (spec 266 P4). Shared
     modal with editors.js; the leave dialog (#editorLeaveDialog) and its
     Stay/Leave buttons are already wired. Only the editor modal and its
     leave dialog own Escape here; if any other dialog (copy confirmation,
     media) is open, Escape is left to that dialog. */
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
      if (window.gkpsEntry && window.gkpsEntry.closeMenus) window.gkpsEntry.closeMenus(content, false);
      return;
    }
    if (leaveEl && leaveEl.open) { hideLeave(true); return; } /* Escape cancels the prompt */
    if (formDirty()) { showLeave(); return; }
    close();
  });
  /* the modal scrolls under an open menu: re-fit it rather than let it clip */
  var pickerScrollGeneration = 0;
  content.addEventListener('scroll', function () {
    var generation = ++pickerScrollGeneration;
    var started = performance.now();
    function follow() {
      if (generation !== pickerScrollGeneration || !modal.open) return;
      placeOpenMenus(content);
      /* Keep it attached while the centered dialog settles around scrolling content. */
      if (performance.now() - started < 350) requestAnimationFrame(follow);
    }
    follow();
  }, { passive: true });
  window.addEventListener('resize', function () { placeOpenMenus(content); });
  modal.addEventListener('cancel', function (event) {
    if (!content.querySelector('.editor__picker-menu:not([hidden])')) return;
    event.preventDefault();
    closeMenus(content, true);
  });
  /* A popover outlives its dialog in the top layer; drop it with the dialog. */
  modal.addEventListener('close', function () { closeMenus(content, true); });

  /* A search combobox: the field is the trigger and the filter is typed into it.
     The song picker drives the same contract from wireSongPicker; this helper gives
     the passage fields the same focus/type/Arrow/Enter/Escape behaviour over options
     that are already in the modal, so no extra endpoint is needed. */
  function wireSearchCombo(config) {
    var input = config.input;
    var menu = config.menu;
    var list = config.list;
    var options = [], active = -1;

    function markActive() {
      [].slice.call(list.querySelectorAll(config.optionSelector)).forEach(function (option) {
        option.classList.remove('is-active');
      });
      options.forEach(function (option, index) {
        if (index === active) option.classList.add('is-active');
      });
      var current = options[active];
      if (current) scrollOptionIntoView(current, list);
    }
    /* Phone sheet search (owner review): the sheet carries its own
       editable filter while the form field stays intact holding the
       last pick. Typing in it runs the same query the form field would;
       picking writes the choice back to the form field as always. */
    var sheetSearch = null, sheetFocusOnOpen = false;
    function ensureSheetSearch() {
      if (sheetSearch) return sheetSearch;
      sheetSearch = document.createElement('input');
      sheetSearch.type = 'search';
      sheetSearch.className = 'editor__songsearch editor__picker-sheetsearch';
      sheetSearch.placeholder = input.getAttribute('placeholder') || '';
      sheetSearch.setAttribute('aria-label', 'Search options');
      sheetSearch.setAttribute('autocomplete', 'off');
      sheetSearch.addEventListener('input', function () {
        window.clearTimeout(sheetSearch.dataset.comboTimer);
        sheetSearch.dataset.comboTimer = window.setTimeout(function () {
          config.query(sheetSearch.value.trim(), refresh, showMenu);
        }, 140);
      });
      sheetSearch.addEventListener('keydown', function (event) {
        if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
          event.preventDefault();
          active = Math.max(0, Math.min(options.length - 1,
            active + (event.key === 'ArrowDown' ? 1 : -1)));
          markActive();
        } else if (event.key === 'Enter' && active >= 0 && options[active]) {
          event.preventDefault();
          config.choose(options[active]);
        } else if (event.key === 'Escape' && !menu.hidden) {
          event.preventDefault();
          event.stopPropagation();
          hideMenu();
        }
      });
      sheetSearch.addEventListener('click', function (event) { event.stopPropagation(); });
      menu.insertBefore(sheetSearch, menu.firstChild);
      return sheetSearch;
    }
    function showMenu() {
      /* One menu at a time in a modal, including the button pickers. */
      if (config.scope) closeMenus(config.scope, true);
      if (mqNarrowPicker.matches) {
        /* Spec 296 (US9): on a phone the sheet carries its own pinned search; the
           form field stays intact. Above 720px the original picker is unchanged
           (FR-017), so no extra search field is injected into the menu. */
        var sheet = ensureSheetSearch();
        openMenu(menu);
        input.setAttribute('aria-expanded', 'true');
        if (sheetFocusOnOpen) {
          sheetFocusOnOpen = false;
          sheet.focus({preventScroll: true});
        }
      } else {
        sheetFocusOnOpen = false;
        openMenu(menu);
        input.setAttribute('aria-expanded', 'true');
      }
    }
    function hideMenu() {
      closeMenu(menu, false);
      input.setAttribute('aria-expanded', 'false');
    }
    function refresh() {
      options = [].slice.call(list.querySelectorAll(config.optionSelector)).filter(function (option) {
        return !option.hidden && !option.disabled;
      });
      if (active >= options.length) active = options.length - 1;
      if (active < 0 && options.length) active = 0;
      markActive();
    }
    /* Opening the menu (focus/click/arrow) shows the full list; only
       actual typing filters by the field text. On edit the field holds
       the current choice's label, and filtering by it on open left only
       that one choice visible — changing it meant clearing the text
       first, which touch users could not reliably do (owner review). */
    function runQuery(fromTyping) {
      config.query(fromTyping ? input.value.trim() : '', refresh, showMenu);
    }

    input.addEventListener('focus', function () {
      /* Selecting the whole label means typing starts a fresh query. */
      window.setTimeout(function () {
        if (document.activeElement === input) input.select();
      }, 0);
      /* Only an opening tap hands focus to the sheet search; a tap on the
         field while the sheet is already open must leave the cursor in
         the field (owner review: it jumped back immediately). */
      sheetFocusOnOpen = menu.hidden;
      if (sheetSearch) sheetSearch.value = '';
      runQuery(false);
    });
    /* Opening the form leaves this field focused — the dialog takes the first
       control — so the first click produces no focus event and the menu stayed
       shut until the operator typed. Clicking is what they do; open on it too. */
    input.addEventListener('click', function () {
      sheetFocusOnOpen = menu.hidden;
      if (sheetSearch) sheetSearch.value = '';
      runQuery(false);
    });
    input.addEventListener('input', function () {
      if (sheetSearch) sheetSearch.value = input.value;
      window.clearTimeout(input.dataset.comboTimer);
      input.dataset.comboTimer = window.setTimeout(function () { runQuery(true); }, 140);
    });
    input.addEventListener('keydown', function (event) {
      if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
        if (menu.hidden) {
          sheetFocusOnOpen = true;
          if (sheetSearch) sheetSearch.value = '';
          runQuery(false);
          return;
        }
        event.preventDefault();
        active = Math.max(0, Math.min(options.length - 1,
          active + (event.key === 'ArrowDown' ? 1 : -1)));
        markActive();
      } else if (event.key === 'Enter' && !menu.hidden && active >= 0 && options[active]) {
        event.preventDefault();
        config.choose(options[active]);
      } else if (event.key === 'Tab' && !menu.hidden) {
        var tabbed = active >= 0 && options[active] ? options[active] : options[0];
        tabToNextField(event, input, function () {
          if (tabbed) config.choose(tabbed);
        });
      } else if (event.key === 'Escape' && !menu.hidden) {
        /* Escape closes the menu; it must not clear the chosen label the way a
           bare search field's native Escape would. */
        event.preventDefault();
        event.stopPropagation();
        hideMenu();
      }
    });
    /* Touch presses choose on the press itself (owner's phone): some
       browsers spend the first click after a layer opens on focus and
       deliver none for it, leaving the tap dead in the open menu. A clean
       press (down+up on the same option, without scrolling) chooses on
       pointerup; the click following a delivered tap is then ignored for
       that press. Mouse and keyboard keep the plain click path. */
    var pressOption = null, pressX = 0, pressY = 0;
    var pressFiredOption = null, pressFiredAt = 0;
    list.addEventListener('pointerdown', function (event) {
      if (event.pointerType === 'mouse') return;
      var option = event.target.closest && event.target.closest(config.optionSelector);
      if (!option || option.disabled || option.hidden || !list.contains(option)) return;
      event.preventDefault();
      pressOption = option;
      pressX = event.clientX;
      pressY = event.clientY;
    });
    list.addEventListener('pointermove', function (event) {
      if (pressOption && (Math.abs(event.clientX - pressX) > 10 ||
                          Math.abs(event.clientY - pressY) > 10)) {
        pressOption = null;
      }
    });
    function chooseOnce(option) {
      if (option === pressFiredOption && Date.now() - pressFiredAt < 800) return;
      pressFiredOption = option;
      pressFiredAt = Date.now();
      config.choose(option);
    }
    function optionAtPoint(x, y) {
      var atPoint = document.elementFromPoint(x, y);
      return atPoint && atPoint.closest &&
        atPoint.closest(config.optionSelector);
    }
    list.addEventListener('pointerup', function (event) {
      if (event.pointerType === 'mouse' || !pressOption) return;
      var option = pressOption;
      pressOption = null;
      if (Math.abs(event.clientX - pressX) > 10 ||
          Math.abs(event.clientY - pressY) > 10) return;
      chooseOnce(option);
    });
    /* Retargeted releases (owner's phone): the lift can land on the menu
       surface instead of the option, so the list never sees it. The menu
       level and the touch pair below trust the option recorded at
       finger-down (within tap tolerance) rather than re-resolving under
       the finger — a layout shift (keyboard dismissing) moves the rows
       between down and up on Chrome Android. */
    if (menu) {
      menu.addEventListener('pointerup', function (event) {
        if (event.pointerType === 'mouse' || !pressOption) return;
        var option = pressOption;
        pressOption = null;
        if (Math.abs(event.clientX - pressX) > 10 ||
            Math.abs(event.clientY - pressY) > 10) return;
        chooseOnce(option);
      });
      var touchPress = null;
      list.addEventListener('touchstart', function (event) {
        var t = event.changedTouches[0];
        var option = t && document.elementFromPoint(t.clientX, t.clientY);
        option = option && option.closest && option.closest(config.optionSelector);
        if (!option || option.disabled || option.hidden || !list.contains(option)) return;
        touchPress = {option: option, x: t.clientX, y: t.clientY};
      }, {passive: true});
      menu.addEventListener('touchend', function (event) {
        if (!touchPress) return;
        var t = event.changedTouches[0];
        var press = touchPress;
        touchPress = null;
        if (!t || Math.abs(t.clientX - press.x) > 10 ||
            Math.abs(t.clientY - press.y) > 10) return;
        chooseOnce(press.option);
      });
      menu.addEventListener('touchcancel', function () { touchPress = null; });
    }
    /* Document-level coordinate capture (owner's Chrome Android): the
       tap's events can be spent on the popover layer without ever
       targeting the option or the list. Resolve the pressed option by
       coordinates in capture phase, where focus-spending cannot hide
       the press. Self-removes once the form (and menu) is gone. */
    if (menu) {
      var docPress = null;
      function docDown(x, y) {
        var option = optionAtPoint(x, y);
        if (!option || option.disabled || option.hidden ||
            !list.contains(option) || !menu.contains(option)) return false;
        docPress = {option: option, x: x, y: y};
        return true;
      }
      function docUp(x, y) {
        if (!docPress) return;
        var press = docPress;
        docPress = null;
        if (Math.abs(x - press.x) > 10 || Math.abs(y - press.y) > 10) return;
        chooseOnce(press.option);
      }
      function docAlive() {
        if (menu.isConnected) return true;
        cleanupDoc();
        return false;
      }
      function onDocPointerDown(event) {
        if (!docAlive() || event.pointerType === 'mouse' ||
            menu.hidden || menu.classList.contains('closing')) return;
        var docOk = docDown(event.clientX, event.clientY);
        if (docOk) event.preventDefault();
      }
      function onDocPointerUp(event) {
        if (!docAlive() || event.pointerType === 'mouse') return;
        docUp(event.clientX, event.clientY);
      }
      function onDocPointerCancel() { docPress = null; }
      function onDocTouchStart(event) {
        if (!docAlive() || menu.hidden || menu.classList.contains('closing')) return;
        var t = event.changedTouches[0];
        if (t) docDown(t.clientX, t.clientY);
      }
      function onDocTouchEnd(event) {
        if (!docAlive()) return;
        var t = event.changedTouches[0];
        if (t) docUp(t.clientX, t.clientY);
      }
      function onDocTouchCancel() { docPress = null; }
      function cleanupDoc() {
        document.removeEventListener('pointerdown', onDocPointerDown, true);
        document.removeEventListener('pointerup', onDocPointerUp, true);
        document.removeEventListener('pointercancel', onDocPointerCancel, true);
        document.removeEventListener('touchstart', onDocTouchStart, true);
        document.removeEventListener('touchend', onDocTouchEnd, true);
        document.removeEventListener('touchcancel', onDocTouchCancel, true);
      }
      document.addEventListener('pointerdown', onDocPointerDown, true);
      document.addEventListener('pointerup', onDocPointerUp, true);
      document.addEventListener('pointercancel', onDocPointerCancel, true);
      document.addEventListener('touchstart', onDocTouchStart, true);
      document.addEventListener('touchend', onDocTouchEnd, true);
      document.addEventListener('touchcancel', onDocTouchCancel, true);
    }
    list.addEventListener('click', function (event) {
      var option = event.target.closest(config.optionSelector);
      if (!option || option.disabled || option.hidden || !list.contains(option)) return;
      chooseOnce(option);
    });

    return { refresh: refresh, show: showMenu, hide: hideMenu };
  }

  /* ---------- the scripture cascade -----------------------------------------
     Book -> chapter -> verse. The to-verse list keeps only the numbers that can
     still end a range, and turns the control off (with its hover note) when the
     start verse is the last one in the chapter. */

  function wireScripture(scope, options) {
    var picker = pickerOf(scope, 'book');
    if (!picker) return;
    var select = scope.querySelector('[name=book_translation]');
    var chapter = scope.querySelector('[name=chapter]');
    var from = scope.querySelector('[name=verse_start]');
    var to = scope.querySelector('[name=verse_end]');
    var wrap = scope.querySelector('[data-end-wrap]');
    var bookSearch = scope.querySelector('#entry-book-search');
    var bookList = scope.querySelector('#entry-book-options');
    var groups = [].slice.call(picker.querySelectorAll('[data-picker-group]'));
    var options = [].slice.call(picker.querySelectorAll('[data-book]'));
    var empty = picker.querySelector('[data-picker-empty]');
    var translationToggle = scope.querySelector('[data-entry-translation-toggle]');
    var editionButtons = translationToggle
      ? [].slice.call(translationToggle.querySelectorAll('[data-edition-option]')) : [];
    if (!select || !chapter || !from || !to) return;
    if (!bookSearch || !bookList) return;
    var form = select.closest('form');

    var verses = [];

    function renderRangeControl(control) {
      var picker = control.closest('.editor__picker');
      var trigger = picker && picker.querySelector('[data-picker-trigger]');
      var list = picker && picker.querySelector('[data-picker-options]');
      if (!trigger || !list) return;
      list.innerHTML = '';
      [].slice.call(control.options).forEach(function (option) {
        var item = document.createElement('button');
        item.type = 'button';
        item.className = 'editor__picker-option';
        item.dataset.pickerOption = 'true';
        item.dataset.value = option.value;
        item.setAttribute('role', 'option');
        item.setAttribute('aria-selected', String(option.selected));
        item.textContent = control.name === 'verse_end' && option.value === ''
          ? 'No ending verse' : option.textContent.trim();
        list.appendChild(item);
      });
      /* Range paint (spec 296, US9): between From and a chosen To. */
      if (control.name === 'verse_end') {
        var rangeStart = Number(from.value), rangeEnd = Number(control.value);
        if (rangeStart && rangeEnd && rangeEnd > rangeStart) {
          [].slice.call(list.querySelectorAll('[data-picker-option]')).forEach(function (item) {
            var v = Number(item.dataset.value);
            if (v > rangeStart && v < rangeEnd) item.classList.add('is-range');
          });
        }
      }
      var selected = control.options[control.selectedIndex];
      var placeholder = trigger.dataset.placeholder || 'Choose an option';
      var text = selected
        ? (control.name === 'verse_end' && selected.value === ''
          ? 'No ending verse' : selected.textContent.trim())
        : placeholder;
      var label = trigger.querySelector('[data-picker-label]');
      if (label) label.textContent = text;
      trigger.disabled = control.disabled;
      /* The wrapper is tabbable only to expose the hover note of a disabled To
         verse. When the control is usable, it must not be an extra Tab stop. */
      var endWrap = picker.closest('[data-end-wrap]');
      if (endWrap) endWrap.setAttribute('tabindex', control.disabled ? '0' : '-1');
      var selectedIndex = [].slice.call(list.querySelectorAll('[data-picker-option]'))
        .map(function (option) { return option.getAttribute('aria-selected'); })
        .indexOf('true');
      setActiveOption(list, selectedIndex >= 0 ? selectedIndex : 0);
      var filter = picker.querySelector('.editor__picker-menu input[type="search"]');
      if (filter) filter.value = '';
      var hint = picker.querySelector('[data-picker-empty]');
      if (hint) hint.hidden = true;
    }

    function wireRangeControl(control) {
      var picker = control.closest('.editor__picker');
      var list = picker && picker.querySelector('[data-picker-options]');
      if (!list) return;
      function chooseItem(item) {
        control.value = item.dataset.value;
        renderRangeControl(control);
        closeMenus(scope, false);
        control.dispatchEvent(new Event('change', { bubbles: true }));
      }
      /* Same press-to-choose as the combos (owner's phone): a clean touch
         press on a tile chooses even when no click is ever delivered. */
      var pressItem = null, pressX = 0, pressY = 0;
      var pressFiredItem = null, pressFiredAt = 0;
      list.addEventListener('pointerdown', function (event) {
        if (event.pointerType === 'mouse') return;
        var item = event.target.closest && event.target.closest('[data-picker-option]');
        if (!item || !list.contains(item) || control.disabled) return;
        event.preventDefault();
        pressItem = item;
        pressX = event.clientX;
        pressY = event.clientY;
      });
      list.addEventListener('pointermove', function (event) {
        if (pressItem && (Math.abs(event.clientX - pressX) > 10 ||
                          Math.abs(event.clientY - pressY) > 10)) pressItem = null;
      });
      function chooseOnce(item) {
        if (item === pressFiredItem && Date.now() - pressFiredAt < 800) return;
        pressFiredItem = item;
        pressFiredAt = Date.now();
        chooseItem(item);
      }
      function itemAtPoint(x, y) {
        var atPoint = document.elementFromPoint(x, y);
        return atPoint && atPoint.closest &&
          atPoint.closest('[data-picker-option]');
      }
      list.addEventListener('pointerup', function (event) {
        if (event.pointerType === 'mouse' || !pressItem) return;
        var item = pressItem;
        pressItem = null;
        if (Math.abs(event.clientX - pressX) > 10 ||
            Math.abs(event.clientY - pressY) > 10) return;
        chooseOnce(item);
      });
      list.addEventListener('pointercancel', function () { pressItem = null; });
      /* Retargeted-release and touch fallbacks, as in the combos above. */
      var rangeMenu = picker.querySelector('.editor__picker-menu');
      if (rangeMenu) {
        rangeMenu.addEventListener('pointerup', function (event) {
          if (event.pointerType === 'mouse' || !pressItem) return;
          var item = pressItem;
          pressItem = null;
          if (Math.abs(event.clientX - pressX) > 10 ||
              Math.abs(event.clientY - pressY) > 10) return;
          chooseOnce(item);
        });
        var touchPress = null;
        list.addEventListener('touchstart', function (event) {
          var t = event.changedTouches[0];
          var item = t && itemAtPoint(t.clientX, t.clientY);
          if (!item || !list.contains(item) || control.disabled) return;
          touchPress = {item: item, x: t.clientX, y: t.clientY};
        }, {passive: true});
        rangeMenu.addEventListener('touchend', function (event) {
          if (!touchPress) return;
          var t = event.changedTouches[0];
          var press = touchPress;
          touchPress = null;
          if (!t || Math.abs(t.clientX - press.x) > 10 ||
              Math.abs(t.clientY - press.y) > 10) return;
          chooseOnce(press.item);
        });
        rangeMenu.addEventListener('touchcancel', function () { touchPress = null; });
      }
      /* Document-level coordinate capture, as in the combos: presses whose
         events are spent on the popover layer still resolve by point. */
      if (rangeMenu) {
        var docPress = null;
        function rangeDocDown(x, y) {
          var item = itemAtPoint(x, y);
          if (!item || !list.contains(item) || !rangeMenu.contains(item) ||
              control.disabled) return false;
          docPress = {item: item, x: x, y: y};
          return true;
        }
        function rangeDocUp(x, y) {
          if (!docPress) return;
          var press = docPress;
          docPress = null;
          if (Math.abs(x - press.x) > 10 || Math.abs(y - press.y) > 10) return;
          chooseOnce(press.item);
        }
        function rangeDocAlive() {
          if (rangeMenu.isConnected) return true;
          cleanupRangeDoc();
          return false;
        }
        function onRangeDocPointerDown(event) {
          if (!rangeDocAlive() || event.pointerType === 'mouse' ||
              rangeMenu.hidden || rangeMenu.classList.contains('closing')) return;
          if (rangeDocDown(event.clientX, event.clientY)) event.preventDefault();
        }
        function onRangeDocPointerUp(event) {
          if (!rangeDocAlive() || event.pointerType === 'mouse') return;
          rangeDocUp(event.clientX, event.clientY);
        }
        function onRangeDocPointerCancel() { docPress = null; }
        function onRangeDocTouchStart(event) {
          if (!rangeDocAlive() || rangeMenu.hidden ||
              rangeMenu.classList.contains('closing')) return;
          var t = event.changedTouches[0];
          if (t) rangeDocDown(t.clientX, t.clientY);
        }
        function onRangeDocTouchEnd(event) {
          if (!rangeDocAlive()) return;
          var t = event.changedTouches[0];
          if (t) rangeDocUp(t.clientX, t.clientY);
        }
        function onRangeDocTouchCancel() { docPress = null; }
        function cleanupRangeDoc() {
          document.removeEventListener('pointerdown', onRangeDocPointerDown, true);
          document.removeEventListener('pointerup', onRangeDocPointerUp, true);
          document.removeEventListener('pointercancel', onRangeDocPointerCancel, true);
          document.removeEventListener('touchstart', onRangeDocTouchStart, true);
          document.removeEventListener('touchend', onRangeDocTouchEnd, true);
          document.removeEventListener('touchcancel', onRangeDocTouchCancel, true);
        }
        document.addEventListener('pointerdown', onRangeDocPointerDown, true);
        document.addEventListener('pointerup', onRangeDocPointerUp, true);
        document.addEventListener('pointercancel', onRangeDocPointerCancel, true);
        document.addEventListener('touchstart', onRangeDocTouchStart, true);
        document.addEventListener('touchend', onRangeDocTouchEnd, true);
        document.addEventListener('touchcancel', onRangeDocTouchCancel, true);
      }
      list.addEventListener('click', function (event) {
        var item = event.target.closest('[data-picker-option]');
        if (!item || !list.contains(item) || control.disabled) return;
        event.preventDefault();
        chooseOnce(item);
      });
    }

    [chapter, from, to].forEach(wireRangeControl);

    /* The chapter and verse popovers keep their button trigger but filter their
       own options from a field inside the menu, like the book picker did. */
    function wireRangeFilter(control) {
      var picker = control.closest('.editor__picker');
      var filter = picker && picker.querySelector('.editor__picker-menu input[type="search"]');
      var list = picker && picker.querySelector('[data-picker-options]');
      var hint = picker && picker.querySelector('[data-picker-empty]');
      if (!filter || !list) return;
      filter.addEventListener('input', function () {
        var text = (filter.value || '').trim();
        var visible = 0;
        [].slice.call(list.querySelectorAll('[data-picker-option]')).forEach(function (option) {
          var hit = !text || option.dataset.value.indexOf(text) !== -1;
          option.hidden = !hit;
          if (hit) visible += 1;
        });
        if (hint) hint.hidden = visible > 0;
        setActiveOption(list, 0);
      });
      filter.addEventListener('keydown', function (event) {
        if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
          event.preventDefault();
          setActiveOption(list, activeOptionIndex(list) + (event.key === 'ArrowDown' ? 1 : -1));
          return;
        }
        function commit(chosen) {
          if (!chosen) return;
          control.value = chosen.dataset.value;
          control.dispatchEvent(new window.Event('change', { bubbles: true }));
          var menu = picker.querySelector('.editor__picker-menu');
          if (menu) menu.hidden = true;
          var trigger = picker.querySelector('[data-picker-trigger]');
          if (trigger) trigger.setAttribute('aria-expanded', 'false');
        }
        if (event.key === 'Enter') {
          /* The filter lives in the entry form: Enter must pick, not submit. */
          event.preventDefault();
          event.stopPropagation();
          commit(visibleOptions(list)[activeOptionIndex(list)]);
          return;
        }
        if (event.key !== 'Tab') return;
        var chosen = visibleOptions(list)[activeOptionIndex(list)];
        tabToNextField(event, filter, function () {
          commit(chosen);
        });
      });
    }
    [chapter, from, to].forEach(wireRangeFilter);

    function numbers(count) {
      var out = '';
      for (var n = 1; n <= count; n += 1) out += '<option value="' + n + '">' + n + '</option>';
      return out;
    }
    function keep(node, wanted) {
      if (wanted === undefined || wanted === null || wanted === '') return;
      var hit = [].slice.call(node.options).some(function (option) {
        return option.value === String(wanted);
      });
      if (hit) node.value = String(wanted);
    }
    function chosenBook() { return select.options[select.selectedIndex]; }
    function chapterCount() {
      var book = chosenBook();
      return (book && book.dataset.chapters) ? Number(book.dataset.chapters) : 0;
    }
    function fillChapters(wanted) {
      var count = chapterCount();
      chapter.disabled = !count;
      if (!count) {
        chapter.innerHTML = '';
        renderRangeControl(chapter);
        return;
      }
      chapter.innerHTML = numbers(count);
      keep(chapter, wanted);
      if (!chapter.value) chapter.value = '1';
      renderRangeControl(chapter);
    }
    function syncTo() {
      var start = Number(from.value) || 1;
      var after = verses.filter(function (n) { return n > start; });
      to.innerHTML = '<option value=""></option>' + after.map(function (n) {
        return '<option value="' + n + '">' + n + '</option>';
      }).join('');
      if (after.length) {
        to.disabled = false;
        if (wrap) wrap.removeAttribute('data-empty');
      } else {
        to.disabled = true;
        if (wrap) wrap.setAttribute('data-empty', 'true');
      }
      renderRangeControl(to);
      return after;
    }
    function chapterUrl(pk, number) {
      return (modal.dataset.entryChapterUrl || '/editor/entry/chapter/0/0/')
        .replace('/0/', '/' + pk + '/').replace('/0/', '/' + number + '/');
    }
    function loadVerses(pk, number, wantedFrom, wantedTo) {
      return fetch(chapterUrl(pk, number), { credentials: 'same-origin' })
        .then(function (response) {
          if (!response.ok) throw new Error('request-failed');
          return response.json();
        })
        .then(function (data) {
          if (!data || !Array.isArray(data.verses)) throw new Error('unexpected');
          verses = data.verses;
          from.disabled = !verses.length;
          from.innerHTML = verses.map(function (n) {
            return '<option value="' + n + '">' + n + '</option>';
          }).join('');
          if (verses.length) from.value = String(verses[0]);
          keep(from, wantedFrom);
          renderRangeControl(from);
          syncTo();
          keep(to, wantedTo);
          renderRangeControl(to);
          if (form) form.dispatchEvent(new Event('change', { bubbles: true }));
          return verses;
        })
        .catch(function () {
          verses = [];
          from.disabled = true;
          from.innerHTML = '';
          renderRangeControl(from);
          syncTo();
          if (form) form.dispatchEvent(new Event('change', { bubbles: true }));
          if (feedback) feedback.showFailure('Could not load chapter verses',
            'The selected chapter’s verses could not be loaded. Try again.');
        });
    }
    function activeEdition() {
      return translationToggle && translationToggle.dataset.edition === 'sim' ? 'sim' : 'tb';
    }
    function bookId(option, edition) {
      var id = edition === 'sim' ? option.dataset.bookSim : option.dataset.bookTb;
      if (!id && edition === 'tb' && !option.dataset.bookSim) id = option.dataset.book;
      return id || '';
    }
    function bookName(option, edition) {
      return (edition === 'sim' ? option.dataset.bookNameSim : option.dataset.bookNameTb) || '';
    }
    function renderEdition(edition, updateSelection) {
      var otherEdition = edition === 'sim' ? 'tb' : 'sim';
      groups.forEach(function (group) {
        var heading = group.querySelector('[data-testament-label]');
        if (heading) {
          var label = heading.dataset[edition === 'sim' ? 'labelSim' : 'labelTb'];
          if (label) heading.textContent = label;
        }
      });
      options.forEach(function (option) {
        var main = option.querySelector('.book__n');
        var secondary = option.querySelector('.book__s');
        var mainName = bookName(option, edition);
        var otherName = bookName(option, otherEdition);
        if (!mainName) { mainName = otherName; otherName = ''; }
        if (main) main.textContent = mainName;
        if (secondary) {
          secondary.textContent = otherName;
          secondary.hidden = !otherName;
        }
        option.disabled = !bookId(option, edition);
      });
      if (!translationToggle) return;
      translationToggle.dataset.edition = edition;
      editionButtons.forEach(function (button) {
        button.setAttribute('aria-pressed', String(button.dataset.editionOption === edition));
      });
      var selected = options.filter(function (option) {
        return option.getAttribute('aria-selected') === 'true';
      })[0];
      if (selected && updateSelection) {
        var id = bookId(selected, edition);
        if (id) {
          select.value = id;
        } else {
          select.value = '';
          selected.setAttribute('aria-selected', 'false');
          selected = null;
        }
      }
      if (selected) bookSearch.value = bookName(selected, edition) || (chosenBook().textContent || '').trim();
      else if (updateSelection) bookSearch.value = '';
    }
    function setEdition(edition) {
      if (!translationToggle || edition === activeEdition()) return;
      renderEdition(edition, true);
      filterBooks(bookSearch.value);
    }
    function filterBooks(query) {
      var text = (query || '').trim().toLowerCase();
      var visible = 0;
      options.forEach(function (option) {
        var names = [option.dataset.bookNameTb, option.dataset.bookNameSim,
          option.dataset.bookCodeTb, option.dataset.bookCodeSim].join(' ');
        var hit = !text || names.toLowerCase().indexOf(text) !== -1;
        option.hidden = !hit;
        if (hit) visible += 1;
      });
      groups.forEach(function (group) {
        group.hidden = !group.querySelector('[data-book]:not([hidden])');
      });
      if (empty) empty.hidden = visible > 0;
    }
    function pickBook(button) {
      var id = bookId(button, activeEdition());
      if (!id) return;
      select.value = id;
      options.forEach(function (option) {
        option.setAttribute('aria-selected', option === button ? 'true' : 'false');
      });
      bookSearch.value = bookName(button, activeEdition()) || button.textContent.trim();
      filterBooks('');
      fillChapters(1);
      loadVerses(select.value, Number(chapter.value) || 1);
    }

    if (translationToggle) {
      translationToggle.classList.add('is-enhanced');
      renderEdition(activeEdition(), false);
      editionButtons.forEach(function (button) {
        button.addEventListener('click', function () {
          setEdition(button.dataset.editionOption);
        });
      });
    }

    var bookCombo = wireSearchCombo({
      scope: scope, input: bookSearch, menu: scope.querySelector('#entry-book-menu'), list: bookList,
      optionSelector: '[data-book]',
      query: function (value, refresh, show) {
        filterBooks(value);
        refresh();
        show();
      },
      choose: function (option) {
        pickBook(option);
        bookCombo.hide();
      }
    });
    /* First paint: what the form already held, else a blank cascade to fill in. */
    if (select.value) {
      bookSearch.value = (chosenBook().textContent || '').trim();
      fillChapters(chapter.dataset.initial);
      loadVerses(select.value, Number(chapter.value) || 1,
                 from.dataset.initial, to.dataset.initial);
    } else {
      chapter.disabled = true;
      from.disabled = true;
      to.disabled = true;
      [chapter, from, to].forEach(renderRangeControl);
      filterBooks('');
    }
    /* A new passage opens with the book filter already open (spec 272), like the song
       picker's add form. A 400 re-render wires without the flag, so an edited-in error
       does not yank the menu open under the operator. Edit never opens it. */
    if (options && options.openBookFilter && form.dataset.entryMode !== 'edit') {
      bookCombo.show();
    }

    chapter.addEventListener('change', function () {
      renderRangeControl(chapter);
      loadVerses(select.value, Number(chapter.value) || 1);
    });
    from.addEventListener('change', function () {
      renderRangeControl(from);
      syncTo();
    });
    to.addEventListener('change', function () {
      renderRangeControl(to);
    });
  }

  /* ---------- the song pick and its verse checklist ------------------------- */

  function collapsedNumbers(numbers) {
    var ranges = [];
    numbers.forEach(function (number) {
      var last = ranges[ranges.length - 1];
      if (last && number === last.end + 1) last.end = number;
      else ranges.push({ start: number, end: number });
    });
    return ranges.map(function (range) {
      return range.start === range.end ? String(range.start)
        : range.start + '\u2013' + range.end;
    });
  }

  function verseSummary(picker, box, songPicked) {
    if (!picker) return;
    var summary = picker.querySelector('[data-verses-summary]');
    var readout = picker.querySelector('[data-verse-readout]');
    var field = picker.closest('[data-verse-field]');
    var panel = field && field.querySelector('[data-verse-panel]');
    var boxes = box ? [].slice.call(box.querySelectorAll('input[type=checkbox]')) : [];
    var checked = boxes.filter(function (input) { return input.checked; })
      .map(function (input) {
        /* the number beside the box, never the ID it submits (spec 195 US4) */
        return Number(input.dataset.number != null ? input.dataset.number : input.value);
      })
      .sort(function (a, b) { return a - b; });
    if (summary) {
      if (!boxes.length) {
        /* No boxes is two states: nothing picked, and a song with nothing in it (spec 162). */
        summary.textContent = songPicked ? 'This song has no verses' : 'Pick a song first';
      } else if (!checked.length) {
        summary.textContent = 'No verses: keep at least one';
      } else {
        summary.textContent = 'Bait ' + collapsedNumbers(checked).join(', ');
      }
    }
    if (readout) {
      readout.textContent = checked.length
        ? checked.length + ' of ' + boxes.length + ' verses · ' + collapsedNumbers(checked).join(', ')
        : '';
    }
    var form = picker.closest('form');
    var all = form && form.querySelector('[data-verse-all]');
    var clear = form && form.querySelector('[data-verse-clear]');
    /* All/Clear stay tab stops even when they do nothing, so the ring order is
       always All → Clear → tiles → Save → Cancel; unavailability is aria-disabled,
       which keeps them focusable (a disabled button would be skipped). */
    if (all) all.setAttribute('aria-disabled', (!boxes.length || checked.length === boxes.length) ? 'true' : 'false');
    if (clear) clear.setAttribute('aria-disabled', checked.length ? 'false' : 'true');
    if (panel) {
      /* A picked song with no verses keeps the section and shows only its summary row
         (spec 235); only "no song at all" collapses the whole field. */
      if (songPicked && !boxes.length) panel.dataset.empty = 'true';
      else delete panel.dataset.empty;
      var shouldHide = !songPicked;
      if (shouldHide) {
        panel.dataset.settled = 'false';
        panel.hidden = true;
      } else if (panel.hidden) {
        panel.dataset.settled = 'false';
        panel.hidden = false;
        window.setTimeout(function () { panel.dataset.settled = 'true'; }, 260);
      } else {
        panel.dataset.settled = 'true';
      }
    }
  }

  function renderVerses(box, verses, chosenIds) {
    /* The picker speaks IDs (spec 189's storage): the checkbox value is the verse's
       ID, its label is the number, and `data-number` carries that number so the
       summary can read either render. A fresh pick starts at verse 1 (spec 210);
       an explicit empty array means "keep nothing" (a same-song re-pick after the
       selection was cleared), which is not the same as a fresh pick. */
    var wanted = chosenIds === undefined
      ? (verses.length ? [String(verses[0].id)] : [])
      : chosenIds.map(String);
    box.innerHTML = verses.map(function (verse) {
      var on = wanted.indexOf(String(verse.id)) !== -1 ? ' checked' : '';
      return '<div><label class="editor__verse-tile"><input type="checkbox" name="verses" value="'
        + verse.id + '" data-number="' + verse.number + '"' + on + '> <span>'
        + verse.number + '</span></label></div>';
    }).join('');
    box.dataset.muted = verses.length === 1 ? 'true' : 'false';
  }

  function wireSongPicker(scope) {
    var picker = pickerOf(scope, 'song');
    if (!picker) return;
    var versesPicker = pickerOf(scope, 'verses');
    var hidden = scope.querySelector('#id_song');
    var search = scope.querySelector('#entry-song-search');
    var menu = scope.querySelector('#entry-song-menu');
    var list = scope.querySelector('#entry-song-options');
    var box = scope.querySelector('#entry-verses');
    if (!hidden || !search || !menu || !list || !box) return;
    var options = [], active = -1, drag = null, suppressClick = false;
    /* After Escape closes the list, a refocus must not reopen it: the test's
       (and a keyboard user's) Escape-then-focus otherwise reopens the menu and
       covers the verse panel's All/Clear row. Cleared on the next real
       interaction (click, type, Arrow/Enter) so normal opening still works. */
    var suppressOpenOnFocus = false;

    /* Clicking anywhere outside the list (e.g. the verse panel's All button)
       is a fresh interaction: it must not inherit the Escape suppression, or
       the next focus on the song search would fail to reopen the list and
       break the Tab order into All/Clear. */
    document.addEventListener('click', function (event) {
      if (event.target === search || menu.contains(event.target)) return;
      suppressOpenOnFocus = false;
    }, true);

    function markActive() {
      options.forEach(function (option, index) {
        option.classList.toggle('is-active', index === active);
      });
      if (options[active]) scrollOptionIntoView(options[active], list);
    }
    /* Phone sheet search (owner review), as on the book combo: the sheet
       filters from its own field; the form field keeps the last pick. */
    var sheetSearch = null, sheetFocusOnOpen = false, wantedQuery = '';
    function ensureSheetSearch() {
      if (sheetSearch) return sheetSearch;
      sheetSearch = document.createElement('input');
      sheetSearch.type = 'search';
      sheetSearch.className = 'editor__songsearch editor__picker-sheetsearch';
      sheetSearch.placeholder = search.getAttribute('placeholder') || '';
      sheetSearch.setAttribute('aria-label', 'Search options');
      sheetSearch.setAttribute('autocomplete', 'off');
      sheetSearch.addEventListener('input', function () {
        window.clearTimeout(sheetSearch.dataset.timer);
        sheetSearch.dataset.timer = window.setTimeout(function () {
          find(sheetSearch.value.trim());
        }, 140);
      });
      sheetSearch.addEventListener('keydown', function (event) {
        if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
          event.preventDefault();
          active = Math.max(0, Math.min(options.length - 1,
            active + (event.key === 'ArrowDown' ? 1 : -1)));
          markActive();
        } else if (event.key === 'Enter' && active >= 0 && options[active]) {
          event.preventDefault();
          choose(options[active]);
        } else if (event.key === 'Escape' && !menu.hidden) {
          event.preventDefault();
          event.stopPropagation();
          hideMenu();
        }
      });
      sheetSearch.addEventListener('click', function (event) { event.stopPropagation(); });
      menu.insertBefore(sheetSearch, menu.firstChild);
      return sheetSearch;
    }
    function showMenu() {
      if (mqNarrowPicker.matches) {
        /* Spec 296 (US9): phone sheet owns the search; desktop keeps the original
           form-field search only (FR-017 "Above 720px all pickers SHALL be unchanged"). */
        var sheet = ensureSheetSearch();
        openMenu(menu);
        search.setAttribute('aria-expanded', 'true');
        if (sheetFocusOnOpen) {
          sheetFocusOnOpen = false;
          sheet.focus({preventScroll: true});
        }
      } else {
        sheetFocusOnOpen = false;
        openMenu(menu);
        search.setAttribute('aria-expanded', 'true');
      }
    }
    function hideMenu() {
      closeMenu(menu, false);
      search.setAttribute('aria-expanded', 'false');
    }
    var findInFlight = null;
    function find(query) {
      /* One click on the field raises focus AND click (below), and both open
         the list: the second call for the same query would fetch again and
         toast a second identical failure. The pair lands within a tick of
         each other, so a same-query call inside a short window is the same
         gesture, settled or not; a deliberate retry a moment later reloads. */
      if (findInFlight && findInFlight.query === query
          && Date.now() - findInFlight.at < 1000) return findInFlight.promise;
      wantedQuery = query;
      var promise = fetch((modal.dataset.entrySongsUrl || '/editor/entry/songs/')
                   + '?q=' + encodeURIComponent(query), { credentials: 'same-origin' })
        .then(function (response) {
          if (!response.ok) throw new Error('request-failed');
          return response.text();
        })
        .then(function (html) {
          /* A slow answer must not overwrite a newer one. */
          if (query !== wantedQuery) return;
          list.innerHTML = html;
          options = [].slice.call(list.querySelectorAll('[data-song]'));
          active = options.length ? 0 : -1;
          markActive();
          showMenu();
        }).catch(function () {
          if (feedback) feedback.showFailure('Could not load songs',
            'Song options could not be loaded. Try again.');
        });
      findInFlight = { query: query, promise: promise, at: Date.now() };
      return promise;
    }
    function currentVerseIds() {
      return [].slice.call(box.querySelectorAll('input[type=checkbox]:checked'))
        .map(function (input) { return input.value; });
    }
    function notifyVerseChange() {
      /* The checkboxes are the form's verse values; a programmatic render or
         All/Clear/drag commit has to look like a change to the Save gate and the
         rest of the form, which listen for the event rather than polling. */
      var form = box.closest('form');
      if (form) form.dispatchEvent(new Event('change', { bubbles: true }));
    }
    function choose(option) {
      if (!option) return;
      /* A same-song re-pick keeps the ticked IDs (filtered to the song's current
         verses when they arrive); a different song is a fresh pick at verse 1. */
      var keep = option.dataset.song === hidden.value ? currentVerseIds() : undefined;
      hidden.value = option.dataset.song;
      search.value = option.dataset.songLabel || option.dataset.songTitle || option.textContent.trim();
      list.innerHTML = '';
      options = [];
      active = -1;
      hideMenu();
      loadVerses(option.dataset.song, keep);
    }
    function loadVerses(songId, keepIds) {
      var pattern = modal.dataset.entrySongVersesUrl || '/editor/entry/song/0/verses/';
      return fetch(pattern.replace('/0/', '/' + songId + '/'), { credentials: 'same-origin' })
        .then(function (response) {
          if (!response.ok) throw new Error('request-failed');
          return response.json();
        })
        .then(function (data) {
          if (!data || !Array.isArray(data.verses)) throw new Error('unexpected');
          var verses = data.verses || [];
          if (keepIds) {
            var available = {};
            verses.forEach(function (verse) { available[String(verse.id)] = true; });
            keepIds = keepIds.filter(function (id) { return available[String(id)]; });
          }
          renderVerses(box, verses, keepIds);
          verseSummary(versesPicker, box, true);
          notifyVerseChange();
          return data;
        })
        .catch(function () {
          if (feedback) feedback.showFailure('Could not load song verses',
            'The selected song’s verses could not be loaded. Try again.');
        });
    }
    function allInputs() {
      return [].slice.call(box.querySelectorAll('input[type=checkbox]'));
    }
    function syncVerse() { verseSummary(versesPicker, box, !!hidden.value); }

    search.addEventListener('focus', function () {
      /* gaining focus selects the whole query, so typing starts a new search
         instead of appending to the stored song's label */
      window.setTimeout(function () {
        if (document.activeElement === search) search.select();
      }, 0);
      sheetFocusOnOpen = menu.hidden;
      if (sheetSearch) sheetSearch.value = '';
      if (suppressOpenOnFocus) return;      /* reopened by focus after Escape — stay closed */
      if (!list.innerHTML.trim() || mqNarrowPicker.matches) {
        find(mqNarrowPicker.matches ? '' : search.value.trim());
      } else showMenu();
    });
    /* As with the book field, the form can open with the search already focused,
       and then the first click raises no focus event. Click opens the list too. */
    search.addEventListener('click', function () {
      suppressOpenOnFocus = false;          /* a real click reopens the list */
      sheetFocusOnOpen = menu.hidden;
      if (sheetSearch) sheetSearch.value = '';
      if (!list.innerHTML.trim() || mqNarrowPicker.matches) {
        find(mqNarrowPicker.matches ? '' : search.value.trim());
      } else showMenu();
    });
    search.addEventListener('input', function () {
      suppressOpenOnFocus = false;
      if (sheetSearch) sheetSearch.value = search.value;
      window.clearTimeout(search.dataset.timer);
      search.dataset.timer = window.setTimeout(function () { find(search.value.trim()); }, 140);
    });
    search.addEventListener('keydown', function (event) {
      if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
        if (menu.hidden) { showMenu(); return; }
        event.preventDefault();
        active = Math.max(0, Math.min(options.length - 1,
          active + (event.key === 'ArrowDown' ? 1 : -1)));
        markActive();
      } else if (event.key === 'Enter' && !menu.hidden && active >= 0) {
        event.preventDefault();
        choose(options[active]);
      } else if (event.key === 'Tab' && !menu.hidden) {
        var tabbed = active >= 0 && options[active] ? options[active] : options[0];
        var form = search.closest('form');
        var panel = form && form.querySelector('[data-verse-panel]');
        var collapsed = !!(panel && panel.hidden);
        if (tabbed && panel && collapsed) {
          /* Choosing a song loads its verses, which reveals the verse panel
             after the fetch. The Tab that commits it must not land on the
             field after the panel (Cancel) while the panel is still hidden:
             wait for the panel and its All button, then put the ring there. */
          event.preventDefault();
          choose(tabbed);
          var tries = 0;
          var timer = window.setInterval(function () {
            tries += 1;
            if (!panel.hidden && panel.dataset.empty === 'true') {
              window.clearInterval(timer);
              tabToNextField(event, search, null);
              return;
            }
            var all = panel.querySelector('[data-verse-all]');
            /* Focus All even when every verse is ticked (it is aria-disabled but
               still a stop); the panel with no verses at all has no quick row. */
            if (!panel.hidden && panel.dataset.empty !== 'true' && all) {
              window.clearInterval(timer);
              all.focus();
              return;
            }
            if (tries > 25) {
              window.clearInterval(timer);
              tabToNextField(event, search, null);
            }
          }, 60);
          return;
        }
        tabToNextField(event, search, function () {
          if (tabbed) choose(tabbed);
        });
      } else if (event.key === 'Escape' && !menu.hidden) {
        /* Escape closes the list and sets suppressOpenOnFocus so a later focus
           does not reopen it (the verse All/Clear row stays clickable). */
        event.preventDefault();
        event.stopPropagation();
        suppressOpenOnFocus = true;
        hideMenu();
      }
    });
    list.addEventListener('click', function (event) {
      var option = event.target.closest('[data-song]');
      if (option) choose(option);
    });

    /* Verse tiles: native checkboxes stay the value carrier; a drag only previews. */
    box.addEventListener('change', function () {
      syncVerse();
      var form = box.closest('form');
      if (form) form.dispatchEvent(new Event('change', { bubbles: true }));
    });
    box.addEventListener('click', function (event) {
      if (!suppressClick) return;
      event.preventDefault();
      event.stopPropagation();
    }, true);
    box.addEventListener('pointerdown', function (event) {
      var tile = event.target.closest('.editor__verse-tile');
      if (!tile || event.button !== 0) return;
      var input = tile.querySelector('input[type=checkbox]');
      if (!input || input.disabled) return;
      var number = Number(input.dataset.number != null ? input.dataset.number : input.value);
      drag = { start: number, current: number, moved: false };
      document.addEventListener('pointermove', onDragMove);
      document.addEventListener('pointerup', onDragEnd);
      document.addEventListener('pointercancel', onDragEnd);
    });
    function onDragMove(event) {
      if (!drag) return;
      var hit = document.elementFromPoint(event.clientX, event.clientY);
      var tile = hit && hit.closest ? hit.closest('.editor__verse-tile') : null;
      if (!tile) return;
      var input = tile.querySelector('input[type=checkbox]');
      if (!input) return;
      var number = Number(input.dataset.number != null ? input.dataset.number : input.value);
      if (number === drag.current) return;
      drag.current = number;
      drag.moved = true;
      var lo = Math.min(drag.start, number), hi = Math.max(drag.start, number);
      [].forEach.call(box.querySelectorAll('.editor__verse-tile'), function (item) {
        var inputInside = item.querySelector('input[type=checkbox]');
        var n = Number(inputInside.dataset.number != null ? inputInside.dataset.number : inputInside.value);
        item.classList.toggle('is-preview', n >= lo && n <= hi);
      });
      var preview = 'Preview: Bait ' + lo + (hi === lo ? '' : '\u2013' + hi) + ' \u00b7 release to keep';
      var readout = scope.querySelector('[data-verse-readout]');
      if (readout) readout.textContent = preview;
      var summary = versesPicker && versesPicker.querySelector('[data-verses-summary]');
      if (summary) summary.textContent = preview;
    }
    function onDragEnd() {
      if (!drag) return;
      var finished = drag;
      drag = null;
      document.removeEventListener('pointermove', onDragMove);
      document.removeEventListener('pointerup', onDragEnd);
      document.removeEventListener('pointercancel', onDragEnd);
      var lo = Math.min(finished.start, finished.current);
      var hi = Math.max(finished.start, finished.current);
      if (finished.moved) {
        suppressClick = true;
        window.setTimeout(function () { suppressClick = false; }, 0);
        allInputs().forEach(function (input) {
          var n = Number(input.dataset.number != null ? input.dataset.number : input.value);
          if (n >= lo && n <= hi) input.checked = true;
        });
      }
      [].forEach.call(box.querySelectorAll('.editor__verse-tile'), function (item) {
        item.classList.remove('is-preview');
      });
      syncVerse();
      notifyVerseChange();
    }

    var allButton = scope.querySelector('[data-verse-all]');
    var clearButton = scope.querySelector('[data-verse-clear]');
    if (allButton) allButton.addEventListener('click', function () {
      if (allButton.getAttribute('aria-disabled') === 'true') return;
      allInputs().forEach(function (input) { input.checked = true; });
      syncVerse();
      notifyVerseChange();
    });
    if (clearButton) clearButton.addEventListener('click', function () {
      if (clearButton.getAttribute('aria-disabled') === 'true') return;
      allInputs().forEach(function (input) { input.checked = false; });
      syncVerse();
      notifyVerseChange();
    });
    syncVerse();                       /* editing: the boxes are already there */
    /* Add opens ready to type; Edit opens on the entry, not on the picker — focusing
       it there would pop the results list the operator did not ask for (spec 210). */
    var mode = search.form && search.form.dataset.entryMode;
    if (mode !== 'edit') window.setTimeout(function () { search.focus(); }, 0);
  }

  /* ---------- the text form's Save guard ------------------------------------ */

  function wireTextSave(scope) {
    /* Spec 287: a note's single-line text field takes the same save gate. */
    var forms = scope.querySelectorAll('[data-entry-form="text"], [data-entry-form="note"]');
    Array.prototype.forEach.call(forms, function (form) {
      var area = form.querySelector('textarea[name=text], input[name=text]');
      var save = form.querySelector('.editor__save');
      if (!area || !save) return;
      function sync() { save.disabled = area.value.trim() === ''; }
      area.addEventListener('input', sync);
      sync();
    });
  }

  /* One Save gate per required-field rule: `test` is re-run on every input/change
     and the primary action follows it. The entry forms name the fields they need
     (the pickers write the hidden selects; the verses are checkboxes), so the
     rule is read from the same controls the form submits. */
  function entryRequired(form, test) {
    var save = form.querySelector('.editor__save');
    if (!save) return;
    function sync() { save.disabled = !test(); }
    form.addEventListener('input', sync);
    form.addEventListener('change', sync);
    sync();
  }

  /* spec: a passage needs a book, a chapter and a starting verse (the ending is
     optional). All three land in the hidden selects the pickers write. */
  function wireScriptureSave(scope) {
    Array.prototype.forEach.call(
      scope.querySelectorAll('form[data-entry-form="scripture"]'), function (form) {
        var value = function (name) {
          var field = form.querySelector('[name="' + name + '"]');
          return !!(field && field.value);
        };
        entryRequired(form, function () {
          return value('book_translation') && value('chapter') && value('verse_start');
        });
      });
  }

  /* spec: a song entry needs a song and at least one verse of it. */
  function wireSongSave(scope) {
    Array.prototype.forEach.call(
      scope.querySelectorAll('form[data-entry-form="song"]'), function (form) {
        var song = form.querySelector('[name="song"]');
        entryRequired(form, function () {
          return !!(song && song.value)
            && form.querySelectorAll('[name="verses"]:checked').length > 0;
        });
      });
  }

  /* The legacy row form (spec 007): a text row needs its text; an end-of-section
     note holds none, so it has no required field and stays enabled. */
  function wireLegacySave(scope) {
    Array.prototype.forEach.call(
      scope.querySelectorAll('form[data-old-item-form="text"]'), function (form) {
        var text = form.querySelector('[name="text"]');
        if (!text) return;
        entryRequired(form, function () { return text.value.trim() !== ''; });
      });
  }

  function wireScreenMode(scope) {
    var switcher = scope.querySelector('[data-create-screen-mode]');
    if (!switcher) return;
    var field = scope.querySelector('[name="default_screen_mode"]');
    var help = scope.querySelector('[data-create-mode-help]');
    switcher.addEventListener('click', function (event) {
      var button = event.target.closest('[data-create-mode]');
      if (!button || !switcher.contains(button)) return;
      field.value = button.dataset.createMode;
      switcher.dataset.selected = field.value;
      switcher.querySelectorAll('[data-create-mode]').forEach(function (option) {
        option.setAttribute('aria-pressed', option === button ? 'true' : 'false');
      });
      help.textContent = field.value === 'single_screen'
        ? 'One fitted screen by default' : 'Two lines per screen by default';
    });
  }

  /* ---------- the form's Preview control ------------------------------------ */

  function escapeHtml(value) {
    return String(value == null ? '' : value)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;').replace(/'/g, '&#39;');
  }

  function previewField(form, name) {
    var field = form.querySelector('[name="' + name + '"]');
    return field ? field.value : '';
  }

  /* The values the preview endpoint needs, read from the same controls the form
     submits (the pickers write hidden selects, the verses are checkboxes). */
  function previewPayload(form) {
    var kind = form.dataset.entryForm;
    if (kind === 'text') {
      return {kind: 'text', entry: form.dataset.entryId || '',
        title: previewField(form, 'title'),
        text: previewField(form, 'text'),
        default_screen_mode: previewField(form, 'default_screen_mode') || 'multi_line'};
    }
    if (kind === 'scripture') {
      return {kind: 'scripture', entry: form.dataset.entryId || '',
        book_translation: previewField(form, 'book_translation'),
        chapter: previewField(form, 'chapter'),
        verse_start: previewField(form, 'verse_start'),
        verse_end: previewField(form, 'verse_end')};
    }
    if (kind === 'song') {
      return {kind: 'song', entry: form.dataset.entryId || '',
        song: previewField(form, 'song'),
        verses: [].map.call(form.querySelectorAll('[name="verses"]:checked'), function (input) {
          return input.value;
        })};
    }
    if (kind === 'note') {
      return {kind: 'note', entry: form.dataset.entryId || '',
        text: previewField(form, 'text')};
    }
    return null;
  }

  /* Media has no server-side copy until the save imports it, so the markup is
     built here from the file or library item the form holds (spec 280). */
  function mediaPreviewMarkup(form, entry) {
    entry = entry || (window.gkpsMediaEntry && window.gkpsMediaEntry.source(form));
    if (!entry) return '';
    var label = window.gkpsMediaEntry.label(entry.family) || 'Media';
    var title = entry.filename || entry.title || label;
    var inline = entry.mode === 'blob';
    var attribute = inline ? ' data-preview-inline="true"' : '';
    var head = '<p class="preview__ref">' + escapeHtml(title) + '</p>';
    if (entry.family === 'slides' && inline) {
      return head
        + '<div class="preview__media-note" role="status"><span>'
        + 'Slides chosen for this entry will render here once the file is saved to the Media Library.</span></div>';
    }
    if (entry.family === 'image') {
      return head
        + '<div class="preview__image" data-preview-image="' + escapeHtml(entry.source) + '"' + attribute + '>'
        + '<img alt="' + escapeHtml(title) + '" hidden>'
        + '<div class="preview__image-unavailable" role="status">'
        + '<svg viewBox="0 0 48 48" aria-hidden="true"><rect x="7" y="9" width="34" height="29" rx="3"/><circle cx="17" cy="19" r="2.5"/><path d="m10 34 9-9 6 6 5-5 9 9M12 5l24 38"/></svg>'
        + '<span>Image unavailable on this computer</span></div></div>';
    }
    if (entry.family === 'audio') {
      return head
        + '<div class="preview__audio" data-preview-audio="' + escapeHtml(entry.source) + '"' + attribute + '>'
        + '<div class="audio-player" hidden>'
        + '<button type="button" class="audio-player__play" data-audio-play aria-label="Play audio"></button>'
        + '<div class="audio-player__timeline">'
        + '<div class="audio-player__filename">' + escapeHtml(title) + '</div>'
        + '<input class="audio-player__seek" data-audio-seek type="range" min="0" max="1" value="0" step="0.1" aria-label="Seek audio">'
        + '<div class="audio-player__times"><span data-audio-elapsed>0:00</span><span class="audio-player__separator">/</span><span data-audio-total>0:00</span></div>'
        + '</div></div>'
        + '<div class="preview__audio-unavailable" role="status" hidden>'
        + '<svg viewBox="0 0 48 48" aria-hidden="true"><rect x="7" y="9" width="34" height="29" rx="3"/><path d="m12 5 24 38M19 18v13m0-13 12-3v13m-12 3c-6 0-6 7 0 7s6-7 0-7m12-3c-6 0-6 7 0 7s6-7 0-7"/></svg>'
        + '<span>Audio unavailable on this computer</span></div></div>';
    }
    if (entry.family === 'video') {
      return head
        + '<div class="preview__video" data-preview-video="' + escapeHtml(entry.source) + '"' + attribute + '>'
        + '<div class="preview__video-frame">'
        + '<video class="preview__video-element" playsinline preload="metadata" hidden></video>'
        + '<button type="button" class="preview__video-overlay-play" data-video-play aria-label="Play video"></button>'
        + '</div>'
        + '<div class="preview__video-controls">'
        + '<button type="button" class="preview__video-play" data-video-play aria-label="Play video"></button>'
        + '<input class="preview__video-seek" data-video-seek type="range" min="0" max="1" value="0" step="0.1" aria-label="Seek video">'
        + '</div>'
        + '<div class="preview__video-meta"><span class="preview__video-filename">' + escapeHtml(title) + '</span><span><span data-video-elapsed>0:00</span> / <span data-video-total>0:00</span></span></div>'
        + '</div>'
        + '<div class="preview__video-unavailable" role="status" hidden>'
        + '<svg viewBox="0 0 48 48" aria-hidden="true"><rect x="7" y="9" width="34" height="29" rx="3"/><path d="m20 17 12 7-12 7zM12 5l24 38"/></svg>'
        + '<span>Video unavailable on this computer</span></div>';
    }
    if (entry.family === 'pdf') {
      return head
        + '<div class="preview__pdf" data-preview-pdf="' + escapeHtml(entry.source) + '"' + attribute + '>'
        + '<div class="preview__pdf-page"><canvas aria-label="PDF page"></canvas></div>'
        + '<div class="preview__pdf-controls" hidden><button type="button" data-pdf-prev aria-label="Previous PDF page">←</button><span data-pdf-count aria-live="polite"></span><button type="button" data-pdf-next aria-label="Next PDF page">→</button></div>'
        + '<div class="preview__pdf-unavailable" role="status" hidden><svg viewBox="0 0 48 48" aria-hidden="true"><path d="M11 4h17l9 9v27H11a3 3 0 0 1-3-3V7a3 3 0 0 1 3-3zM28 4v9h9M15 23h15M12 6l27 36"/></svg><span>PDF unavailable on this computer</span></div>'
        + '</div>';
    }
    if (entry.family === 'slides') {
      if (entry.mode === 'blob') {
        return head
          + '<div class="preview__media-note" role="status"><span>'
          + 'Slides chosen for this entry will render here once the file is saved to the Media Library.</span></div>';
      }
      return head
        + '<div class="preview__pdf" data-preview-slides="' + escapeHtml(entry.source) + '">'
        + '<div class="preview__pdf-preparing" role="status">Preparing slides…</div>'
        + '<div class="preview__pdf-page"><canvas aria-label="PowerPoint slide"></canvas></div>'
        + '<div class="preview__pdf-controls" hidden><button type="button" data-pdf-prev aria-label="Previous slide">←</button><span data-pdf-count aria-live="polite"></span><button type="button" data-pdf-next aria-label="Next slide">→</button></div>'
        + '<div class="preview__pdf-unavailable" role="status" hidden><svg viewBox="0 0 48 48" aria-hidden="true"><rect x="7" y="7" width="34" height="34" rx="3"/><path d="M13 15h22M13 33h22M17 25l5-5 4 4 5-5M12 5l27 38"/></svg><span>PowerPoint unavailable on this computer</span></div>'
        + '</div>';
    }
    return '';
  }

  function previewStatus(form) {
    return form.querySelector('[data-preview-status]');
  }

  function showPreviewStatus(form, message) {
    var status = previewStatus(form);
    if (!status) return;
    status.textContent = message || '';
    status.hidden = !message;
  }

  async function openFormPreview(form, button) {
    showPreviewStatus(form, '');
    var kind = form.dataset.entryForm;
    if (kind === 'media') {
      var entry = window.gkpsMediaEntry && window.gkpsMediaEntry.previewEntry
        ? await window.gkpsMediaEntry.previewEntry(form)
        : (window.gkpsMediaEntry && window.gkpsMediaEntry.source(form));
      var markup = mediaPreviewMarkup(form, entry);
      if (!markup) { showPreviewStatus(form, 'Choose a file to preview.'); return; }
      window.gkpsPreview.open(markup, button, false);
      return;
    }
    fetch('/editor/entry/preview/', {
      method: 'POST',
      credentials: 'same-origin',
      headers: {'Content-Type': 'application/json', 'X-CSRFToken': csrf(), 'X-Requested-With': 'fetch'},
      body: JSON.stringify(previewPayload(form))
    }).then(function (response) {
      if (!response.ok) throw new Error('HTTP ' + response.status);
      return response.text();
    }).then(function (html) {
      window.gkpsPreview.open(html, button, false);
    }).catch(function () {
      showPreviewStatus(form, 'The preview could not be opened. Your entry was not changed.');
    });
  }

  function wireEntryPreview(scope) {
    Array.prototype.forEach.call(scope.querySelectorAll('form[data-entry-form]'), function (form) {
      var button = form.querySelector('[data-entry-preview]');
      var save = form.querySelector('.editor__save');
      if (!button || !save) return;
      function sync() {
        button.disabled = save.disabled;
        if (button.disabled) showPreviewStatus(form, '');
      }
      form.addEventListener('input', sync);
      form.addEventListener('change', sync);
      sync();
      button.addEventListener('click', function (event) {
        if (button.disabled) return;
        event.preventDefault();
        openFormPreview(form, button);
      });
    });
  }

  function wire(scope, options) {
    wirePickerMenus(scope);
    wireScripture(scope, options);
    wireSongPicker(scope);
    wireTextSave(scope);
    wireScriptureSave(scope);
    wireSongSave(scope);
    wireLegacySave(scope);
    wireScreenMode(scope);
    if (window.gkpsMediaEntry) window.gkpsMediaEntry.wire(scope);
    wireEntryPreview(scope);
  }

  /* editors.js swaps the form back in after a 400; that copy needs wiring too. */
  document.addEventListener('editor:rendered', function () { wire(content); });

  /* ---------- the delete confirmation --------------------------------------- */

  /* Spec 310: before a delete lands, snapshot the entry's edit form and its
     stage seam so history.js can recreate it on undo. Best-effort: any
     failure just leaves the delete unrecorded. Legacy rows recreate through
     the old-item create endpoint (spec 311). */
  function historyPairsFromParsedForm(doc) {
    var form = doc.querySelector('form');
    if (!form) return [];
    var pairs = [];
    try {
      new FormData(form).forEach(function (value, name) {
        if (name === 'expected_version' || name === 'expected_parent_version') return;
        if (typeof File !== 'undefined' && value instanceof File && value.size === 0) return;
        pairs.push([name, value]);
      });
    } catch (error) { /* detached-form capture is best-effort */ }
    /* The media form's kind input is disabled, so FormData omits it — but a
       create replay needs it (entry_save 404s without a kind). */
    var kindEl = form.querySelector('[name="kind"]');
    if (kindEl && kindEl.value && !pairs.some(function (p) { return p[0] === 'kind'; })) {
      pairs.push(['kind', kindEl.value]);
    }
    return pairs;
  }
  function historySeamFor(id) {
    var readBody = document.getElementById('readBody');
    var el = document.querySelector(
      '[data-entry-pk="' + id + '"], [data-old-item-pk="' + id + '"]');
    if (!readBody || !el) return 'start';
    var node = el;
    while (node && node.parentNode !== readBody) node = node.parentNode;
    if (!node) return 'start';
    var prev = node.previousElementSibling;
    while (prev) {
      if (prev.dataset && prev.dataset.entryPk) return 'e' + prev.dataset.entryPk;
      if (prev.dataset && prev.dataset.oldItemPk) return 'l' + prev.dataset.oldItemPk;
      prev = prev.previousElementSibling;
    }
    return 'start';
  }
  function captureDeleteForHistory(id, oldItem) {
    var read = document.getElementById('read');
    var tatibId = read ? read.dataset.pageId : '';
    if (oldItem) {
      var legacyCreateUrl = (modal.dataset.oldItemSaveNewUrl || '/editor/item/new/save/')
        + (tatibId ? '?tatib=' + encodeURIComponent(tatibId) : '');
      var legacyFormUrl = oldItemEditUrl(id);
      return fetch(legacyFormUrl, {
        credentials: 'same-origin', headers: { 'X-Requested-With': 'fetch' }
      }).then(function (response) {
        if (!response.ok) throw new Error('history capture failed');
        return response.text();
      }).then(function (html) {
        return {
          op: 'delete', label: 'delete row', targetKind: 'old-item', targetId: id,
          saveUrl: legacyCreateUrl, getUrl: legacyFormUrl,
          deleteUrl: (modal.dataset.oldItemDeleteUrl || '/editor/item/0/delete/')
            .replace('/0/', '/' + id + '/'),
          before: historyPairsFromParsedForm(new DOMParser().parseFromString(html, 'text/html')),
          seam: historySeamFor(id),
        };
      }).catch(function () { return null; });
    }
    var createUrl = (modal.dataset.entrySaveNewUrl || '/editor/entry/new/save/')
      + (tatibId ? '?tatib=' + encodeURIComponent(tatibId) : '');
    var editFormUrl = editUrl(id);
    function fieldsFor(pk) {
      return fetch(editUrl(pk), { credentials: 'same-origin', headers: { 'X-Requested-With': 'fetch' } })
        .then(function (response) {
          if (!response.ok) throw new Error('history capture failed');
          return response.text();
        })
        .then(function (html) {
          return historyPairsFromParsedForm(new DOMParser().parseFromString(html, 'text/html'));
        });
    }
    var el = document.querySelector('[data-entry-pk="' + id + '"]');
    var optionEls = el ? [].slice.call(el.querySelectorAll('[data-option-of="' + id + '"]')) : [];
    var chain = fieldsFor(id).then(function (fields) {
      if (!optionEls.length) return { fields: fields, members: null };
      var seq = Promise.resolve([{ targetId: id, fields: fields }]);
      optionEls.forEach(function (opt) {
        seq = seq.then(function (acc) {
          return fieldsFor(opt.dataset.entryPk).then(function (f) {
            acc.push({ targetId: Number(opt.dataset.entryPk), fields: f });
            return acc;
          });
        });
      });
      return seq.then(function (members) { return { fields: fields, members: members }; });
    });
    return chain.then(function (cap) {
      return {
        op: 'delete', label: 'delete entry', targetKind: 'entry', targetId: id,
        saveUrl: createUrl, getUrl: editFormUrl,
        deleteUrl: (modal.dataset.entryDeleteUrl || '/editor/entry/0/delete/').replace('/0/', '/' + id + '/'),
        before: cap.fields, seam: historySeamFor(id), members: cap.members,
      };
    }).catch(function () { return null; });
  }

  function confirmDelete(id, oldItem) {
    var historyCapture = Promise.resolve(null);
    try { historyCapture = captureDeleteForHistory(id, oldItem); } catch (error) { /* best-effort (spec 310) */ }
    var capturedForHistory = null;
    historyCapture.then(function (cap) { capturedForHistory = cap; });
    announce('');
    content.innerHTML =
      '<div class="editor__confirm editor__confirm--entry">'
      + '<h3 class="editor__confirm-title">Delete this ' + (oldItem ? 'row' : 'entry') + '?</h3>'
      + '<p class="confirm__lead">The service order stays as it was otherwise; only this item goes.</p>'
      + '<div class="editor__actions">'
      + '<button type="button" class="editor__cancel" data-editor-close>Cancel</button>'
      + '<button type="button" class="editor__danger editor__danger--confirm" data-confirm-delete data-enter-delete>Delete '
      + (oldItem ? 'row' : 'entry') + '</button>'
      + '</div></div>';
    if (!modal.open) modal.showModal();
    markOrigin();
    var deleteButton = content.querySelector('[data-confirm-delete]');
    var deleting = false;
    deleteButton.addEventListener('click', function () {
      if (deleting || deleteButton.disabled || (feedback && feedback.isDialogBusy(modal))) return;
      deleting = true;
      var preserveKeyboardFocus = keyboardOpened;
      var pattern = oldItem
        ? (modal.dataset.oldItemDeleteUrl || '/editor/item/0/delete/')
        : (modal.dataset.entryDeleteUrl || '/editor/entry/0/delete/');
      var label = oldItem ? 'row' : 'entry';
      var action = feedback && feedback.beginAction({
        pendingTitle: 'Deleting ' + label + '…',
        successTitle: label.charAt(0).toUpperCase() + label.slice(1) + ' deleted',
        failureTitle: 'Could not delete ' + label,
        failureMessage: 'Your change was not saved. Try again.'
      });
      announce('');
      var release = feedback ? feedback.setDialogBusy(modal) : null;
      deleteButton.disabled = true;
      Promise.resolve(historyCapture).then(function () {
        return fetch(pattern.replace('/0/', '/' + id + '/'), {
          method: 'POST', credentials: 'same-origin',
          headers: { 'X-Requested-With': 'fetch', 'X-CSRFToken': csrf() }
        });
      }).then(function (response) {
        if (!response.ok) throw new Error('HTTP ' + response.status);
        var focus = targetAfterDelete(id, oldItem);
        var savedEvent = new CustomEvent('editor:saved', {
          detail: {
            id: id,
            kind: oldItem ? 'old-item' : 'entry',
            focusKind: focus.kind,
            focusId: focus.id,
            deferFocus: true,
            noLocationFallback: true
          }
        });
        document.dispatchEvent(savedEvent);
        if (capturedForHistory) {
          document.dispatchEvent(new CustomEvent('history:record', { detail: capturedForHistory }));
        }
        return Promise.resolve(savedEvent.detail.viewUpdate).catch(function () { return false; })
          .then(function (updated) { return {focus: focus, updated: updated === true}; });
      }).then(function (result) {
        if (!result.updated) {
          try { removeDeletedLocally(id, oldItem); }
          catch (error) { if (window.console && console.error) console.error(error); }
          if (action) action.failure(
            'The deletion succeeded, but the latest view could not be verified.',
            'Deleted, but latest view could not be verified');
        } else if (action) {
          action.success();
        }
        if (release) { release(); release = null; }
        close();
        focusAfterDelete(result.focus, preserveKeyboardFocus);
      }).catch(function () {
        announce('');
        if (action) action.failure();
        deleting = false;
        if (release) { release(); release = null; }
        /* The accept stays disabled until this confirmation is closed. The
           next confirmDelete() builds a fresh, enabled button (spec 291). */
        deleteButton.disabled = true;
      });
    });
  }

  /* The fill-in / choice modal's four kind chips (spec 167). */
  document.addEventListener('click', function (event) {
    var chip = event.target.closest('[data-slot-kind]');
    if (!chip) return;
    var group = chip.closest('[data-slot-kinds]');
    if (!group) return;
    Array.prototype.forEach.call(group.querySelectorAll('[data-slot-kind]'), function (button) {
      button.setAttribute('aria-pressed', String(button === chip));
    });
    var field = group.closest('form').querySelector('input[name="fill_kind"]');
    if (field) field.value = chip.dataset.slotKind;
  });

  document.addEventListener('click', function (event) {
    /* Spec 026: projecting no longer refuses an entry write. The operator keeps working
       while a Tata Ibadah is on screen, and the display follows every change. */
    var oldDel = event.target.closest('[data-old-item-delete]');
    if (oldDel && !oldDel.disabled) {
      event.preventDefault();
      trigger = oldDel;
      keyboardOpened = event.detail === 0;
      confirmDelete(oldDel.dataset.oldItemDelete, true);
      return;
    }
    var oldEdit = event.target.closest('[data-old-item-edit]');
    if (oldEdit && !oldEdit.disabled) {
      if (!window.gkpsEditorLoadForm.canOpen()) return;
      event.preventDefault();
      trigger = oldEdit;
      keyboardOpened = event.detail === 0;
      load(oldItemEditUrl(oldEdit.dataset.oldItemEdit), 'Edit row');
      return;
    }
    var del = event.target.closest('[data-entry-delete]');
    if (del && !del.disabled) {
      event.preventDefault();
      trigger = del;
      keyboardOpened = event.detail === 0;
      confirmDelete(del.dataset.entryDelete);
      return;
    }
    var edit = event.target.closest('[data-entry-edit]');
    if (edit && !edit.disabled) {
      if (!window.gkpsEditorLoadForm.canOpen()) return;
      event.preventDefault();
      trigger = edit;
      keyboardOpened = event.detail === 0;
      load(editUrl(edit.dataset.entryEdit), 'Edit entry');
      return;
    }
    var addOption = event.target.closest('[data-add-option]');
    if (addOption && !addOption.disabled) {
      /* A choice's own Add option (spec 167): the kind comes from the choice, and the
         parent travels in the URL so the saved entry lands under it. */
      if (!window.gkpsEditorLoadForm.canOpen()) return;
      event.preventDefault();
      trigger = addOption;
      keyboardOpened = event.detail === 0;
      load(newUrl(addOption.dataset.addOptionKind, addOption.dataset.entryTatib, '',
                  addOption.dataset.addOption), 'Add option');
      return;
    }
    var opener = event.target.closest('[data-entry-open]');
    if (!opener || opener.disabled) return;
    if (!window.gkpsEditorLoadForm.canOpen()) return;
    event.preventDefault();
    var row = opener.closest('[data-entry-after]');
    var after = row ? row.dataset.entryAfter
                    : (opener.closest('[data-entry-start]') ? 'start' : '');
    trigger = opener;
    keyboardOpened = false;
    var titles = { scripture: 'Add Passage', song: 'Add Song', text: 'Add Text', media: 'Add Media',
                   fill_in: 'Add fill-in', choice: 'Add choice' };
    load(newUrl(opener.dataset.entryOpen, opener.dataset.entryTatib, after),
      titles[opener.dataset.entryOpen] || 'Add entry');
  });

  /* ---------- phone stage: tap-to-sheet + plus seams (spec 296, US5) ------
     At ≤720px the floating entry cluster and seam bars are not drawn; tapping
     an entry body opens the shared sheet with that entry's own actions (the
     title link keeps its jump), and each seam's ＋ row opens the add sheet
     listing that seam's kinds. Actions click the existing buttons, so every
     flow (editor, preview, delete, insertion) is today's. */
  var mqNarrowStage = window.matchMedia('(max-width: 720px)');
  /* Each add row carries its kind's own glyph (owner review) — the same
     paths the stage kind marks and the empty-service tiles draw. */
  var KIND_ICONS = {
    text: '<path d="M4.5 6.5h15M4.5 12h15M4.5 17.5h9"/>',
    song: '<path d="M9 17.4V5.6l10.2-2v11.6"/><circle cx="6.7" cy="17.4" r="2.4"/><circle cx="16.9" cy="15.2" r="2.4"/>',
    scripture: '<path d="M12 9.6c-1.6-1.3-3.8-1.9-6.9-1.7v10.4c3.1-.2 5.3.4 6.9 1.7 1.6-1.3 3.8-1.9 6.9-1.7V7.9c-3.1-.2-5.3.4-6.9 1.7z"/><path d="M12 9.6v10.4"/><path d="M12 2.6v4.6M10.1 4.5h3.8"/>',
    media: '<rect x="3.2" y="5.2" width="17.6" height="13.6" rx="2.4"/><path d="M10.4 9.2v5.6l4.6-2.8z"/>',
    note: '<path d="M5 3.5h10.5L19 7v13.5H5z"/><path d="M15.3 3.5V7H19"/><path d="M8.2 11h7.6M8.2 14.8h5.2"/>',
    fill_in: '<rect x="3.4" y="3.4" width="17.2" height="17.2" rx="3" stroke-dasharray="3 2.4"/><path d="M12 8.2v7.6M8.2 12h7.6"/>',
    choice: '<rect x="3.4" y="3.4" width="17.2" height="17.2" rx="3" stroke-dasharray="3 2.4"/><circle cx="12" cy="12" r="3.4"/>'
  };
  document.addEventListener('click', function (event) {
    if (!mqNarrowStage.matches || !window.gkpsSheet) return;
    var plus = event.target.closest && event.target.closest('[data-entry-plus]');
    if (plus) {
      var seam = plus.closest('.entry__add, .entry__start');
      var kindBtns = seam ? seam.querySelectorAll(
        '.entry__add-inner .entry__add-btn, .entry__start-inner .entry__add-btn') : [];
      if (!kindBtns.length) return;
      var addActions = [].slice.call(kindBtns).map(function (btn) {
        return {
          kind: 'add',
          label: btn.textContent.trim().replace(/^\+/, '').trim(),
          iconSvg: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" ' +
            'stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' +
            (KIND_ICONS[btn.dataset.entryOpen] || '<path d="M12 5v14M5 12h14"/>') + '</svg>',
          run: function () { btn.click(); }
        };
      });
      window.gkpsSheet.open({title: 'Add an entry', actions: addActions, opener: plus});
      return;
    }
    if (event.target.closest && event.target.closest(
        'a, button, input, select, textarea, [contenteditable="true"]')) return;
    var item = event.target.closest && event.target.closest('.tatib__item, .tatib__eos');
    if (!item) return;
    var acts = item.querySelector(':scope > .entry__acts');
    if (!acts) return;
    var ctrlBtns = acts.querySelectorAll('button');
    if (!ctrlBtns.length) return;
    var head = item.querySelector('.read__sec, .slot__kind');
    var entryActions = [].slice.call(ctrlBtns).map(function (btn) {
      var labEl = btn.querySelector('.entry__ctrl-label');
      var svg = btn.querySelector('svg');
      return {
        kind: 'entry',
        danger: btn.classList.contains('entry__ctrl--danger'),
        label: labEl ? labEl.textContent.trim() : (btn.getAttribute('aria-label') || 'Action'),
        iconSvg: svg ? svg.outerHTML : '',
        run: function () { btn.click(); }
      };
    });
    /* The title's jump rides along as the sheet's first action (owner
       review: at phone width the title itself is inert, tapping anywhere
       on the entry opens this sheet). */
    var jumpAnchor = item.querySelector('.entry__jump');
    if (jumpAnchor) {
      entryActions.unshift({
        kind: 'jump',
        label: item.classList.contains('tatib__item--song') ? 'Open song'
          : item.classList.contains('tatib__item--scripture') ? 'Open passage'
          : (jumpAnchor.getAttribute('aria-label') || 'Open entry'),
        iconSvg: '<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" ' +
          'stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' +
          '<path d="M3.5 10h12M11 4.5 16.5 10 11 15.5"/></svg>',
        run: function () { jumpAnchor.click(); }
      });
    }
    var subEl = item.querySelector(':scope > .read__sub');
    window.gkpsSheet.open({
      title: head ? head.textContent.trim() : 'Entry',
      sub: subEl ? subEl.textContent.trim() : '',
      actions: entryActions, opener: item
    });
  });

  /* ---------- a hovered item reveals its neighbouring add rows (spec 037) ----
     CSS cannot reach a preceding sibling, so the pair of add rows around the row
     under the pointer (or holding keyboard focus) is revealed here. Hovering an add
     row itself reveals only that row (spec 036): the item is not hovered then. The
     first item's "above" row is the start bar: it collapses and reveals like the
     other rows (spec 055), through the first block's hover or focus.
     A reveal can also MOVE the item (spec 052): the row above it expands in flow
     and pushes a short item -- the 2px section break most of all -- out from under
     a stationary pointer. Dropping the reveal there would collapse the row, slide
     the item back, reveal again, and oscillate forever. The pointer's coordinates
     tell the two cases apart: a mouseout at the exact coordinates of the mouseover
     that revealed the rows is the layout moving under a still pointer, not the
     pointer leaving -- the rows stay open, and the pointer is on the row that just
     opened for them. */
  var poised = null;                    // {item, x, y} of the last hovered item

  /* A row is an add row or the start bar (spec 055). The bar precedes the first
     block, so CSS alone cannot reveal it; it joins the same `is-revealed` scheme. */
  function isRow(node) {
    return node && node.classList && (node.classList.contains('entry__add') ||
      node.classList.contains('entry__start'));
  }

  /* A row gives back the height it takes (spec 142). Opened, it draws its buttons in
     the empty air the two neighbouring entries already leave — 8px of padding on each
     side — instead of borrowing from the page: no padding of its own and -7.8px of
     margin on each side, so its 27.6px of buttons nets the 12px the resting band
     already occupied. Nothing above it, below it, or under the pointer moves. */
  function neighboursOf(item) {
    return [item.previousElementSibling, item.nextElementSibling].filter(isRow);
  }

  function revealNeighbours(item, on) {
    neighboursOf(item).forEach(function (row) {
      row.classList.toggle('is-revealed', on);
    });
  }

  function hideAllRows() {
    var rows = document.querySelectorAll('.entry__add.is-revealed, .entry__start.is-revealed');
    Array.prototype.forEach.call(rows, function (row) {
      row.classList.remove('is-revealed');
    });
  }

  function itemOf(node) {
    return node && node.closest ? node.closest('.tatib__item, .tatib__eos') : null;
  }

  document.addEventListener('mouseover', function (event) {
    var item = itemOf(event.target);
    if (item) {
      poised = {item: item, x: event.clientX, y: event.clientY};
      revealNeighbours(item, true);
      return;
    }
    // Not on an item: unless the pointer is on one of the revealed rows, nothing
    // is hovered any more -- every reveal is dropped (moving onto a bar shows
    // only that bar, spec 036; moving off the group closes all of them).
    var row = event.target.closest ? event.target.closest('.entry__add, .entry__start') : null;
    if (!row) hideAllRows();
  });
  document.addEventListener('mouseout', function (event) {
    var item = itemOf(event.target);
    if (!item || item.contains(event.relatedTarget)) return;
    if (poised && poised.item === item &&
        event.clientX === poised.x && event.clientY === poised.y) return;
    revealNeighbours(item, false);
  });
  document.addEventListener('focusin', function (event) {
    var item = itemOf(event.target);
    if (item) revealNeighbours(item, true);
  });
  document.addEventListener('focusout', function (event) {
    var item = itemOf(event.target);
    if (!item || item.contains(event.relatedTarget)) return;
    revealNeighbours(item, false);
  });
})();
