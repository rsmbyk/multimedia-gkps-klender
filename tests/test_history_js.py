"""Deterministic Node.js VM tests for the reading-stage history module (spec 310).

Reuses the spec 302 DOM harness (`tests.test_freshness_js.run_node_scenario`).
"""

import json

from django.test import SimpleTestCase

from tests.test_freshness_js import run_node_scenario

CLUSTER_HTML = (
    '<div id="freshnessBadge" hidden><span>edited elsewhere</span></div>'
    '<article id="read" data-page-kind="service" data-page-id="12" data-page-version="3">'
    '<header class="read__head">'
    '<div class="reading-history" id="readingHistory" role="group" aria-label="Edit history" hidden>'
    '<button type="button" id="histUndo" aria-label="Undo" title="Undo">Undo</button>'
    '<button type="button" id="histRedo" aria-label="Redo" title="Redo" disabled>Redo</button>'
    '</div></header></article>'
)

PRELUDE = """
  const h = createHarness({ html: %HTML%, url: 'http://testserver/tatib/12/' });
  h.window.FormData = FormData;
  const observers = [];
  h.window.MutationObserver = class {
    constructor(cb) { this.cb = cb; observers.push(this); }
    observe() {}
    disconnect() {}
    fire() { this.cb([], this); }
  };
  h.loadScript('static/web/history.js');
  const cluster = h.document.getElementById('readingHistory');
  const undoBtn = h.document.getElementById('histUndo');
  const redoBtn = h.document.getElementById('histRedo');
  const badge = h.document.getElementById('freshnessBadge');
  function record(detail) {
    h.document.dispatchEvent(new h.window.CustomEvent('history:record', { detail: detail }));
  }
  function editEntry(id, label) {
    return { source: 'form', saveUrl: '/editor/entry/' + id + '/save/', getUrl: '/editor/entry/' + id + '/edit/',
      deleteUrl: '/editor/entry/' + id + '/delete/',
      initial: [['text', 'old ' + id]], submitted: [['text', 'new ' + id]],
      response: { ok: true, id: id, kind: 'entry' } };
  }
  let fetchIdx = 0;
  async function settleNext(postPayload) {
    for (let i = 0; i < 20 && fetchIdx >= h.fetchQueue.length; i++) await h.flushMicrotasks();
    const getEntry = h.fetchQueue[fetchIdx++];
    if (!getEntry) throw new Error('expected a queued GET fetch');
    getEntry.resolve({ ok: true, status: 200, text: '<form><input type="hidden" name="expected_version" value="7"><input type="hidden" name="expected_parent_version" value="3"><input name="text" value="x"></form>', json: {} });
    await h.flushMicrotasks();
    for (let i = 0; i < 20 && fetchIdx >= h.fetchQueue.length; i++) await h.flushMicrotasks();
    const postEntry = h.fetchQueue[fetchIdx++];
    if (!postEntry) throw new Error('expected a queued POST fetch');
    postEntry.resolve(postPayload);
    await h.flushMicrotasks();
  }
  function state() {
    return {
      hidden: cluster.hidden,
      hiding: cluster.classList.contains('is-hiding'),
      undoDisabled: undoBtn.disabled,
      redoDisabled: redoBtn.disabled,
      undoLabel: undoBtn.getAttribute('aria-label'),
      redoLabel: redoBtn.getAttribute('aria-label'),
    };
  }
"""


def scenario(body):
    return PRELUDE.replace('%HTML%', json.dumps(CLUSTER_HTML)) + body


