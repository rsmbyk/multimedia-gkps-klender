"""Spec 323 FR-014 — the shared decision's text-layout landing, run through node.

The seam is `tests/test_freshness_js.py`'s: a node subprocess loads the static module
with a bare `window` object and answers one `decide()` call from JSON.
"""
import json
import shutil
import subprocess
import unittest
from pathlib import Path

from django.test import SimpleTestCase

ROOT = Path(__file__).resolve().parent.parent
MODULE = ROOT / 'static' / 'web' / 'display-transitions.js'
NODE_BIN = shutil.which('node')

HARNESS = r'''
const fs = require('fs');
global.window = {};
eval(fs.readFileSync(process.argv[1], 'utf8'));
const input = JSON.parse(process.argv[2]);
const index = window.GKPSDisplayTransitions.decide(input.old, input.fresh, input.current);
process.stdout.write(JSON.stringify({index: index}));
'''


def entry(key, type_, content, title, start, end):
    return {'key': key, 'type': type_, 'content': content, 'title': title,
            'start': start, 'end': end}


def scr(key, lines=None, blank=False):
    return {'blank': blank, 'entry_key': key,
            'lines': [{'text': line} for line in (lines or [])]}


DOA_OLD_SCREENS = [scr('text-1', ['one']), scr('text-1', ['two', 'three']),
                   scr('text-1', [], blank=True)]
DOA_OLD = {'entries': [entry('text-1', 'text', 'one\ntwo\nthree', 'Doa', 0, 2)],
           'screens': DOA_OLD_SCREENS}


@unittest.skipUnless(NODE_BIN, 'node is not installed')
class DisplayTransitionsJsTests(SimpleTestCase):
    def decide(self, old, fresh, current):
        proc = subprocess.run(
            [NODE_BIN, '-e', HARNESS, MODULE.as_posix(),
             json.dumps({'old': old, 'fresh': fresh, 'current': current})],
            capture_output=True, text=True, timeout=30)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return json.loads(proc.stdout)['index']

    def test_text_layout_change_lands_on_the_screen_holding_the_lines(self):
        # Merging screens 1 and 2: old screen 1 held 'two' and 'three'.
        fresh = {'entries': [entry('text-1', 'text', 'one\ntwo\nthree', 'Doa', 0, 1)],
                 'screens': [scr('text-1', ['one', 'two', 'three']),
                             scr('text-1', [], blank=True)]}
        self.assertEqual(self.decide(DOA_OLD, fresh, 1), 0)
        self.assertEqual(self.decide(DOA_OLD, fresh, 0), 0)
        # A rest stays a rest.
        self.assertEqual(self.decide(DOA_OLD, fresh, 2), 1)

    def test_unchanged_text_entry_keeps_offset(self):
        self.assertEqual(self.decide(DOA_OLD, DOA_OLD, 1), 1)

    def test_title_only_edit_keeps_its_rule(self):
        fresh = {'entries': [entry('text-1', 'text', 'one\ntwo\nthree', 'Doa baru', 0, 2)],
                 'screens': DOA_OLD_SCREENS}
        self.assertEqual(self.decide(DOA_OLD, fresh, 1), 1)

    def test_content_edit_still_resets_to_the_first_screen(self):
        fresh = {'entries': [entry('text-1', 'text', 'satu\ndua\ntiga', 'Doa', 0, 2)],
                 'screens': [scr('text-1', ['satu']), scr('text-1', ['dua', 'tiga']),
                             scr('text-1', [], blank=True)]}
        self.assertEqual(self.decide(DOA_OLD, fresh, 1), 0)
