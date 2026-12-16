"""Modal fit audit on phone viewports (spec 296, US7; research D5).

Every dialog in the fit matrix is measured at 390x844 and 320x568: the box
must sit inside the visual viewport with margin, its actions reachable, and
nested children must leave the parent's state untouched. Failing boxes here
are the audit evidence that selects each repair mechanism.
"""
import unittest
from datetime import date

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import override_settings, tag
from django.urls import reverse

from multimedia.songs import models as songs
from multimedia.tatib import models as tatib
from multimedia.tatib.models import TataIbadahKind

try:
    from playwright.sync_api import expect, sync_playwright
    HAS_PLAYWRIGHT = True
except ImportError:  # pragma: no cover - depends on environment
    HAS_PLAYWRIGHT = False

MEASURE = """(sel) => {
  const el = document.querySelector(sel);
  if (!el) return null;
  const r = el.getBoundingClientRect();
  const inner = (s) => { const n = el.querySelector(s); if (!n) return null;
    const b = n.getBoundingClientRect();
    return {top: b.top, bottom: b.bottom, left: b.left, right: b.right, w: b.width, h: b.height}; };
  return {x: r.x, y: r.y, right: r.right, bottom: r.bottom, w: r.width, h: r.height,
          vw: window.innerWidth, vh: window.innerHeight,
          save: inner('.editor__save'), actions: inner('.editor__actions'),
          previewBtn: inner('[data-entry-preview]')};
}"""


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class MobileDialogFitE2ETests(StaticLiveServerTestCase):
    def setUp(self):
        self.empty = tatib.TataIbadah.objects.create(
            name='Ibadah Kosong', date=date(2026, 12, 20), is_active=True)
        self.template = tatib.TataIbadah.objects.create(
            name='Minggu Biasa', kind=TataIbadahKind.TEMPLATE, is_active=True)
        tatib.ServiceEntry.objects.create(
            tatib=self.template, kind=tatib.ServiceEntryKind.TEXT, order_number=1,
            title='Pembuka', text='Isi pembuka template.')
        ordinary = songs.Book.objects.create(name='Buku Ende', short_name='BE')
        self.song = songs.Song.objects.create(book=ordinary, title='Sihol Pujionku')
        songs.Verse.objects.create(song=self.song, number=1, lyric='Bait satu')
        self._playwright = sync_playwright().start()
        try:
            self.browser = self._playwright.chromium.launch()
        except Exception as error:  # pragma: no cover - depends on environment
            self._playwright.stop()
            raise unittest.SkipTest(f'playwright browser unavailable: {error}')
        self.context = self.browser.new_context(
            viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True)
        self.page = self.context.new_page()
        self.page.set_default_timeout(8000)

    def tearDown(self):
        self.browser.close()
        self._playwright.stop()
        super().tearDown()

    def open_service(self, service):
        self.page.goto(self.live_server_url + reverse('web-tatib-service', args=[service.id]))
        self.page.wait_for_load_state('networkidle')

    def click_opener(self, kind):
        self.page.evaluate(
            "(kind) => document.querySelector(`[data-entry-open=\"${kind}\"]`).click()", kind)
        self.page.wait_for_selector('#editorModal[open]')
        self.page.wait_for_timeout(300)

    def assert_fits(self, sel, label):
        m = self.page.evaluate(MEASURE, sel)
        self.assertIsNotNone(m, label)
        self.assertGreaterEqual(m['x'], 8, (label, m))
        self.assertGreaterEqual(m['y'], 8, (label, m))
        self.assertLessEqual(m['right'], m['vw'] - 8, (label, m))
        self.assertLessEqual(m['bottom'], m['vh'] - 8, (label, m))
        if m['save']:
            self.assertLessEqual(m['save']['bottom'], m['vh'] - 4, (label, 'save clipped', m))
        return m

    def assert_no_overlap(self, selectors, label):
        overlaps = self.page.evaluate("""(sels) => {
          const rects = sels.map((sel) => {
            const el = document.querySelector(sel);
            if (!el || el.hidden) return null;
            const r = el.getBoundingClientRect();
            return r.height > 0 ? {sel, top: r.top, bottom: r.bottom} : null;
          }).filter(Boolean);
          const bad = [];
          for (let i = 1; i < rects.length; i++) {
            if (rects[i].top < rects[i - 1].bottom - 1) {
              bad.push([rects[i - 1].sel, rects[i].sel,
                        Math.round(rects[i - 1].bottom - rects[i].top)]);
            }
          }
          return bad;
        }""", selectors)
        self.assertEqual(overlaps, [], (label, 'stacked blocks overlap', overlaps))

    def scroll_editor_to_bottom(self):
        self.page.evaluate("""() => {
          const c = document.querySelector('#editorModal .editor__content');
          c.scrollTop = c.scrollHeight;
        }""")
        self.page.wait_for_timeout(300)

    def close_editor(self):
        # Escape may first close an open picker menu, or raise the leave
        # confirmation on a dirty form — walk through both to a closed editor.
        for _ in range(4):
            if not self.page.evaluate(
                    "() => document.querySelector('#editorModal')?.open"):
                return
            self.page.keyboard.press('Escape')
            self.page.wait_for_timeout(250)
            leave = self.page.locator('#editorLeaveDialog[open] [data-leave-accept]')
            if leave.count():
                leave.click()
                self.page.wait_for_timeout(300)
        self.page.wait_for_function(
            "() => !document.querySelector('#editorModal')?.open")

    TEXT_BLOCKS = ['.editor__title', '.editor__screen-mode-wrap',
                   '[data-editor-grow] textarea', '.editor__actions']
    MEDIA_BLOCKS = ['.editor__title', '.media-entry__tabs', '.media-entry__drop',
                    'form[data-entry-form="media"] > .editor__field',
                    '.editor__actions']

    def test_large_text_dialog_fits_at_phone_sizes(self):
        self.open_service(self.empty)
        for width, height in ((390, 844), (320, 568)):
            self.page.set_viewport_size({'width': width, 'height': height})
            self.click_opener('text')
            self.assert_no_overlap(self.TEXT_BLOCKS, f'text {width}x{height}')
            self.scroll_editor_to_bottom()
            self.assert_fits('#editorModal', f'text {width}x{height}')
            self.close_editor()

    def test_large_media_dialog_fits_at_phone_sizes(self):
        self.open_service(self.empty)
        for width, height in ((390, 844), (320, 568)):
            self.page.set_viewport_size({'width': width, 'height': height})
            self.click_opener('media')
            self.assert_no_overlap(self.MEDIA_BLOCKS, f'media {width}x{height}')
            self.scroll_editor_to_bottom()
            self.assert_fits('#editorModal', f'media {width}x{height}')
            self.close_editor()

    def test_large_dialogs_do_not_overlap_at_keyboard_height(self):
        # Owner screenshots: with the keyboard up (~half the screen) the
        # textarea/drop zone painted over the title field and action bar
        # instead of the modal scrolling. At 420px tall the stacked
        # blocks must not overlap, and Save must be reachable by
        # scrolling the dialog's own content.
        self.open_service(self.empty)
        self.page.set_viewport_size({'width': 390, 'height': 420})
        for kind, blocks in (('text', self.TEXT_BLOCKS), ('media', self.MEDIA_BLOCKS)):
            self.click_opener(kind)
            self.page.locator('#editorModal input').first.focus()
            self.page.wait_for_timeout(300)
            self.assert_no_overlap(blocks, f'{kind} keyboard height')
            self.scroll_editor_to_bottom()
            self.assert_fits('#editorModal', f'{kind} keyboard height')
            self.close_editor()

    def test_compact_passage_dialog_fits_at_phone_sizes(self):
        self.open_service(self.empty)
        for width, height in ((390, 844), (320, 568)):
            self.page.set_viewport_size({'width': width, 'height': height})
            self.click_opener('scripture')
            self.assert_fits('#editorModal', f'passage {width}x{height}')
            self.close_editor()

    def test_editor_preview_button_is_icon_only_on_phone(self):
        self.open_service(self.empty)
        self.click_opener('text')
        btn = self.page.locator('[data-entry-preview]')
        expect(btn).to_be_visible()
        label_box = btn.locator('span').bounding_box()
        # the word is visually hidden: clipped to a stub, name kept for AT
        self.assertIsNotNone(label_box)
        self.assertLessEqual(label_box['width'], 2)
        self.assertEqual(btn.get_attribute('aria-label'), 'Preview the current value')
        self.close_editor()

    def test_preview_over_editor_fits_and_preserves_editor(self):
        self.open_service(self.empty)
        self.click_opener('text')
        self.page.locator('#editorModal textarea').fill('Satu baris doa pembuka.')
        self.page.locator('#editorModal input[name="title"]').fill('Doa Pembuka')
        self.page.locator('[data-entry-preview]').click()
        self.page.wait_for_selector('#previewModal[open]')
        self.page.wait_for_timeout(300)
        self.assert_fits('#previewModal', 'preview')
        self.assert_fits('#editorModal', 'editor under preview')
        preview_gap = self.page.evaluate("""() => {
          const head = document.querySelector('#previewModal .preview__head');
          const first = document.querySelector('#previewModal .preview__line, #previewModal .preview__row');
          if (!head || !first) return 0;
          return Math.round(first.getBoundingClientRect().top - head.getBoundingClientRect().bottom);
        }""")
        self.assertLessEqual(preview_gap, 16, preview_gap)
        self.page.keyboard.press('Escape')
        self.page.wait_for_selector('#previewModal[open]', state='detached')
        # parent untouched: still open, text preserved
        expect(self.page.locator('#editorModal[open]')).to_be_visible()
        value = self.page.locator('#editorModal textarea').input_value()
        self.assertIn('Satu baris doa', value)
        self.close_editor()

    def test_preview_close_footer_is_full_width_on_phone(self):
        self.open_service(self.empty)
        self.click_opener('text')
        self.page.locator('#editorModal textarea').fill('Satu baris doa pembuka.')
        self.page.locator('[data-entry-preview]').click()
        self.page.wait_for_selector('#previewModal[open]')
        self.page.wait_for_timeout(400)
        close = self.page.locator('#previewModal [data-preview-close]')
        expect(close).to_be_visible()
        geo = self.page.evaluate("""() => {
          const d = document.querySelector('#previewModal').getBoundingClientRect();
          const b = document.querySelector('#previewModal [data-preview-close]')
            .getBoundingClientRect();
          return {dialogW: d.width, dialogBottom: d.bottom,
                  btnW: b.width, btnBottom: b.bottom, btnH: b.height};
        }""")
        self.assertGreaterEqual(geo['btnW'], geo['dialogW'] - 40, geo)
        self.assertLessEqual(geo['btnBottom'], geo['dialogBottom'] + 1, geo)
        self.assertGreaterEqual(geo['btnH'], 44, geo)
        close.tap()
        self.page.wait_for_selector('#previewModal[open]', state='detached')
        expect(self.page.locator('#editorModal[open]')).to_be_visible()

    def test_new_verse_header_gaps_at_phone(self):
        self.page.goto(self.live_server_url + reverse('web-song', args=[self.song.id]))
        self.page.wait_for_load_state('networkidle')
        self.page.locator('[data-add-verse]').evaluate('el => el.click()')
        self.page.wait_for_selector('#editorModal[open]')
        self.page.wait_for_timeout(400)
        m = self.page.evaluate("""() => {
          const dlg = document.querySelector('#editorModal').getBoundingClientRect();
          const head = document.querySelector('#editorModal .editor__head');
          const title = document.querySelector('#editorModal .editor__title');
          const field = document.querySelector('#editorModal .editor__form > .editor__field');
          const hb = head.getBoundingClientRect(), tb = title.getBoundingClientRect();
          const fb = field.getBoundingClientRect();
          const range = document.createRange();
          range.selectNodeContents(title);
          const tr = range.getClientRects()[0] || tb;
          return {
            titleLeft: tr.left - dlg.left,
            titleTop: tr.top - dlg.top,
            ruleGap: hb.bottom - tr.bottom,
            fieldGap: fb.top - hb.bottom,
            headPadding: getComputedStyle(head).padding,
            titlePadding: getComputedStyle(title).padding,
          };
        }""")
        # phone gutters are 18px (R10): the title sits on the same inset as
        # the fields, one rule 16-17px below it, first field 14px below that
        self.assertAlmostEqual(m['titleLeft'], 18, delta=2, msg=m)
        self.assertAlmostEqual(m['titleTop'], 16, delta=2, msg=m)
        # phone gaps below the header are tight (owner review, spec 296)
        self.assertAlmostEqual(m['ruleGap'], 8, delta=2, msg=m)
        self.assertAlmostEqual(m['fieldGap'], 6, delta=2, msg=m)
        self.close_editor()

    def test_below_header_gaps_are_tight_on_phone(self):
        self.open_service(self.empty)
        gaps = {}
        # headless large (text): title bottom -> first field top
        self.click_opener('text')
        gaps['text'] = self.page.evaluate("""() => {
          const t = document.querySelector('#editorModal .editor__title');
          const n = t.nextElementSibling;
          return Math.round(n.getBoundingClientRect().top - t.getBoundingClientRect().bottom);
        }""")
        self.close_editor()
        # compact (passage): title bottom -> first field top
        self.click_opener('scripture')
        gaps['passage'] = self.page.evaluate("""() => {
          const t = document.querySelector('#editorModal .editor__title');
          const n = t.nextElementSibling;
          return Math.round(n.getBoundingClientRect().top - t.getBoundingClientRect().bottom);
        }""")
        self.close_editor()
        for name, gap in gaps.items():
            self.assertLessEqual(gap, 12, (name, gap))

    def test_date_calendar_fits_phone_viewport(self):
        self.page.set_viewport_size({'width': 390, 'height': 844})
        self.open_service(self.template)
        self.page.locator('[data-generate-open]').tap()
        self.page.wait_for_selector('#generateModal[open]')
        self.page.locator('[data-generate-next]').tap()
        self.page.locator('[data-date-picker-trigger]').tap()
        self.page.wait_for_selector('.editor__date-calendar:not([hidden])')
        self.page.wait_for_timeout(300)
        m = self.page.evaluate("""() => {
          const el = document.querySelector('.editor__date-calendar');
          const r = el.getBoundingClientRect();
          return {x: r.x, y: r.y, right: r.right, bottom: r.bottom,
                  vw: window.innerWidth, vh: window.innerHeight};
        }""")
        self.assertGreaterEqual(m['x'], 4, m)
        self.assertLessEqual(m['right'], m['vw'] - 4, m)
        self.assertLessEqual(m['bottom'], m['vh'] - 4, m)