class HistoryStackJsTests(SimpleTestCase):
    def test_stack_pointer_render_and_redo_truncation(self):
        out = run_node_scenario(scenario("""
          const atRest = state();
          record({ failed: true, op: 'edit' });
          const afterRejected = state();
          record(editEntry(5, 'edit entry'));
          const afterOne = state();
          record(editEntry(6, 'edit entry'));
          const afterTwo = state();

          undoBtn.click();
          await settleNext({ ok: true, status: 200, json: { ok: true, id: 6 }, text: '' });
          const afterUndo1 = state();

          undoBtn.click();
          await settleNext({ ok: true, status: 200, json: { ok: true, id: 5 }, text: '' });
          const afterUndo2 = state();

          redoBtn.click();
          await settleNext({ ok: true, status: 200, json: { ok: true, id: 5 }, text: '' });
          const afterRedo = state();

          record(editEntry(9, 'add entry'));
          const afterNewRecord = state();
          return { atRest, afterRejected, afterOne, afterTwo, afterUndo1, afterUndo2, afterRedo, afterNewRecord };
        """))
        self.assertTrue(out['atRest']['hidden'])
        self.assertEqual(out['afterRejected'], out['atRest'])
        self.assertFalse(out['afterOne']['hidden'])
        self.assertFalse(out['afterOne']['undoDisabled'])
        self.assertTrue(out['afterOne']['redoDisabled'])
        self.assertEqual(out['afterOne']['undoLabel'], 'Undo edit entry')
        self.assertFalse(out['afterTwo']['undoDisabled'])
        self.assertTrue(out['afterTwo']['redoDisabled'])
        self.assertFalse(out['afterUndo1']['undoDisabled'])
        self.assertFalse(out['afterUndo1']['redoDisabled'])
        self.assertEqual(out['afterUndo1']['redoLabel'], 'Redo edit entry')
        self.assertTrue(out['afterUndo2']['undoDisabled'])
        self.assertFalse(out['afterUndo2']['redoDisabled'])
        self.assertFalse(out['afterRedo']['undoDisabled'])
        self.assertFalse(out['afterRedo']['redoDisabled'])
        # The new record truncated the redo branch (entry 6 is gone for redo).
        self.assertTrue(out['afterNewRecord']['redoDisabled'])
        self.assertFalse(out['afterNewRecord']['undoDisabled'])

    def test_failed_undo_keeps_pointer_and_cluster(self):
        out = run_node_scenario(scenario("""
          record(editEntry(5, 'edit entry'));
          undoBtn.click();
          await settleNext({ ok: false, status: 409, json: { error: 'conflict', message: 'This record changed.' }, text: '' });
          return state();
        """))
        self.assertFalse(out['hidden'])
        self.assertFalse(out['undoDisabled'])
        self.assertTrue(out['redoDisabled'])


class HistoryLifetimeJsTests(SimpleTestCase):
    def test_identity_change_clears_but_same_identity_refresh_keeps(self):
        out = run_node_scenario(scenario("""
          record(editEntry(5, 'edit entry'));
          const before = state();
          h.document.dispatchEvent(new h.window.CustomEvent('shell:page', { detail: { kind: 'refresh' } }));
          const afterRefresh = state();
          const oldRead = h.document.getElementById('read');
          const nextRead = h.document.createElement('article');
          nextRead.id = 'read';
          nextRead.setAttribute('data-page-kind', 'song');
          nextRead.setAttribute('data-page-id', '9');
          nextRead.setAttribute('data-page-version', '1');
          nextRead.innerHTML = '<header class="read__head"><div class="reading-history" id="readingHistory" role="group" aria-label="Edit history" hidden><button type="button" id="histUndo" aria-label="Undo" title="Undo" disabled>Undo</button><button type="button" id="histRedo" aria-label="Redo" title="Redo" disabled>Redo</button></div></header>';
          oldRead.parentNode.replaceChild(nextRead, oldRead);
          h.document.dispatchEvent(new h.window.CustomEvent('shell:page', { detail: { kind: 'song' } }));
          const cluster2 = h.document.getElementById('readingHistory');
          const hidingOut = { hidden: cluster2.hidden, hiding: cluster2.classList.contains('is-hiding') };
          h.runTimeouts();
          const settled = {
            hidden: cluster2.hidden,
            undoDisabled: h.document.getElementById('histUndo').disabled,
            redoDisabled: h.document.getElementById('histRedo').disabled,
          };
          return { before, afterRefresh, hidingOut, settled };
        """))
        self.assertFalse(out['before']['hidden'])
        self.assertFalse(out['afterRefresh']['hidden'])
        # The swapped-in cluster starts hidden in the fresh DOM (nothing
        # painted to morph out); the cleared stack keeps it there.
        self.assertTrue(out['hidingOut']['hidden'])
        self.assertTrue(out['settled']['hidden'])
        self.assertTrue(out['settled']['undoDisabled'])
        self.assertTrue(out['settled']['redoDisabled'])

    def test_freshness_badge_hides_and_restores_cluster(self):
        out = run_node_scenario(scenario("""
          record(editEntry(5, 'edit entry'));
          badge.hidden = false;
          observers.forEach((o) => o.fire());
          const underBadge = state();
          h.runTimeouts();
          const settledHidden = state();
          badge.hidden = true;
          observers.forEach((o) => o.fire());
          const restored = state();
          return { underBadge, settledHidden, restored };
        """))
        self.assertTrue(out['underBadge']['hiding'])
        self.assertTrue(out['settledHidden']['hidden'])
        self.assertFalse(out['restored']['hidden'])
        self.assertFalse(out['restored']['undoDisabled'])

    def test_rapid_badge_toggle_cancels_pending_hide(self):
        out = run_node_scenario(scenario("""
          record(editEntry(5, 'edit entry'));
          badge.hidden = false;
          observers.forEach((o) => o.fire());
          badge.hidden = true;
          observers.forEach((o) => o.fire());
          h.runTimeouts();
          return state();
        """))
        self.assertFalse(out['hidden'])
        self.assertFalse(out['undoDisabled'])
