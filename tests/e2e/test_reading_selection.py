"""Text selection on the reading pages (spec 318).

The owner's map, region by region: the reading header selects only its eyebrow
and its title; search selects everything except the phone Filter sheet dialog
(`dialog.search-sheet`, the desktop filter panel `aside.search-aside` stays
selectable); the Bible, song and Tata Ibadah text selects as today except the
service's add-row labels and entry-action labels (and the phone action sheet's
actions); the entry preview modal selects everything except the break labels
and the screen-mode labels. The shell — main rail, sidebar list and chapter
rail (and the phone Filter sheet) — selects nothing, while the search fields
inside it (`#bookFilter`, `#songFilter`) keep text selection.

The rules are CSS (`static/styles/design/components.css`, spec 318 block), so
the tests read computed `user-select` and drive real gestures through Chromium.
"""
import struct
import unittest
import zlib
from datetime import date

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import override_settings, tag
from django.urls import reverse

from multimedia.bible import models as bible
from multimedia.songs import models as songs
from multimedia.tatib import models as tatib

try:
    from tests.e2e.browser import sync_playwright
    HAS_PLAYWRIGHT = True
except ImportError:  # pragma: no cover - depends on environment
    HAS_PLAYWRIGHT = False


SENTINEL = 'GKPS318!'


def selection(page):
    return page.evaluate("() => window.getSelection().toString()")


def _decode_png(data):
    """Minimal PNG reader for Playwright screenshots (8-bit RGB, non-interlaced)."""
    assert data[:8] == b'\x89PNG\r\n\x1a\n'
    pos, idat, width, height, colour = 8, b'', 0, 0, 0
    while pos < len(data):
        length = struct.unpack('>I', data[pos:pos + 4])[0]
        tag = data[pos + 4:pos + 8]
        chunk = data[pos + 8:pos + 8 + length]
        pos += 12 + length
        if tag == b'IHDR':
            width, height, _depth, colour = struct.unpack('>IIBB', chunk[:10])
        elif tag == b'IDAT':
            idat += chunk
        elif tag == b'IEND':
            break
    raw = zlib.decompress(idat)
    bpp = {2: 3, 6: 4}[colour]
    stride = width * bpp
    rows, prev, i = [], bytearray(stride), 0
    for _ in range(height):
        mode = raw[i]
        i += 1
        line = bytearray(raw[i:i + stride])
        i += stride
        if mode == 1:
            for x in range(bpp, stride):
                line[x] = (line[x] + line[x - bpp]) & 0xFF
        elif mode == 2:
            for x in range(stride):
                line[x] = (line[x] + prev[x]) & 0xFF
        elif mode == 3:
            for x in range(stride):
                left = line[x - bpp] if x >= bpp else 0
                line[x] = (line[x] + ((left + prev[x]) >> 1)) & 0xFF
        elif mode == 4:
            for x in range(stride):
                a = line[x - bpp] if x >= bpp else 0
                bb = prev[x]
                cc = prev[x - bpp] if x >= bpp else 0
                p = a + bb - cc
                pa, pb, pc = abs(p - a), abs(p - bb), abs(p - cc)
                pr = a if (pa <= pb and pa <= pc) else (bb if pb <= pc else cc)
                line[x] = (line[x] + pr) & 0xFF
        rows.append(bytes(line))
        prev = line
    return width, height, bpp, rows


def painted_pixels(a, b, threshold=12):
    """Count pixels whose colour differs by more than `threshold` between two PNGs."""
    w1, h1, bpp1, r1 = _decode_png(a)
    w2, h2, bpp2, r2 = _decode_png(b)
    assert (w1, h1) == (w2, h2) and bpp1 == bpp2
    count = 0
    for y in range(h1):
        row_a, row_b = r1[y], r2[y]
        for x in range(w1):
            pa = row_a[x * bpp1:x * bpp1 + 3]
            pb = row_b[x * bpp2:x * bpp2 + 3]
            if pa != pb and max(abs(pa[k] - pb[k]) for k in range(3)) > threshold:
                count += 1
    return count


def clear_selection(page):
    page.evaluate("""() => {
      if (document.activeElement && document.activeElement.blur) document.activeElement.blur();
      window.getSelection().removeAllRanges();
    }""")


