/* Shared decision table for the projector and the OBS dock (spec 259).
 *
 * Pure: given the payload the surface was showing, the fresh payload, and the
 * screen index it was on, name the screen the fresh payload should show. Both
 * surfaces call the same function so their live places cannot drift.
 */
(function () {
  'use strict';

  function entryByKey(entries, key) {
    for (var i = 0; i < entries.length; i += 1) {
      if (entries[i].key === key) return entries[i];
    }
    return null;
  }

  function indexOfKey(entries, key) {
    for (var i = 0; i < entries.length; i += 1) {
      if (entries[i].key === key) return i;
    }
    return -1;
  }

  function projectable(entry) {
    return !!entry && entry.type !== 'break' && !!entry.content;
  }

  function firstProjectable(entries) {
    for (var i = 0; i < entries.length; i += 1) {
      if (projectable(entries[i])) return entries[i].start;
    }
    return entries.length ? entries[0].start : 0;
  }

  function verseIds(screens, entry) {
    var ids = [];
    for (var i = entry.start; i <= entry.end && i < screens.length; i += 1) {
      var id = screens[i].verse;
      if (id != null && ids.indexOf(id) < 0) ids.push(id);
    }
    return ids;
  }

  function rangeFor(screens, entry, verse) {
    var first = -1, last = -1;
    for (var i = entry.start; i <= entry.end && i < screens.length; i += 1) {
      if (screens[i].verse === verse) {
        if (first < 0) first = i;
        last = i;
      }
    }
    return first < 0 ? null : {first: first, last: last};
  }

  function linesFor(screens, entry, verse) {
    var lines = [];
    for (var i = entry.start; i <= entry.end && i < screens.length; i += 1) {
      if (screens[i].verse === verse) {
        (screens[i].lines || []).forEach(function (line) { lines.push(line.text); });
      }
    }
    return lines.join('\n');
  }

  function decide(oldData, newData, current) {
    var oldScreens = oldData.screens || [];
    var newScreens = newData.screens || [];
    var oldEntries = oldData.entries || [];
    var newEntries = newData.entries || [];
    var fallen = newScreens[current] || oldScreens[current];
    if (!fallen) return firstProjectable(newEntries);

    var key = fallen.entry_key;
    var oldEntry = entryByKey(oldEntries, key);
    var newEntry = entryByKey(newEntries, key);
    var offset = oldEntry ? current - oldEntry.start : 0;

    if (!newEntry) {
      var at = oldEntry ? indexOfKey(oldEntries, oldEntry.key) : 0;
      for (var i = at - 1; i >= 0; i -= 1) {
        var candidate = entryByKey(newEntries, oldEntries[i].key);
        if (projectable(candidate)) return candidate.start;
      }
      return firstProjectable(newEntries);
    }

    if (oldEntry && oldEntry.type === 'passage') {
      var verse = oldScreens[current] && oldScreens[current].verse;
      var passageScreen = verse == null ? null : rangeFor(newScreens, newEntry, verse);
      return passageScreen ? passageScreen.first : newEntry.start;
    }

    if (oldEntry && oldEntry.type === 'song') {
      var oldVerse = oldScreens[current] && oldScreens[current].verse;
      var oldVerses = verseIds(oldScreens, oldEntry);
      var newVerses = verseIds(newScreens, newEntry);
      if (!newVerses.length) return newEntry.end;
      var target = oldVerse;
      if (oldVerses.indexOf(target) < 0 || newVerses.indexOf(target) < 0) {
        var before = oldVerses.indexOf(target) - 1;
        while (before >= 0 && newVerses.indexOf(oldVerses[before]) < 0) before -= 1;
        target = before >= 0 ? oldVerses[before] : newVerses[0];
      }
      var group = rangeFor(newScreens, newEntry, target);
      var sameLyric = linesFor(oldScreens, oldEntry, target) ===
        linesFor(newScreens, newEntry, target);
      if (!sameLyric) return group.first;
      return Math.min(group.last, group.first + Math.max(0, offset));
    }

    if (oldEntry && oldEntry.title !== newEntry.title &&
        oldEntry.content === newEntry.content) {
      return Math.min(newEntry.end, newEntry.start + Math.max(0, offset));
    }
    if (oldEntry && oldEntry.content !== newEntry.content) return newEntry.start;
    return Math.min(newEntry.end, newEntry.start + Math.max(0, offset));
  }

  window.GKPSDisplayTransitions = {decide: decide, projectable: projectable};
})();
