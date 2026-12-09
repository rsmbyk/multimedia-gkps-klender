/* Enter takes the primary action of the open modal/dialog.
   - A confirmation dialog/layer (leave / copy / copy-leave / generate confirm or
     leave / preview screen-mode switch) -> its primary button, wherever focus sits
     (the focused button may be the secondary).
   - A text or file field of a form inside a modal -> the modal's primary (the
     entry form's Save, or the generate modal's Next/Create).
   The delete confirmation keeps enter-delete.js (spec 256); picker menus own their
   Enter (pick the option); textareas keep their newline. */
(function () {
  'use strict';

  function usable(button) {
    return !!button && !button.disabled
      && !button.classList.contains('disabled')
      && button.getAttribute('aria-disabled') !== 'true'
      && button.getClientRects().length > 0;
  }

  function popoverIsOpen(layer) {
    if (!layer) return false;
    if (typeof layer.showPopover === 'function') return layer.matches(':popover-open');
    return !layer.hidden;
  }

  function confirmationPrimary() {
    var leave = document.getElementById('editorLeaveDialog');
    if (leave && leave.open) {
      var b = leave.querySelector('[data-leave-accept]');
      if (usable(b)) return b;
    }
    /* The copy-leave guard sits on top of the copy dialog, so it wins when open. */
    var copyLeave = document.querySelector('[data-copy-leave]');
    if (copyLeave && copyLeave.open) {
      var leaveCopy = copyLeave.querySelector('[data-copy-leave-accept]');
      if (usable(leaveCopy)) return leaveCopy;
    }
    var copy = document.querySelector('.editor__copy-dialog[data-copy-confirm]');
    if (copy && copy.open) {
      var c = copy.querySelector('[data-copy-accept]');
      if (usable(c)) return c;
    }
    var gen = document.getElementById('generateModal');
    if (gen && gen.open) {
      var confirm = gen.querySelector('[data-generate-confirm]:not([hidden])');
      if (confirm) {
        var a = confirm.querySelector('[data-generate-accept]');
        if (usable(a)) return a;
      }
      var leaveLayer = gen.querySelector('[data-generate-leave]:not([hidden])');
      if (leaveLayer) {
        var l = leaveLayer.querySelector('[data-leave-accept]');
        if (usable(l)) return l;
      }
    }
    /* The preview screen-mode switch is a top-layer popover, not a dialog. */
    var preview = document.getElementById('previewModal');
    var modeConfirm = preview && preview.querySelector('[data-mode-confirm]');
    if (preview && preview.open && popoverIsOpen(modeConfirm)) {
      var switchAndRemove = modeConfirm.querySelector('[data-confirm-accept]');
      if (usable(switchAndRemove)) return switchAndRemove;
    }
    return null;
  }

  function formPrimary(modal) {
    var save = modal.querySelector('form[data-entry-form] button[type="submit"].editor__save');
    if (usable(save)) return save;
    if (modal.id === 'generateModal') {
      var create = modal.querySelector('[data-generate-create]:not([hidden])');
      if (usable(create)) return create;
      var next = modal.querySelector('[data-generate-next]:not([disabled])');
      if (usable(next)) return next;
    }
    return null;
  }

  document.addEventListener('keydown', function (event) {
    if (event.key !== 'Enter' || event.defaultPrevented || event.repeat
        || event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
    var target = event.target;
    if (!target || !target.closest) return;
    /* Pickers own their Enter (pick the option); textareas own their newline. */
    if (target.closest('.editor__picker, textarea, [contenteditable="true"]')) return;

    /* A confirmation takes Enter wherever focus sits: the focused control may be
       the secondary (Stay / Keep custom), so the primary wins. */
    var confirm = confirmationPrimary();
    if (confirm) {
      event.preventDefault();
      event.stopPropagation();
      confirm.click();
      return;
    }

    /* Otherwise a text or file field inside a form modal submits that form's primary. */
    var field = target.closest('input:not([type="hidden"]):not([type="checkbox"]):not([type="radio"]):not([type="button"]):not([type="submit"]):not([type="reset"])');
    if (!field) return;
    var modal = field.closest('dialog');
    if (!modal) return;
    var primary = formPrimary(modal);
    if (primary) {
      event.preventDefault();
      event.stopPropagation();
      primary.click();
    }
  }, true);
})();