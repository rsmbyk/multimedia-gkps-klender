"""Text selection on the projector page (spec 318).

Nothing on the projector page is selectable or copiable — the screen head and
its lines, the corner cue, the panels' labels and rows, the shortcuts sheet and
the empty notice — except the two search fields inside the Service entries and
Go To panels (`#entry-list-search`, `#projectorFindInput`). The rule is CSS
(`body.projector { user-select: none }` plus the `input, textarea` re-allow in
`static/styles/design/projector.css`), so the tests read computed `user-select`
and drive real gestures through Chromium.
"""
import unittest
from datetime import date

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import override_settings, tag

from multimedia.tatib import models as tatib

try:
    from tests.e2e.browser import sync_playwright
    HAS_PLAYWRIGHT = True
except ImportError:  # pragma: no cover - depends on environment
    HAS_PLAYWRIGHT = False


SENTINEL = 'GKPS318!'


def wait_for_goto(page):
    """The Go To index is fetched with the page; wait until the panel can search."""
    page.evaluate("""(async () => {
      const deadline = Date.now() + 25000;
      while (Date.now() < deadline) {
        if (window.GKPSProjectorLibrary && GKPSProjectorLibrary.ready()) return true;
        await new Promise(resolve => setTimeout(resolve, 40));
      }
      throw new Error('Go To index did not load');
    })()""")


def selection(page):
    return page.evaluate("() => window.getSelection().toString()")


def clear_selection(page):
    page.evaluate("""() => {
      if (document.activeElement && document.activeElement.blur) document.activeElement.blur();
      window.getSelection().removeAllRanges();
    }""")


def text_point(page, selector):
    """Centre of the first non-blank character of the selector's first text node."""
    return page.evaluate("""(sel) => {
      const el = document.querySelector(sel);
      if (!el) return null;
      const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
      let node = walker.nextNode();
      while (node && !node.textContent.trim()) node = walker.nextNode();
      if (!node) return null;
      const index = node.textContent.search(/\\S/);
      const range = document.createRange();
      range.setStart(node, index);
      range.setEnd(node, Math.min(node.textContent.length, index + 1));
      const box = range.getBoundingClientRect();
      if (!box.width || !box.height) return null;
      return {x: box.left + box.width / 2, y: box.top + box.height / 2};
    }""", selector)


def text_span(page, selector):
    """Drag start/end points covering the selector's whole text (first and last line)."""
    return page.evaluate("""(sel) => {
      const el = document.querySelector(sel);
      if (!el) return null;
      const range = document.createRange();
      range.selectNodeContents(el);
      const rects = [...range.getClientRects()].filter(r => r.width > 1 && r.height > 1);
      if (!rects.length) return null;
      const first = rects[0];
      const last = rects[rects.length - 1];
      return {
        x1: first.left + 1, y1: first.top + first.height / 2,
        x2: last.right - 1, y2: last.top + last.height / 2,
      };
    }""", selector)


def drag(page, span):
    page.mouse.move(span['x1'], span['y1'])
    page.mouse.down()
    page.mouse.move(span['x2'], span['y2'], steps=10)
    page.mouse.up()


def drag_across(page, selector):
    span = text_span(page, selector)
    if span is None:
        raise AssertionError(f'no text to drag in {selector}')
    drag(page, span)


