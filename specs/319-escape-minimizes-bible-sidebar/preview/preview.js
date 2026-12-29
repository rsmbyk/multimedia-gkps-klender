/* Spec 319 preview: the R20 Escape state machine, with the Alkitab first list
 * minimized on Escape while open. The handler mirrors static/web/reading.js. */
(function () {
  'use strict';

  var root = document.documentElement;
  var panel = document.getElementById('panel');
  var chapters = document.getElementById('chapters');
  var filter = document.getElementById('bookFilter');
  var dialog = document.getElementById('previewDialog');

  function panelOwner() {
    return document.querySelector('.rail__btn[data-panel="' + root.dataset.section + '"]');
  }

  function setNav(state) {
    root.dataset.nav = state;
    panel.classList.toggle('is-mini', state === 'mini');
    panel.classList.toggle('is-closed', state === 'closed');
  }

  function setCh(state) {
    root.dataset.ch = state;
    chapters.classList.toggle('is-closed', state === 'closed');
  }

  function miniPanel() { setNav('mini'); }
  function closePanel() { setNav('closed'); }
  function closeChapters() { setCh('closed'); }
  function closeAllPanels() { setNav('closed'); setCh('closed'); }

  function focusedSidebar() {
    var active = document.activeElement;
    if (!active || !active.closest) return null;
    if (active.closest('#chapters')) return 'chapters';
    if (active.closest('#panel')) return 'panel';
    return null;
  }

  function updateRail() {
    document.querySelectorAll('.rail__btn[data-panel]').forEach(function (button) {
      if (button.dataset.panel === root.dataset.section) {
        button.setAttribute('aria-current', 'page');
      } else {
        button.removeAttribute('aria-current');
      }
    });
  }

  function activeLabel() {
    var active = document.activeElement;
    if (!active || active === document.body) return 'body';
    if (active.dataset && active.dataset.panel) return 'rail[data-panel="' + active.dataset.panel + '"]';
    return active.id || active.className || active.tagName;
  }

  function renderReadout() {
    document.getElementById('readout').textContent =
      'section=' + root.dataset.section +
      '  nav=' + root.dataset.nav +
      '  ch=' + root.dataset.ch +
      '  focus=' + activeLabel();
  }

  function openSection(section) {
    root.dataset.section = section;
    setNav('open');
    setCh('open');
    root.removeAttribute('data-narrow');
    panel.setAttribute('aria-label', 'Books — ' + section);
    updateRail();
    var first = panel.querySelector('.book');
    if (first) first.focus();
    renderReadout();
  }

  document.querySelectorAll('.rail__btn[data-panel]').forEach(function (button) {
    button.addEventListener('click', function () { openSection(button.dataset.panel); });
  });

  document.getElementById('panelCollapse').addEventListener('click', function () {
    setNav('mini');
    panelOwner().focus();
    renderReadout();
  });

  document.getElementById('panelExpand').addEventListener('click', function () {
    setNav('open');
    panelOwner().focus();
    renderReadout();
  });

  document.getElementById('chCollapse').addEventListener('click', function () {
    closeChapters();
    panelOwner().focus();
    renderReadout();
  });

  document.getElementById('bookFilter').addEventListener('keydown', function (event) {
    if (event.key !== 'Escape') return;
    if (event.target.value !== '') {
      event.preventDefault();
      event.stopPropagation();
      event.target.value = '';
      event.target.dispatchEvent(new Event('input', { bubbles: true }));
    }
  });

  document.getElementById('previewDialog').addEventListener('close', renderReadout);

  document.addEventListener('keydown', function (event) {
    if (event.key !== 'Escape') return;
    if (document.querySelector('dialog[open]')) return;
    if (root.hasAttribute('data-narrow')) {
      closeAllPanels();
      panelOwner().focus();
      renderReadout();
      return;
    }
    var sidebar = focusedSidebar();
    if (sidebar === 'chapters') {
      closeChapters();
      panelOwner().focus();
      renderReadout();
    } else if (sidebar === 'panel') {
      if (root.dataset.section === 'alkitab' && root.dataset.nav === 'open') miniPanel();
      else closePanel();
      panelOwner().focus();
      renderReadout();
    }
  });

  document.getElementById('pressEscape').addEventListener('mousedown', function (event) {
    event.preventDefault();
  });
  document.getElementById('pressEscape').addEventListener('click', function () {
    if (document.activeElement && document.activeElement !== document.body) {
      document.activeElement.dispatchEvent(new KeyboardEvent('keydown', {
        key: 'Escape', bubbles: true, cancelable: true
      }));
    }
  });

  var setups = {
    reset: function () {
      document.getElementById('bookFilter').value = '';
      openSection('alkitab');
    },
    'alkitab-open': function () {
      document.getElementById('bookFilter').value = '';
      openSection('alkitab');
    },
    mini: function () {
      openSection('alkitab');
      setNav('mini');
      var first = panel.querySelector('.book');
      if (first) first.focus();
      renderReadout();
    },
    contents: function () {
      openSection('alkitab');
      var row = document.querySelector('#chList .ch__row');
      if (row) row.focus();
      renderReadout();
    },
    stage: function () {
      openSection('alkitab');
      document.getElementById('read').focus();
      renderReadout();
    },
    kidung: function () {
      openSection('kidung');
      var first = panel.querySelector('.book');
      if (first) first.focus();
      renderReadout();
    },
    tatib: function () {
      openSection('tatib');
      var first = panel.querySelector('.book');
      if (first) first.focus();
      renderReadout();
    },
    narrow: function () {
      openSection('alkitab');
      root.setAttribute('data-narrow', 'true');
      var first = panel.querySelector('.book');
      if (first) first.focus();
      renderReadout();
    },
    'filter-text': function () {
      openSection('alkitab');
      filter.value = 'gen';
      filter.dispatchEvent(new Event('input', { bubbles: true }));
      filter.focus();
      renderReadout();
    },
    'filter-empty': function () {
      openSection('alkitab');
      filter.value = '';
      filter.dispatchEvent(new Event('input', { bubbles: true }));
      filter.focus();
      renderReadout();
    },
    dialog: function () {
      openSection('alkitab');
      dialog.showModal();
      renderReadout();
    }
  };

  document.querySelectorAll('[data-setup]').forEach(function (button) {
    button.addEventListener('click', function () {
      var setup = setups[button.dataset.setup];
      if (setup) setup();
    });
  });

  document.addEventListener('focusin', renderReadout);
  renderReadout();
})();