def computed_user_select(page, selectors):
    return page.evaluate("""(sels) => {
      const out = {};
      for (const sel of sels) {
        const el = document.querySelector(sel);
        out[sel] = el ? getComputedStyle(el).userSelect : null;
      }
      return out;
    }""", selectors)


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


def drag_between(page, start_selector, end_selector):
    """Drag across the text from the start element's first word to the end element's last."""
    span = page.evaluate("""([startSel, endSel]) => {
      const firstTextNode = (el) => {
        const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
        let node = walker.nextNode();
        while (node && !node.textContent.trim()) node = walker.nextNode();
        return node;
      };
      const startEl = document.querySelector(startSel);
      const ends = [...document.querySelectorAll(endSel)];
      const endEl = ends[ends.length - 1];
      if (!startEl || !endEl) return null;
      const startNode = firstTextNode(startEl);
      const endNode = firstTextNode(endEl);
      if (!startNode || !endNode) return null;
      const range = document.createRange();
      range.setStart(startNode, startNode.textContent.search(/\\S/));
      range.setEnd(endNode, endNode.textContent.trimEnd().length);
      const rects = [...range.getClientRects()].filter(r => r.width > 1 && r.height > 1);
      if (!rects.length) return null;
      const first = rects[0];
      const last = rects[rects.length - 1];
      return {
        x1: first.left + 1, y1: first.top + first.height / 2,
        x2: last.right - 1, y2: last.top + last.height / 2,
      };
    }""", [start_selector, end_selector])
    if span is None:
        raise AssertionError(f'no text between {start_selector} and {end_selector}')
    drag(page, span)