def double_click_word(page, selector):
    point = text_point(page, selector)
    if point is None:
        raise AssertionError(f'no word to double-click in {selector}')
    page.mouse.dblclick(point['x'], point['y'])


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class ProjectorSelectionE2ETests(StaticLiveServerTestCase):
    def setUp(self):
        super().setUp()
        self.service = tatib.TataIbadah.objects.create(
            name='Ibadah Minggu', date=date(2026, 12, 27), is_active=True)
        tatib.ServiceEntry.objects.create(
            tatib=self.service, order_number=1, kind=tatib.ServiceEntryKind.TEXT,
            title='Nas', text='Mazmur 23\n\nTuhan adalah gembalaku, takkan kekurangan aku.')
        tatib.ServiceEntry.objects.create(
            tatib=self.service, order_number=2, kind=tatib.ServiceEntryKind.TEXT,
            title='Salam', text='Kasih karunia Tuhan beserta kita semua')
        self.empty_service = tatib.TataIbadah.objects.create(
            name='Ibadah Kosong', date=date(2026, 12, 28), is_active=True)
        self._playwright = sync_playwright().start()
        try:
            self.browser = self._playwright.chromium.launch()
        except Exception as error:  # pragma: no cover - depends on environment
            self._playwright.stop()
            raise unittest.SkipTest(f'playwright browser unavailable: {error}')
        self._contexts = []

    def tearDown(self):
        for context in self._contexts:
            try:
                context.close()
            except Exception:
                pass
        self.browser.close()
        self._playwright.stop()
        super().tearDown()

    def _open(self, service=None):
        context = self.browser.new_context(viewport={'width': 1440, 'height': 900})
        context.grant_permissions(['clipboard-read', 'clipboard-write'])
        self._contexts.append(context)
        page = context.new_page()
        page.set_default_timeout(8000)
        service = service or self.service
        page.goto(self.live_server_url + f'/projector?service={service.pk}')
        page.wait_for_load_state('networkidle')
        return page

    def _open_state(self, state):
        page = self._open(self.empty_service if state == 'empty' else self.service)
        if state == 'entries':
            page.keyboard.press('j')
            page.wait_for_selector('#entry-list:not([hidden])')
        elif state == 'goto':
            page.keyboard.press('g')
            wait_for_goto(page)
            page.wait_for_selector('#projectorFind:not([hidden])')
        elif state == 'shortcuts':
            page.keyboard.press('k')
            page.wait_for_selector('.sheet')
            page.wait_for_function(
                "() => document.body.classList.contains('keys-open')")
        return page

    def test_computed_user_select_roots_and_fields(self):
        page = self._open()
        values = page.evaluate("""() => {
          const read = (sel) => {
            const el = document.querySelector(sel);
            return el ? getComputedStyle(el).userSelect : null;
          };
          return {
            body: getComputedStyle(document.body).userSelect,
            head: read('.screen__head'),
            line: read('.screen__line'),
            cue: read('.cue'),
            heading: read('.entry-list__heading'),
            findLabel: read('.projector-find label'),
            sheet: read('.sheet'),
            entriesField: read('#entry-list-search'),
            findField: read('#projectorFindInput'),
          };
        }""")
        self.assertEqual(values['body'], 'none', values)
        for key in ('head', 'line', 'cue', 'heading', 'findLabel', 'sheet'):
            self.assertEqual(values[key], 'none', f'{key}: {values}')
        self.assertEqual(values['entriesField'], 'text', values)
        self.assertEqual(values['findField'], 'text', values)

    def test_drag_double_click_and_triple_click_select_nothing_on_the_stage(self):
        page = self._open()
        page.wait_for_selector('#projectorScreens .screen.is-active .screen__line')
        for selector in ('#projectorScreens .screen.is-active .screen__head',
                         '#projectorScreens .screen.is-active .screen__line'):
            clear_selection(page)
            drag_across(page, selector)
            self.assertEqual(selection(page), '', selector)
        clear_selection(page)
        double_click_word(page, '#projectorScreens .screen.is-active .screen__line')
        self.assertEqual(selection(page), '', 'double-click')
        clear_selection(page)
        point = text_point(page, '#projectorScreens .screen.is-active .screen__line')
        page.mouse.click(point['x'], point['y'], click_count=3)
        self.assertEqual(selection(page), '', 'triple-click')

    def test_ctrl_a_selects_nothing_and_copy_leaves_the_clipboard_unchanged(self):
        for state in ('service', 'entries', 'goto', 'shortcuts', 'empty'):
            page = self._open_state(state)
            clear_selection(page)
            page.keyboard.press('Control+a')
            self.assertEqual(selection(page), '', state)
            page.evaluate("(text) => navigator.clipboard.writeText(text)", SENTINEL)
            page.keyboard.press('Control+c')
            copied = page.evaluate("() => navigator.clipboard.readText()")
            self.assertEqual(copied, SENTINEL, state)

    def test_cue_entries_goto_and_shortcuts_words_do_not_select(self):
        page = self._open()
        clear_selection(page)
        drag_across(page, '#cue-prefix')
        self.assertEqual(selection(page), '', 'cue drag')
        clear_selection(page)
        double_click_word(page, '#cue-next-name')
        self.assertEqual(selection(page), '', 'cue next-entry double-click')

        page = self._open_state('entries')
        clear_selection(page)
        drag_across(page, '.entry-list__heading')
        self.assertEqual(selection(page), '', 'entries heading drag')
        clear_selection(page)
        double_click_word(page, '.entry-list__heading')
        self.assertEqual(selection(page), '', 'entries heading double-click')
        clear_selection(page)
        drag_across(page, '.entry-list__item')
        self.assertEqual(selection(page), '', 'entries row drag')

        page = self._open_state('goto')
        page.locator('#projectorFindInput').fill('Matius 2')
        page.wait_for_function(
            "() => document.querySelector('.projector-find__suggestion')"
            " && document.querySelector('.projector-find__suggestion').textContent.trim()")
        clear_selection(page)
        drag_across(page, '#projectorFindLabel')
        self.assertEqual(selection(page), '', 'Go To label drag')
        clear_selection(page)
        double_click_word(page, '.projector-find__suggestion')
        self.assertEqual(selection(page), '', 'Go To suggestion double-click')

        page = self._open_state('shortcuts')
        clear_selection(page)
        drag_across(page, '.sheet .fn')
        self.assertEqual(selection(page), '', 'shortcuts label drag')
        clear_selection(page)
        double_click_word(page, '.sheet .fn')
        self.assertEqual(selection(page), '', 'shortcuts label double-click')

    def test_empty_service_notice_selects_nothing(self):
        page = self._open_state('empty')
        self.assertTrue(page.locator('.projector__empty').is_visible())
        clear_selection(page)
        drag_across(page, '.projector__empty')
        self.assertEqual(selection(page), '', 'notice drag')
        clear_selection(page)
        double_click_word(page, '.projector__empty')
        self.assertEqual(selection(page), '', 'notice double-click')
        clear_selection(page)
        page.keyboard.press('Control+a')
        self.assertEqual(selection(page), '', 'notice Ctrl+A')

    def _field_round_trip(self, page, selector, value):
        field = page.locator(selector)
        field.click()
        page.keyboard.type(value)
        self.assertEqual(field.input_value(), value)
        box = field.bounding_box()
        page.mouse.move(box['x'] + 6, box['y'] + box['height'] / 2)
        page.mouse.down()
        page.mouse.move(box['x'] + box['width'] * 0.55, box['y'] + box['height'] / 2, steps=8)
        page.mouse.up()
        dragged = page.evaluate("""(sel) => {
          const el = document.querySelector(sel);
          return {start: el.selectionStart, end: el.selectionEnd, value: el.value};
        }""", selector)
        self.assertGreater(dragged['end'], dragged['start'], f'{selector}: {dragged}')
        span = dragged['value'][dragged['start']:dragged['end']]
        self.assertTrue(value.startswith(span), f'{selector}: {span!r}')
        page.keyboard.press('Control+c')
        self.assertEqual(page.evaluate("() => navigator.clipboard.readText()"), span, selector)

        page.keyboard.press('Control+a')
        whole = page.evaluate("""(sel) => {
          const el = document.querySelector(sel);
          return {start: el.selectionStart, end: el.selectionEnd, length: el.value.length};
        }""", selector)
        self.assertEqual((whole['start'], whole['end']), (0, whole['length']), selector)
        page.keyboard.press('Control+c')
        self.assertEqual(page.evaluate("() => navigator.clipboard.readText()"), value, selector)

        page.keyboard.type('X')
        self.assertEqual(field.input_value(), 'X', selector)

        # a selection in the field, then a click outside it: the field loses focus and
        # the page still selects nothing
        page.keyboard.press('Control+a')
        box = page.locator('#cue-prefix').bounding_box()
        page.mouse.click(box['x'] + box['width'] / 2, box['y'] + box['height'] / 2)
        self.assertNotEqual(page.evaluate("() => document.activeElement.id"), selector.lstrip('#'))
        self.assertEqual(selection(page), '', selector)

    def test_the_two_search_fields_keep_selection_and_copy(self):
        page = self._open_state('entries')
        self._field_round_trip(page, '#entry-list-search', 'pujian jemaat')

        page = self._open_state('goto')
        self._field_round_trip(page, '#projectorFindInput', 'Matius 2')
