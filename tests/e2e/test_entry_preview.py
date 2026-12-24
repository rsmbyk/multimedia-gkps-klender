"""The entry preview (spec 032; the entry names itself in the header, spec 085; a song's verse tabs
get a row of their own, spec 153).

A read-only modal: the entry's identity in a pinned header, a scrolling body, and a
sticky Close. Esc and the overlay dismiss it, and focus returns to the trigger. The dialog opens on
its scrolling body, never on a verse tab.
"""
import base64
import tempfile
from datetime import date
import unittest

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import override_settings, tag
from django.urls import reverse

from multimedia.bible import models as bible
from multimedia.songs import models as songs
from multimedia.tatib import models as tatib

try:
    from playwright.sync_api import expect
    from tests.e2e.browser import sync_playwright

    HAS_PLAYWRIGHT = True
except ImportError:  # pragma: no cover - depends on environment
    HAS_PLAYWRIGHT = False


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class EntryPreviewE2ETests(StaticLiveServerTestCase):
    def setUp(self):
        super().setUp()
        lang = bible.Language.objects.create(name='Indonesia')
        version = bible.Version.objects.create(lang=lang, name='Terjemahan Baru', abbreviation='TB')
        book = bible.Book.objects.create(name='Mat', testament='new', number_of_chapters=28)
        matius = bible.BookTranslation.objects.create(
            version=version, book=book, translation='Matius')
        for number in (2, 3):
            bible.Verse.objects.create(book_translation=matius, chapter=5, verse=number,
                                       text=f'ayat {number}')

        songbook = songs.Book.objects.create(name='Kidung Jemaat', short_name='KJ',
                                             is_hymn_book=True)
        song = songs.Song.objects.create(book=songbook, number=152, title='Ada Kuasa')
        for number in (1, 2, 3):
            songs.Verse.objects.create(song=song, number=number, lyric=f'bait {number}')
        # ServiceEntry.verses stores verse IDs, not numbers (spec 189): use the
        # created verses' own IDs so the fixture is valid on any database, not
        # only one where the auto-increment happens to start at 1.
        song_verse_ids = list(song.verse_set.order_by('number').values_list('pk', flat=True)[:2])
        self.tatib = tatib.TataIbadah.objects.create(
            name='Ibadah Minggu', date=date(2026, 10, 4), is_active=True)
        tatib.ServiceEntry.objects.create(
            tatib=self.tatib, order_number=1, kind=tatib.ServiceEntryKind.SCRIPTURE,
            book_translation=matius, chapter=5, verse_start=2, verse_end=3)
        song_entry = tatib.ServiceEntry.objects.create(
            tatib=self.tatib, order_number=2, kind=tatib.ServiceEntryKind.SONG,
            song=song, verses=song_verse_ids)
        if self._testMethodName == 'test_a_song_preview_verse_tabs_keep_equal_circles_and_scroll':
            for number in range(4, 13):
                songs.Verse.objects.create(song=song, number=number, lyric=f'bait {number}')
            # Still verse IDs (spec 189), not the numbers 1-12.
            song_entry.verses = list(
                song.verse_set.order_by('number').values_list('pk', flat=True))
            song_entry.save(update_fields=['verses'])
        if self._testMethodName == 'test_a_song_preview_gives_its_long_title_the_header_width':
            long_song = songs.Song.objects.create(
                book=songbook, number=581, title='Sangap di Jahowa ' + 'A' * 47)
            for number in (1, 2):                        # two verses, so the tab row renders
                songs.Verse.objects.create(song=long_song, number=number, lyric=f'bait {number}')
            long_verse_ids = list(long_song.verse_set.order_by('number').values_list('pk', flat=True))
            tatib.ServiceEntry.objects.create(
                tatib=self.tatib, order_number=5, kind=tatib.ServiceEntryKind.SONG,
                song=long_song, verses=long_verse_ids)
        tatib.ServiceEntry.objects.create(
            tatib=self.tatib, order_number=3, kind=tatib.ServiceEntryKind.TEXT,
            title='Long prayer', text='\n'.join(f'Line {number}' for number in range(1, 70)))

        tatib.ServiceEntry.objects.create(
            tatib=self.tatib, order_number=4, kind=tatib.ServiceEntryKind.TEXT,
            text='L : Marilah kita bangun berdiri.')

        self._playwright = sync_playwright().start()
        try:
            self.browser = self._playwright.chromium.launch()
        except Exception as error:  # pragma: no cover - depends on environment
            self._playwright.stop()
            raise unittest.SkipTest(f'playwright browser unavailable: {error}')

    def tearDown(self):
        self.browser.close()
        self._playwright.stop()
        super().tearDown()

    def _dismiss_drawer(self, page):
        # At <=1272px the sidebars are drawers over the stage (spec 138); tests
        # that shrink the viewport must dismiss them before hovering the stage,
        # exactly as an operator does. Above that width this is a no-op. The
        # backdrop click covers a direct load; after a resize crossing the
        # chapters drawer can cover the stage with no backdrop up, so fall back
        # to the drawers' own collapse controls.
        if page.evaluate('window.innerWidth') > 1272:
            return
        backdrop = page.locator('#drawerBackdrop')
        if backdrop.is_visible():
            width = page.evaluate('window.innerWidth')
            backdrop.click(position={'x': max(width - 8, 1), 'y': 40})
            expect(backdrop).to_be_hidden()
            return
        chapters = page.locator('#chapters')
        if chapters.is_visible():
            page.locator('#chCollapse').click()
            expect(chapters).to_be_hidden()
        panel = page.locator('#panel')
        if panel.is_visible():
            page.locator('#panelCollapse').click()
            expect(panel).to_be_hidden()

    def _page(self):
        context = self.browser.new_context(viewport={'width': 1440, 'height': 900},
                                           color_scheme='light')
        # Pin the light theme: the daynight default (spec 267) resolves by sun
        # position, which would otherwise make colour assertions clock-dependent.
        context.add_init_script("localStorage.setItem('gkps-theme', 'light')")
        page = context.new_page()
        page.goto(self.live_server_url + reverse('web-tatib-service', args=[self.tatib.pk]))
        page.wait_for_load_state('networkidle')
        return page

    def _open_preview(self, page, index):
        self._dismiss_drawer(page)
        item = page.locator('.tatib__item').nth(index)
        item.scroll_into_view_if_needed()
        item.hover()
        item.locator('[data-preview-open]').click()
        page.wait_for_selector('#previewModal[open]')
        # Geometry assertions must not measure the entrance scale animation.
        page.wait_for_function(
            "() => document.getAnimations().every(a => a.playState === 'finished')")

    def test_the_modal_preview_shows_each_kind_before_saving(self):
        page = self._page()

        def open_modal(text):
            item = page.locator('.tatib__item', has_text=text).first
            item.hover()
            item.locator('[data-entry-edit]').click()
            page.wait_for_selector('#editorModal[open]')
            return page.locator('#editorContent form[data-entry-form]')

        def close_modals():
            if page.locator('#previewModal').evaluate("el => el.open"):
                page.keyboard.press('Escape')
                page.wait_for_timeout(150)
            if page.locator('#editorModal').evaluate("el => el.open"):
                page.keyboard.press('Escape')
                page.wait_for_timeout(150)
            if page.locator('#editorLeaveDialog').evaluate("el => el.open"):
                page.locator('[data-leave-accept]').click()
                page.wait_for_timeout(150)

        form = open_modal('Matius 5:2-3')
        form.locator('[data-entry-preview]').click()
        page.wait_for_selector('#previewModal[open]')
        expect(page.locator('#previewContent')).to_contain_text('ayat 2', timeout=10000)
        self.assertEqual(page.locator('#previewTitle').inner_text(), 'Matius 5:2-3')
        close_modals()

        form = open_modal('Ada Kuasa')
        form.locator('[data-entry-preview]').click()
        page.wait_for_selector('#previewModal[open]')
        expect(page.locator('#previewContent')).to_contain_text('bait 1', timeout=10000)
        self.assertIn('Ada Kuasa', page.locator('#previewTitle').inner_text())
        close_modals()

        page.locator('.entry__add-btn[data-entry-open="media"]').last.click(force=True)
        page.wait_for_selector('#editorModal[open]')
        form = page.locator('#editorContent form[data-entry-form="media"]')
        handle, path = tempfile.mkstemp(suffix='.png')
        with open(handle, 'wb') as handle_file:
            handle_file.write(base64.b64decode(
                'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk'
                '+A8AAQUBAScY42YAAAAASUVORK5CYII='))
        form.locator('input[data-media-file]').set_input_files(path)
        expect(form.locator('[data-entry-preview]')).to_be_enabled(timeout=5000)
        form.locator('[data-entry-preview]').click()
        page.wait_for_selector('#previewModal[open]')
        expect(page.locator('#previewContent img').first).to_be_visible(timeout=10000)
        close_modals()

    def test_a_passage_preview_shows_its_reference_and_full_text(self):
        page = self._page()
        self._open_preview(page, 0)
        expect(page.locator('.preview__head')).to_be_visible()
        self.assertEqual(page.locator('#previewTitle').inner_text(), 'Matius 5:2-3')
        body = page.locator('#previewContent').inner_text()
        self.assertNotIn('Matius 5:2-3', body)          # named once, up in the header
        self.assertIn('ayat 2', body)
        self.assertIn('ayat 3', body)
        page.keyboard.press('Escape')
        page.wait_for_function("!document.querySelector('#previewModal[open]')")

    def test_the_preview_dialog_sits_on_the_shared_scrim(self):
        """The preview shares the editor's scrim and lift (spec 086)."""
        page = self._page()
        self._open_preview(page, 0)
        scrim = page.evaluate("""() => getComputedStyle(
          document.querySelector('#previewModal'), '::backdrop').backgroundColor""")
        dialog = page.evaluate(
            "() => getComputedStyle(document.querySelector('#previewModal')).backgroundColor")
        self.assertEqual(scrim, 'rgba(20, 20, 18, 0.52)')
        self.assertNotEqual(scrim, dialog)

        shadow = page.evaluate(
            "() => getComputedStyle(document.querySelector('#previewModal')).boxShadow")
        self.assertIn('0px 0px 0px 1px', shadow)
        self.assertIn('48px', shadow)

        painted = page.screenshot(clip={'x': 6, 'y': 6, 'width': 2, 'height': 2})
        page.add_style_tag(content='.preview::backdrop { background: transparent !important; }')
        self.assertNotEqual(
            painted, page.screenshot(clip={'x': 6, 'y': 6, 'width': 2, 'height': 2}))
    def test_a_titled_text_preview_names_it_in_the_header(self):
        page = self._page()
        self._open_preview(page, 2)                     # the titled, long text
        expect(page.locator('.preview__head')).to_be_visible()
        self.assertEqual(page.locator('#previewTitle').inner_text(), 'Long prayer')
        self.assertNotIn('Long prayer', page.locator('#previewContent').inner_text())
        self.assertEqual(page.locator('#previewModal').get_attribute('aria-labelledby'),
                         'previewTitle')

    def test_an_untitled_text_preview_has_no_header(self):
        page = self._page()
        self._open_preview(page, 3)                     # a text with no title
        expect(page.locator('.preview__head')).to_be_hidden()
        expect(page.locator('#previewContent')).to_contain_text('Marilah kita bangun berdiri')
        self.assertEqual(page.locator('#previewModal').get_attribute('aria-label'), 'Preview')
        self.assertIsNone(page.locator('#previewModal').get_attribute('aria-labelledby'))

    def test_the_preview_header_stays_put_while_the_body_scrolls(self):
        page = self._page()
        page.set_viewport_size({'width': 900, 'height': 380})
        self._open_preview(page, 2)
        head = page.locator('.preview__head')
        head_top = head.bounding_box()['y']
        page.locator('#previewContent').evaluate('el => { el.scrollTop = 120; }')
        page.wait_for_function("document.querySelector('#previewContent').scrollTop > 100")
        self.assertEqual(head.bounding_box()['y'], head_top)
        self.assertGreater(page.locator('#previewContent').evaluate('el => el.scrollTop'), 100)

    def test_short_preview_arrow_keys_do_not_scroll_the_page(self):
        page = self._page()
        page.set_viewport_size({'width': 900, 'height': 380})
        self._open_preview(page, 0)
        body = page.locator('#previewContent')
        self.assertLessEqual(body.evaluate('el => el.scrollHeight'),
                             body.evaluate('el => el.clientHeight'))
        body.locator('.preview__line').first.click()
        page.wait_for_timeout(400)  # let the pane's opener scroll settle
        page_scroll = page.evaluate('window.scrollY')
        page.keyboard.press('ArrowDown')
        page.keyboard.press('ArrowUp')
        page.wait_for_timeout(150)
        self.assertEqual(body.evaluate('el => el.scrollTop'), 0)
        self.assertEqual(page.evaluate('window.scrollY'), page_scroll)

    def test_a_song_preview_tabs_between_its_verses(self):
        page = self._page()
        self._open_preview(page, 1)
        tabs = page.locator('.preview__versetabs .preview__tab')  # the band below the header (spec 153)
        self.assertEqual(tabs.count(), 2)
        self.assertIn('bait 1', page.locator('#previewContent .preview__panel').first.inner_text())
        tabs.nth(1).click()
        self.assertIn('bait 2', page.locator('#previewContent .preview__panel').nth(1).inner_text())
        self.assertTrue(page.evaluate(
            'document.activeElement === document.querySelectorAll(".preview__versetabs .preview__tab")[1]'))

    def test_a_song_preview_verse_tabs_keep_equal_circles_and_scroll(self):
        page = self._page()
        self._open_preview(page, 1)
        page.set_viewport_size({'width': 390, 'height': 844})
        tabs = page.locator('.preview__versetabs .preview__tab')
        self.assertEqual(tabs.count(), 12)
        self.assertEqual(tabs.evaluate_all('''els => els.map(el => {
          const box = el.getBoundingClientRect();
          return [box.width, box.height, getComputedStyle(el).borderRadius];
        })'''), [[30, 30, '50%']] * 12)
        tablist = page.locator('.preview__versetabs .preview__tabs')
        self.assertGreater(tablist.evaluate('el => el.scrollWidth'),
                           tablist.evaluate('el => el.clientWidth'))
        self.assertTrue(tabs.first.evaluate('''el => {
          const box = el.getBoundingClientRect();
          const viewport = el.closest('.preview__tabs').getBoundingClientRect();
          return box.left >= viewport.left && box.right <= viewport.right;
        }'''))
        tabs.nth(11).click()
        self.assertIn('bait 12', page.locator('#previewContent .preview__panel').nth(11).inner_text())
        self.assertEqual(tabs.nth(11).evaluate('el => el.getBoundingClientRect().width'), 30)
        tablist.evaluate('el => { el.scrollLeft = el.scrollWidth; }')
        self.assertTrue(tabs.nth(11).evaluate('''el => {
          const box = el.getBoundingClientRect();
          const viewport = el.closest('.preview__tabs').getBoundingClientRect();
          return box.left >= viewport.left && box.right <= viewport.right;
        }'''))

    def test_clicking_long_preview_text_allows_arrow_key_scrolling(self):
        page = self._page()
        page.set_viewport_size({'width': 900, 'height': 380})
        self._open_preview(page, 2)
        body = page.locator('#previewContent')
        self.assertGreater(body.evaluate('el => el.scrollHeight'),
                           body.evaluate('el => el.clientHeight'))
        body.locator('.preview__line').first.click()
        self.assertEqual(page.evaluate('document.activeElement.id'), 'previewContent')
        page.wait_for_timeout(400)  # let the pane's opener scroll settle before measuring it
        page_scroll = page.evaluate('window.scrollY')
        page.keyboard.press('ArrowDown')
        page.wait_for_function("document.querySelector('#previewContent').scrollTop >= 30")
        moved = body.evaluate('el => el.scrollTop')
        page.keyboard.press('ArrowUp')
        page.wait_for_function("document.querySelector('#previewContent').scrollTop < %d" % moved)
        page.wait_for_function("document.querySelector('#previewContent').scrollTop === 0")
        page.keyboard.press('ArrowUp')
        page.wait_for_timeout(150)
        self.assertEqual(page.evaluate('window.scrollY'), page_scroll)
        page.keyboard.press('Escape')
        page.wait_for_function("!document.querySelector('#previewModal[open]')")

    def test_a_song_preview_header_reads_the_short_reference(self):
        page = self._page()
        self._open_preview(page, 1)
        self.assertEqual(page.locator('#previewTitle').inner_text(), 'KJ 152 — Ada Kuasa')
        self.assertFalse(page.locator('#previewContent').inner_text().startswith('KJ 152'))

    def test_a_song_entry_reads_its_short_reference_and_verse_line(self):
        page = self._page()
        item = page.locator('.tatib__item').nth(1)           # the song entry
        self.assertEqual(item.locator('.read__sec').inner_text(), 'KJ 152 — Ada Kuasa')
        self.assertEqual(item.locator('.read__sub').inner_text(), 'Bait 1–2')

    def test_the_overlay_closes_the_preview(self):
        page = self._page()
        self._open_preview(page, 0)
        page.mouse.click(20, 20)                       # the backdrop
        page.wait_for_function("!document.querySelector('#previewModal[open]')")

    def test_a_song_preview_gives_its_long_title_the_header_width(self):
        """The tabs left the title's row, so the title takes the header's whole content width (spec 153)."""
        page = self._page()
        self._open_preview(page, 4)                     # the long-titled song
        measured = page.evaluate("""() => {
          const head = document.querySelector('.preview__head');
          const title = document.querySelector('#previewTitle');
          const style = getComputedStyle(head);
          return {
            title: title.getBoundingClientRect().width,
            content: head.getBoundingClientRect().width
              - parseFloat(style.paddingLeft) - parseFloat(style.paddingRight),
            ellipsized: title.scrollWidth > title.clientWidth + 1,
          };
        }""")
        self.assertTrue(measured['ellipsized'], 'the fixture title must be wider than the header')
        self.assertAlmostEqual(measured['title'], measured['content'], delta=0.5)

    def test_a_song_preview_puts_its_verse_tabs_under_the_header(self):
        page = self._page()
        self._open_preview(page, 1)
        geometry = page.evaluate("""() => {
          const dialog = document.querySelector('#previewModal').getBoundingClientRect();
          const head = document.querySelector('.preview__head');
          const band = document.querySelector('.preview__versetabs');
          const headBox = head.getBoundingClientRect();
          const bandBox = band.getBoundingClientRect();
          return {
            inHead: head.contains(band),
            headHeight: headBox.height,
            bandTop: bandBox.top - dialog.top,
            headBottom: headBox.bottom - dialog.top,
            tabs: band.querySelectorAll('.preview__tab').length,
            firstTab: band.querySelector('.preview__tab').getBoundingClientRect().left - dialog.left,
          };
        }""")
        self.assertFalse(geometry['inHead'], 'the tab band is the header band\'s sibling, not its child')
        self.assertEqual(geometry['tabs'], 2)
        self.assertAlmostEqual(geometry['headHeight'], 52, delta=0.5)
        self.assertAlmostEqual(geometry['bandTop'], geometry['headBottom'], delta=0.5)
        self.assertAlmostEqual(geometry['firstTab'], 22, delta=0.5)

    def test_a_song_preview_draws_one_header_rule_below_the_tabs(self):
        page = self._page()
        self._open_preview(page, 1)
        measured = page.evaluate("""() => {
          const head = document.querySelector('.preview__head');
          const band = document.querySelector('.preview__versetabs');
          const tab = band.querySelector('.preview__tab').getBoundingClientRect();
          const bandBox = band.getBoundingClientRect();
          const line = document.querySelector('#previewContent .preview__line').getBoundingClientRect();
          return {
            headRule: getComputedStyle(head).borderBottomWidth,
            bandRule: getComputedStyle(band).borderBottomWidth,
            tabToRule: bandBox.bottom - tab.bottom,
            ruleToLine: line.top - bandBox.bottom,
          };
        }""")
        self.assertEqual(measured['headRule'], '0px')
        self.assertEqual(measured['bandRule'], '1px')
        self.assertAlmostEqual(measured['tabToRule'], 15, delta=0.5)   # 14px band padding + its 1px rule
        self.assertAlmostEqual(measured['ruleToLine'], 22, delta=0.5)  # the body's own top padding

    def test_a_passage_preview_keeps_its_header_box_and_rule(self):
        page = self._page()
        self._open_preview(page, 0)                     # the passage
        measured = page.evaluate("""() => {
          const dialog = document.querySelector('#previewModal').getBoundingClientRect();
          const head = document.querySelector('.preview__head');
          const band = document.querySelector('.preview__versetabs');
          const body = document.querySelector('#previewContent');
          const headBox = head.getBoundingClientRect();
          return {
            headHeight: headBox.height,
            headRule: getComputedStyle(head).borderBottomWidth,
            bandHidden: band.hidden,
            bandDisplay: getComputedStyle(band).display,
            bodyTop: body.getBoundingClientRect().top - dialog.top,
            headBottom: headBox.bottom - dialog.top,
          };
        }""")
        self.assertAlmostEqual(measured['headHeight'], 52, delta=0.5)
        self.assertEqual(measured['headRule'], '1px')
        self.assertEqual(page.evaluate('document.activeElement.id'), 'previewContent')
        self.assertTrue(measured['bandHidden'])
        self.assertEqual(measured['bandDisplay'], 'none')
        self.assertAlmostEqual(measured['bodyTop'], measured['headBottom'], delta=0.5)

    def test_a_song_preview_opens_with_the_body_focused(self):
        page = self._page()
        self._open_preview(page, 1)
        self.assertEqual(page.evaluate('document.activeElement.id'), 'previewContent')
        self.assertFalse(page.evaluate(
            "document.querySelector('.preview__tab').matches(':focus-visible')"))

    def test_a_song_preview_opened_by_keyboard_focuses_the_body(self):
        page = self._page()
        item = page.locator('.tatib__item').nth(1)
        item.scroll_into_view_if_needed()
        item.hover()
        opener = item.locator('[data-preview-open]')
        opener.focus()
        page.keyboard.press('Enter')
        page.wait_for_selector('#previewModal[open]')
        self.assertEqual(page.evaluate('document.activeElement.id'), 'previewContent')
        self.assertTrue(page.evaluate(
            "document.querySelector('#previewContent').matches(':focus-visible')"))
        self.assertFalse(page.evaluate(
            "document.querySelector('.preview__tab').matches(':focus-visible')"))

    def test_tab_from_the_body_reaches_the_selected_verse_tab(self):
        page = self._page()
        self._open_preview(page, 1)
        page.keyboard.press('Tab')
        self.assertTrue(page.evaluate(
            "document.activeElement.classList.contains('preview__tab')"))
        self.assertEqual(page.evaluate("document.activeElement.getAttribute('aria-selected')"),
                         'true')
        page.keyboard.press('Shift+Tab')
        self.assertEqual(page.evaluate('document.activeElement.id'), 'previewContent')

    def test_the_modal_preview_shows_the_edited_text_before_saving(self):
        page = self._page()
        item = page.locator('.tatib__item', has_text='Marilah kita bangun berdiri').first
        item.hover()
        item.locator('[data-entry-edit]').click()
        page.wait_for_selector('#editorModal[open]')
        form = page.locator('#editorContent form[data-entry-form="text"]')
        form.locator('textarea[name="text"]').fill('Edited in the modal, not saved yet.')
        form.locator('[data-entry-preview]').click()
        page.wait_for_selector('#previewModal[open]')
        self.assertIn('Edited in the modal, not saved yet.',
                      page.locator('#previewContent').inner_text())
        page.keyboard.press('Escape')
        page.wait_for_function("!document.querySelector('#previewModal[open]')")
        self.assertNotIn('Edited in the modal, not saved yet.',
                         page.locator('.stage').inner_text())
    def _open_entry_modal(self, page, text):
        item = page.locator('.tatib__item', has_text=text).first
        item.hover()
        item.locator('[data-entry-edit]').click()
        page.wait_for_selector('#editorModal[open]')
        return page.locator('#editorContent form[data-entry-form]')