def double_click_word(page, selector):
    point = text_point(page, selector)
    if point is None:
        raise AssertionError(f'no word to double-click in {selector}')
    page.mouse.dblclick(point['x'], point['y'])


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class ReadingSelectionE2ETests(StaticLiveServerTestCase):
    def setUp(self):
        super().setUp()
        lang = bible.Language.objects.create(name='Indonesia')
        self.version = bible.Version.objects.create(
            lang=lang, name='Terjemahan Baru', abbreviation='TB')
        sim_lang = bible.Language.objects.create(name='Simalungun')
        self.sim_version = bible.Version.objects.create(
            lang=sim_lang, name='Simalungun', abbreviation='SIM')
        self.kej = bible.Book.objects.create(name='Kej', testament='old', number_of_chapters=50)
        self.kej_tb = bible.BookTranslation.objects.create(
            version=self.version, book=self.kej, translation='Kejadian')
        bible.Verse.objects.create(
            book_translation=self.kej_tb, chapter=1, verse=1,
            text='Pada mulanya Allah menciptakan langit dan bumi.')
        self.mat = bible.Book.objects.create(name='Mat', testament='new', number_of_chapters=28)
        self.mat_tb = bible.BookTranslation.objects.create(
            version=self.version, book=self.mat, translation='Matius')
        self.mat_sim = bible.BookTranslation.objects.create(
            version=self.sim_version, book=self.mat, translation='Mateus', abbreviation='Mat')
        bible.Verse.objects.create(
            book_translation=self.mat_tb, chapter=5, verse=1,
            text='Ketika Yesus melihat orang banyak itu, naiklah Ia ke atas bukit dan '
                 'setelah Ia duduk, datanglah murid-murid-Nya kepada-Nya.')
        bible.Verse.objects.create(
            book_translation=self.mat_tb, chapter=5, verse=2,
            text='Lalu Ia membuka mulut-Nya dan mengajar mereka, kata-Nya:')
        bible.Verse.objects.create(
            book_translation=self.mat_tb, chapter=5, verse=3,
            text='Berbahagialah orang yang miskin di hadapan Allah, karena merekalah yang '
                 'empunya Kerajaan Sorga.')
        bible.Verse.objects.create(
            book_translation=self.mat_tb, chapter=5, verse=4,
            text='Kasih karunia menyertai kamu sekalian.')
        bible.Verse.objects.create(
            book_translation=self.mat_sim, chapter=5, verse=1,
            text='Anak ni Mateus ayat sada.')
        self.nkb = songs.Book.objects.create(
            name='Nyanyikanlah Kidung Baru', short_name='NKB', is_hymn_book=True)
        self.hymn = songs.Song.objects.create(book=self.nkb, number=12, title='Di Waktu Pagi')
        songs.Verse.objects.create(song=self.hymn, number=1, lyric='Di waktu pagi aku bersyukur')
        songs.Song.objects.create(book=self.nkb, number=13, title='Sinar Pagi')
        self.harian = songs.Book.objects.create(
            name='Kidung Harian', short_name='KH', is_hymn_book=False)
        self.song = songs.Song.objects.create(book=self.harian, title='Nyanyian Pembuka')
        songs.Verse.objects.create(
            song=self.song, number=1, lyric='Haleluya, pujilah Tuhan, hai segala bangsa')
        songs.Verse.objects.create(
            song=self.song, number=2, lyric='Kasih karunia menyertai kamu sekalian.')
        songs.Song.objects.create(book=self.harian, title='Doa Pagi')
        self.service = tatib.TataIbadah.objects.create(
            name='Ibadah Syukur', date=date(2026, 12, 20), is_active=True)
        tatib.ServiceEntry.objects.create(
            tatib=self.service, kind=tatib.ServiceEntryKind.TEXT, order_number=1,
            title='Nyanyian Pembuka',
            text='Haleluya, pujilah Tuhan,\nhai segala bangsa\nDOA\nTuhan, dengarkanlah doa kami.')
        tatib.ServiceEntry.objects.create(
            tatib=self.service, kind=tatib.ServiceEntryKind.TEXT, order_number=2,
            title='Doa Syafaat', text='Tuhan, dengarkanlah doa kami.')
        self.other_service = tatib.TataIbadah.objects.create(
            name='Ibadah Malam', date=date(2026, 12, 21), is_active=True)
        tatib.ServiceEntry.objects.create(
            tatib=self.other_service, kind=tatib.ServiceEntryKind.TEXT, order_number=1,
            title='Pembuka', text='Selamat malam.')
        self.template = tatib.TataIbadah.objects.create(
            name='Kerangka Ibadah', kind=tatib.TataIbadahKind.TEMPLATE, is_active=True)
        tatib.ServiceEntry.objects.create(
            tatib=self.template, kind=tatib.ServiceEntryKind.TEXT, order_number=1,
            title='Votum', text='Pertolongan kita adalah dalam nama Tuhan.')
        tatib.ServiceEntry.objects.create(
            tatib=self.template, kind=tatib.ServiceEntryKind.CHOICE,
            fill_kind=tatib.SlotKind.TEXT, title='Doa Pengutusan', order_number=2)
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

    def _open(self, name, args=(), query='', width=1440, height=900, touch=False):
        options = {'viewport': {'width': width, 'height': height}}
        if touch:
            options.update(is_mobile=True, has_touch=True)
        context = self.browser.new_context(**options)
        context.grant_permissions(['clipboard-read', 'clipboard-write'])
        self._contexts.append(context)
        page = context.new_page()
        page.set_default_timeout(8000)
        page.goto(self.live_server_url + reverse(name, args=list(args)) + query)
        page.wait_for_load_state('networkidle')
        return page

    def _bible_page(self):
        return self._open('web-bible-chapter', [self.mat.pk, 5])

    def _song_page(self):
        return self._open('web-song', [self.song.pk])

    def _service_page(self, width=1440, height=900, touch=False):
        return self._open('web-tatib-service', [self.service.pk],
                          width=width, height=height, touch=touch)

    # ---------- the computed map and the shell ----------

    def test_computed_map_on_the_bible_chapter(self):
        page = self._bible_page()
        values = computed_user_select(page, [
            '.rail__name', '.group__head', '.book__n', '.ch-num',
            '.read__head', '.read__eyebrow', '.read__title',
            '.read__lang a', '.reading-history button', '.read__project-btn',
            '.v__n', '#readBody .v', '#bookFilter', '#songFilter',
        ])
        self.assertEqual(values, {
            '.rail__name': 'none', '.group__head': 'none', '.book__n': 'none',
            '.ch-num': 'none',
            '.read__head': 'none', '.read__eyebrow': 'text', '.read__title': 'text',
            '.read__lang a': 'none', '.reading-history button': 'none',
            '.read__project-btn': 'none',
            '.v__n': 'none', '#readBody .v': 'auto',
            '#bookFilter': 'text', '#songFilter': 'text',
        })

    def test_shell_drag_and_double_click_select_nothing(self):
        page = self._bible_page()
        clear_selection(page)
        drag_across(page, '.group__head')
        self.assertEqual(selection(page), '', 'group heading drag')
        clear_selection(page)
        drag_between(page, '.group__head', '.book__n')
        self.assertEqual(selection(page), '', 'heading to last book name')
        clear_selection(page)
        double_click_word(page, '.group__head')
        self.assertEqual(selection(page), '', 'group heading double-click')

    def test_bible_chapter_ctrl_a_takes_the_stage_alone(self):
        page = self._bible_page()
        clear_selection(page)
        page.keyboard.press('Control+a')
        text = selection(page)
        self.assertIn('Ketika Yesus melihat orang banyak itu', text)
        self.assertIn('Matius', text)
        for word in ('Kejadian', 'Project', 'TB', 'SIM', 'Undo', 'Redo'):
            self.assertNotIn(word, text, word)
        page.evaluate("(value) => navigator.clipboard.writeText(value)", SENTINEL)
        page.keyboard.press('Control+c')
        copied = page.evaluate("() => navigator.clipboard.readText()")
        # Windows hands line breaks back as CRLF; the words are what matter.
        self.assertEqual(copied.replace('\r\n', '\n'), text)
        self.assertNotIn('Kejadian', copied)

    # ---------- the header ----------

    def test_header_eyebrow_and_title_select_while_its_controls_do_not(self):
        page = self._bible_page()
        values = computed_user_select(page, [
            '.read__head', '.read__eyebrow', '.read__title', '.read__lang a',
            '.reading-history button', '.read__project-btn',
        ])
        self.assertEqual(values, {
            '.read__head': 'none', '.read__eyebrow': 'text', '.read__title': 'text',
            '.read__lang a': 'none', '.reading-history button': 'none',
            '.read__project-btn': 'none',
        })
        clear_selection(page)
        drag_between(page, '#readName', '#readNo')
        self.assertIn('Matius', selection(page))
        clear_selection(page)
        double_click_word(page, '#readName')
        self.assertEqual(selection(page).strip(), 'Matius')
        clear_selection(page)
        page.keyboard.press('Control+a')
        text = selection(page)
        self.assertIn('Matius', text)
        for word in ('Project', 'TB', 'SIM'):
            self.assertNotIn(word, text, word)

        page = self._open('web-song', [self.hymn.pk])
        self.assertTrue(page.locator('#readEyebrow').is_visible())
        clear_selection(page)
        double_click_word(page, '#readEyebrow')
        self.assertEqual(selection(page).strip(), 'NKB')
        clear_selection(page)
        double_click_word(page, '#readName')
        self.assertEqual(selection(page).strip(), 'Di')

        page = self._song_page()
        self.assertTrue(page.locator('.read__project-btn').is_visible())
        self.assertTrue(page.locator('[data-add-verse]').first.is_visible())
        clear_selection(page)
        page.keyboard.press('Control+a')
        text = selection(page)
        self.assertIn('Nyanyian Pembuka', text)
        for word in ('Project', 'Add verse', 'Nyanyikanlah Kidung Baru', 'Doa Pagi'):
            self.assertNotIn(word, text, word)

    # ---------- search ----------

    def test_search_keeps_the_filter_panel_and_the_filter_sheet_selects_nothing(self):
        page = self._open('web-search', query='?q=kasih')
        page.wait_for_selector('#searchResults')
        values = computed_user_select(page, [
            '.search-aside__title', '.search-aside__opt',
            '.search-sheet__title', '.search-sheet__opt', '.search-sheet__close',
        ])
        self.assertEqual(values, {
            '.search-aside__title': 'auto', '.search-aside__opt': 'auto',
            '.search-sheet__title': 'none', '.search-sheet__opt': 'none',
            '.search-sheet__close': 'none',
        })
        clear_selection(page)
        page.keyboard.press('Control+a')
        text = selection(page)
        self.assertIn('FILTER BY SECTION', text)
        self.assertIn('All', text)
        self.assertIn('Kasih', text)
        clear_selection(page)
        double_click_word(page, '.search-aside__title')
        self.assertEqual(selection(page).strip().upper(), 'FILTER')
        clear_selection(page)
        drag_between(page, '.search-aside__title', '.search-aside__opt')
        self.assertIn('All', selection(page))

        page = self._open('web-search', query='?q=kasih', width=390, height=844, touch=True)
        page.wait_for_selector('#searchFilterTrigger')
        page.click('#searchFilterTrigger')
        page.wait_for_selector('#searchFilterSheet[open]')
        values = computed_user_select(page, [
            '.search-sheet__title', '.search-sheet__opt', '.search-sheet__close',
        ])
        self.assertEqual(values, {
            '.search-sheet__title': 'none', '.search-sheet__opt': 'none',
            '.search-sheet__close': 'none',
        })
        clear_selection(page)
        page.keyboard.press('Control+a')
        self.assertEqual(selection(page), '', 'Filter sheet Ctrl+A')
        page.evaluate("(value) => navigator.clipboard.writeText(value)", SENTINEL)
        page.keyboard.press('Control+c')
        self.assertEqual(page.evaluate("() => navigator.clipboard.readText()"), SENTINEL)
        clear_selection(page)
        drag_across(page, '.search-sheet__title')
        self.assertEqual(selection(page), '', 'Filter sheet title drag')
        clear_selection(page)
        double_click_word(page, '.search-sheet__title')
        self.assertEqual(selection(page), '', 'Filter sheet title double-click')
        clear_selection(page)
        double_click_word(page, '.search-sheet__opt')
        # the chip is a button: its own click may filter; nothing of its label selects
        self.assertEqual(selection(page).strip(), '', 'Filter sheet chip double-click')

    # ---------- reading content and the service labels ----------

    def test_song_and_tatib_ctrl_a_exclude_chrome_and_service_labels(self):
        page = self._song_page()
        clear_selection(page)
        page.keyboard.press('Control+a')
        text = selection(page)
        self.assertIn('Haleluya, pujilah Tuhan', text)
        for word in ('Project', 'Add verse', 'Nyanyikanlah Kidung Baru', 'Doa Pagi'):
            self.assertNotIn(word, text, word)

        page = self._service_page()
        values = computed_user_select(page, [
            '.entry__add-label', '.entry__ctrl-label', '.entry__acts', '.tatib__tx',
        ])
        self.assertEqual(values, {
            '.entry__add-label': 'none', '.entry__ctrl-label': 'none',
            '.entry__acts': 'none', '.tatib__tx': 'auto',
        })
        clear_selection(page)
        page.keyboard.press('Control+a')
        text = selection(page)
        self.assertIn('Haleluya, pujilah Tuhan', text)
        self.assertIn('Nyanyian Pembuka', text)
        for word in ('+ Text', '+ Song', '+ Add option', 'Preview', 'Edit', 'Delete',
                     'Ibadah Malam'):
            self.assertNotIn(word, text, word)

        page = self._open('web-tatib-service', [self.template.pk])
        values = computed_user_select(page, ['.slot__add-row', '.tatib__tx'])
        self.assertEqual(values, {'.slot__add-row': 'none', '.tatib__tx': 'auto'})
        clear_selection(page)
        page.keyboard.press('Control+a')
        text = selection(page)
        self.assertIn('Pertolongan kita adalah dalam nama Tuhan.', text)
        for word in ('+ Add option', '+ Text', '+ Choice', 'Preview', 'Edit', 'Delete'):
            self.assertNotIn(word, text, word)

    def test_phone_action_sheet_actions_do_not_select(self):
        page = self._service_page(width=390, height=844, touch=True)
        page.locator('.tatib__item[data-entry-pk]').first.locator('.tatib__tx').first.tap()
        page.wait_for_selector('#actionSheet[open]')
        values = computed_user_select(page, [
            '.sheet__actions', '.sheet__action span', '.sheet__title',
        ])
        self.assertEqual(values, {
            '.sheet__actions': 'none', '.sheet__action span': 'none',
            '.sheet__title': 'text',
        })
        self.assertIn('Nyanyian Pembuka',
                      page.locator('#actionSheet .sheet__title').inner_text())
        clear_selection(page)
        page.keyboard.press('Control+a')
        text = selection(page)
        self.assertIn('Nyanyian Pembuka', text)
        for word in ('Open song', 'Preview', 'Edit', 'Delete'):
            self.assertNotIn(word, text, word)
        clear_selection(page)
        drag_across(page, '.sheet__actions')
        self.assertEqual(selection(page), '', 'action sheet drag')

    # ---------- the entry preview modal ----------

    def test_preview_modal_break_and_mode_labels_do_not_select(self):
        page = self._service_page()
        page.locator('[data-preview-open]').first.click()
        page.wait_for_selector('#previewModal[open]')
        values = computed_user_select(page, [
            '.preview__gap', '.preview__gap [data-break-label]',
            '.preview__screen-mode', '.preview__screen-mode button',
            '.preview__row',
        ])
        self.assertEqual(values, {
            '.preview__gap': 'none', '.preview__gap [data-break-label]': 'none',
            '.preview__screen-mode': 'none', '.preview__screen-mode button': 'none',
            '.preview__row': 'text',
        })
        clear_selection(page)
        page.keyboard.press('Control+a')
        text = selection(page)
        self.assertIn('Haleluya, pujilah Tuhan,', text)
        self.assertIn('Nyanyian Pembuka', text)
        for word in ('Add break', 'Remove break', 'Multi-line', 'Single-screen',
                     'Custom breaks'):
            self.assertNotIn(word, text, word)
        clear_selection(page)
        drag_across(page, '.preview__gap')
        self.assertEqual(selection(page), '', 'break gap drag')
        clear_selection(page)
        double_click_word(page, '.preview__row')
        self.assertTrue(selection(page).startswith('Haleluya'), selection(page))

    @override_settings(SIDEBAR_EDITORS_REQUIRE_LOGIN=True)
    def test_read_only_preview_footer_does_not_select(self):
        page = self._service_page()
        page.locator('[data-preview-open]').first.click()
        page.wait_for_selector('#previewModal[open]')
        footer = page.locator('[data-mode-readonly]')
        self.assertTrue(footer.is_visible())
        self.assertIn(footer.inner_text().strip(),
                      ('Multi-line', 'Single-screen', 'Custom breaks'))
        mode_text = footer.inner_text().strip()
        values = computed_user_select(page, [
            '.preview__screen-mode', '.preview__mode-readonly', '.preview__row',
        ])
        self.assertEqual(values, {
            '.preview__screen-mode': 'none', '.preview__mode-readonly': 'none',
            '.preview__row': 'text',
        })
        clear_selection(page)
        page.keyboard.press('Control+a')
        text = selection(page)
        self.assertIn('Haleluya, pujilah Tuhan,', text)
        for word in ('Add break', 'Remove break', 'Multi-line', 'Single-screen',
                     'Custom breaks'):
            self.assertNotIn(word, text, word)
        clear_selection(page)
        double_click_word(page, '[data-mode-readonly]')
        self.assertEqual(selection(page), '', mode_text)
        self.assertFalse(page.locator('[data-preview-screen-mode]').is_visible())

    # ---------- controls: fields and stage keep selecting ----------

    def _field_round_trip(self, page, selector, value, click_away, ctrl_a_is_stage=False):
        field = page.locator(selector)
        field.fill(value)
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

        if ctrl_a_is_stage:
            # a sidebar filter: a manual drag selects and copies its span, typing replaces
            # the dragged span; Ctrl+A leaves the field and takes the reading stage
            # instead of the field's value (spec 318 refinement)
            page.keyboard.type('X')
            self.assertEqual(field.input_value(), 'X' + value[dragged['end']:], selector)
            field.fill(value)
            page.keyboard.press('Control+a')
            text = selection(page)
            self.assertIn('Ketika Yesus' if selector == '#bookFilter' else 'Haleluya', text,
                          f'{selector}: {text[:80]!r}')
            self.assertNotEqual(page.evaluate("() => document.activeElement.id"),
                                selector.lstrip('#'))
            self.assertEqual(field.input_value(), value, selector)
            page.keyboard.press('Control+c')
            self.assertEqual(
                page.evaluate("() => navigator.clipboard.readText()").replace('\r\n', '\n').lower(),
                text.lower())
            page.locator(click_away).first.click()
            self.assertEqual(selection(page), '', selector)
            return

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

        page.keyboard.press('Control+a')
        page.locator(click_away).first.click()
        self.assertNotEqual(page.evaluate("() => document.activeElement.id"),
                            selector.lstrip('#'))
        self.assertEqual(selection(page), '', selector)

    def test_search_fields_select_and_copy_on_the_reading_pages(self):
        page = self._bible_page()
        self._field_round_trip(page, '#bookFilter', 'Matius', '.read__title',
                               ctrl_a_is_stage=True)

        page = self._song_page()
        self.assertTrue(page.locator('#songFilter').is_visible())
        self._field_round_trip(page, '#songFilter', 'Haleluya', '.read__title',
                               ctrl_a_is_stage=True)

        page = self._service_page()
        self.assertTrue(page.locator('#songFilter').is_visible())
        self._field_round_trip(page, '#songFilter', 'Doa', '.read__title',
                               ctrl_a_is_stage=True)

        page = self._open('web-search', query='?q=kasih')
        page.wait_for_selector('#searchResults')
        self._field_round_trip(page, '#searchQuery', 'kasih', '.search-results__intro')

    def test_ctrl_a_in_a_sidebar_filter_selects_the_reading_stage(self):
        # spec 318 refinement: a sidebar filter's text is selectable only by hand inside
        # it; Ctrl+A with focus in it takes the reading stage's text instead.
        page = self._bible_page()
        clear_selection(page)
        page.keyboard.press('Control+a')
        baseline = selection(page)
        self.assertIn('Ketika Yesus', baseline)
        page.locator('#bookFilter').fill('Kej')
        self.assertEqual(page.evaluate("() => document.activeElement.id"), 'bookFilter')
        page.keyboard.press('Control+a')
        text = selection(page)
        self.assertEqual(text, baseline)
        self.assertNotIn('Kej', text)
        self.assertEqual(page.locator('#bookFilter').input_value(), 'Kej')
        self.assertEqual(page.evaluate("() => document.activeElement.id"), '')
        page.keyboard.press('Control+c')
        self.assertEqual(
            page.evaluate("() => navigator.clipboard.readText()").replace('\r\n', '\n').lower(),
            text.lower())
        values = computed_user_select(page, ['#bookFilter'])
        self.assertEqual(values, {'#bookFilter': 'text'})

        page = self._song_page()
        page.locator('#songFilter').fill('Doa')
        page.keyboard.press('Control+a')
        text = selection(page)
        self.assertIn('Haleluya, pujilah Tuhan', text)
        self.assertNotIn('Doa', text)
        self.assertEqual(page.locator('#songFilter').input_value(), 'Doa')
        self.assertEqual(page.evaluate("() => document.activeElement.id"), '')

        page = self._service_page()
        page.locator('#songFilter').fill('Kidung')
        page.keyboard.press('Control+a')
        text = selection(page)
        self.assertIn('Haleluya, pujilah Tuhan', text)
        self.assertNotIn('Kidung', text)
        self.assertEqual(page.locator('#songFilter').input_value(), 'Kidung')

        # the stage's own search field keeps the normal field behaviour: Ctrl+A in it
        # selects its value (it is not one of the sidebars' filters)
        page = self._open('web-search', query='?q=kasih')
        page.wait_for_selector('#searchResults')
        page.locator('#searchQuery').fill('kasih')
        page.keyboard.press('Control+a')
        self.assertEqual(selection(page), 'kasih')

    def test_ctrl_a_paints_no_highlight_on_the_sidebar_filters(self):
        # the DOM selection and the clipboard excluded the filters already, but Chromium
        # still painted the highlight over the filter's value and placeholder after a
        # document-level Select All; the filter looks untouched while unfocused
        page = self._bible_page()
        box = page.locator('#bookFilter').bounding_box()
        clip = {'x': box['x'] - 2, 'y': box['y'] - 2,
                'width': box['width'] + 4, 'height': box['height'] + 4}

        page.locator('#bookFilter').fill('Kej')
        page.locator('.read__title').click()
        page.wait_for_timeout(200)
        before = page.screenshot(clip=clip)
        page.keyboard.press('Control+a')
        page.wait_for_timeout(200)
        after = page.screenshot(clip=clip)
        self.assertEqual(painted_pixels(before, after), 0, 'Ctrl+A from the stage painted the filter')

        page.locator('#bookFilter').click()
        page.keyboard.press('Control+a')
        page.wait_for_timeout(200)
        after_field = page.screenshot(clip=clip)
        self.assertEqual(painted_pixels(before, after_field), 0,
                         'Ctrl+A in the filter painted the filter')

        page.locator('#bookFilter').fill('')
        page.locator('.read__title').click()
        page.wait_for_timeout(200)
        before_empty = page.screenshot(clip=clip)
        page.keyboard.press('Control+a')
        page.wait_for_timeout(200)
        after_empty = page.screenshot(clip=clip)
        self.assertEqual(painted_pixels(before_empty, after_empty), 0,
                         'Ctrl+A painted the filter placeholder')

        # a hand drag inside the focused field still paints its selection
        page.locator('#bookFilter').fill('Kejadian')
        page.locator('#bookFilter').click()
        box = page.locator('#bookFilter').bounding_box()
        page.mouse.move(box['x'] + 4, box['y'] + box['height'] / 2)
        page.mouse.down()
        page.mouse.move(box['x'] + box['width'] * 0.3, box['y'] + box['height'] / 2, steps=6)
        page.mouse.up()
        page.wait_for_timeout(200)
        dragged = page.screenshot(clip=clip)
        self.assertGreater(painted_pixels(before, dragged), 20, 'a manual drag should paint its span')

        page = self._song_page()
        page.locator('#songFilter').fill('Doa')
        page.locator('.read__title').click()
        page.wait_for_timeout(200)
        box = page.locator('#songFilter').bounding_box()
        clip = {'x': box['x'] - 2, 'y': box['y'] - 2,
                'width': box['width'] + 4, 'height': box['height'] + 4}
        before = page.screenshot(clip=clip)
        page.keyboard.press('Control+a')
        page.wait_for_timeout(200)
        after = page.screenshot(clip=clip)
        self.assertEqual(painted_pixels(before, after), 0, 'song Ctrl+A painted the filter')

    def test_stage_text_drag_doubleclick_unchanged(self):
        page = self._bible_page()
        values = computed_user_select(page, ['.v__n', '#readBody .v'])
        self.assertEqual(values, {'.v__n': 'none', '#readBody .v': 'auto'})
        clear_selection(page)
        drag_across(page, '#readBody .v > span:not(.v__n)')
        self.assertIn('Ketika Yesus melihat orang banyak itu', selection(page))
        clear_selection(page)
        double_click_word(page, '#readBody .v > span:not(.v__n)')
        self.assertEqual(selection(page).strip(), 'Ketika')

        page = self._song_page()
        values = computed_user_select(page, ['.v__text', '.v__n'])
        self.assertEqual(values, {'.v__text': 'auto', '.v__n': 'none'})
        clear_selection(page)
        drag_across(page, '.v__text')
        self.assertIn('Haleluya, pujilah Tuhan', selection(page))
        clear_selection(page)
        double_click_word(page, '.v__text')
        self.assertTrue(selection(page).startswith('Haleluya'), selection(page))

        page = self._service_page()
        values = computed_user_select(page, ['.tatib__tx'])
        self.assertEqual(values, {'.tatib__tx': 'auto'})
        clear_selection(page)
        drag_across(page, '.tatib__tx')
        self.assertIn('Haleluya, pujilah Tuhan', selection(page))
        clear_selection(page)
        double_click_word(page, '.tatib__tx')
        self.assertTrue(selection(page).startswith('Haleluya'), selection(page))

        page = self._open('web-search', query='?q=kasih')
        page.wait_for_selector('#searchResults')
        clear_selection(page)
        double_click_word(page, '.search-results__intro')
        self.assertEqual(selection(page).strip(), 'Results')

    def test_phone_width_keeps_the_map(self):
        page = self._open('web-bible-chapter', [self.mat.pk, 5],
                          width=390, height=844, touch=True)
        values = computed_user_select(page, ['.v__n', '#readBody .v', '.read__head',
                                             '.read__eyebrow'])
        self.assertEqual(values, {'.v__n': 'none', '#readBody .v': 'none',
                                  '.read__head': 'none', '.read__eyebrow': 'text'})
        clear_selection(page)
        page.keyboard.press('Control+a')
        text = selection(page)
        for word in ('TB', 'SIM', 'Undo', 'Project', 'Kejadian', 'Matius'):
            self.assertNotIn(word, text, word)

        page = self._open('web-song', [self.song.pk], width=390, height=844, touch=True)
        values = computed_user_select(page, ['.v__text', '.v__n'])
        self.assertEqual(values, {'.v__text': 'none', '.v__n': 'none'})

        page = self._service_page(width=390, height=844, touch=True)
        clear_selection(page)
        page.keyboard.press('Control+a')
        text = selection(page)
        self.assertIn('Haleluya, pujilah Tuhan', text)
        for word in ('+ Text', 'Preview', 'Edit', 'Delete', 'Ibadah Malam'):
            self.assertNotIn(word, text, word)
