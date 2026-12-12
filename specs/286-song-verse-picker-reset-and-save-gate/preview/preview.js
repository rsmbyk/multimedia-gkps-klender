/* Static states preview for spec 286.
   The page presents the real verse-panel markup and CSS; the picker's fetch and
   keep/filter logic live in static/web/entries.js and are pinned by the E2E tests.
   This script only renders the resulting states. */
(function () {
  'use strict';

  var VERSE_COUNT = 12;
  var STATES = {
    fresh: {
      label: 'Fresh pick',
      title: 'Fresh pick',
      text: 'A different song (or the first pick) ticks verse 1 only. Save is enabled because one verse is ticked.',
      ticks: [1],
      empty: false,
      picked: true
    },
    keep: {
      label: 'Re-pick same song',
      title: 'Re-picking the same song keeps the ticks',
      text: 'The operator had verses 1, 2 and 4 ticked; choosing the same song again keeps 1, 2 and 4 and the summary reads Bait 1–2, 4. Save stays enabled.',
      ticks: [1, 2, 4],
      empty: false,
      picked: true
    },
    edit: {
      label: 'Edit 1, 3, 5',
      title: 'An Edit entry keeps its saved verses',
      text: 'The server rendered 1, 3 and 5 as ticked; re-picking the same song keeps them and the summary reads Bait 1, 3, 5. Save is enabled.',
      ticks: [1, 3, 5],
      empty: false,
      picked: true
    },
    different: {
      label: 'Different song',
      title: 'A different song starts at verse 1',
      text: 'The previous ticks (1, 2, 4) are dropped; the new song’s fresh pick is verse 1 only. Save is enabled.',
      ticks: [1],
      empty: false,
      picked: true
    },
    empty: {
      label: 'Cleared all',
      title: 'Every verse cleared',
      text: 'With no tick the section reads No verses: keep at least one and Save is disabled. Ticking one verse enables it again.',
      ticks: [],
      empty: false,
      picked: true
    },
    noverses: {
      label: 'No verses',
      title: 'A song with no live verses',
      text: 'The Verses label and panel stay, collapsed to This song has no verses. There are no tiles, quick row or readout, and Save is disabled with the named refusal.',
      ticks: [],
      empty: true,
      picked: true
    },
    nosong: {
      label: 'No song',
      title: 'No song picked',
      text: 'The whole Verses section, label included, is hidden and measures 0 px. Save stays disabled.',
      ticks: [],
      empty: false,
      picked: false
    }
  };

  var boxes = [];
  var current = 'fresh';

  function formatBait(numbers) {
    var sorted = numbers.slice().sort(function (a, b) { return a - b; });
    var parts = [];
    var start = null;
    var prev = null;
    sorted.forEach(function (n) {
      if (start === null) { start = prev = n; return; }
      if (n === prev + 1) { prev = n; return; }
      parts.push(start === prev ? String(start) : start + '–' + prev);
      start = prev = n;
    });
    if (start !== null) parts.push(start === prev ? String(start) : start + '–' + prev);
    return parts.join(', ');
  }

  function buildTiles() {
    var root = document.getElementById('entry-verses');
    var frag = document.createDocumentFragment();
    for (var i = 1; i <= VERSE_COUNT; i++) {
      var wrap = document.createElement('div');
      var label = document.createElement('label');
      label.className = 'editor__verse-tile';
      var input = document.createElement('input');
      input.type = 'checkbox';
      input.name = 'verses';
      input.value = String(i);
      input.dataset.number = String(i);
      var span = document.createElement('span');
      span.textContent = String(i);
      label.appendChild(input);
      label.appendChild(span);
      wrap.appendChild(label);
      frag.appendChild(wrap);
      boxes.push(input);
    }
    root.appendChild(frag);
  }

  function paint(name) {
    current = name;
    var state = STATES[name];
    document.querySelectorAll('[data-state]').forEach(function (b) {
      b.setAttribute('aria-selected', String(b.dataset.state === name));
    });
    document.getElementById('pvTitle').textContent = state.title;
    document.getElementById('pvText').textContent = state.text;

    var panel = document.querySelector('[data-verse-panel]');
    var label = document.getElementById('entry-verses-label');
    var summary = document.querySelector('[data-verses-summary]');
    var save = document.getElementById('pvSave');
    var readout = document.querySelector('[data-verse-readout]');
    var values = document.getElementById('pvValues');
    var height = document.getElementById('pvHeight');
    var quick = panel.querySelector('.editor__verse-quick');
    var tiles = document.getElementById('entry-verses');

    panel.dataset.empty = String(state.empty);
    panel.hidden = !state.picked;
    panel.dataset.settled = state.picked ? 'true' : 'false';
    label.hidden = !state.picked;
    summary.textContent = !state.picked
      ? 'Pick a song first'
      : (state.empty
        ? 'This song has no verses'
        : (state.ticks.length === 0
          ? 'No verses: keep at least one'
          : 'Bait ' + formatBait(state.ticks)));
    save.disabled = !state.picked || state.ticks.length === 0;

    boxes.forEach(function (box) {
      box.checked = state.picked && state.ticks.indexOf(Number(box.value)) !== -1;
    });

    var checked = boxes.filter(function (b) { return b.checked; });
    readout.textContent = checked.length
      ? checked.length + ' of ' + boxes.length + ' verses · ' + formatBait(checked.map(function (b) { return Number(b.dataset.number); }))
      : '';
    values.textContent = checked.length ? checked.map(function (b) { return b.value; }).join(', ') : '—';
    height.textContent = state.picked
      ? 'panel visible: ' + (state.empty ? 'summary-only' : 'tiles ' + boxes.length)
      : 'panel hidden: 0 px';

    document.querySelectorAll('.pv-tab, .pv-states [data-state]').forEach(function (b) {
      if (b.dataset.state === name) b.setAttribute('aria-pressed', 'true');
      else b.removeAttribute('aria-pressed');
    });
  }

  document.addEventListener('click', function (event) {
    var stateButton = event.target.closest('[data-state]');
    if (stateButton) { paint(stateButton.dataset.state); return; }
    if (event.target.closest('#pvTheme')) {
      var dark = document.documentElement.dataset.theme !== 'light';
      document.documentElement.dataset.theme = dark ? 'light' : 'dark';
      event.target.textContent = dark ? 'Dark' : 'Light';
      return;
    }
  });

  document.addEventListener('keydown', function (event) {
    if (event.key >= '1' && event.key <= '7') {
      var names = Object.keys(STATES);
      if (names[event.key - 1]) paint(names[event.key - 1]);
    }
  });

  buildTiles();
  paint('fresh');
})();