"""Position memory for positioned entries in the open projector page (spec 322)."""
import hashlib
import json
import unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import date

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import override_settings, tag

from multimedia.bible import models as bible
from multimedia.songs import models as songs
from multimedia.tatib import models as tatib
from multimedia.web.reading import versions

try:
    from tests.e2e.browser import sync_playwright
    HAS_PLAYWRIGHT = True
except ImportError:  # pragma: no cover
    HAS_PLAYWRIGHT = False


def _pdf(marker=b''):
    """A three-page PDF with a landscape middle page; no external fixture."""
    objects = [
        b'<< /Type /Catalog /Pages 2 0 R >>',
        b'<< /Type /Pages /Count 3 /Kids [3 0 R 4 0 R 5 0 R] >>',
        b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 300 400] /Contents 6 0 R >>',
        b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 500 300] /Contents 6 0 R >>',
        b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 300 400] /Contents 6 0 R >>',
        b'<< /Length 0 >>\nstream\n\nendstream',
    ]
    data = bytearray(b'%PDF-1.4\n')
    if marker:
        data.extend(b'% ' + marker + b'\n')
    offsets = [0]
    for number, body in enumerate(objects, 1):
        offsets.append(len(data))
        data.extend(f'{number} 0 obj\n'.encode() + body + b'\nendobj\n')
    start = len(data)
    data.extend(f'xref\n0 {len(offsets)}\n0000000000 65535 f \n'.encode())
    for offset in offsets[1:]:
        data.extend(f'{offset:010d} 00000 n \n'.encode())
    data.extend(f'trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{start}\n%%EOF\n'.encode())
    return bytes(data)


ACTIVE = """() => {
  const active = document.querySelector('#projectorScreens .screen.is-active');
  const cue = document.getElementById('cue-progress');
  const prefix = document.getElementById('cue-prefix');
  const next = document.getElementById('cue-next');
  const canvas = active && active.querySelector('.screen__pdf-page');
  return {
    index: Number(document.body.dataset.currentScreen || -1),
    showing: document.body.dataset.showing,
    service: Number(document.body.dataset.service || 0),
    entry: active ? Number(active.dataset.entry) : -1,
    key: active ? active.dataset.entryKey : '',
    screen: active ? Number(active.dataset.screen) : -1,
    blank: active ? active.classList.contains('is-blank') : false,
    text: active ? ((active.querySelector('.screen__lines') || {}).textContent || '') : '',
    head: active ? ((active.querySelector('.screen__head') || {}).textContent || '') : '',
    verse: active ? (active.dataset.verse || '') : '',
    split: active ? (active.dataset.split || '') : '',
    baitRest: active ? (active.dataset.baitRest || '') : '',
    cue: cue ? cue.textContent : '',
    prefix: prefix ? prefix.textContent : '',
    nextHidden: next ? next.hidden : true,
    pdfPainted: Boolean(canvas && !canvas.hidden && canvas.style.width !== ''),
    detour: Boolean(document.querySelector('.projector-detour.is-active'))
  };
}"""


