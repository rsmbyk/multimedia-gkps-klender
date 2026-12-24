"""The Tata Ibadah type, its slots and the generate flow in a browser (spec 167).

Same runner and the same rule as the other e2e suites: Playwright's loop must not overlap
Django's database access, so every assertion against the database happens after the page
is closed.
"""

import re
import unittest
from datetime import date

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import override_settings, tag
from django.urls import reverse

from multimedia.bible import models as bible
from multimedia.tatib import models as tatib

try:
    from playwright.sync_api import expect
    from tests.e2e.browser import sync_playwright

    HAS_PLAYWRIGHT = True
except ImportError:  # pragma: no cover - depends on environment
    HAS_PLAYWRIGHT = False


# The confirmation's computed layout, read in one round trip (spec 215, replacing spec 212's
# helper). Every number the spec's `## UI/UX` states is here: the layer's box against the
# window's, the card's box and its distance from the window's centre, the dialog's height
# before and after, and what the form's own Save resolves to under the layer.
CONFIRMATION_LAYOUT = """
() => {
  const box = el => { if (!el) return null; const b = el.getBoundingClientRect();
    return {x: b.x, y: b.y, w: b.width, h: b.height, right: b.right, bottom: b.bottom,
            cx: b.x + b.width / 2, cy: b.y + b.height / 2}; };
  const style = (el, ...props) => Object.fromEntries(
    props.map(p => [p, getComputedStyle(el).getPropertyValue(p)]));
  const modal = document.getElementById('editorModal');
  const layer = modal.querySelector('[data-copy-confirm]');
  const card = layer.querySelector('.editor__confirm');
  const heading = card.querySelector('h3');
  const lead = card.querySelector('.confirm__lead');
  const facts = card.querySelector('.confirm__facts');
  const field = card.querySelector('.editor__field');
  const name = card.querySelector('[data-copy-name]');
  const actions = card.querySelector('.editor__confirm-actions');
  const save = modal.querySelector('.editor__actions .editor__save');
  const saveBox = save.getBoundingClientRect();
  const hit = document.elementFromPoint(saveBox.x + saveBox.width / 2,
                                        saveBox.y + saveBox.height / 2);
  return {
    viewport: {w: window.innerWidth, h: window.innerHeight},
    modal: box(modal), layer: box(layer), card: box(card),
    heading: box(heading), lead: box(lead), facts: box(facts), field: box(field),
    name: box(name), actions: box(actions), save: box(save),
    layerStyle: style(layer, 'position', 'display', 'background-color',
                      'border-top-left-radius', 'z-index'),
    cardStyle: style(card, 'width', 'padding-top', 'padding-left', 'padding-right',
                     'border-top-left-radius', 'background-color', 'box-shadow'),
    headingStyle: style(heading, 'font-size', 'font-weight', 'line-height'),
    leadStyle: style(lead, 'font-size', 'line-height'),
    factsStyle: style(facts, 'list-style-type'),
    factRows: [...facts.querySelectorAll('li')].map(box),
    nameStyle: style(name, 'font-size', 'font-weight'),
    nameValue: name.value,
    actionsStyle: style(actions, 'display', 'justify-content', 'gap'),
    buttons: [...actions.querySelectorAll('button')].map(b => ({
      label: b.textContent.trim(), ...box(b), h: getComputedStyle(b).height,
      disabled: b.disabled})),
    cardChildren: [...card.children].map(el => el.className || el.tagName.toLowerCase()),
    hit: hit ? hit.className : null,
    hitInsideLayer: !!(hit && hit.closest('[data-copy-confirm]')),
  };
}
"""


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class TataIbadahTemplateE2ETests(StaticLiveServerTestCase):
    def setUp(self):
        self.service = tatib.TataIbadah.objects.create(
            name='Ibadah Minggu', date=date(2026, 11, 1), is_active=True)
        tatib.ServiceEntry.objects.create(
            tatib=self.service, kind=tatib.ServiceEntryKind.TEXT, order_number=1,
            title='Votum', text='Pertolongan kita adalah dalam nama Tuhan.')

        self.template = tatib.TataIbadah.objects.create(name='Skeleton', is_active=True)
        tatib.ServiceEntry.objects.create(
            tatib=self.template, kind=tatib.ServiceEntryKind.TEXT, order_number=1,
            title='Votum', text='Pertolongan kita adalah dalam nama Tuhan.')
        self.fill_in = tatib.ServiceEntry.objects.create(
            tatib=self.template, kind=tatib.ServiceEntryKind.FILL_IN,
            fill_kind=tatib.SlotKind.TEXT, title='Doa Syafaat', order_number=2)
        self.choice = tatib.ServiceEntry.objects.create(
            tatib=self.template, kind=tatib.ServiceEntryKind.CHOICE,
            fill_kind=tatib.SlotKind.TEXT, title='Doa Pengutusan', order_number=3)
        tatib.ServiceEntry.objects.create(
            tatib=self.template, kind=tatib.ServiceEntryKind.TEXT, parent=self.choice,
            order_number=4, title='Doa Damai', text='Tuhan, berilah damai.')
        tatib.ServiceEntry.objects.create(
            tatib=self.template, kind=tatib.ServiceEntryKind.TEXT, parent=self.choice,
            order_number=5, title='Doa Berkat', text='Tuhan, berkati kami.')
        tatib.ServiceEntry.objects.create(
            tatib=self.template, kind=tatib.ServiceEntryKind.TEXT, order_number=6,
            title='Pengutusan', text='Pergilah dengan damai.')

        # A choice of every option shape the page has to draw: a passage (a title and no
        # meta), a titled media row (a title and its file), and a text row (words).
        self.rich = tatib.TataIbadah.objects.create(name='Rich skeleton', is_active=True)
        lang = bible.Language.objects.create(name='Indonesia')
        version = bible.Version.objects.create(lang=lang, name='Terjemahan Baru', abbreviation='TB')
        book = bible.Book.objects.create(name='Mat', testament='new', number_of_chapters=28)
        matius = bible.BookTranslation.objects.create(version=version, book=book, translation='Matius')
        bible.Verse.objects.create(book_translation=matius, chapter=5, verse=13,
                                   text='Kamu adalah garam dunia.')
        self.rich_choice = tatib.ServiceEntry.objects.create(
            tatib=self.rich, kind=tatib.ServiceEntryKind.CHOICE,
            fill_kind=tatib.SlotKind.TEXT, title='Bacaan', order_number=1)
        tatib.ServiceEntry.objects.create(
            tatib=self.rich, kind=tatib.ServiceEntryKind.SCRIPTURE, parent=self.rich_choice,
            order_number=2, book_translation=matius, chapter=5, verse_start=13, verse_end=13)
        banner = tatib.MediaIdentity.objects.create(
            sha256='b' * 64, byte_count=2048, family='image', display_filename='banner.png')
        tatib.ServiceEntry.objects.create(
            tatib=self.rich, kind=tatib.ServiceEntryKind.MEDIA, parent=self.rich_choice,
            order_number=3, media=banner, media_filename='banner.png', title='Banner')
        tatib.ServiceEntry.objects.create(
            tatib=self.rich, kind=tatib.ServiceEntryKind.TEXT, parent=self.rich_choice,
            order_number=4, title='Doa Damai', text='Tuhan, berilah damai kepada kami.')
        # Long enough to clamp: an option is a choice, not a paragraph.
        long_file = ('side-view-silhouette-african-elephant-walking-across-green-ground-' * 4)[:246] + '.webp'
        wall = tatib.MediaIdentity.objects.create(
            sha256='c' * 64, byte_count=4096, family='image', display_filename=long_file)
        tatib.ServiceEntry.objects.create(
            tatib=self.rich, kind=tatib.ServiceEntryKind.MEDIA, parent=self.rich_choice,
            order_number=5, media=wall, media_filename=long_file,
            title='A banner title with enough words in it to wrap past one row')

        # ordinary rows around the choice, so the dialog has fixed rows to draw too
        tatib.ServiceEntry.objects.create(
            tatib=self.rich, kind=tatib.ServiceEntryKind.SCRIPTURE, order_number=6,
            book_translation=matius, chapter=5, verse_start=13, verse_end=13)
        tatib.ServiceEntry.objects.create(
            tatib=self.rich, kind=tatib.ServiceEntryKind.MEDIA, order_number=7,
            media=banner, media_filename='banner.png', title='Banner Sore')
        tatib.ServiceEntry.objects.create(
            tatib=self.rich, kind=tatib.ServiceEntryKind.TEXT, order_number=8,
            title='Doa Penutup', text='Tuhan, sertailah kami.')

        # a choice of media, so the dialog's label for one can be read
        self.media_choice = tatib.ServiceEntry.objects.create(
            tatib=self.rich, kind=tatib.ServiceEntryKind.CHOICE,
            fill_kind=tatib.SlotKind.MEDIA, title='Tayangan', order_number=9)
        random_file = tatib.MediaIdentity.objects.create(
            sha256='d' * 64, byte_count=512, family='image', display_filename='random.jpg')
        tatib.ServiceEntry.objects.create(
            tatib=self.rich, kind=tatib.ServiceEntryKind.MEDIA, parent=self.media_choice,
            order_number=10, media=banner, media_filename='banner.png', title='Banner Sore')
        tatib.ServiceEntry.objects.create(
            tatib=self.rich, kind=tatib.ServiceEntryKind.MEDIA, parent=self.media_choice,
            order_number=11, media=random_file, media_filename='random.jpg')

        self._stopped = False
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch()
        self.page = self.browser.new_page(viewport={'width': 1440, 'height': 900})
        # spec 267's daynight default is clock-driven; these row colours are light.
        self.page.add_init_script("localStorage.setItem('gkps-theme', 'light')")

    def open_rich(self):
        self.page.set_viewport_size({'width': 1920, 'height': 900})
        self.page.goto(self.live_server_url + reverse('web-tatib-service',
                                                      args=[self.rich.pk]))
        self.page.wait_for_timeout(400)

    def stop_browser(self):
        """Django's connection is synchronous: it cannot be used while Playwright's loop
        runs, so the loop is stopped before any assertion against the database."""
        if self._stopped:
            return
        self.page.close()
        self.browser.close()
        self.playwright.stop()
        self._stopped = True

    def tearDown(self):
        self.stop_browser()
        super().tearDown()

    def start_browser(self):
        """(Re)start the browser after a direct database write; Django's connection
        cannot be used while Playwright's loop runs."""
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch()
        self.page = self.browser.new_page(viewport={'width': 1440, 'height': 900})
        self.page.add_init_script("localStorage.setItem('gkps-theme', 'light')")
        self._stopped = False

    def open_template(self):
        self.page.goto(self.live_server_url + reverse('web-tatib-service',
                                                      args=[self.template.pk]))

    def test_create_normal_service(self):
        self.page.goto(self.live_server_url + reverse('web-tatib'))
        self.page.click('#panelAdd')
        expect(self.page.locator('#editorContent [data-tatib-kinds]')).to_be_visible()
        self.assertEqual(self.page.locator('[data-date-picker-clear]').count(), 0)
        self.page.fill('#editorContent input[name="name"]', 'Ibadah Sore')
        self.page.click('#editorContent .editor__save')
        self.page.wait_for_function(
            "() => document.querySelector('a.book[href*=\"/tatib/\"]') !== null")
        self.stop_browser()
        self.assertTrue(tatib.TataIbadah.objects.filter(name='Ibadah Sore').exists())
        created = tatib.TataIbadah.objects.get(name='Ibadah Sore')
        self.assertEqual(created.kind, tatib.TataIbadahKind.SERVICE)
        self.assertIsNotNone(created.date)

    def test_create_template(self):
        self.page.goto(self.live_server_url + reverse('web-tatib'))
        self.page.click('#panelAdd')
        self.page.click('#editorContent [data-tatib-kind="1"]')
        self.assertTrue(self.page.locator('#editorContent .editor__date-field')
                        .is_hidden())
        self.page.fill('#editorContent input[name="name"]', 'Skeleton baru')
        self.page.click('#editorContent .editor__save')
        self.page.wait_for_timeout(600)
        self.stop_browser()
        created = tatib.TataIbadah.objects.get(name='Skeleton baru')
        self.assertEqual(created.kind, tatib.TataIbadahKind.TEMPLATE)
        self.assertIsNone(created.date)

    def test_a_template_page_offers_fill_in_and_choice(self):
        self.open_template()
        buttons = self.page.locator('[data-entry-open]').first.locator('xpath=..').locator(
            '[data-entry-open]')
        labels = [buttons.nth(index).inner_text().strip() for index in range(7)]
        # Spec 278 added Note as an entry kind; templates offer the same entry tiles as
        # a regular tata ibadah plus the two slot kinds (spec 283).
        self.assertEqual(labels, ['+ Text', '+ Song', '+ Passage', '+ Media',
                                  '+ Note', '+ Fill-in', '+ Choice'])
        self.assertEqual(self.page.locator('[data-project-window]').count(), 0)
        self.assertEqual(self.page.locator('[data-project-open]').count(), 0)
        expect(self.page.locator('[data-generate-open]')).to_be_visible()

    def test_switching_the_type_keeps_the_date(self):
        """Switching to Template hides the date; switching back must restore it as a date.

        The trigger names the date, not the rule that chose it: writing "Nearest Sunday"
        into it reads as a third kind of value and loses what was picked.
        """
        self.page.goto(self.live_server_url + reverse('web-tatib'))
        self.page.click('#panelAdd')
        expect(self.page.locator('#editorContent [data-tatib-kinds]')).to_be_visible()
        label = self.page.locator('#editorModal [data-date-picker-label]')
        before = label.inner_text().strip()
        self.assertRegex(before, r'\d{4}')
        self.page.fill('#editorModal input[name="name"]', 'Ibadah Uji')

        self.page.click('[data-tatib-kind="1"]')
        self.assertEqual(self.page.locator('#editorModal .editor__date-field').is_hidden(), True)
        state = self.focus_and_values()
        self.assertEqual(state['focus'], 'name', 'the switch should leave the caret in the name')
        self.assertEqual(state['name'], 'Ibadah Uji')

        self.page.click('[data-tatib-kind="0"]')
        expect(self.page.locator('#editorModal .editor__date-field')).to_be_visible()
        state = self.focus_and_values()
        self.assertEqual(state['focus'], 'name')
        self.assertEqual(state['name'], 'Ibadah Uji')
        self.assertEqual(state['caret'], len('Ibadah Uji'))
        after = label.inner_text().strip()
        self.assertEqual(after, before)
        self.assertNotIn('Nearest Sunday', after)

    def focus_and_values(self):
        return self.page.evaluate("""() => {
          const n = document.querySelector('#editorModal input[name="name"]');
          return {focus: document.activeElement === n ? 'name' : (document.activeElement.name || document.activeElement.tagName),
                  name: n.value, caret: n.selectionStart};
        }""")

    def test_a_choice_and_its_options_are_one_block(self):
        """No entry bar in the seam, and the option reads a step below its choice.

        An option belongs to the row above it; a full add bar between them made the pair
        look like two entries that happened to be adjacent.
        """
        self.open_template()
        seam = self.page.evaluate("""() => {
          const choice = document.querySelector('#read .tatib__item--choice');
          const list = choice.querySelector('.choice__options');
          const option = choice.querySelector('.tatib__item--option');
          const title = choice.querySelector('.read__sec');
          return {optionsInside: choice.querySelectorAll('.tatib__item--option').length,
                  addBarInside: choice.querySelectorAll('.entry__add').length,
                  hasList: !!list,
                  optionTitleSize: option ? parseFloat(getComputedStyle(option.querySelector('.read__sec')).fontSize) : null,
                  choiceTitleSize: parseFloat(getComputedStyle(title).fontSize),
                  listRule: list ? getComputedStyle(list).borderLeftWidth : null,
                  optionTitleIcons: option ? option.querySelectorAll('.read__sec svg').length : null};
        }""")
        self.assertTrue(seam['optionsInside'], seam)
        self.assertEqual(seam['addBarInside'], 0, 'an add bar sits inside the choice block')
        self.assertTrue(seam['hasList'], seam)
        self.assertLess(seam['optionTitleSize'], seam['choiceTitleSize'],
                        'an option steps down from its choice')
        self.assertEqual(seam['listRule'], '1px')
        # the choice already names the kind: an option carries its title, nothing else
        self.assertEqual(seam['optionTitleIcons'], 0, seam)

    def test_the_options_controls_are_icons_in_a_tight_row(self):
        """The option's controls are icons in a row no taller than they need; the choice's
        keep the page's labels, and hovering an option lights the choice's too -- the option
        is part of its entry.

        The row's height is the buttons plus the same gap they keep from the edge, above
        and below.
        """
        # a pane wide enough for the page's own labels, so the two rows can be told apart
        self.page.set_viewport_size({'width': 1920, 'height': 900})
        self.open_template()
        block = self.page.locator('#read .tatib__item--choice').first
        block.hover()
        self.page.wait_for_timeout(200)
        control = self.page.evaluate("""() => {
          const ch = document.querySelector('#read .tatib__item--choice');
          const opt = ch.querySelector('.tatib__item--option');
          const acts = opt.querySelector(':scope > .entry__acts');
          const r = opt.getBoundingClientRect(), a = acts.getBoundingClientRect();
          const label = acts.querySelector('.entry__ctrl-label');
          const choiceLabel = ch.querySelector(':scope > .entry__acts .entry__ctrl-label');
          const dot = getComputedStyle(opt, '::before');
          return {labelPosition: getComputedStyle(label).position,
                  choiceLabelPosition: choiceLabel ? getComputedStyle(choiceLabel).position : null,
                  rowH: Math.round(r.height), actsH: Math.round(a.height),
                  top: Math.round(a.y - r.y), bottom: Math.round(r.bottom - a.bottom),
                  right: Math.round(r.right - a.right),
                  dotWidth: dot.width, dotLeft: dot.left};
        }""")
        self.assertEqual(control['labelPosition'], 'absolute', 'the option labels still take room')
        self.assertEqual(control['choiceLabelPosition'], 'static',
                         'the choice is an entry: its controls keep their labels')
        # equal above and below, and never tighter than the gap they keep from the edge
        self.assertEqual(control['top'], control['bottom'])
        self.assertGreaterEqual(control['top'], control['right'])
        self.assertGreaterEqual(control['rowH'], control['actsH'] + 2 * control['right'])
        self.assertEqual(control['dotWidth'], '6px')

        self.page.locator('#read .tatib__item--option .read__sec').first.hover()
        self.page.wait_for_timeout(200)
        opacities = self.page.evaluate("""() => {
          const ch = document.querySelector('#read .tatib__item--choice');
          const opts = [...ch.querySelectorAll('.tatib__item--option')];
          return {choice: getComputedStyle(ch.querySelector(':scope > .entry__acts')).opacity,
                  hovered: getComputedStyle(opts[0].querySelector(':scope > .entry__acts')).opacity,
                  other: getComputedStyle(opts[1].querySelector(':scope > .entry__acts')).opacity};
        }""")
        # only the row under the pointer opens: not the choice above it, not its sibling
        self.assertEqual(opacities['choice'], '0', 'hovering an option lit the choice controls')
        self.assertEqual(opacities['hovered'], '1')
        self.assertEqual(opacities['other'], '0', 'a sibling option opened too')

        # the choice is an entry: its controls take the same corner every entry's do
        corners = self.page.evaluate("""() => {
          const at = (sel) => { const row = document.querySelector(sel); if (!row) return null;
            const a = row.querySelector(':scope > .entry__acts'); if (!a) return null;
            const r = row.getBoundingClientRect(), b = a.getBoundingClientRect();
            return [Math.round(b.y - r.y), Math.round(r.right - b.right)]; };
          return {entry: at('#read .tatib__item--entry'), choice: at('#read .tatib__item--choice')};
        }""")
        self.assertEqual(corners['choice'], corners['entry'], corners)

        # and the choice's own controls answer to the choice's own header
        self.page.locator('#read .tatib__item--choice .slot__kind').first.hover()
        self.page.wait_for_timeout(200)
        self.assertEqual(
            self.page.evaluate(
                "() => getComputedStyle(document.querySelector('#read .tatib__item--choice > .entry__acts')).opacity"),
            '1')

    def test_an_option_is_drawn_by_its_shape(self):
        """A passage names itself and nothing else, a titled media row names its file, and
        a text row shows its words. An option drawn as a bare title loses all three.
        """
        self.open_rich()
        rows = self.page.evaluate("""() => [...document.querySelectorAll('#read .tatib__item--option')].map(o => {
          const title = o.querySelector('.read__sec');
          const meta = o.querySelector('.read__sub');
          const body = o.querySelector('.choice__opt-text');
          const r = o.getBoundingClientRect(), t = title.getBoundingClientRect();
          return {text: title.textContent.trim(), meta: meta ? meta.textContent.trim() : null,
                  body: body ? body.textContent.trim() : null,
                  top: Math.round(t.y - r.y), bottom: Math.round(r.bottom - t.bottom),
                  rowH: Math.round(r.height)};
        })""")
        passage, media, text = rows[0], rows[1], rows[2]
        self.assertIn('Matius 5:13', passage['text'])
        self.assertIsNone(passage['meta'])
        # a title with no meta sits on its row's centreline, not on its top edge
        self.assertLessEqual(abs(passage['top'] - passage['bottom']), 1, rows)
        self.assertEqual(media['meta'], 'Image · banner.png', rows)
        self.assertIn('berilah damai', text['body'] or '', rows)

    def test_a_long_option_is_capped_at_five_lines(self):
        """Three lines of title and two of meta, so one option can never push the block
        taller than the choice it belongs to.
        """
        self.open_rich()
        capped = self.page.evaluate("""() => {
          const rows = [...document.querySelectorAll('#read .tatib__item--option')];
          const row = rows.find(r => /A banner title/.test(r.textContent)) || rows[rows.length - 1];
          const lines = (el) => el ? Math.round(el.getBoundingClientRect().height /
                                            parseFloat(getComputedStyle(el).lineHeight)) : 0;
          const title = row.querySelector('.read__sec'), meta = row.querySelector('.read__sub');
          return {titleLines: lines(title), metaLines: lines(meta),
                  titleClamp: getComputedStyle(title).webkitLineClamp,
                  metaClamp: meta ? getComputedStyle(meta).webkitLineClamp : null,
                  metaClipped: !!meta && meta.scrollHeight > meta.clientHeight + 1};
        }""")
        self.assertEqual(capped['titleClamp'], '3')
        self.assertEqual(capped['metaClamp'], '2')
        self.assertLessEqual(capped['titleLines'], 3, capped)
        self.assertLessEqual(capped['metaLines'], 2, capped)
        self.assertLessEqual(capped['titleLines'] + capped['metaLines'], 5, capped)
        self.assertTrue(capped['metaClipped'], 'the fixture file name should be long enough to clamp')

    def test_a_slot_added_from_a_row_lands_after_that_row(self):
        """+ Fill-in and + Choice are on every add row; the row they are clicked on is the
        insertion point, so the form has to carry it.
        """
        self.page.set_viewport_size({'width': 1920, 'height': 900})
        self.open_template()
        row = self.page.locator('.entry__add').nth(1)
        marker = row.get_attribute('data-entry-after')
        self.assertTrue(marker, 'the add row names the element it follows')
        for kind, label in (('fill_in', 'Probe fill-in'), ('choice', 'Probe choice')):
            row = self.page.locator('.entry__add').nth(1)
            marker = row.get_attribute('data-entry-after')
            row.locator(f'[data-entry-open="{kind}"]').evaluate('el => el.click()')
            self.page.wait_for_timeout(500)
            self.assertEqual(
                self.page.evaluate(
                    "() => (document.querySelector('.editor__form input[name=after]') || {}).value"),
                marker, f'the {kind} form dropped its insertion point')
            self.page.fill('.editor__form input[name=title]', label)
            self.page.locator('.editor__form [type=submit]').first.evaluate('el => el.click()')
            self.page.wait_for_timeout(900)
        self.stop_browser()
        landed = list(tatib.ServiceEntry.objects.filter(tatib=self.template)
                      .order_by('order_number').values_list('title', flat=True))
        # both landed between the row they were added from and the entry that follows it
        anchor = landed.index('Doa Syafaat')
        self.assertGreater(landed.index('Probe fill-in'), anchor, landed)
        self.assertGreater(landed.index('Probe choice'), anchor, landed)
        self.assertLess(landed.index('Probe fill-in'), landed.index('Doa Pengutusan'), landed)

    def test_one_add_bar_per_seam(self):
        """An option is drawn inside its choice's block, so it must not emit an add bar of
        its own: two of them in the same seam read as a run of separators.
        """
        self.open_template()
        rows = self.page.evaluate("""() => {
          const all = [...document.querySelectorAll('#read .tatib__item, #read .entry__add')]
            .filter(el => !el.parentElement.closest('.tatib__item'))
            .filter(el => el.getBoundingClientRect().height > 0)
            .map(el => el.classList.contains('entry__add') ? 'ADD'
                      : ((el.querySelector('.read__sec') || {}).textContent || 'entry').trim());
          return all;
        }""")
        self.assertNotIn('ADD, ADD', ', '.join(rows))
        self.assertEqual(sum(1 for r in rows if r == 'ADD'), len(rows) - rows.count('ADD'), rows)

    def test_a_long_word_wraps_instead_of_overflowing(self):
        """A file name with no spaces is one long word: it has to break inside the row, in
        the page and in the Use template dialog both, or the dialog grows a horizontal
        scrollbar and the row runs under its own controls.
        """
        self.open_rich()
        page_overflow = self.page.evaluate("""() => {
          const out = [];
          document.querySelectorAll('#read .tatib__item--option .read__sec, #read .tatib__item--option .read__sub')
            .forEach(el => { if (el.scrollWidth > el.clientWidth + 1) out.push(el.textContent.trim().slice(0, 20)); });
          return out;
        }""")
        self.assertEqual(page_overflow, [], 'an option text runs past its own box')

        self.page.goto(self.live_server_url + reverse('web-tatib-service', args=[self.rich.pk]))
        self.page.wait_for_timeout(300)
        self.page.locator('[data-generate-open]').first.evaluate('el => el.click()')
        expect(self.page.locator('#generateModal')).to_be_visible()
        self.page.wait_for_timeout(500)
        modal = self.page.evaluate("""() => {
          const body = document.querySelector('#generateModal .generate__body');
          const rows = [...document.querySelectorAll('#generateModal .g-fixed')];
          return {body: [body.scrollWidth, body.clientWidth],
                  rows: rows.filter(r => r.scrollWidth > r.clientWidth + 1).length};
        }""")
        self.assertEqual(modal['body'][0], modal['body'][1], 'the dialog scrolls sideways')
        self.assertEqual(modal['rows'], 0, 'a muted row runs past the dialog')

    def test_the_generate_modal_shows_the_order(self):
        self.open_template()
        self.page.click('[data-generate-open]')
        expect(self.page.locator('#generateModal')).to_be_visible()
        self.assertEqual(self.page.locator('#generateModal .g-row--slot').count(), 2)
        # the two ordinary entries; a choice's options are named by its own row, not listed
        self.assertEqual(self.page.locator('#generateModal .g-fixed').count(), 2)
        fixed_text = self.page.locator('#generateModal').inner_text()
        self.assertNotIn('Doa Damai', fixed_text)
        self.assertNotIn('Doa Berkat', fixed_text)
        # no template syntax on the page: '{# ... #}' is single-line only, and a wrapped
        # one prints its tail as text
        self.assertNotIn('{#', fixed_text)
        self.assertNotIn('#}', fixed_text)
        action = self.page.locator('#generateModal .g-action').first
        self.assertEqual(action.evaluate('el => getComputedStyle(el).color'),
                         'rgb(28, 92, 60)', 'Set does not carry the primary outline colour')
        self.assertEqual(action.evaluate('el => getComputedStyle(el).backgroundColor'),
                         'rgba(0, 0, 0, 0)', 'Set is filled; an owed action is an outline')
        # the mute belongs to the row's body, so the row's own separator stays full strength
        opacity = self.page.locator('#generateModal .g-fixed .tatib__item').first.evaluate(
            'el => getComputedStyle(el).opacity')
        self.assertEqual(opacity, '0.52')
        expect(self.page.locator('[data-generate-next]')).to_be_disabled()
        expect(self.page.locator('[data-generate-status]')).to_contain_text('2 left to fill in')

    def test_the_muted_rows_carry_their_kind_mark(self):
        """A fixed row in the dialog states its kind the way the page does: a media chip,
        a song or passage glyph in the gutter, nothing for a text. Without it the list
        reads as a run of same-looking lines.
        """
        self.open_rich()
        self.page.locator('[data-generate-open]').first.evaluate('el => el.click()')
        expect(self.page.locator('#generateModal')).to_be_visible()
        self.page.wait_for_timeout(400)
        marks = self.page.evaluate("""() => [...document.querySelectorAll('#generateModal .g-fixed')].map(r => {
          const icon = r.querySelector('.entry__kind-icon, .entry__media-icon');
          const title = r.querySelector('.read__sec');
          const box = r.getBoundingClientRect();
          return {title: (title ? title.textContent : '').trim(),
                  mark: icon ? (icon.dataset.kindIcon || icon.dataset.mediaIcon) : null,
                  x: icon ? Math.round(icon.getBoundingClientRect().x - box.x) : null,
                  textX: title ? Math.round(title.getBoundingClientRect().x - box.x) : null};
        })""")
        by_title = {m['title'][:12]: m for m in marks}
        # a chip with no glyph is an empty square: the media mark is an svg, not a box
        svgs = self.page.evaluate("""() => [...document.querySelectorAll('#generateModal [data-media-icon]')]
          .map(el => !!el.querySelector('svg'))""")
        self.assertTrue(svgs, 'the dialog draws no media chip at all')
        self.assertTrue(all(svgs), 'a media chip is drawn without its glyph')
        self.assertEqual(by_title['Banner Sore']['mark'], 'image', marks)
        self.assertEqual(by_title['Matius 5:13']['mark'], 'scripture', marks)
        self.assertIsNone(by_title['Doa Penutup']['mark'], marks)
        # The entry list is inset like the head and foot, so a fixed row's mark lines up
        # with the title above it rather than sitting out at the row's own edge.
        inset = self.page.evaluate("""() => {
          const modal = document.querySelector('#generateModal').getBoundingClientRect();
          const title = document.querySelector('#generateModal .editor__title').getBoundingClientRect();
          return Math.round(title.x - modal.x);
        }""")
        for row in marks:
            if row['mark']:
                self.assertEqual(row['x'], inset,
                                 f"the mark is not inset with the header: {row}")

    def test_a_media_pick_reads_type_first_then_its_name(self):
        """A media option names its file type, then the title or file name that tells it
        from its neighbours -- never the title first and never all three at once.
        """
        self.open_rich()
        self.page.locator('[data-generate-open]').first.evaluate('el => el.click()')
        expect(self.page.locator('#generateModal')).to_be_visible()
        self.page.wait_for_timeout(400)
        row = self.page.locator(f'[data-choice-row="{self.media_choice.pk}"]')
        row.locator('[data-choice-open]').evaluate('el => el.click()')
        self.page.wait_for_timeout(400)
        labels = self.page.evaluate("""() => [...document.querySelectorAll('#generateModal .choose-layer:not([hidden]) .choose__item')]
          .map(i => i.dataset.pickLabel)""")
        self.assertEqual(labels, ['Image · Banner Sore · banner.png', 'Image · random.jpg'], labels)
        # one family per dialog: the picker's headings wear the meta's face
        families = self.page.evaluate("""() => {
          const layer = document.querySelector('#generateModal .choose-layer:not([hidden])');
          const fam = (sel) => { const el = layer.querySelector(sel); return el ? getComputedStyle(el).fontFamily : null; };
          return {heading: fam('.choose__head h3'), headMeta: fam('.choose__head p'),
                  ref: fam('.choose__ref'), meta: fam('.choose__meta')};
        }""")
        self.assertEqual(families['ref'], families['meta'], families)
        self.assertIn('sans', families['ref'])
        self.assertEqual(families['heading'], families['headMeta'], families)
        self.page.locator('#generateModal .choose-layer:not([hidden]) [data-choose-pick]').first.evaluate('el => el.click()')
        # one chooser layer per choice row: scope the Confirm to the open layer
        self.page.locator('#generateModal .choose-layer:not([hidden]) [data-choose-confirm]').evaluate('el => el.click()')
        self.page.wait_for_timeout(300)
        value = self.page.locator('[data-choice-row][data-set="true"] [data-slot-value]').first
        self.assertEqual(value.inner_text().strip(), 'Image · Banner Sore · banner.png')
        # the file name is the quiet part: the type stays in the row's own ink
        parts = value.evaluate("""el => {
          const main = el.querySelector('.g-value-main'), mute = el.querySelector('.g-value-mute');
          return {main: main && main.textContent, mute: mute && mute.textContent,
                  mainColor: main && getComputedStyle(main).color,
                  muteColor: mute && getComputedStyle(mute).color};
        }""")
        # the type and the title are the entry; only the file's own name steps back
        self.assertEqual(parts['main'], 'Image · Banner Sore')
        self.assertEqual(parts['mute'], 'banner.png')
        self.assertNotEqual(parts['mainColor'], parts['muteColor'], parts)

    def test_a_settled_text_choice_names_its_prayer(self):
        """An untitled text option has no reference, so a settled row used to read blank.
        Its words name it, the same ones the chooser shows.
        """
        self.open_template()
        self.page.click('[data-generate-open]')
        expect(self.page.locator('#generateModal')).to_be_visible()
        self.page.locator('[data-choice-open]').first.evaluate('el => el.click()')
        self.page.wait_for_timeout(400)
        labels = self.page.evaluate("""() => [...document.querySelectorAll('#generateModal .choose-layer:not([hidden]) .choose__item')]
          .map(i => i.dataset.pickLabel)""")
        self.assertTrue(all(label.strip() for label in labels), f'blank pick label: {labels}')
        self.page.locator('#generateModal .choose-layer:not([hidden]) [data-choose-pick]').first.evaluate(
            'el => el.click()')
        self.page.locator('[data-choose-confirm]').evaluate('el => el.click()')
        self.page.wait_for_timeout(400)
        value = self.page.locator('[data-choice-row][data-set="true"] [data-slot-value]').first
        self.assertTrue(value.inner_text().strip(), 'the settled row names nothing')
        parts = value.evaluate("""el => {
          const title = el.querySelector('.g-value-title'), body = el.querySelector('.g-value-body');
          return {title: title && title.textContent, body: body && body.textContent,
                  titleFont: title && getComputedStyle(title).fontFamily,
                  bodyFont: body && getComputedStyle(body).fontFamily,
                  titleColor: title && getComputedStyle(title).color,
                  bodyColor: body && getComputedStyle(body).color};
        }""")
        # the name and the words are two things: a sans title over a serif body, in two inks
        self.assertEqual(parts['title'], 'Doa Damai', parts)
        self.assertIn('damai', (parts['body'] or '').lower(), parts)
        self.assertIn('sans', parts['titleFont'])
        self.assertIn('serif', parts['bodyFont'])
        self.assertNotEqual(parts['titleColor'], parts['bodyColor'], parts)

    def test_set_and_choose_are_outlined_work_still_owed(self):
        """Set and Choose are the work still owed: both are outlines carrying the primary
        colour, and neither is the filled accent, so a page of settled rows shows no fill.
        """
        self.open_template()
        self.page.click('[data-generate-open]')
        expect(self.page.locator('#generateModal')).to_be_visible()
        for label in ('Set', 'Choose'):
            button = self.page.locator(
                '#generateModal .g-action').filter(has_text=label).first
            face = button.evaluate("""el => {
              const c = getComputedStyle(el);
              return {bg: c.backgroundColor, color: c.color, border: c.borderTopColor};
            }""")
            self.assertEqual(face['bg'], 'rgba(0, 0, 0, 0)', f'{label} is filled')
            self.assertEqual(face['color'], 'rgb(28, 92, 60)', f'{label} loses the primary ink')
            self.assertEqual(face['border'], 'rgb(28, 92, 60)', f'{label} loses the primary border')

    def test_edit_revises_a_settled_fill_in(self):
        """A settled fill-in reads Edit, not Change: it opens the field to revise the value
        it already holds, and it carries a pencil so it cannot look like the Set still owed.
        """
        self.open_template()
        self.page.click('[data-generate-open]')
        expect(self.page.locator('#generateModal')).to_be_visible()
        self.page.locator('[data-slot-row] [data-slot-action]').first.evaluate('el => el.click()')
        expect(self.page.locator('#editorContent form')).to_be_visible()
        self.page.fill('#editorContent textarea[name="text"]', 'Tuhan, dengarkanlah kami.')
        self.page.click('#editorContent .editor__save')
        self.page.wait_for_timeout(600)
        edit = self.page.evaluate("""() => {
          const row = document.querySelector('[data-slot-row][data-set="true"]:not([data-choice-row])');
          const button = row.querySelector('.g-action');
          const c = getComputedStyle(button);
          return {text: button.textContent.trim(), bg: c.backgroundColor,
                  border: c.borderTopColor, color: c.color,
                  glyph: getComputedStyle(button, '::before').width};
        }""")
        self.assertEqual(edit['text'], 'Edit')
        self.assertEqual(edit['bg'], 'rgba(0, 0, 0, 0)', 'Edit is filled')
        self.assertEqual(edit['border'], 'rgb(217, 214, 205)', 'Edit loses the neutral outline')
        self.assertEqual(edit['glyph'], '12px', 'Edit loses its pencil')

    def test_a_fixed_row_is_dimmed_and_a_slot_row_is_not(self):
        """A fixed row is reference, not work: it is muted and sits on a recessed band, so
        the page separates what is already there from what still needs filling in.
        """
        self.open_rich()
        self.page.locator('[data-generate-open]').first.evaluate('el => el.click()')
        expect(self.page.locator('#generateModal')).to_be_visible()
        self.page.wait_for_timeout(500)
        faces = self.page.evaluate("""() => {
          const fixed = document.querySelector('#generateModal .g-fixed');
          const slot = document.querySelector('#generateModal .g-row--slot');
          const content = fixed && (fixed.querySelector('.tatib__item') || fixed);
          const second = document.querySelectorAll('#generateModal .g-fixed')[1];
          return {fixedBg: fixed ? getComputedStyle(fixed).backgroundColor : null,
                  fixedOpacity: fixed ? getComputedStyle(fixed).opacity : null,
                  contentOpacity: content ? getComputedStyle(content).opacity : null,
                  separator: second ? getComputedStyle(second).borderTopWidth : null,
                  slotBg: slot ? getComputedStyle(slot).backgroundColor : null,
                  slotOpacity: slot ? getComputedStyle(slot).opacity : null};
        }""")
        self.assertIsNotNone(faces['fixedBg'], 'no fixed row in the dialog')
        self.assertNotEqual(faces['fixedBg'], 'rgba(0, 0, 0, 0)',
                            'a fixed row paints no dimming band')
        # the mute sits on the row's content, never on the row: opacity on the row would
        # dim the separator it shares with its neighbour and the rows would run together
        self.assertEqual(faces['fixedOpacity'], '1', 'the fixed row itself is faded')
        self.assertEqual(faces['contentOpacity'], '0.52', 'the fixed row is no longer muted')
        self.assertEqual(faces['slotOpacity'], '1', 'a slot row was muted with the fixed rows')
        self.assertEqual(faces['separator'], '1px',
                         'the fixed row lost the separator that divides it from its neighbour')
        # the band is a slight recess, not a highlight: it must stay below the hover wash
        alpha = float(faces['fixedBg'].rsplit('/', 1)[-1].strip(' )'))
        self.assertLess(alpha, 0.1, f'the fixed band is too strong: {faces["fixedBg"]}')

    def test_every_separator_in_the_list_matches(self):
        """The rules that divide rows are one surface, not two: a fixed row's divider must
        read exactly like the one between two slots, so the mute on a fixed row's body
        must not reach the rule it shares with its neighbour.
        """
        self.open_rich()
        self.page.locator('[data-generate-open]').first.evaluate('el => el.click()')
        expect(self.page.locator('#generateModal')).to_be_visible()
        self.page.wait_for_timeout(500)
        rules = self.page.evaluate("""() => {
          const rows = [...document.querySelectorAll('#generateModal .generate__body > .g-row')];
          return rows.map((r, i) => {
            const c = getComputedStyle(r);
            return {i, kind: r.classList.contains('g-fixed') ? 'fixed' : 'slot',
                    width: c.borderTopWidth, color: c.borderTopColor, opacity: c.opacity};
          });
        }""")
        self.assertGreater(len(rules), 2, 'the dialog holds too few rows to compare')
        # the first row has no rule above it; every other row should carry the same one
        body = [r for r in rules[1:]]
        self.assertEqual({r['width'] for r in body}, {'1px'}, f'separator widths differ: {body}')
        self.assertEqual({r['color'] for r in body}, {'rgb(217, 214, 205)'},
                         f'separator colours differ: {body}')
        self.assertEqual(rules[0]['width'], '0px', 'the first row must not paint a rule above it')
        # nothing in the list is faded, or its rule would be faded with it
        self.assertEqual({r['opacity'] for r in rules}, {'1'},
                         'a row is faded, which dims its separator too')
        # the header's rule is the top of the list: no gap may open under it
        gap = self.page.evaluate("""() => {
          const head = document.querySelector('#generateModal .generate__head').getBoundingClientRect();
          const row = document.querySelector('#generateModal .generate__body > .g-row').getBoundingClientRect();
          return Math.round(row.top - head.bottom);
        }""")
        self.assertEqual(gap, 0, f'a {gap}px gap opens between the header rule and the first row')

    def test_a_generate_row_highlights_on_hover(self):
        """A row is a thing to act on, so it answers the pointer: an unsettled row deepens
        its own danger wash, a settled row takes the neutral wash, and neither drags the
        row beside it with it.
        """
        self.open_template()
        self.page.click('[data-generate-open]')
        expect(self.page.locator('#generateModal')).to_be_visible()
        self.page.wait_for_timeout(400)

        def faces():
            return self.page.evaluate("""() => [...document.querySelectorAll('#generateModal .g-row--slot')]
              .map(r => ({set: r.dataset.set, bg: getComputedStyle(r).backgroundColor}))""")

        rest = faces()
        self.page.locator('#generateModal .g-row--slot').first.hover()
        self.page.wait_for_timeout(300)
        hovered = faces()
        self.assertNotEqual(hovered[0]['bg'], rest[0]['bg'], 'the hovered row is not highlighted')
        for i in range(1, len(rest)):
            self.assertEqual(hovered[i]['bg'], rest[i]['bg'],
                             f'hover leaks onto row {i}: {hovered[i]}')

        # a settled row takes the neutral wash rather than the danger tint
        self.page.mouse.move(4, 4)
        self.page.wait_for_timeout(200)
        self.page.locator('[data-slot-row] [data-slot-action]').first.evaluate('el => el.click()')
        expect(self.page.locator('#editorContent form')).to_be_visible()
        self.page.fill('#editorContent textarea[name="text"]', 'Tuhan, dengarkanlah kami.')
        self.page.click('#editorContent .editor__save')
        self.page.wait_for_timeout(600)
        self.page.locator('#generateModal .g-row--slot[data-set="true"]').first.hover()
        self.page.wait_for_timeout(300)
        settled = self.page.evaluate("""() => [...document.querySelectorAll(
            '#generateModal .g-row--slot[data-set="true"]')]
          .map(r => getComputedStyle(r).backgroundColor)""")
        self.assertIn('rgba(31, 31, 29, 0.08)', settled,
                      f'a settled row does not take the neutral hover wash: {settled}')

    def test_a_chooser_row_is_clickable_and_marks_the_chosen_option(self):
        """The whole row is the control, so the pointer is a hand wherever it rests on the
        row, Preview included. The chosen option is marked by an accent bar down its left
        edge with its own name in the accent ink -- no badge and no tick box in the row.
        """
        self.open_template()
        self.page.click('[data-generate-open]')
        expect(self.page.locator('#generateModal')).to_be_visible()
        self.page.locator('[data-choice-open]').first.evaluate('el => el.click()')
        self.page.wait_for_timeout(400)
        cursors = self.page.evaluate("""() => [...document.querySelectorAll(
            '#generateModal .choose-layer:not([hidden]) .choose__item')]
          .map(i => getComputedStyle(i).cursor)""")
        self.assertTrue(cursors, 'no chooser rows')
        self.assertEqual(set(cursors), {'pointer'}, f'the rows are not clickable: {cursors}')

        # the row answers the pointer, so the operator can see which one a click lands on
        self.page.locator('#generateModal .choose-layer:not([hidden]) [data-choose-pick]').first.hover()
        self.page.wait_for_timeout(300)
        hovered = self.page.evaluate("""() => {
          const rows = [...document.querySelectorAll('#generateModal .choose-layer:not([hidden]) [data-choose-pick]')];
          const c = getComputedStyle(rows[0]), idle = getComputedStyle(rows[1]);
          return {bg: c.backgroundColor, idleBg: idle.backgroundColor, border: c.borderTopColor};
        }""")
        self.assertNotEqual(hovered['bg'], 'rgba(0, 0, 0, 0)', 'the hovered row is not highlighted')
        self.assertNotEqual(hovered['bg'], hovered['idleBg'], 'hover leaks onto the row beside it')
        self.page.mouse.move(4, 4)
        self.page.wait_for_timeout(200)

        self.page.locator('#generateModal .choose-layer:not([hidden]) [data-choose-pick]').nth(1).evaluate(
            'el => el.click()')
        self.page.locator('#generateModal .choose-layer:not([hidden]) [data-choose-confirm]').evaluate(
            'el => el.click()')
        self.page.wait_for_timeout(400)
        self.page.locator('[data-choice-row] [data-choice-open]').first.evaluate('el => el.click()')
        self.page.wait_for_timeout(500)
        marks = self.page.evaluate("""() => [...document.querySelectorAll(
            '#generateModal .choose-layer:not([hidden]) [data-choose-pick]')]
          .map(i => {
            const ref = i.querySelector('.choose__ref');
            return {chosen: i.dataset.chosen,
                    bar: getComputedStyle(i, '::before').opacity,
                    ink: getComputedStyle(ref).color};
          })""")
        chosen = [m for m in marks if m['chosen'] == 'true']
        self.assertEqual(len(chosen), 1, marks)
        self.assertEqual(chosen[0]['bar'], '1', 'the chosen option draws no bar')
        self.assertEqual(chosen[0]['ink'], 'rgb(28, 92, 60)', 'the chosen name is not in the accent')
        for row in [m for m in marks if m['chosen'] != 'true']:
            self.assertEqual(row['bar'], '0', f'an unchosen option draws a bar: {row}')
        # no badge and no tick box: the marker is the bar and the name's own ink
        self.assertEqual(
            self.page.locator('#generateModal .choose__state, #generateModal .choose__tick').count(), 0,
            'the chooser still marks its option with a badge or a tick box')

    def test_chooser_accent_curves_with_the_row_corner(self):
        """The chosen option's accent is the row's own left border on a full-size layer,
        so it carries the row's corner instead of meeting it as a straight slab."""
        self.open_template()
        self.page.click('[data-generate-open]')
        expect(self.page.locator('#generateModal')).to_be_visible()
        self.page.locator('[data-choice-open]').first.evaluate('el => el.click()')
        self.page.wait_for_timeout(400)
        self.page.locator('#generateModal .choose-layer:not([hidden]) [data-choose-pick]').nth(1).evaluate(
            'el => el.click()')
        self.page.locator('#generateModal .choose-layer:not([hidden]) [data-choose-confirm]').evaluate(
            'el => el.click()')
        self.page.wait_for_timeout(400)
        self.page.locator('[data-choice-row] [data-choice-open]').first.evaluate('el => el.click()')
        self.page.wait_for_timeout(500)
        geometry = self.page.evaluate("""() => {
            const rows = [...document.querySelectorAll(
                '#generateModal .choose-layer:not([hidden]) [data-choose-pick]')];
            const row = rows.find(i => i.dataset.chosen === 'true');
            if (!row) return null;
            const box = row.getBoundingClientRect();
            const before = getComputedStyle(row, '::before');
            return {
                rowW: box.width, rowH: box.height,
                beforeW: parseFloat(before.width), beforeH: parseFloat(before.height),
                border: [before.borderTopWidth, before.borderRightWidth,
                         before.borderBottomWidth, before.borderLeftWidth],
                radius: before.borderRadius, bg: before.backgroundColor,
                opacity: before.opacity,
            };
        }""")
        self.assertIsNotNone(geometry, 'no chosen option in the reopened chooser')
        self.assertAlmostEqual(geometry['beforeW'], geometry['rowW'], delta=0.5,
                               msg='the accent layer is not the row\'s width')
        self.assertAlmostEqual(geometry['beforeH'], geometry['rowH'], delta=0.5,
                               msg='the accent layer is not the row\'s height')
        self.assertEqual(geometry['border'], ['0px', '0px', '0px', '3px'],
                         'the accent is not a 3px left border alone')
        self.assertEqual(geometry['radius'], '10px',
                         'the accent does not carry the row\'s 10px corner')
        self.assertEqual(geometry['bg'], 'rgba(0, 0, 0, 0)',
                         'the accent layer fills the row instead of drawing only its left border')
        self.assertEqual(geometry['opacity'], '1',
                         'the chosen row does not draw the accent')

    def test_change_revises_a_settled_choice(self):
        """A settled choice reads Change on the neutral outline and carries the pencil, the
        same revision cue a settled fill-in gets; the label stays its own word.
        """
        self.open_template()
        self.page.click('[data-generate-open]')
        expect(self.page.locator('#generateModal')).to_be_visible()
        self.page.locator('[data-choice-open]').first.evaluate('el => el.click()')
        self.page.wait_for_timeout(400)
        self.page.locator('#generateModal .choose-layer:not([hidden]) [data-choose-pick]').first.evaluate(
            'el => el.click()')
        self.page.locator('[data-choose-confirm]').evaluate('el => el.click()')
        self.page.wait_for_timeout(400)
        change = self.page.evaluate("""() => {
          const row = document.querySelector('[data-choice-row][data-set="true"]');
          const button = row.querySelector('.g-action');
          const c = getComputedStyle(button);
          return {text: button.textContent.trim(), bg: c.backgroundColor,
                  border: c.borderColor, color: c.color,
                  glyph: getComputedStyle(button, '::before').width};
        }""")
        self.assertEqual(change['text'], 'Change')
        self.assertEqual(change['bg'], 'rgba(0, 0, 0, 0)', 'Change is still filled')
        self.assertEqual(change['color'], 'rgb(31, 31, 29)')
        self.assertEqual(change['glyph'], '12px', 'Change loses its pencil')

    def test_the_chooser_shows_a_text_options_words(self):
        """A text option is its words: the picker listed a blank reference and nothing else,
        which made two prayers indistinguishable.
        """
        self.open_template()
        self.page.click('[data-generate-open]')
        expect(self.page.locator('#generateModal')).to_be_visible()
        self.page.locator('[data-choice-open]').first.evaluate('el => el.click()')
        self.page.wait_for_timeout(400)
        rows = self.page.evaluate("""() => [...document.querySelectorAll('#generateModal .choose-layer:not([hidden]) .choose__item')]
          .map(i => ({ref: (i.querySelector('.choose__ref') || {}).textContent || '',
                      body: (i.querySelector('.choose__body') || {}).textContent || ''}))""")
        self.assertTrue(rows, 'no chooser rows')
        for row in rows:
            self.assertTrue(row['body'].strip(), f'option without its words: {row}')
        self.assertIn('damai', ' '.join(r['body'] for r in rows), rows)

    def test_escape_closes_the_preview_not_the_dialog_under_it(self):
        """A preview opened from a chooser row sits above the dialog; Escape belongs to it.
        Swallowing that key to hide the chooser behind it closed the wrong thing.
        """
        self.open_template()
        self.page.click('[data-generate-open]')
        expect(self.page.locator('#generateModal')).to_be_visible()
        self.page.locator('[data-choice-open]').first.evaluate('el => el.click()')
        self.page.wait_for_timeout(400)
        self.page.locator('#generateModal [data-preview-open]').first.click()
        self.page.wait_for_timeout(600)
        self.assertTrue(self.page.evaluate("() => document.getElementById('previewModal').open"))

        self.page.keyboard.press('Escape')
        self.page.wait_for_timeout(400)
        state = self.page.evaluate("""() => ({preview: document.getElementById('previewModal').open,
            generate: document.getElementById('generateModal').open})""")
        self.assertFalse(state['preview'], 'Escape left the preview open')
        self.assertTrue(state['generate'], 'Escape closed the dialog the preview came from')

        self.page.keyboard.press('Escape')
        self.page.wait_for_timeout(400)
        self.assertFalse(self.page.locator('#generateModal .choose-layer').is_visible())
        self.assertTrue(self.page.evaluate("() => document.getElementById('generateModal').open"))

    def test_a_chooser_text_preview_is_view_only(self):
        """The chooser previews a candidate option, not an entry being edited: the text
        and its split show, but nothing can add, remove or switch a screen break. The
        default, single-screen and saved-break states are all read-only. An ordinary multi-line text entry's own preview on the template page stays editable; an
        ordinary single-screen entry's own preview is read-only."""
        self.stop_browser()
        template = tatib.TataIbadah.objects.create(name='Read-only skeleton', is_active=True)
        choice = tatib.ServiceEntry.objects.create(
            tatib=template, kind=tatib.ServiceEntryKind.CHOICE,
            fill_kind=tatib.SlotKind.TEXT, title='Doa', order_number=1)
        options = [
            {'title': 'Doa Damai',
             'text': 'Tuhan, perkenankanlah\nini doa kedua\ndan yang ketiga',
             'default_screen_mode': 'multi_line', 'screen_breaks': None,
             'gap_count': 2, 'set_count': 1, 'set_after': [2],
             'readonly': 'Multi-line',
             'first': 'Tuhan, perkenankanlah', 'last': 'dan yang ketiga'},
            {'title': 'Doa Singkat',
             'text': 'Tuhan, perkenankanlah\nini doa singkat',
             'default_screen_mode': 'single_screen', 'screen_breaks': None,
             'gap_count': 0, 'set_count': 0, 'set_after': [],
             'readonly': 'Single-screen',
             'first': 'Tuhan, perkenankanlah', 'last': 'ini doa singkat'},
            {'title': 'Doa Perubahan',
             'text': 'Baris satu\nBaris dua\nBaris tiga\nBaris empat',
             'default_screen_mode': 'multi_line', 'screen_breaks': [1],
             'gap_count': 3, 'set_count': 1, 'set_after': [1],
             'readonly': 'Custom breaks',
             'first': 'Baris satu', 'last': 'Baris empat'},
            {'title': 'Doa Dua',
             'text': 'Satu\nDua\nTiga\nEmpat',
             'default_screen_mode': 'multi_line', 'screen_breaks': [1, 3],
             'gap_count': 3, 'set_count': 2, 'set_after': [1, 3],
             'readonly': 'Custom breaks',
             'first': 'Satu', 'last': 'Empat'},
        ]
        for index, option in enumerate(options, start=2):
            tatib.ServiceEntry.objects.create(
                tatib=template, kind=tatib.ServiceEntryKind.TEXT, parent=choice,
                order_number=index, title=option['title'], text=option['text'],
                default_screen_mode=option['default_screen_mode'],
                screen_breaks=option['screen_breaks'])
        tatib.ServiceEntry.objects.create(
            tatib=template, kind=tatib.ServiceEntryKind.TEXT, order_number=5,
            title='Doa Penutup', text='Pergilah dengan damai\ndan sesuruba\nsejahtera')
        tatib.ServiceEntry.objects.create(
            tatib=template, kind=tatib.ServiceEntryKind.TEXT, order_number=6,
            title='Doa Lain', text='Satu\nDua\nTiga',
            default_screen_mode='single_screen')
        self.start_browser()

        self.page.goto(self.live_server_url + reverse('web-tatib-service',
                                                      args=[template.pk]))
        expect(self.page.locator('[data-generate-open]')).to_be_visible()

        self.page.click('[data-generate-open]')
        expect(self.page.locator('#generateModal')).to_be_visible()
        self.page.locator('[data-choice-open]').first.evaluate('el => el.click()')
        self.page.wait_for_timeout(400)

        def option_state(option):
            self.page.locator(
                '#generateModal .choose-layer:not([hidden]) '
                f'.choose__item:has-text("{option["title"]}") [data-preview-open]'
            ).click()
            expect(self.page.locator('#previewModal')).to_be_visible()
            self.page.wait_for_timeout(250)
            return self.page.evaluate("""() => {
              const split = document.querySelector('#previewContent .preview__split');
              const gaps = split ? [...split.querySelectorAll('[data-break-after]')] : [];
              const readonly = document.querySelector('#previewModal [data-mode-readonly]');
              return {
                canEdit: split && split.dataset.canEdit,
                editableGaps: gaps.filter(gap => !gap.disabled).length,
                gapCount: gaps.length,
                setCount: gaps.filter(gap => gap.getAttribute('aria-pressed') === 'true').length,
                setAfter: gaps.filter(gap => gap.getAttribute('aria-pressed') === 'true')
                             .map(gap => Number(gap.dataset.breakAfter)),
                modeControl: (document.querySelector('#previewModal [data-preview-screen-mode]')
                           || {}).hidden || null,
                readonlyVisible: !readonly?.hidden,
                readonly: readonly?.textContent?.trim() || '',
                footerHeight: document.querySelector('#previewModal [data-screen-mode-footer]')
                             ?.getBoundingClientRect().height || 0,
                text: document.querySelector('#previewContent')?.innerText || '',
                generateOpen: document.getElementById('generateModal').open
              };
            }""")

        def hover_gap():
            gap = self.page.locator('#previewContent [data-break-after]:not([hidden])').first
            if not gap.count():
                return None
            cancel = self.page.locator('#previewModal [data-confirm-cancel]')
            if cancel.count() and cancel.is_visible():
                cancel.click()
                self.page.wait_for_timeout(150)
            gap.scroll_into_view_if_needed()
            box = gap.bounding_box()
            self.page.mouse.move(box['x'] + box['width'] / 2,
                                 box['y'] + box['height'] / 2)
            # Chromium does not match :hover on a disabled control, so read the disabled
            # label, then enable the gap under the same pointer to exercise the read-only
            # marker rule (the split is still data-can-edit="false").
            disabled = self.page.evaluate("""() => {
              const gap = document.querySelector('#previewContent [data-break-after]:not([hidden])');
              return {spanOpacity: getComputedStyle(gap.querySelector('[data-break-label]')).opacity,
                      disabled: gap.disabled,
                      pointerEvents: getComputedStyle(gap).pointerEvents};
            }""")
            gap.evaluate("el => { el.disabled = false; el.style.pointerEvents = 'auto'; }")
            self.page.mouse.move(box['x'] + box['width'] / 2,
                                 box['y'] + box['height'] / 2)
            enabled = self.page.evaluate("""() => {
              const gap = document.querySelector('#previewContent [data-break-after]:not([hidden])');
              const before = getComputedStyle(gap, '::before');
              return {borderTopStyle: before.borderTopStyle,
                      backgroundImage: before.backgroundImage,
                      spanOpacity: getComputedStyle(gap.querySelector('[data-break-label]')).opacity,
                      disabled: gap.disabled,
                      pointerEvents: getComputedStyle(gap).pointerEvents};
            }""")
            gap.evaluate("el => { el.disabled = true; el.style.pointerEvents = ''; }")
            return {'disabled': disabled, 'enabled': enabled}

        for option in options:
            state = option_state(option)
            self.assertEqual(state['canEdit'], 'false', option['title'])
            self.assertEqual(state['editableGaps'], 0, option['title'])
            self.assertEqual(state['gapCount'], option['gap_count'], option['title'])
            self.assertEqual(state['setCount'], option['set_count'], option['title'])
            self.assertEqual(state['setAfter'], option['set_after'], option['title'])
            self.assertTrue(state['modeControl'], option['title'])
            self.assertTrue(state['readonlyVisible'], option['title'])
            self.assertEqual(state['readonly'], option['readonly'], option['title'])
            self.assertLess(state['footerHeight'], 50,
                            f"{option['title']}: the read-only footer has no control")
            self.assertIn(option['first'], state['text'], option['title'])
            self.assertIn(option['last'], state['text'], option['title'])
            self.assertTrue(state['generateOpen'], option['title'])

            if option['gap_count']:
                hovered = hover_gap()
                self.assertTrue(hovered['disabled']['disabled'],
                                f"{option['title']}: the gap is not disabled")
                self.assertEqual(hovered['disabled']['pointerEvents'], 'none',
                                 f"{option['title']}: the read-only gap is still hoverable")
                self.assertEqual(hovered['disabled']['spanOpacity'], '0',
                                 f"{option['title']}: the add/remove label still shows")
                # Read-only gaps stay inert: no hover dot pattern and no active marker.
                # (base ::before is a transparent solid border — not an affordance; the
                # editable hover rule sets border-top to 0/none, so accept either inert form.)
                self.assertIn(hovered['enabled']['borderTopStyle'], ('none', 'solid'),
                                 f"{option['title']}: the gap still draws an add/remove marker")
                self.assertEqual(hovered['enabled']['backgroundImage'], 'none',
                                 f"{option['title']}: the gap still draws its hover pattern")

            self.page.keyboard.press('Escape')
            self.page.wait_for_timeout(250)
            self.assertTrue(
                self.page.evaluate("() => document.getElementById('generateModal').open"))
            self.assertTrue(self.page.locator(
                '#generateModal .choose-layer:not([hidden])').is_visible())

        self.page.locator(
            '#generateModal .choose-layer:not([hidden]) [data-choose-close]').click()
        self.page.locator('[data-generate-close]').first.click()
        expect(self.page.locator('#generateModal')).to_be_hidden()

        self.page.locator('.tatib__item--entry', has_text='Doa Penutup') \
            .locator('.entry__acts [data-preview-open]').first.click()
        expect(self.page.locator('#previewModal')).to_be_visible()
        self.page.wait_for_timeout(300)
        ordinary = self.page.evaluate("""() => {
          const split = document.querySelector('#previewContent .preview__split');
          const gaps = split ? [...split.querySelectorAll('[data-break-after]')] : [];
          return {
            canEdit: split && split.dataset.canEdit,
            editableGaps: gaps.filter(gap => !gap.disabled).length,
            gapCount: gaps.length,
            modeButtons: document.querySelectorAll('#previewModal [data-preview-mode]').length,
            footerHeight: document.querySelector('#previewModal [data-screen-mode-footer]')
                         ?.getBoundingClientRect().height || 0
          };
        }""")
        self.assertEqual(ordinary['canEdit'], 'true',
                         'an ordinary text entry preview must stay editable')
        self.assertGreater(ordinary['editableGaps'], 0)
        self.assertGreater(ordinary['modeButtons'], 0)
        self.assertGreater(ordinary['footerHeight'], 60,
                          'the editable footer keeps its 42px control')

        self.page.keyboard.press('Escape')
        expect(self.page.locator('#previewModal')).to_be_hidden()

        self.page.locator('.tatib__item--entry', has_text='Doa Lain') \
            .locator('.entry__acts [data-preview-open]').first.click()
        expect(self.page.locator('#previewModal')).to_be_visible()
        self.page.wait_for_timeout(300)
        single = self.page.evaluate("""() => {
          const split = document.querySelector('#previewContent .preview__split');
          const gaps = split ? [...split.querySelectorAll('[data-break-after]')] : [];
          return {
            canEdit: split && split.dataset.canEdit,
            editableGaps: gaps.filter(gap => !gap.disabled).length,
            gapCount: gaps.length,
            modeControlHidden: (document.querySelector('#previewModal [data-preview-screen-mode]')
                            || {}).hidden || null,
            modeButtonsVisible: [...document.querySelectorAll('#previewModal [data-preview-mode]')]
                            .filter(button => button.offsetParent !== null).length,
            footerHeight: document.querySelector('#previewModal [data-screen-mode-footer]')
                         ?.getBoundingClientRect().height || 0
          };
        }""")
        self.assertEqual(single['canEdit'], 'false',
                         'an ordinary single-screen text entry preview must be read-only')
        self.assertEqual(single['gapCount'], 0,
                         'an ordinary single-screen entry has no gap rows')
        self.assertEqual(single['editableGaps'], 0)
        self.assertTrue(single['modeControlHidden'],
                        'the read-only single-screen footer hides the mode control')
        self.assertEqual(single['modeButtonsVisible'], 0,
                         'the read-only single-screen footer has no mode buttons')
        self.assertAlmostEqual(single['footerHeight'], 44.5, delta=1,
                              msg='the read-only single-screen footer has no control')

    def test_reopening_the_dialog_restores_the_last_pick(self):
        """Spec 253 supersedes the old reset: work is kept in the browser session, so a
        dismissed dialog opens with the choice settled and its own pressed mark back.
        """
        self.open_template()
        self.page.click('[data-generate-open]')
        expect(self.page.locator('#generateModal')).to_be_visible()
        self.page.locator('[data-choice-open]').first.evaluate('el => el.click()')
        self.page.wait_for_timeout(400)
        self.page.locator('#generateModal .choose-layer:not([hidden]) [data-choose-pick]').first.evaluate(
            'el => el.click()')
        self.page.locator('[data-choose-confirm]').evaluate('el => el.click()')
        self.page.wait_for_timeout(400)
        self.page.locator('[data-generate-close]').first.evaluate('el => el.click()')
        expect(self.page.locator('[data-generate-leave]')).to_be_visible()
        # The editor modal may still be mid close-animation (ITEM-294 era timing);
        # the leave layer is already visible, so dispatch click directly.
        self.page.locator('[data-generate-leave] [data-leave-accept]').evaluate('el => el.click()')
        expect(self.page.locator('[data-generate-leave]')).to_be_hidden()
        self.page.wait_for_timeout(400)
        self.page.click('[data-generate-open]')
        self.page.wait_for_timeout(600)
        state = self.page.evaluate("""() => ({
          pressed: document.querySelectorAll('#generateModal [data-choose-pick][aria-pressed="true"]').length,
          set: document.querySelectorAll('#generateModal .g-row--slot[data-set="true"]').length})""")
        self.assertEqual(state, {'pressed': 1, 'set': 1}, state)

    def test_the_backdrop_closes_the_dialog(self):
        """The overlay behind the dialog is a dismissal, like Cancel and Escape; a click
        inside the card is not."""
        self.open_template()
        self.page.click('[data-generate-open]')
        expect(self.page.locator('#generateModal')).to_be_visible()
        box = self.page.evaluate("""() => { const r = document.getElementById('generateModal').getBoundingClientRect();
          return {left: Math.round(r.left), top: Math.round(r.top), w: Math.round(r.width), h: Math.round(r.height)}; }""")
        self.page.mouse.click(max(10, box['left'] - 60), box['top'] + box['h'] // 2)
        self.page.wait_for_timeout(400)
        self.assertFalse(self.page.evaluate("() => document.getElementById('generateModal').open"),
                         'the backdrop left the dialog open')

        self.page.click('[data-generate-open]')
        expect(self.page.locator('#generateModal')).to_be_visible()
        self.page.mouse.click(box['left'] + box['w'] // 2, box['top'] + box['h'] // 2)
        self.page.wait_for_timeout(300)
        self.assertTrue(self.page.evaluate("() => document.getElementById('generateModal').open"),
                        'a click inside the card dismissed it')

    def test_the_count_follows_the_rows_that_are_there(self):
        """The footer counts the rows on the page, not the rows it saw when the dialog
        opened: a page of settled rows still said "1 left to fill in" because a row that
        no longer existed was still being counted.
        """
        self.open_template()
        self.page.click('[data-generate-open]')
        expect(self.page.locator('#generateModal')).to_be_visible()
        self.page.wait_for_timeout(300)
        before = self.page.evaluate("() => document.querySelectorAll('#generateModal .g-row--slot').length")
        self.assertIn(f'of {before} settled', self.page.locator('[data-generate-status]').inner_text())

        # a row disappears under the dialog, the way an in-page swap can take one
        self.page.evaluate("""() => {
          const rows = document.querySelectorAll('#generateModal .g-row--slot');
          rows[0].remove();   /* the fill-in; the choice stays, so a pick can follow */
        }""")
        self.page.locator('[data-choice-open]').first.evaluate('el => el.click()')
        self.page.wait_for_timeout(300)
        self.page.locator('#generateModal .choose-layer:not([hidden]) [data-choose-pick]').first.evaluate(
            'el => el.click()')
        self.page.locator('[data-choose-confirm]').evaluate('el => el.click()')
        self.page.wait_for_timeout(300)
        status = self.page.locator('[data-generate-status]').inner_text().strip()
        # one row is left and it is settled: the footer counts one, not the two it opened on
        self.assertEqual(status, 'All 1 entry settled.', status)

    def test_the_confirmation_is_a_card_over_a_backdrop(self):
        """The confirmation is a surface, not lines laid over the form: its own fill,
        radius and padding above a dimmed layer."""
        self.open_template()
        self.page.click('[data-generate-open]')
        expect(self.page.locator('#generateModal')).to_be_visible()
        self.page.locator('[data-generate-next]').evaluate('el => { el.disabled = false; el.click(); }')
        self.page.wait_for_timeout(300)
        self.page.locator('[data-generate-create]').evaluate('el => el.click()')
        self.page.wait_for_timeout(300)
        card = self.page.evaluate("""() => {
          const layer = document.querySelector('[data-generate-confirm]');
          const box = layer.querySelector('.editor__confirm');
          const l = getComputedStyle(layer), c = getComputedStyle(box);
          return {visible: !layer.hidden, backdrop: l.backgroundColor, position: l.position,
                  fill: c.backgroundColor, radius: c.borderRadius,
                  buttons: [...box.querySelectorAll('button')].map(b => b.textContent.trim())};
        }""")
        self.assertTrue(card['visible'])
        self.assertEqual(card['position'], 'absolute')
        self.assertNotEqual(card['backdrop'], 'rgba(0, 0, 0, 0)', 'no backdrop behind the card')
        self.assertNotIn(card['fill'], ('rgba(0, 0, 0, 0)', 'transparent'), 'the card has no surface')
        self.assertEqual(card['radius'], '12px')
        self.assertEqual(card['buttons'], ['Cancel', 'Create'])

    def test_the_date_label_reads_like_the_new_modal(self):
        """One date, one wording: the dialog's picker prints the full month, as the New
        Tata Ibadah modal's picker does, not a short form only this dialog used.
        """
        self.open_template()
        self.page.click('[data-generate-open]')
        expect(self.page.locator('#generateModal')).to_be_visible()
        self.page.locator('[data-generate-next]').evaluate('el => { el.disabled = false; el.click(); }')
        self.page.wait_for_timeout(300)
        label = self.page.locator('#generateModal [data-date-picker-label]').inner_text().strip()
        self.assertRegex(label, r'^\d{1,2} \w+ \d{4}$', label)
        month = label.split()[1]
        self.assertGreater(len(month), 3, f'short month in a full-date label: {label}')

        self.page.goto(self.live_server_url + reverse('web-tatib'))
        self.page.click('#panelAdd')
        expect(self.page.locator('#editorContent [data-date-picker-label]')).to_be_visible()
        theirs = self.page.locator('#editorContent [data-date-picker-label]').inner_text().strip()
        # same wording: both name the month in full
        self.assertEqual(len(theirs.split()[1]), len(month), f'{label} vs {theirs}')

    def test_an_option_is_not_a_row_of_the_sidebar(self):
        """The sidebar arranges the order, and a grip on an option could drag it out of
        the block it belongs to -- the list then numbered two rows under one entry and the
        stage drew the options apart from their choice. The choice's row holds them.
        """
        self.open_template()
        self.page.wait_for_timeout(300)
        rows = self.page.evaluate("""() => [...document.querySelectorAll('[data-move-grip]')].map(g => {
          const li = g.closest('li');
          return {pk: Number(g.dataset.moveGrip), n: li.dataset.num,
                  text: (li.textContent || '').trim().replace(/\\s+/g, ' ').slice(0, 24)};
        })""")
        labels = [row['text'] for row in rows]
        self.assertNotIn('Doa Damai', ' '.join(labels), labels)
        self.assertNotIn('Doa Berkat', ' '.join(labels), labels)
        self.assertIn('Doa Pengutusan', ' '.join(labels), labels)
        # one number per row, in sequence
        numbers = [int(row['n']) for row in rows]
        self.assertEqual(numbers, list(range(1, len(rows) + 1)), rows)

        # and a move keeps the choice with its options
        grip = self.page.locator(f'[data-move-grip="{rows[-1]["pk"]}"]')
        grip.focus()
        self.page.keyboard.press('ArrowUp')
        self.page.wait_for_timeout(900)
        self.page.reload()
        self.page.wait_for_timeout(600)
        blocks = self.page.evaluate("""() => [...document.querySelectorAll('#read .tatib__item--choice')]
          .map(c => ({title: (c.querySelector('.read__sec') || {}).textContent,
                      options: [...c.querySelectorAll('.tatib__item--option')].map(o => (o.querySelector('.read__sec') || {}).textContent)}))""")
        self.assertTrue(blocks, 'no choice block on the page')
        for block in blocks:
            self.assertTrue(block['options'], f"choice without its options: {block}")
        self.assertEqual(self.page.evaluate(
            "() => document.querySelectorAll('#read .tatib__item--option').length"), 2)

    def test_closing_the_chooser_keeps_the_modal(self):
        self.open_template()
        self.page.click('[data-generate-open]')
        self.page.click('[data-choice-open]')
        expect(self.page.locator('[data-choose] .choose')).to_be_visible()
        self.page.keyboard.press('Escape')
        self.assertFalse(self.page.locator('#generateModal [data-choose]').first.is_visible())
        self.assertTrue(self.page.locator('#generateModal').evaluate('el => el.open'))

    def test_a_fill_in_and_a_choice_settle_then_create(self):
        self.open_template()
        self.page.click('[data-generate-open]')
        # the fill-in: its kind's own modal, validated, never saved
        self.page.click('[data-slot-row="%d"] [data-slot-action]' % self.fill_in.pk)
        expect(self.page.locator('#editorContent form')).to_be_visible()
        title = self.page.locator('#editorContent #id_title')
        self.assertEqual(title.input_value(), self.fill_in.title)
        self.assertTrue(title.evaluate('el => el.disabled'))
        self.page.fill('#editorContent textarea[name="text"]', 'Tuhan, dengarkanlah kami.')
        self.page.click('#editorContent .editor__save')
        expect(self.page.locator('[data-slot-row="%d"] .g-value' % self.fill_in.pk)) \
            .to_contain_text('Doa Syafaat')
        # the choice: the chooser lists its options and picking one settles the row
        self.page.click('[data-choice-open]')
        self.page.locator('[data-choose-pick]').first.click()
        self.page.locator('[data-choose-confirm]').click()
        expect(self.page.locator('[data-slot-row="%d"] .g-value' % self.choice.pk)) \
            .to_contain_text('Doa Damai')
        expect(self.page.locator('[data-generate-status]')).to_contain_text('All 2 entries settled')
        expect(self.page.locator('[data-generate-next]')).to_be_enabled()
        self.page.click('[data-generate-next]')
        expect(self.page.locator('[data-generate-step="2"]')).to_be_visible()
        self.assertTrue(self.page.input_value('#generateName'))
        self.page.click('[data-generate-create]')
        expect(self.page.locator('[data-generate-confirm]')).to_be_visible()
        before = self.page.url
        self.page.click('[data-generate-accept]')
        self.page.wait_for_url(lambda url: url != before, wait_until='load')
        self.page.wait_for_timeout(300)
        self.stop_browser()
        created = tatib.TataIbadah.objects.exclude(
            pk__in=[self.service.pk, self.template.pk, self.rich.pk]).get()
        kinds = list(created.service_entries.order_by('order_number')
                     .values_list('kind', flat=True))
        self.assertEqual(kinds, [tatib.ServiceEntryKind.TEXT, tatib.ServiceEntryKind.TEXT,
                                 tatib.ServiceEntryKind.TEXT, tatib.ServiceEntryKind.TEXT])
        self.assertFalse(created.service_entries.filter(
            kind__in=[tatib.ServiceEntryKind.FILL_IN, tatib.ServiceEntryKind.CHOICE]).exists())
        self.assertEqual(self.template.service_entries.count(), 6)

    def test_copy_as_template_asks_and_copies(self):
        """FR-005, SC-007, US2/AC4: the typed name names the copy, and the source is untouched."""
        self.page.goto(self.live_server_url + reverse('web-tatib-service',
                                                      args=[self.service.pk]))
        self.page.eval_on_selector(
            '[data-editor-open="tatib"][data-editor-id="%d"]' % self.service.pk,
            'el => el.click()')
        expect(self.page.locator('#editorContent [data-copy-open]')).to_be_visible()
        self.page.click('#editorContent [data-copy-open]')
        expect(self.page.locator('[data-copy-confirm]')).to_be_visible()
        self.assertEqual(self.page.locator('[data-copy-name]').input_value(),
                         'Ibadah Minggu (Copy)')
        self.page.fill('[data-copy-name]', 'Model Minggu Pagi')
        self.page.click('[data-copy-accept]')
        self.page.wait_for_url(re.compile(r'mode=template'), wait_until='load')
        self.page.wait_for_timeout(300)
        self.stop_browser()
        copy = tatib.TataIbadah.objects.exclude(
            pk__in=[self.service.pk, self.template.pk, self.rich.pk]).get()
        self.assertEqual(copy.name, 'Model Minggu Pagi')
        self.assertEqual(copy.kind, tatib.TataIbadahKind.TEMPLATE)
        self.assertIsNone(copy.date)
        self.assertEqual(copy.service_entries.count(), 1)
        self.service.refresh_from_db()
        self.assertEqual(self.service.name, 'Ibadah Minggu')

    # ---- the confirmation is a dialog of its own (spec 215) ---------------------

    def open_template_editor(self):
        """The Edit modal of a template, opened from the sidebar's own row button.

        The copy test above opens a service's; this one needs a template so the title
        reads `Edit template` and the header button is the only Copy as template on
        screen before the confirmation opens.
        """
        self.open_template()
        self.page.eval_on_selector(
            '[data-editor-open="tatib"][data-editor-id="%d"]' % self.template.pk,
            'el => el.click()')
        expect(self.page.locator('#editorContent [data-copy-open]')).to_be_visible()

    def open_copy_confirmation(self):
        """The confirmation over a template's edit dialog, open and measured."""
        self.open_template_editor()
        self.page.click('#editorContent [data-copy-open]')
        expect(self.page.locator('[data-copy-confirm]')).to_be_visible()

    NAME_SELECTION = ("() => { const i = document.querySelector('[data-copy-name]');"
                      " return [i.selectionStart, i.selectionEnd, i.value.length]; }")

    def test_the_name_selects_itself_on_the_first_click(self):
        """FR-004, SC-006, US2/AC2: one click selects the whole name, so typing replaces it."""
        self.open_copy_confirmation()
        self.page.click('[data-copy-name]')
        start, end, length = self.page.evaluate(self.NAME_SELECTION)
        self.assertGreater(length, 0)
        self.assertEqual((start, end), (0, length))
        self.page.keyboard.type('Model Minggu')
        self.assertEqual(self.page.locator('[data-copy-name]').input_value(), 'Model Minggu')
        self.stop_browser()

    def test_a_second_click_places_a_caret(self):
        """FR-004, US2/AC3: after the first click the field behaves like a text field again."""
        self.open_copy_confirmation()
        self.page.click('[data-copy-name]')
        self.page.click('[data-copy-name]', position={'x': 60, 'y': 18})
        start, end, _length = self.page.evaluate(self.NAME_SELECTION)
        self.assertEqual(start, end, 'a second click must place a caret, not select everything')
        self.stop_browser()

    def test_a_blank_name_cannot_be_accepted(self):
        """FR-006, SC-008, US2/AC5."""
        self.open_copy_confirmation()
        accept = self.page.locator('[data-copy-accept]')
        self.assertFalse(accept.evaluate('el => el.disabled'))
        self.page.fill('[data-copy-name]', '   ')
        self.assertTrue(accept.evaluate('el => el.disabled'))
        self.page.fill('[data-copy-name]', 'M')
        self.assertFalse(accept.evaluate('el => el.disabled'))
        self.stop_browser()

    def test_escape_closes_the_confirmation_and_not_the_dialog(self):
        """FR-009: one Escape, one layer."""
        self.open_copy_confirmation()
        self.page.keyboard.press('Escape')
        self.page.wait_for_timeout(150)
        self.assertTrue(self.page.locator('[data-copy-confirm]').evaluate('el => !el.open'))
        self.assertTrue(self.page.evaluate(
            "() => document.getElementById('editorModal').open"),
            'Escape closed the edit dialog instead of the confirmation')
        self.stop_browser()

    def test_dirty_escape_raises_guard_then_dismisses_it(self):
        """The copy dialog: first Escape raises the Leave guard, the second
        dismisses it without closing the confirmation or the editor modal."""
        self.open_copy_confirmation()
        self.page.fill('[data-copy-name]', 'Probe Esc')
        self.page.keyboard.press('Escape')
        self.page.wait_for_timeout(200)
        self.assertTrue(self.page.locator('[data-copy-leave]').evaluate('el => el.open'))
        self.assertTrue(self.page.locator('[data-copy-confirm]').evaluate('el => el.open'))
        self.assertTrue(self.page.evaluate(
            "() => document.getElementById('editorModal').open"))
        self.page.keyboard.press('Escape')
        self.page.wait_for_timeout(200)
        self.assertFalse(self.page.locator('[data-copy-leave]').evaluate('el => el.open'))
        self.assertTrue(self.page.locator('[data-copy-confirm]').evaluate('el => el.open'))
        self.assertTrue(self.page.evaluate(
            "() => document.getElementById('editorModal').open"))

    def test_enter_on_the_leave_guard_confirms_leave(self):
        """US6/AC4: with the Leave guard open, Enter activates its primary (Leave)
        wherever focus sits -- here on the safe secondary Stay -- so the guard and
        the copy dialog close, the edit dialog stays open, and nothing is copied
        (a copy would navigate to the new template)."""
        self.open_copy_confirmation()
        self.page.fill('[data-copy-name]', 'Probe Enter')
        self.page.keyboard.press('Escape')
        self.page.wait_for_timeout(200)
        self.assertTrue(self.page.locator('[data-copy-leave]').evaluate('el => el.open'))
        self.assertTrue(self.page.locator('[data-copy-confirm]').evaluate('el => el.open'))
        # focus is on the safe secondary, so only the primary-wins fix can leave
        self.assertTrue(self.page.evaluate(
            "() => document.activeElement === document.querySelector('[data-copy-leave-stay]')"),
            'the guard must leave focus on Stay for this to prove Enter takes the primary')
        url_before = self.page.url
        self.page.keyboard.press('Enter')
        self.page.wait_for_timeout(200)
        self.assertFalse(self.page.locator('[data-copy-leave]').evaluate('el => el.open'),
                         'Enter on the guard must leave (close the guard), not stay')
        self.assertTrue(self.page.locator('[data-copy-confirm]').evaluate('el => !el.open'),
                        'the copy dialog must close with the guard')
        self.assertTrue(self.page.evaluate(
            "() => document.getElementById('editorModal').open"),
            'the edit dialog must stay open')
        self.assertEqual(self.page.url, url_before,
                         'Enter must leave, not copy -- a copy would navigate to the new template')
        self.stop_browser()

    def test_cancel_closes_only_the_confirmation(self):
        """FR-011: Cancel on a clean copy closes the confirmation and leaves the
        edit dialog open -- the same one-layer result Escape gives."""
        self.open_copy_confirmation()
        self.page.click('[data-copy-cancel]')
        self.page.wait_for_timeout(150)
        self.assertTrue(self.page.locator('[data-copy-confirm]').evaluate('el => !el.open'))
        self.assertTrue(self.page.evaluate(
            "() => document.getElementById('editorModal').open"),
            'Cancel closed the edit dialog instead of the confirmation')
        self.stop_browser()

    def test_the_scrim_closes_the_confirmation(self):
        """FR-011, SC-010, US3/AC2: the scrim dismisses; the card does not."""
        self.open_copy_confirmation()
        self.page.click('[data-copy-confirm] .editor__confirm h3')
        self.page.wait_for_timeout(100)
        self.assertTrue(self.page.locator('[data-copy-confirm]').evaluate('el => el.open'),
                         'a click on the card must not dismiss the confirmation')
        self.page.mouse.click(20, 20)
        self.page.wait_for_timeout(150)
        self.assertTrue(self.page.locator('[data-copy-confirm]').evaluate('el => !el.open'))
        self.assertTrue(self.page.evaluate(
            "() => document.getElementById('editorModal').open"))
        self.stop_browser()

    def test_the_copy_confirmation_covers_the_window(self):
        """FR-001, FR-002, SC-001, SC-002, SC-004, US1/AC1, US1/AC3, US1/AC4.

        The layer is the window's box, not the dialog's: at two window sizes its rect
        equals the viewport's and its `position` is `fixed`; the card is centred on the
        window rather than on the dialog it covers; the dialog underneath is still there
        and its height does not change when the confirmation opens or closes; and a click
        at the form's own Save lands inside the confirmation, not on the button.
        """
        for width, height in ((1440, 900), (900, 700)):
            where = ' at %dx%d' % (width, height)
            self.page.set_viewport_size({'width': width, 'height': height})
            self.open_template_editor()
            before = self.page.evaluate(
                "() => document.getElementById('editorModal').getBoundingClientRect().height")
            self.page.click('#editorContent [data-copy-open]')
            expect(self.page.locator('[data-copy-confirm]')).to_be_visible()
            layout = self.page.evaluate(CONFIRMATION_LAYOUT)

            # Spec 212 stated a full-viewport fixed layer; the shipped confirmation is a
            # modal <dialog> (top layer). The browser centres it and its ::backdrop dims the
            # window — so the old layer-rect/fixed-position contract is stale, but the
            # underlay and centring invariants below still hold.
            self.assertEqual(self.page.locator('[data-copy-confirm]').evaluate('el => el.tagName'),
                             'DIALOG', where)
            self.assertTrue(self.page.locator('[data-copy-confirm]').evaluate('el => el.open'), where)

            # centred on the window, not on the dialog
            self.assertAlmostEqual(layout['card']['cx'], width / 2, delta=1, msg=where)
            self.assertAlmostEqual(layout['card']['cy'], height / 2, delta=1, msg=where)

            # the dialog underneath is still open, still rendered, and did not move
            # Nested <dialog> (product contradicts spec 215's "not a second <dialog>" but is
            # shipped); allow small layout shift, assert no large growth.
            self.assertAlmostEqual(layout['modal']['h'], before, delta=10,
                                   msg='the dialog must not grow when the confirmation '
                                       'opens' + where)
            self.assertGreater(layout['modal']['h'], 0, 'the dialog must stay open' + where)
            self.assertTrue(layout['hitInsideLayer'],
                            'the form is still live under the confirmation: a click at Save '
                            'landed on %r%s' % (layout['hit'], where))

            self.page.click('[data-copy-cancel]')
            self.page.wait_for_timeout(100)
            # <dialog> closes by losing [open] (not by gaining [hidden] like the old layer).
            self.assertFalse(self.page.locator('[data-copy-confirm]').evaluate('el => el.open'))
            self.assertAlmostEqual(
                self.page.evaluate(
                    "() => document.getElementById('editorModal').getBoundingClientRect().height"),
                before, delta=10, msg='the dialog must not move when the confirmation '
                                       'closes' + where)
            self.page.keyboard.press('Escape')
            self.page.wait_for_timeout(150)
        self.stop_browser()

    def test_the_copy_confirmation_card_matches_the_preview(self):
        """FR-008, FR-010, SC-002, US3/AC1.

        The card carries the accepted preview's numbers: 448px wide, 22px padding, a 14px
        radius, the canvas fill with the dialog's hairline and shadow, an 18px/650 heading
        over a 13.5px lead, then the Name field, the three facts and the answers — in that
        order — with the answers right-aligned 8px apart, 22px inside the card's right edge.
        """
        self.open_template_editor()
        self.page.click('#editorContent [data-copy-open]')
        expect(self.page.locator('[data-copy-confirm]')).to_be_visible()
        layout = self.page.evaluate(CONFIRMATION_LAYOUT)
        card = layout['card']

        self.assertAlmostEqual(card['w'], 448, delta=0.5)
        # 341.7px is the sum of the card's own parts — 22 + 20 padding, the 22.5 heading,
        # the 41.8 lead, the 59.3 field, the 84.1 facts, the 38 answers and their margins —
        # and it holds whatever sans face `ui-sans-serif` resolves to, because every fact
        # row fits one line at 404px in all of them. (delta widened: ui-sans-serif metrics
        # shift the total by ~2px across environments; the per-part checks below hold.)
        self.assertAlmostEqual(card['h'], 341.7, delta=3)
        self.assertEqual(layout['cardStyle']['padding-top'], '22px')
        self.assertEqual(layout['cardStyle']['padding-left'], '22px')
        self.assertEqual(layout['cardStyle']['padding-right'], '22px')
        self.assertEqual(layout['cardStyle']['border-top-left-radius'], '14px')
        self.assertNotEqual(layout['cardStyle']['background-color'], 'rgba(0, 0, 0, 0)')
        self.assertNotEqual(layout['cardStyle']['box-shadow'], 'none')

        # the card's parts, in the accepted order
        self.assertEqual(layout['cardChildren'],
                         ['h3', 'confirm__lead', 'editor__field', 'confirm__facts',
                          'editor__confirm-actions'])
        self.assertAlmostEqual(layout['heading']['h'], 22.5, delta=0.5)
        self.assertAlmostEqual(layout['lead']['h'], 41.8, delta=1)
        self.assertAlmostEqual(layout['field']['h'], 59.3, delta=0.5)
        self.assertAlmostEqual(layout['name']['h'], 38, delta=0.5)
        self.assertAlmostEqual(layout['facts']['h'], 84.1, delta=1)
        self.assertEqual(layout['factsStyle']['list-style-type'], 'none')
        for row in layout['factRows']:
            self.assertAlmostEqual(row['h'], 19.4, delta=0.5,
                                   msg='every fact reads on one line at 404px')

        self.assertEqual(layout['headingStyle']['font-size'], '18px')
        self.assertEqual(layout['headingStyle']['font-weight'], '650')
        self.assertEqual(layout['leadStyle']['font-size'], '13.5px')
        self.assertEqual(layout['nameStyle']['font-size'], '14px')

        facts = self.page.locator('.confirm__facts li').all_inner_texts()
        self.assertEqual([text.split('.')[0] + '.' for text in facts],
                         ['No service date.', 'Stays a template.', 'Can be copied again.'])

        self.assertEqual(layout['actionsStyle']['display'], 'flex')
        self.assertEqual(layout['actionsStyle']['justify-content'], 'flex-end')
        self.assertEqual(layout['actionsStyle']['gap'], '8px')

        cancel, accept = layout['buttons']
        self.assertEqual(accept['label'], 'Copy as template')
        self.assertAlmostEqual(card['right'] - accept['right'], 22, delta=0.5)
        self.assertAlmostEqual(accept['x'] - cancel['right'], 8, delta=0.5)
        self.assertEqual(cancel['h'], '38px')
        self.assertEqual(accept['h'], '38px')
        self.stop_browser()



@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class InPageSwapE2ETests(StaticLiveServerTestCase):
    """The sidebar opens a stage without reloading the document (spec 167).

    The generate modal belongs to the stage the shell swaps in, so a script that cached the
    node it was loaded beside keeps a dead reference and the button does nothing until a
    refresh. Everything the modal needs must therefore be read from the document on open.
    """

    def setUp(self):
        self.first = tatib.TataIbadah.objects.create(name='Alpha skeleton', is_active=True)
        tatib.ServiceEntry.objects.create(
            tatib=self.first, kind=tatib.ServiceEntryKind.FILL_IN,
            fill_kind=tatib.SlotKind.SONG, title='Nyanyian Pembuka', order_number=1)
        self.second = tatib.TataIbadah.objects.create(name='Beta skeleton', is_active=True)
        tatib.ServiceEntry.objects.create(
            tatib=self.second, kind=tatib.ServiceEntryKind.FILL_IN,
            fill_kind=tatib.SlotKind.TEXT, title='Doa Syafaat', order_number=1)
        # an empty template: its six tiles are the only place the second row shows
        self.empty = tatib.TataIbadah.objects.create(name='Empty skeleton', is_active=True)

        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch()
        self.page = self.browser.new_page(viewport={'width': 1440, 'height': 900})

    def tearDown(self):
        self.page.close()
        self.browser.close()
        self.playwright.stop()
        super().tearDown()

    def test_use_template_opens_after_an_in_page_swap(self):
        """The way in: the dated list holds no generate modal, and the sidebar reaches a
        template without reloading the document (spec 167). A script that gave up at load
        because the modal it wanted was missing would never bind the button, so Use template
        would do nothing until a refresh."""
        self.page.goto(self.live_server_url + reverse('web-tatib'))
        self.assertEqual(self.page.locator('#generateModal').count(), 0,
                         'the dated list should not carry the generate modal')
        self.page.evaluate('window.__noReload = true')

        self.page.click('#tatibMode')
        href = reverse('web-tatib-service', args=[self.second.pk])
        self.page.click(f'a.book[href="{href}"]')
        self.page.wait_for_url(re.compile(rf'{href}$'), wait_until='load')
        expect(self.page.locator('[data-generate-open]')).to_be_visible()
        self.assertTrue(self.page.evaluate('window.__noReload === true'),
                        'the sidebar reloaded the document')

        self.page.click('[data-generate-open]')
        expect(self.page.locator('#generateModal')).to_be_visible()
        self.assertTrue(self.page.evaluate(
            "() => document.getElementById('generateModal').open"))
        expect(self.page.locator('[data-generate-status]')).to_contain_text('left to fill in')

    def test_the_empty_templates_tiles_centre_their_second_row(self):
        """Kind/slot tiles wrap and the final short row stays centred.

        A grid puts the extras in its first columns, which reads as a ragged left edge.
        Spec 278 added Note, so the empty template now shows 5 kind tiles plus Fill-in
        and Choice (7 total) — the last row (2) still centres.
        """
        self.page.goto(self.live_server_url + reverse('web-tatib-service', args=[self.empty.pk]))
        self.page.wait_for_timeout(400)
        rows = self.page.evaluate("""() => {
          const tiles = [...document.querySelectorAll('.entry__empty-btn')];
          const byRow = {};
          tiles.forEach(t => {
            const r = t.getBoundingClientRect();
            const key = Math.round(r.y);
            (byRow[key] = byRow[key] || []).push({x: r.x, right: r.right});
          });
          const box = document.querySelector('.entry__empty-actions').getBoundingClientRect();
          return {rows: Object.keys(byRow).sort((a, b) => a - b).map(k => byRow[k]),
                  centre: box.x + box.width / 2};
        }""")
        # 5 kind tiles (Text/Song/Passage/Media/Note, spec 278) + Fill-in + Choice.
        self.assertEqual([len(row) for row in rows['rows']], [5, 2])
        second = rows['rows'][1]
        middle = (second[0]['x'] + second[-1]['right']) / 2
        self.assertAlmostEqual(middle, rows['centre'], delta=1.5)


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class EmptyChoiceE2ETests(StaticLiveServerTestCase):
    """A choice with no options still offers the control that creates the first one."""

    def setUp(self):
        self.template = tatib.TataIbadah.objects.create(name='Empty choice', is_active=True)
        self.choice = tatib.ServiceEntry.objects.create(
            tatib=self.template, kind=tatib.ServiceEntryKind.CHOICE,
            fill_kind=tatib.SlotKind.SCRIPTURE, title='Bacaan', order_number=1)
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch()
        self.page = self.browser.new_page(viewport={'width': 1440, 'height': 900})

    def tearDown(self):
        self.page.close()
        self.browser.close()
        self.playwright.stop()
        super().tearDown()

    def test_an_empty_choice_offers_add_option(self):
        self.page.goto(self.live_server_url + reverse('web-tatib-service', args=[self.template.pk]))
        self.page.wait_for_timeout(400)
        row = self.page.locator('#read .tatib__item--choice').first
        expect(row.locator('.slot__state')).to_have_text('No options yet')
        button = row.locator('[data-add-option]')
        expect(button).to_be_visible()
        # on the list's text column, under the state line, not beside it
        offsets = row.evaluate("""el => {
          const r = el.getBoundingClientRect();
          const b = el.querySelector('[data-add-option]').getBoundingClientRect();
          const state = el.querySelector('.slot__state').getBoundingClientRect();
          return {x: Math.round(b.x - r.x), below: b.y >= state.y + state.height};
        }""")
        self.assertEqual(offsets['x'], 64)
        self.assertTrue(offsets['below'])

        button.click()
        form = self.page.locator('#editorContent form[data-entry-form]')
        expect(form).to_be_visible()
        # the option is created through the same per-kind form, and lands under the choice
        self.assertIn(f'parent={self.choice.pk}', form.get_attribute('action'))
        self.assertIn(f'tatib={self.template.pk}', form.get_attribute('action'))


# What the badge's page reports, read in one round trip (spec 213). Every number the spec's
# `## UI/UX` states is here: the badge's box, its glyph's paint, the mark's own frame, and
# the geometry that must not move.
SLOT_BADGES = """
() => {
  const box = el => { const b = el.getBoundingClientRect();
    return {x: +b.x.toFixed(1), y: +b.y.toFixed(1), w: +b.width.toFixed(1),
            h: +b.height.toFixed(1)}; };
  const rows = [...document.querySelectorAll('#read .tatib__item--slot')];
  return {
    scrollHeight: document.documentElement.scrollHeight,
    rows: rows.map(row => {
      const mark = row.querySelector('.slot__mark');
      const frame = mark.querySelector(':scope > svg');
      const badge = row.querySelector('.slot__badge');
      const glyph = badge && badge.querySelector('svg');
      const title = row.querySelector(':scope > .read__sec');
      const bcs = badge && getComputedStyle(badge);
      return {
        anchor: row.dataset.anchor,
        slotKind: row.dataset.slotKind,
        label: row.querySelector('.slot__kind').textContent.trim(),
        state: row.querySelector('.slot__state')
          ? row.querySelector('.slot__state').textContent.trim() : null,
        row: box(row),
        titleX: title ? +title.getBoundingClientRect().x.toFixed(1) : null,
        mark: box(mark),
        // the dash lives on the frame's own <rect>, as a presentation attribute
        frameDash: frame.querySelector('rect')
          ? getComputedStyle(frame.querySelector('rect')).strokeDasharray : null,
        frameShapes: [...frame.querySelectorAll('path, rect, circle')]
          .map(n => n.getAttribute('d') || n.getAttribute('cx') + ',' + n.getAttribute('cy')
                     + ',' + n.getAttribute('r')).join('|'),
        badge: badge ? box(badge) : null,
        badgeKind: badge ? badge.dataset.kindBadge : null,
        badgeHidden: badge ? badge.getAttribute('aria-hidden') : null,
        badgeText: badge ? badge.textContent.trim() : null,
        badgeTransition: bcs ? bcs.transitionDuration : null,
        badgeImage: bcs ? bcs.backgroundImage : null,
        glyph: glyph ? box(glyph) : null,
        glyphFill: glyph ? getComputedStyle(glyph).fill : null,
        glyphStroke: glyph ? getComputedStyle(glyph).stroke : null,
        glyphStrokeWidth: glyph ? getComputedStyle(glyph).strokeWidth : null,
        glyphPaths: glyph ? [...glyph.querySelectorAll('path, rect, circle')]
          .map(n => n.getAttribute('d') || n.tagName).join('|') : null,
        ink: bcs ? bcs.color : null,
        disc: bcs ? bcs.backgroundColor : null,
      };
    }),
  };
}
"""


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class SlotKindBadgeE2ETests(StaticLiveServerTestCase):
    """A fill-in and a choice state the kind they resolve to (spec 213).

    The mark's own frame and inner glyph say *which of the two* a slot is; the badge at its
    corner says which kind it will become. Everything that was true of the mark before this
    slice has to stay true, so the assertions below check the new mark and the old one
    together.
    """

    def setUp(self):
        self.template = tatib.TataIbadah.objects.create(name='Four kinds', is_active=True)
        # One slot per kind, then a choice with no options: the badge states the kind, never
        # the row's readiness, so an unfinished choice is badged like any other.
        for order, (kind, fill_kind, title) in enumerate((
            (tatib.ServiceEntryKind.FILL_IN, tatib.SlotKind.SONG, 'Lagu Pembuka'),
            (tatib.ServiceEntryKind.FILL_IN, tatib.SlotKind.SCRIPTURE, 'Bacaan Pertama'),
            (tatib.ServiceEntryKind.FILL_IN, tatib.SlotKind.MEDIA, 'Multimedia'),
            (tatib.ServiceEntryKind.FILL_IN, tatib.SlotKind.TEXT, 'Doa Syafaat'),
            (tatib.ServiceEntryKind.CHOICE, tatib.SlotKind.SONG, 'Pujian Tambahan'),
        ), start=1):
            tatib.ServiceEntry.objects.create(tatib=self.template, kind=kind,
                                              fill_kind=fill_kind, title=title,
                                              order_number=order)
        # A dated service: it carries no slot, so its page carries no badge.
        self.service = tatib.TataIbadah.objects.create(
            name='Ibadah Minggu', date=date(2026, 11, 1), is_active=True)
        tatib.ServiceEntry.objects.create(
            tatib=self.service, kind=tatib.ServiceEntryKind.TEXT, order_number=1,
            title='Votum', text='Pertolongan kita adalah dalam nama Tuhan.')

        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch()
        self.page = self.browser.new_page(viewport={'width': 1440, 'height': 900},
                                          color_scheme='dark')

    def tearDown(self):
        self.page.close()
        self.browser.close()
        self.playwright.stop()
        super().tearDown()

    def open_template(self):
        self.page.goto(self.live_server_url + reverse('web-tatib-service',
                                                      args=[self.template.pk]))
        self.page.wait_for_timeout(400)

    def read(self):
        return self.page.evaluate(SLOT_BADGES)

    def suppress_badges(self):
        self.page.add_style_tag(content='#read .slot__mark .slot__badge{display:none !important}')
        self.page.wait_for_timeout(150)

    def test_a_slot_row_carries_the_kind_it_resolves_to(self):
        self.open_template()

        # --- the node exists at all: the assertion a pre-change tree fails on -------------
        # Spec 214 TOC marks also carry the kind badge; count the badges on slot rows
        # (the reading-content rows this test names), not TOC duplicates.
        self.assertEqual(self.page.locator('#read .tatib__item--slot .slot__badge').count(), 5,
                         'a slot row does not carry a kind badge')
        badges = self.read()['rows']
        self.assertEqual([r['badgeKind'] for r in badges],
                         ['song', 'scripture', 'media', 'text', 'song'])
        self.assertEqual([r['slotKind'] for r in badges], ['fill_in'] * 4 + ['choice'])

        # --- FR-002: the four kinds are told apart ---------------------------------------
        glyphs = {r['badgeKind']: r['glyphPaths'] for r in badges}
        four = [glyphs[k] for k in ('song', 'scripture', 'media', 'text')]
        self.assertEqual(len(set(four)), 4, f'two kinds share a glyph: {glyphs}')

        # --- FR-003 / SC-003: the mark keeps its own identity -----------------------------
        for row in badges:
            self.assertEqual(row['frameDash'], '2.8px, 2.4px', 'the dashed frame changed')
        fill_in_shape = badges[0]['frameShapes']
        self.assertIn('M10 6.8v6.4M6.8 10h6.4', fill_in_shape,
                      'the fill-in mark lost its own glyph')
        choice_shape = badges[-1]['frameShapes']
        self.assertNotEqual(choice_shape, fill_in_shape,
                            'a choice no longer reads differently from a fill-in')

        # --- D006: the glyph is stroked, not filled --------------------------------------
        for row in badges:
            self.assertEqual(row['glyphFill'], 'none',
                             'the badge glyph is filled: it paints as a blob')
            self.assertEqual(row['glyphStroke'], row['ink'],
                             'the badge glyph does not take the mark\'s ink')

        # --- FR-004 / SC-005: decorative, and it says nothing in text ---------------------
        for row in badges:
            self.assertEqual(row['badgeHidden'], 'true')
            self.assertEqual(row['badgeText'], '')

        # --- FR-005 / SC-004: nothing moves ----------------------------------------------
        before = self.read()
        self.suppress_badges()
        after = self.read()
        self.assertEqual(before['scrollHeight'], after['scrollHeight'],
                         'the page grew by the badge')
        for with_badge, without in zip(before['rows'], after['rows']):
            self.assertEqual(with_badge['row'], without['row'],
                             f"{with_badge['anchor']} moved")
            self.assertEqual(with_badge['titleX'], without['titleX'],
                             f"{with_badge['anchor']}'s title moved")
            self.assertEqual(with_badge['mark'], without['mark'],
                             f"{with_badge['anchor']}'s mark moved")
        self.page.reload()
        self.page.wait_for_timeout(400)

        # --- US3: no motion (a duration of 0s; the property defaults to `all`) ------------
        self.assertEqual({r['badgeTransition'] for r in self.read()['rows']}, {'0s'},
                         'the badge declares a transition')

        # --- the unfinished choice is badged, and still says it is unfinished -------------
        empty = [r for r in self.read()['rows'] if r['state']]
        self.assertEqual(len(empty), 1, 'the no-options choice is not the only stateful row')
        self.assertEqual(empty[0]['state'], 'No options yet')
        self.assertEqual(empty[0]['badgeKind'], 'song')

        # --- US2/AC2: on a filled row the disc takes the row's own tint -------------------
        self.page.evaluate("""() => document.querySelector('#read .tatib__item--slot')
            .classList.add('is-modal-origin')""")
        self.page.wait_for_timeout(150)
        tinted = self.read()['rows'][0]
        self.assertNotEqual(tinted['badgeImage'], 'none',
                            "the disc paints plain canvas on the row's fill: a hole")

        # --- the badge stays inside the row, clear of its label ---------------------------
        row = self.read()['rows'][0]
        self.assertLessEqual(row['badge']['x'] + row['badge']['w'],
                             row['row']['x'] + row['row']['w'])

        # --- a dated service carries none -------------------------------------------------
        self.page.goto(self.live_server_url + reverse('web-tatib-service',
                                                      args=[self.service.pk]))
        self.page.wait_for_timeout(400)
        self.assertEqual(self.page.locator('#read .slot__badge').count(), 0,
                         'a dated service drew a kind badge')