@tag('e2e')
@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class ProjectorEntryPositionE2ETests(StaticLiveServerTestCase):
    def setUp(self):
        super().setUp()
        self.pdf_payload = _pdf()
        self.pdf_sha = hashlib.sha256(self.pdf_payload).hexdigest()
        self.pdf2_payload = _pdf(b'dua')
        self.pdf2_sha = hashlib.sha256(self.pdf2_payload).hexdigest()
        self.slides_payload = _pdf(b'slides')
        self.slides_sha = hashlib.sha256(self.slides_payload).hexdigest()
        self.payloads = {
            self.pdf_sha: self.pdf_payload,
            self.pdf2_sha: self.pdf2_payload,
            self.slides_sha: self.slides_payload,
        }
        self.media_pdf = tatib.MediaIdentity.objects.create(
            sha256=self.pdf_sha, byte_count=len(self.pdf_payload),
            family='pdf', display_filename='order.pdf')
        self.media_pdf2 = tatib.MediaIdentity.objects.create(
            sha256=self.pdf2_sha, byte_count=len(self.pdf2_payload),
            family='pdf', display_filename='order2.pdf')
        self.media_slides = tatib.MediaIdentity.objects.create(
            sha256=self.slides_sha, byte_count=len(self.slides_payload),
            family='slides', display_filename='order.pptx')

        # Service A: multi-screen text, song (verse 1 has two splits), passage, PDF, single text.
        self.service = tatib.TataIbadah.objects.create(
            name='Position service', date=date(2026, 11, 1), is_active=True)
        self.text = tatib.ServiceEntry.objects.create(
            tatib=self.service, kind=tatib.ServiceEntryKind.TEXT, order_number=1,
            title='Doa Syafaat',
            text='doa satu\ndoa dua\n\ndoa tiga\ndoa empat\n\ndoa lima\ndoa enam')
        book = songs.Book.objects.create(name='Kidung Jemaat', short_name='KJ', is_hymn_book=True)
        self.song = songs.Song.objects.create(book=book, number=1, title='Satu')
        self.verse1 = songs.Verse.objects.create(
            song=self.song, number=1,
            lyric='lagu satu\nlagu dua\nlagu tiga\nlagu empat')
        self.verse2 = songs.Verse.objects.create(
            song=self.song, number=2, lyric='lagu lima\nlagu enam')
        self.song_entry = tatib.ServiceEntry.objects.create(
            tatib=self.service, kind=tatib.ServiceEntryKind.SONG, order_number=2,
            song=self.song, verses=[self.verse1.pk, self.verse2.pk])
        lang = bible.Language.objects.create(name='Indonesia')
        tb = bible.Version.objects.create(lang=lang, name='Terjemahan Baru', abbreviation='TB')
        sim = bible.Version.objects.create(lang=lang, name='Situasi Masa Kini', abbreviation='SIM')
        mat = bible.Book.objects.create(name='Mat', testament='new', number_of_chapters=28)
        self.translation = bible.BookTranslation.objects.create(
            version=tb, book=mat, translation='Matius')
        self.translation_sim = bible.BookTranslation.objects.create(
            version=sim, book=mat, translation='Matius')
        for verse, label in ((3, 'tiga'), (4, 'empat'), (5, 'lima'), (6, 'enam')):
            bible.Verse.objects.create(book_translation=self.translation, chapter=5,
                                       verse=verse, text=f'ayat {label}')
        for verse in (3, 4, 5):
            bible.Verse.objects.create(book_translation=self.translation_sim, chapter=5,
                                       verse=verse, text=f'ayat {verse} SIM')
        self.passage = tatib.ServiceEntry.objects.create(
            tatib=self.service, kind=tatib.ServiceEntryKind.SCRIPTURE, order_number=3,
            book_translation=self.translation, chapter=5, verse_start=3, verse_end=5)
        self.pdf_entry = tatib.ServiceEntry.objects.create(
            tatib=self.service, kind=tatib.ServiceEntryKind.MEDIA, order_number=4,
            media=self.media_pdf, media_filename='order.pdf', title='Warta Jemaat')
        self.closing = tatib.ServiceEntry.objects.create(
            tatib=self.service, kind=tatib.ServiceEntryKind.TEXT, order_number=5,
            title='Penutup', text='penutup satu layar')

        # Service B: opening text, converted deck, closing text.
        self.slides_service = tatib.TataIbadah.objects.create(
            name='Slides service', date=date(2026, 11, 2), is_active=True)
        self.slides_opening = tatib.ServiceEntry.objects.create(
            tatib=self.slides_service, kind=tatib.ServiceEntryKind.TEXT, order_number=1,
            title='Pembuka', text='pembuka satu layar')
        self.slides_entry = tatib.ServiceEntry.objects.create(
            tatib=self.slides_service, kind=tatib.ServiceEntryKind.MEDIA, order_number=2,
            media=self.media_slides, media_filename='order.pptx', title='Slide Ibadah')
        self.slides_closing = tatib.ServiceEntry.objects.create(
            tatib=self.slides_service, kind=tatib.ServiceEntryKind.TEXT, order_number=3,
            title='Penutup Slides', text='penutup slides satu layar')

        # Service C: single-screen text, single-verse passage, break and note.
        self.single_service = tatib.TataIbadah.objects.create(
            name='Single service', date=date(2026, 11, 3), is_active=True)
        self.single_text = tatib.ServiceEntry.objects.create(
            tatib=self.single_service, kind=tatib.ServiceEntryKind.TEXT, order_number=1,
            title='Tunggal', text='tunggal satu layar')
        self.single_passage = tatib.ServiceEntry.objects.create(
            tatib=self.single_service, kind=tatib.ServiceEntryKind.SCRIPTURE, order_number=2,
            book_translation=self.translation, chapter=5, verse_start=6, verse_end=6)
        self.single_break = tatib.ServiceEntry.objects.create(
            tatib=self.single_service, kind=tatib.ServiceEntryKind.SECTION_BREAK,
            order_number=3, title='Jeda')
        self.single_note = tatib.ServiceEntry.objects.create(
            tatib=self.single_service, kind=tatib.ServiceEntryKind.NOTE,
            order_number=4, text='Catatan singkat')

        self.playwright = sync_playwright().start()
        try:
            self.browser = self.playwright.chromium.launch()
        except Exception as error:  # pragma: no cover
            self.playwright.stop()
            raise unittest.SkipTest(f'playwright browser unavailable: {error}')
        self.context = self.browser.new_context(viewport={'width': 1440, 'height': 900})

    def tearDown(self):
        self.context.close()
        self.browser.close()
        self.playwright.stop()
        super().tearDown()

    # --- fixtures and helpers -------------------------------------------------

    def _key(self, entry):
        if entry.kind == tatib.ServiceEntryKind.MEDIA and entry.media_id:
            return f'{entry.media.family}_sha256'
        return f'entry-{entry.pk}'

    def _new_page(self, files_available=True, slides_available=True):
        page = self.context.new_page()
        def files(route):
            sha = route.request.url.rsplit('/', 1)[-1]
            body = self.payloads.get(sha) if files_available else None
            if sha == self.pdf2_sha and files_available:
                body = self.pdf2_payload
            route.fulfill(status=200 if body else 404,
                          headers={'Access-Control-Allow-Origin': route.request.headers.get('origin', '*'),
                                   'Content-Type': 'application/octet-stream'},
                          body=body or b'')
        def slides(route):
            sha = route.request.url.rsplit('/', 1)[-1]
            body = self.payloads.get(sha) if slides_available else None
            route.fulfill(status=200 if body else 404,
                          headers={'Access-Control-Allow-Origin': route.request.headers.get('origin', '*'),
                                   'Content-Type': 'application/octet-stream'},
                          body=body or b'')
        page.route('**/v1/files/**', files)
        page.route('**/v1/slides/**', slides)
        self._stub_goto(page)
        return page

    def _stub_goto(self, page):
        payload = {
            'label': 'KJ 1',
            'screens': [{'blank': False, 'header': 'Lagu', 'lines': [{'text': 'go to line'}],
                         'split': 1, 'split_total': 1}],
            'baits': [],
        }
        page.route('**/projector/goto/**',
                   lambda route: route.fulfill(status=200, content_type='application/json',
                                               body=json.dumps(payload)))

    def _open(self, service, files_available=True, slides_available=True):
        page = self._new_page(files_available=files_available,
                              slides_available=slides_available)
        page.goto(self.live_server_url + f'/projector?service={service.pk}')
        page.wait_for_selector('#projectorScreens section[data-screen]', state='attached')
        page.wait_for_function("() => document.body.dataset.showing === 'true'")
        return page

    def _state(self, page):
        return page.evaluate(ACTIVE)

    def _wait(self, page, timeout=10000, **expected):
        page.wait_for_function("""expected => {
          const active = document.querySelector('#projectorScreens .screen.is-active');
          if (!active) return false;
          if (expected.key && active.dataset.entryKey !== expected.key) return false;
          if (expected.entry != null && Number(active.dataset.entry) !== expected.entry) return false;
          if (expected.verse != null && (active.dataset.verse || '') !== expected.verse) return false;
          if (expected.split != null && (active.dataset.split || '') !== expected.split) return false;
          if (expected.blank != null && active.classList.contains('is-blank') !== expected.blank) return false;
          if (expected.text && !((active.querySelector('.screen__lines') || {}).textContent || '').includes(expected.text)) return false;
          if (expected.cue != null && document.getElementById('cue-progress').textContent !== expected.cue) return false;
          if (expected.prefix && !(document.getElementById('cue-prefix').textContent || '').includes(expected.prefix)) return false;
          if (expected.showing != null && document.body.dataset.showing !== expected.showing) return false;
          if (expected.service != null && Number(document.body.dataset.service || 0) !== expected.service) return false;
          if (expected.detour != null && Boolean(document.querySelector('.projector-detour.is-active')) !== expected.detour) return false;
          return true;
        }""", arg=expected, timeout=timeout)

    def _wait_pdf(self, page, progress, timeout=10000):
        page.wait_for_function("""progress => {
          const active = document.querySelector('#projectorScreens .screen.is-active');
          const c = active && active.querySelector('.screen__pdf-page');
          return Boolean(c) && !c.hidden && c.style.width !== '' &&
            document.getElementById('cue-progress').textContent === progress;
        }""", arg=progress, timeout=timeout)

    def _wait_pdf_missing(self, page, timeout=10000):
        page.wait_for_function("""() => {
          const active = document.querySelector('#projectorScreens .screen.is-active');
          const m = active && active.querySelector('.screen__pdf-missing');
          return Boolean(m) && !m.hasAttribute('hidden');
        }""", timeout=timeout)

    def _entry_list(self, page, index):
        page.keyboard.press('j')
        page.wait_for_selector('#entry-list:not([hidden])')
        page.locator(f'.entry-list__item[data-entry-index="{index}"]').click()
        page.wait_for_function(
            "() => !document.body.classList.contains('entry-list-open') && "
            "!document.body.classList.contains('entry-list-closing')")

    def _to_pdf(self, page):
        for _ in range(3):
            page.keyboard.press('Control+ArrowRight')
        self._wait_pdf(page, '1/3')

    def _channel(self, page, message):
        page.evaluate("""msg => {
          const ch = new BroadcastChannel('gkps-service-display');
          ch.postMessage(msg);
          setTimeout(() => ch.close(), 100);
        }""", message)

    def _toggle(self, page, showing):
        page.keyboard.press('Space')
        page.wait_for_function("expected => document.body.dataset.showing === expected",
                               arg=showing)

    def _stored_goto(self, page):
        page.evaluate("""() => {
          const state = JSON.parse(localStorage.getItem('gkps-display'));
          state.goto = {kind: 'song', song_id: 1, index: 0};
          state.at = Date.now();
          localStorage.setItem('gkps-display', JSON.stringify(state));
          window.dispatchEvent(new StorageEvent('storage', {key: 'gkps-display'}));
        }""")
        page.wait_for_function(
            "() => document.querySelector('.projector-detour').classList.contains('is-active')",
            timeout=8000)

    def _leave_goto(self, page):
        page.keyboard.press('Escape')
        page.wait_for_function(
            "() => !document.querySelector('.projector-detour').classList.contains('is-active')")

    def _change(self, service, callback):
        def work():
            callback()
            versions.bump_service(service)
            service.refresh_from_db()
        with ThreadPoolExecutor(max_workers=1) as pool:
            pool.submit(work).result()

    def _update(self, page, service, callback, wait_js=None, arg=None):
        self._change(service, callback)
        self._channel(page, {'type': 'update'})
        if wait_js:
            page.wait_for_function(wait_js, arg=arg, timeout=10000)

    def _pdf_bait(self, page):
        page.keyboard.press('j')

    def _at_text_screen2(self, page):
        page.keyboard.press('ArrowRight')
        self._wait(page, key=self._key(self.text), text='doa tiga', cue='2/3')

    def _at_song_split2(self, page):
        page.keyboard.press('Control+ArrowRight')
        self._wait(page, key=self._key(self.song_entry), text='lagu satu', cue='1/2')
        page.keyboard.press('ArrowRight')
        self._wait(page, key=self._key(self.song_entry), text='lagu tiga',
                   cue='2/2', split='2')

    def _at_passage_verse4(self, page):
        page.keyboard.press('j')
        page.wait_for_selector('#entry-list:not([hidden])')
        page.keyboard.press('Escape')
        page.keyboard.press('Control+ArrowRight')
        page.wait_for_function(
            "key => (document.querySelector('.screen.is-active') || {dataset:{}}).dataset.entryKey === key",
            arg=self._key(self.passage))
        page.keyboard.press('ArrowRight')
        self._wait(page, key=self._key(self.passage), text='ayat empat', prefix='4/5')

    # --- US1: display off and on ---------------------------------------------

    def test_pdf_page_survives_display_off_and_on(self):
        """SC-001, US1/AC1, AC3: page 2 and 3 come back after display off/on."""
        page = self._open(self.service)
        self._to_pdf(page)
        page.keyboard.press('ArrowRight')
        self._wait_pdf(page, '2/3')
        self._toggle(page, 'false')
        self._wait(page, showing='false', key=self._key(self.pdf_entry))
        self._toggle(page, 'true')
        self._wait_pdf(page, '2/3')
        page.keyboard.press('ArrowRight')
        self._wait_pdf(page, '3/3')
        self._toggle(page, 'false')
        self._wait(page, showing='false')
        self._toggle(page, 'true')
        self._wait_pdf(page, '3/3')
        page.keyboard.press('ArrowRight')
        self._wait(page, key=self._key(self.pdf_entry), blank=True)
        page.keyboard.press('ArrowRight')
        self._wait(page, key=self._key(self.closing), text='penutup satu layar')
        page.close()

    def test_slides_page_survives_display_off_and_on(self):
        """SC-002, US1/AC2: deck page 3 returns after display off/on."""
        page = self._open(self.slides_service)
        page.keyboard.press('Control+ArrowRight')
        self._wait_pdf(page, '1/3')
        page.keyboard.press('ArrowRight')
        self._wait_pdf(page, '2/3')
        page.keyboard.press('ArrowRight')
        self._wait_pdf(page, '3/3')
        self._toggle(page, 'false')
        self._wait(page, showing='false', key=self._key(self.slides_entry))
        self._toggle(page, 'true')
        self._wait_pdf(page, '3/3')
        page.close()

    def test_unavailable_pdf_keeps_unavailable_mark_across_display_off_on(self):
        """US1/AC4: an unavailable document keeps its missing mark."""
        page = self._open(self.service, files_available=False)
        for _ in range(3):
            page.keyboard.press('Control+ArrowRight')
        self._wait(page, key=self._key(self.pdf_entry), blank=False)
        self._wait_pdf_missing(page)
        self._toggle(page, 'false')
        self._wait(page, showing='false')
        self._toggle(page, 'true')
        self._wait_pdf_missing(page)
        self._wait(page, key=self._key(self.pdf_entry), blank=False)
        page.close()

    # --- US2: PDF and deck in-window paths ------------------------------------

    def test_pdf_page_resumes_after_in_window_entry_jumps(self):
        """SC-003, US2/AC1, AC2, AC6: entry jumps, list, cue controls, boundaries."""
        page = self._open(self.service)
        self._to_pdf(page)
        page.keyboard.press('ArrowRight')
        self._wait_pdf(page, '2/3')
        page.keyboard.press('Control+ArrowRight')
        self._wait(page, key=self._key(self.closing), text='penutup satu layar')
        page.keyboard.press('Control+ArrowLeft')
        self._wait_pdf(page, '2/3')
        page.keyboard.press('Control+ArrowRight')
        self._wait(page, key=self._key(self.closing))
        self._entry_list(page, 3)
        self._wait_pdf(page, '2/3')
        page.keyboard.press('Control+End')
        self._wait(page, key=self._key(self.closing))
        page.keyboard.press('Control+Home')
        self._wait(page, key=self._key(self.text), text='doa satu')
        self._entry_list(page, 3)
        self._wait_pdf(page, '2/3')
        page.locator('#cue-next').click()
        self._wait(page, key=self._key(self.closing))
        page.keyboard.press('Control+ArrowLeft')
        self._wait_pdf(page, '2/3')
        page.close()

    def test_slides_page_resumes_after_entry_jump(self):
        """US2/AC7, SC-003: deck page 2 returns after jumping away to closing."""
        page = self._open(self.slides_service)
        page.keyboard.press('Control+ArrowRight')
        self._wait_pdf(page, '1/3')
        page.keyboard.press('ArrowRight')
        self._wait_pdf(page, '2/3')
        page.keyboard.press('Control+ArrowRight')
        self._wait(page, key=self._key(self.slides_closing), text='penutup slides satu layar')
        page.keyboard.press('Control+ArrowLeft')
        self._wait_pdf(page, '2/3')
        page.close()

    def test_pdf_page_resumes_after_go_to_then_back(self):
        """FR-008, US2/AC3: Go To Back paints page 2 again."""
        page = self._open(self.service)
        self._to_pdf(page)
        page.keyboard.press('ArrowRight')
        self._wait_pdf(page, '2/3')
        self._stored_goto(page)
        self._leave_goto(page)
        self._wait_pdf(page, '2/3')
        page.close()

    def test_pdf_page_resumes_after_service_switch(self):
        """US2/AC4: switching service and back resumes the remembered page."""
        page = self._open(self.service)
        self._to_pdf(page)
        page.keyboard.press('ArrowRight')
        self._wait_pdf(page, '2/3')
        screen_index = self._state(page)['index']
        self._channel(page, {'type': 'show', 'service': self.slides_service.pk, 'screen': 0})
        self._wait(page, service=self.slides_service.pk, key=self._key(self.slides_opening))
        self._channel(page, {'type': 'show', 'service': self.service.pk,
                             'screen': screen_index})
        self._wait(page, service=self.service.pk, key=self._key(self.pdf_entry))
        self._wait_pdf(page, '2/3')
        page.close()

    def test_pdf_page_resumes_after_reflow_when_unchanged(self):
        """US2/AC5: a title-only update keeps page 2."""
        page = self._open(self.service)
        self._to_pdf(page)
        page.keyboard.press('ArrowRight')
        self._wait_pdf(page, '2/3')
        self._update(
            page, self.service,
            lambda: tatib.ServiceEntry.objects.filter(pk=self.pdf_entry.pk).update(
                title='Warta Jemaat Baru'),
            "() => document.getElementById('projectorEntryData').textContent.includes('Warta Jemaat Baru')")
        self._wait_pdf(page, '2/3')
        self._wait(page, prefix='Warta Jemaat Baru')
        page.close()

    def test_pdf_entry_reorder_and_title_edit_keep_remembered_page(self):
        """US6/AC3: reorder and title-only edit keep page 2."""
        page = self._open(self.service)
        self._to_pdf(page)
        page.keyboard.press('ArrowRight')
        self._wait_pdf(page, '2/3')

        def title_edit():
            tatib.ServiceEntry.objects.filter(pk=self.pdf_entry.pk).update(
                title='Warta Jemaat Baru')

        self._update(
            page, self.service, title_edit,
            "() => document.getElementById('projectorEntryData').textContent.includes('Warta Jemaat Baru')")
        self._wait_pdf(page, '2/3')

        def reorder():
            tatib.ServiceEntry.objects.filter(pk=self.passage.pk).update(order_number=4)
            tatib.ServiceEntry.objects.filter(pk=self.pdf_entry.pk).update(order_number=3)

        self._update(page, self.service, reorder)
        self._wait_pdf(page, '2/3')
        page.close()

    def test_pdf_content_edit_starts_page_one(self):
        """FR-007, SC-007, US6/AC3: changed media content starts at page 1."""
        page = self._open(self.service)
        self._to_pdf(page)
        page.keyboard.press('ArrowRight')
        self._wait_pdf(page, '2/3')

        def change_media():
            tatib.ServiceEntry.objects.filter(pk=self.pdf_entry.pk).update(
                media=self.media_pdf2, media_filename='order2.pdf')

        self._update(
            page, self.service, change_media,
            "() => document.getElementById('projectorEntryData').textContent.includes('" + self.pdf2_sha + "')")
        self._wait_pdf(page, '1/3')
        page.close()

    def test_pdf_trailing_rest_keeps_page_and_completion_past_rest_resets_to_page_one(self):
        """FR-011, SC-009, US2/AC8: rest keeps page 3; rest->next completes; return page 1."""
        page = self._open(self.service)
        self._to_pdf(page)
        page.keyboard.press('ArrowRight')
        self._wait_pdf(page, '2/3')
        page.keyboard.press('ArrowRight')
        self._wait_pdf(page, '3/3')
        page.keyboard.press('ArrowRight')
        self._wait(page, key=self._key(self.pdf_entry), blank=True)
        page.keyboard.press('ArrowLeft')
        self._wait_pdf(page, '3/3')
        page.keyboard.press('ArrowRight')
        self._wait(page, key=self._key(self.pdf_entry), blank=True)
        self._entry_list(page, 4)
        self._wait(page, key=self._key(self.closing))
        self._entry_list(page, 3)
        self._wait_pdf(page, '3/3')
        page.keyboard.press('ArrowRight')
        self._wait(page, key=self._key(self.pdf_entry), blank=True)
        page.keyboard.press('ArrowRight')
        self._wait(page, key=self._key(self.closing), text='penutup satu layar')
        self._entry_list(page, 3)
        self._wait_pdf(page, '1/3')
        page.close()

    # --- US3: multi-screen text ----------------------------------------------

    def test_multiscreen_text_resumes_after_in_window_entry_jumps(self):
        """SC-004, US3/AC1, AC2: text screen 2 returns after jumps, list and cue."""
        page = self._open(self.service)
        self._at_text_screen2(page)
        page.keyboard.press('Control+ArrowRight')
        self._wait(page, key=self._key(self.song_entry))
        page.keyboard.press('Control+ArrowLeft')
        self._wait(page, key=self._key(self.text), text='doa tiga', cue='2/3')
        page.keyboard.press('Control+ArrowRight')
        self._wait(page, key=self._key(self.song_entry))
        self._entry_list(page, 0)
        self._wait(page, key=self._key(self.text), text='doa tiga', cue='2/3')
        page.locator('#cue-next').click()
        self._wait(page, key=self._key(self.song_entry))
        page.keyboard.press('Control+ArrowLeft')
        self._wait(page, key=self._key(self.text), text='doa tiga', cue='2/3')
        page.keyboard.press('Control+End')
        self._wait(page, key=self._key(self.closing))
        page.keyboard.press('Control+Home')
        self._wait(page, key=self._key(self.text), text='doa tiga', cue='2/3')
        page.close()

    def test_text_screen_resumes_after_go_to_then_back(self):
        """US3/AC3, FR-008: Go To Back keeps text screen 2."""
        page = self._open(self.service)
        self._at_text_screen2(page)
        self._stored_goto(page)
        self._leave_goto(page)
        self._wait(page, key=self._key(self.text), text='doa tiga', cue='2/3')
        page.close()

    def test_text_screen_resumes_after_service_switch(self):
        """US3/AC4: service switch keeps text screen 2."""
        page = self._open(self.service)
        self._at_text_screen2(page)
        index = self._state(page)['index']
        self._channel(page, {'type': 'show', 'service': self.slides_service.pk, 'screen': 0})
        self._wait(page, service=self.slides_service.pk, key=self._key(self.slides_opening))
        self._channel(page, {'type': 'show', 'service': self.service.pk, 'screen': index})
        self._wait(page, service=self.service.pk, key=self._key(self.text),
                   text='doa tiga', cue='2/3')
        page.close()

    def test_text_screen_resumes_after_reflow_when_unchanged(self):
        """US3/AC4, FR-007: title-only edit keeps screen 2; content change restarts."""
        page = self._open(self.service)
        self._at_text_screen2(page)

        def title_edit():
            tatib.ServiceEntry.objects.filter(pk=self.text.pk).update(title='Doa Baru')

        self._update(
            page, self.service, title_edit,
            "() => document.getElementById('projectorEntryData').textContent.includes('Doa Baru')")
        self._wait(page, key=self._key(self.text), text='doa tiga', cue='2/3')

        def content_edit():
            tatib.ServiceEntry.objects.filter(pk=self.text.pk).update(
                text='doa satu baru\ndoa dua\n\ndoa tiga\ndoa empat\n\ndoa lima\ndoa enam')

        self._update(
            page, self.service, content_edit,
            "() => (document.querySelector('#projectorScreens .screen.is-active .screen__lines') || {textContent:''}).textContent.includes('doa satu baru')")
        self._wait(page, key=self._key(self.text), text='doa satu baru', cue='1/3')
        page.close()

    def test_text_trailing_rest_keeps_screen_and_completion_past_rest_resets_to_first(self):
        """US3/AC5, AC7, FR-011, SC-009: rest keeps screen 3; rest->next completes."""
        page = self._open(self.service)
        page.keyboard.press('ArrowRight')
        page.keyboard.press('ArrowRight')
        self._wait(page, key=self._key(self.text), text='doa lima', cue='3/3')
        page.keyboard.press('ArrowRight')
        self._wait(page, key=self._key(self.text), blank=True)
        page.keyboard.press('ArrowLeft')
        self._wait(page, key=self._key(self.text), text='doa lima', cue='3/3')
        page.keyboard.press('ArrowRight')
        self._wait(page, key=self._key(self.text), blank=True)
        self._entry_list(page, 1)
        self._wait(page, key=self._key(self.song_entry))
        self._entry_list(page, 0)
        self._wait(page, key=self._key(self.text), text='doa lima', cue='3/3')
        page.keyboard.press('ArrowRight')
        self._wait(page, key=self._key(self.text), blank=True)
        page.keyboard.press('ArrowRight')
        self._wait(page, key=self._key(self.song_entry), text='lagu satu', cue='1/2')
        self._entry_list(page, 0)
        self._wait(page, key=self._key(self.text), text='doa satu', cue='1/3')
        page.close()

    def test_text_first_visit_starts_first_screen(self):
        """US3/FR-006: first visit to a multi-screen text entry starts screen 1."""
        page = self._open(self.service)
        page.keyboard.press('Control+ArrowRight')
        self._wait(page, key=self._key(self.song_entry))
        page.keyboard.press('Control+ArrowLeft')
        self._wait(page, key=self._key(self.text), text='doa satu', cue='1/3')
        page.close()

    # --- US4: song and passage ------------------------------------------------

    def test_song_resumes_after_in_window_entry_jumps(self):
        """SC-005, US4/AC1: song verse 1 split 2/2 returns with bait mark."""
        page = self._open(self.service)
        self._at_song_split2(page)
        page.keyboard.press('Control+ArrowRight')
        self._wait(page, key=self._key(self.passage))
        page.keyboard.press('Control+ArrowLeft')
        self._wait(page, key=self._key(self.song_entry), text='lagu tiga',
                   cue='2/2', split='2', verse=str(self.verse1.pk))
        pressed = page.locator('#cue-baits .cue-bait[data-bait-index="0"]').get_attribute('aria-pressed')
        self.assertEqual(pressed, 'true')
        page.close()

    def test_passage_resumes_after_in_window_entry_jumps(self):
        """SC-005, US4/AC4: passage verse 4 returns after entry jumps and list."""
        page = self._open(self.service)
        self._entry_list(page, 2)
        self._wait(page, key=self._key(self.passage), text='ayat tiga')
        page.keyboard.press('ArrowRight')
        self._wait(page, key=self._key(self.passage), text='ayat empat', prefix='4/5')
        page.keyboard.press('Control+ArrowRight')
        self._wait(page, key=self._key(self.pdf_entry))
        page.keyboard.press('Control+ArrowLeft')
        self._wait(page, key=self._key(self.passage), text='ayat empat', prefix='4/5')
        page.keyboard.press('Control+ArrowRight')
        self._wait(page, key=self._key(self.pdf_entry))
        self._entry_list(page, 2)
        self._wait(page, key=self._key(self.passage), text='ayat empat', prefix='4/5')
        page.close()

    def test_song_bait_selection_updates_remembered_screen(self):
        """US4/AC3: a bait button sets the remembered song screen."""
        page = self._open(self.service)
        self._at_song_split2(page)
        page.locator('#cue-baits .cue-bait[data-bait-index="1"]').click()
        self._wait(page, key=self._key(self.song_entry), text='lagu lima',
                   cue='1/1', verse=str(self.verse2.pk))
        page.keyboard.press('Control+ArrowRight')
        self._wait(page, key=self._key(self.passage))
        page.keyboard.press('Control+ArrowLeft')
        self._wait(page, key=self._key(self.song_entry), text='lagu lima',
                   cue='1/1', verse=str(self.verse2.pk))
        pressed = page.locator('#cue-baits .cue-bait[data-bait-index="1"]').get_attribute('aria-pressed')
        self.assertEqual(pressed, 'true')
        page.close()

    def test_song_and_passage_resume_after_go_to_then_back(self):
        """FR-008, US4: Go To Back restores song split and passage verse."""
        page = self._open(self.service)
        self._at_song_split2(page)
        self._stored_goto(page)
        self._leave_goto(page)
        self._wait(page, key=self._key(self.song_entry), text='lagu tiga',
                   cue='2/2', split='2')
        self._entry_list(page, 2)
        self._wait(page, key=self._key(self.passage), text='ayat tiga')
        page.keyboard.press('ArrowRight')
        self._wait(page, key=self._key(self.passage), text='ayat empat', prefix='4/5')
        self._stored_goto(page)
        self._leave_goto(page)
        self._wait(page, key=self._key(self.passage), text='ayat empat', prefix='4/5')
        page.close()

    def test_song_and_passage_resume_after_service_switch(self):
        """US4/AC2: service switch keeps song verse 2 and passage verse 4."""
        page = self._open(self.service)
        self._at_song_split2(page)
        page.keyboard.press('ArrowRight')
        self._wait(page, key=self._key(self.song_entry), blank=True, baitRest='true')
        page.keyboard.press('ArrowRight')
        self._wait(page, key=self._key(self.song_entry), text='lagu lima', verse=str(self.verse2.pk))
        song_index = self._state(page)['index']
        self._channel(page, {'type': 'show', 'service': self.slides_service.pk, 'screen': 0})
        self._wait(page, service=self.slides_service.pk, key=self._key(self.slides_opening))
        self._channel(page, {'type': 'show', 'service': self.service.pk, 'screen': song_index})
        self._wait(page, service=self.service.pk, key=self._key(self.song_entry),
                   text='lagu lima', verse=str(self.verse2.pk))
        self._entry_list(page, 2)
        self._wait(page, key=self._key(self.passage), text='ayat tiga')
        page.keyboard.press('ArrowRight')
        self._wait(page, key=self._key(self.passage), text='ayat empat', prefix='4/5')
        passage_index = self._state(page)['index']
        self._channel(page, {'type': 'show', 'service': self.slides_service.pk, 'screen': 0})
        self._wait(page, service=self.slides_service.pk)
        self._channel(page, {'type': 'show', 'service': self.service.pk,
                             'screen': passage_index})
        self._wait(page, service=self.service.pk, key=self._key(self.passage),
                   text='ayat empat', prefix='4/5')
        page.close()

    def test_song_and_passage_resume_after_reflow_when_unchanged(self):
        """US4/AC2: an Update bump with unchanged content keeps both positions."""
        page = self._open(self.service)
        self._at_song_split2(page)
        self._update(page, self.service, lambda: None)
        self._wait(page, key=self._key(self.song_entry), text='lagu tiga',
                   cue='2/2', split='2')
        self._entry_list(page, 2)
        self._wait(page, key=self._key(self.passage), text='ayat tiga')
        page.keyboard.press('ArrowRight')
        self._wait(page, key=self._key(self.passage), text='ayat empat', prefix='4/5')
        self._update(page, self.service, lambda: None)
        self._wait(page, key=self._key(self.passage), text='ayat empat', prefix='4/5')
        page.close()

    def test_song_inter_verse_rest_keeps_last_screen_and_leaving_from_rest_resumes(self):
        """FR-005, US4/AC5: inter-verse rest keeps the last non-blank song screen."""
        page = self._open(self.service)
        self._at_song_split2(page)
        page.keyboard.press('ArrowRight')
        self._wait(page, key=self._key(self.song_entry), blank=True, baitRest='true')
        self._entry_list(page, 2)
        self._wait(page, key=self._key(self.passage))
        self._entry_list(page, 1)
        self._wait(page, key=self._key(self.song_entry), text='lagu tiga',
                   cue='2/2', split='2')
        page.close()

    def test_song_and_passage_trailing_rest_and_completion_past_rest(self):
        """FR-011, SC-009, US4/AC8: trailing rest keeps; rest->next completes."""
        page = self._open(self.service)
        self._entry_list(page, 1)
        self._wait(page, key=self._key(self.song_entry), text='lagu satu', cue='1/2')
        for _ in range(3):
            page.keyboard.press('ArrowRight')
        self._wait(page, key=self._key(self.song_entry), text='lagu lima',
                   cue='1/1', verse=str(self.verse2.pk))
        page.keyboard.press('ArrowRight')
        self._wait(page, key=self._key(self.song_entry), blank=True)
        page.keyboard.press('ArrowLeft')
        self._wait(page, key=self._key(self.song_entry), text='lagu lima',
                   cue='1/1', verse=str(self.verse2.pk))
        page.keyboard.press('ArrowRight')
        self._wait(page, key=self._key(self.song_entry), blank=True)
        page.keyboard.press('ArrowRight')
        self._wait(page, key=self._key(self.passage), text='ayat tiga')
        self._entry_list(page, 1)
        self._wait(page, key=self._key(self.song_entry), text='lagu satu', cue='1/2')
        self._entry_list(page, 2)
        self._wait(page, key=self._key(self.passage), text='ayat tiga')
        page.keyboard.press('ArrowRight')
        self._wait(page, key=self._key(self.passage), text='ayat empat', prefix='4/5')
        page.keyboard.press('ArrowRight')
        self._wait(page, key=self._key(self.passage), text='ayat lima', prefix='5/5')
        page.keyboard.press('ArrowRight')
        self._wait(page, key=self._key(self.passage), blank=True)
        page.keyboard.press('ArrowLeft')
        self._wait(page, key=self._key(self.passage), text='ayat lima', prefix='5/5')
        page.keyboard.press('ArrowRight')
        self._wait(page, key=self._key(self.passage), blank=True)
        page.keyboard.press('ArrowRight')
        self._wait(page, key=self._key(self.pdf_entry))
        self._entry_list(page, 2)
        self._wait(page, key=self._key(self.passage), text='ayat tiga', prefix='3/5')
        page.close()

    def test_passage_translation_flip_is_not_remembered(self):
        """US4/AC6: verse resumes; the translation flip returns to the entry default."""
        page = self._open(self.service)
        self._entry_list(page, 2)
        self._wait(page, key=self._key(self.passage), text='ayat tiga')
        page.keyboard.press('ArrowRight')
        self._wait(page, key=self._key(self.passage), text='ayat empat', prefix='4/5')
        page.keyboard.press('t')
        self._wait(page, key=self._key(self.passage), text='ayat 4 SIM')
        page.keyboard.press('Control+ArrowRight')
        self._wait(page, key=self._key(self.pdf_entry))
        page.keyboard.press('Control+ArrowLeft')
        self._wait(page, key=self._key(self.passage), text='ayat empat', prefix='4/5')
        state = self._state(page)
        self.assertNotIn('SIM', state['text'])
        self.assertIn('TB', state['prefix'])
        page.close()

    def test_song_and_passage_first_visit_starts_first(self):
        """US4/AC7, FR-006: first visits start the first song screen and first verse."""
        page = self._open(self.service)
        page.keyboard.press('Control+ArrowRight')
        self._wait(page, key=self._key(self.song_entry), text='lagu satu', cue='1/2')
        page.keyboard.press('Control+ArrowRight')
        self._wait(page, key=self._key(self.passage), text='ayat tiga', prefix='3/5')
        page.close()

    def test_passage_verse_outside_new_range_starts_passage_first(self):
        """FR-007, US6/AC4: a removed remembered verse restarts the passage."""
        page = self._open(self.service)
        self._entry_list(page, 2)
        self._wait(page, key=self._key(self.passage), text='ayat tiga')
        page.keyboard.press('ArrowRight')
        self._wait(page, key=self._key(self.passage), text='ayat empat', prefix='4/5')

        def shrink():
            tatib.ServiceEntry.objects.filter(pk=self.passage.pk).update(
                verse_start=3, verse_end=3)

        self._update(page, self.service, shrink)
        self._wait(page, key=self._key(self.passage), text='ayat tiga', prefix='3/3')
        page.close()

    def test_song_lyric_edit_drops_remembered_screen(self):
        """FR-007, US6/AC3: changed song lyric restarts the verse at its first screen."""
        page = self._open(self.service)
        self._at_song_split2(page)

        def edit_lyric():
            songs.Verse.objects.filter(pk=self.verse1.pk).update(
                lyric='lagu baru satu\nlagu baru dua\nlagu baru tiga\nlagu baru empat')

        self._update(
            page, self.service, edit_lyric,
            "() => document.getElementById('projectorEntryData').textContent.includes('lagu baru')")
        self._wait(page, key=self._key(self.song_entry), text='lagu baru satu', cue='1/2')
        page.close()

    # --- US5: window close, reload and stored rest ----------------------------

    def test_window_close_resets_each_entry_to_first(self):
        """FR-012, SC-010, US5/AC1-AC3: closing and reopening starts entries at first."""
        page = self._open(self.service)
        self._at_text_screen2(page)
        self._entry_list(page, 1)
        self._wait(page, key=self._key(self.song_entry), text='lagu satu', cue='1/2')
        page.keyboard.press('ArrowRight')
        self._wait(page, key=self._key(self.song_entry), text='lagu tiga', cue='2/2', split='2')
        self._entry_list(page, 2)
        self._wait(page, key=self._key(self.passage), text='ayat tiga')
        page.keyboard.press('ArrowRight')
        self._wait(page, key=self._key(self.passage), text='ayat empat', prefix='4/5')
        self._entry_list(page, 3)
        self._wait_pdf(page, '1/3')
        page.keyboard.press('ArrowRight')
        self._wait_pdf(page, '2/3')
        page.close()
        reopened = self._new_page()
        reopened.goto(self.live_server_url + '/projector')
        reopened.wait_for_selector('#projectorScreens section[data-screen]', state='attached')
        reopened.wait_for_function("() => document.body.dataset.showing === 'true'")
        self._wait_pdf(reopened, '1/3')
        self._entry_list(reopened, 0)
        self._wait(reopened, key=self._key(self.text), text='doa satu', cue='1/3')
        self._entry_list(reopened, 1)
        self._wait(reopened, key=self._key(self.song_entry), text='lagu satu', cue='1/2')
        self._entry_list(reopened, 2)
        self._wait(reopened, key=self._key(self.passage), text='ayat tiga', prefix='3/5')
        reopened.close()

    def test_reload_resets_each_entry_to_first(self):
        """FR-012, SC-010, US5/AC4: reload opens at the first position, not the stored one."""
        page = self._open(self.service)
        page.evaluate("() => history.replaceState({}, '', '/projector')")
        self._at_text_screen2(page)
        page.keyboard.press('ArrowRight')
        self._wait(page, key=self._key(self.text), text='doa lima', cue='3/3')
        page.reload()
        page.wait_for_selector('#projectorScreens section[data-screen]', state='attached')
        page.wait_for_function("() => document.body.dataset.showing === 'true'")
        self._wait(page, key=self._key(self.text), text='doa satu', cue='1/3')
        page.close()

    def test_window_closed_display_off_reopens_entry_at_first_when_display_on(self):
        """FR-012, US5/AC5: closed while off; reopen, display on -> first position."""
        page = self._open(self.service)
        self._at_text_screen2(page)
        self._toggle(page, 'false')
        page.close()
        reopened = self._new_page()
        reopened.goto(self.live_server_url + '/projector')
        reopened.wait_for_selector('#projectorScreens section[data-screen]', state='attached')
        self._wait(reopened, key=self._key(self.text), showing='false')
        self._toggle(reopened, 'true')
        self._wait(reopened, key=self._key(self.text), text='doa satu', cue='1/3')
        reopened.close()

    def test_stored_rest_screen_reopens_as_rest_then_entry_first(self):
        """FR-012, US5/AC6: a stored rest stays a rest; entering the entry starts first."""
        page = self._open(self.service)
        page.keyboard.press('ArrowRight')
        page.keyboard.press('ArrowRight')
        self._wait(page, key=self._key(self.text), text='doa lima', cue='3/3')
        page.keyboard.press('ArrowRight')
        self._wait(page, key=self._key(self.text), blank=True)
        page.close()
        reopened = self._new_page()
        reopened.goto(self.live_server_url + '/projector')
        reopened.wait_for_selector('#projectorScreens section[data-screen]', state='attached')
        reopened.wait_for_function("() => document.body.dataset.showing === 'true'")
        self._wait(reopened, key=self._key(self.text), blank=True)
        self._entry_list(reopened, 0)
        self._wait(reopened, key=self._key(self.text), text='doa satu', cue='1/3')
        reopened.close()

    # --- US6: guards, fallback, other kinds ----------------------------------

    def test_first_visit_keeps_existing_entry_rules(self):
        """FR-006, SC-006, US6/AC1: first visit PDF from before page 1; backward from after final page."""
        page = self._open(self.service)
        self._to_pdf(page)
        self._wait_pdf(page, '1/3')
        page.close()
        second = self._open(self.service)
        self._entry_list(second, 4)
        self._wait(second, key=self._key(self.closing), text='penutup satu layar')
        second.keyboard.press('ArrowLeft')
        self._wait(second, key=self._key(self.pdf_entry), blank=True)
        second.keyboard.press('ArrowLeft')
        self._wait_pdf(second, '3/3')
        second.close()

    def test_single_verse_passage_and_single_screen_text_have_no_inner_position(self):
        """FR-009, US3/AC6, US6/AC5: single-screen text and single-verse passage stay unchanged."""
        page = self._open(self.single_service)
        self._wait(page, key=self._key(self.single_text), text='tunggal satu layar')
        page.keyboard.press('ArrowRight')
        self._wait(page, key=self._key(self.single_text), blank=True)
        page.keyboard.press('ArrowRight')
        self._wait(page, key=self._key(self.single_passage), verse='6')
        state = self._state(page)
        self.assertIn('6/6', state['prefix'])
        page.keyboard.press('ArrowRight')
        self._wait(page, key=self._key(self.single_passage), blank=True)
        page.keyboard.press('ArrowRight')
        self._wait(page, key=self._key(self.single_break))
        self._entry_list(page, 1)
        self._wait(page, key=self._key(self.single_passage), verse='6')
        self._entry_list(page, 0)
        self._wait(page, key=self._key(self.single_text), text='tunggal satu layar')
        page.close()

    def test_other_entry_kinds_navigation_is_unchanged(self):
        """FR-009, SC-008, US6/AC5: section break and note navigation stays as today."""
        page = self._open(self.single_service)
        self._wait(page, key=self._key(self.single_text), text='tunggal satu layar')
        page.keyboard.press('ArrowRight')
        self._wait(page, key=self._key(self.single_text), blank=True)
        page.keyboard.press('ArrowRight')
        self._wait(page, key=self._key(self.single_passage), verse='6')
        page.keyboard.press('ArrowRight')
        self._wait(page, key=self._key(self.single_passage), blank=True)
        page.keyboard.press('ArrowRight')
        self._wait(page, key=self._key(self.single_break))
        page.keyboard.press('ArrowRight')
        self._wait(page, key=self._key(self.single_note))
        page.keyboard.press('Control+ArrowLeft')
        self._wait(page, key=self._key(self.single_break))
        page.keyboard.press('Control+ArrowLeft')
        self._wait(page, key=self._key(self.single_passage), verse='6')
        page.close()

    def test_memory_is_page_only_no_storage_written(self):
        """FR-004: positions restore in-window while only the display state is stored."""
        page = self._open(self.service)
        self._at_text_screen2(page)
        page.keyboard.press('Control+ArrowRight')
        self._wait(page, key=self._key(self.song_entry))
        page.keyboard.press('Control+ArrowLeft')
        self._wait(page, key=self._key(self.text), text='doa tiga', cue='2/3')
        stored = page.evaluate("""() => ({
          keys: Object.keys(localStorage),
          state: JSON.parse(localStorage.getItem('gkps-display') || 'null'),
          sessionKeys: Object.keys(sessionStorage)
        })""")
        self.assertEqual(stored['keys'], ['gkps-display'])
        self.assertEqual(sorted(stored['state'].keys()),
                         ['at', 'goto', 'on', 'screen', 'service', 'session', 'translation'])
        self.assertEqual(stored['sessionKeys'], [])
        self.assertEqual(stored['state']['screen'], self._state(page)['index'])
        page.close()
