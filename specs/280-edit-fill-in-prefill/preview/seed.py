"""Seed the live preview's template: one fill-in of every kind (spec 280).

Run from the repo root with the preview's own throwaway database:
    DJANGO_DEVELOPMENT_MODE=True python specs/280-edit-fill-in-prefill/preview/seed.py
Prints the template page path. Idempotent: the seeded template is rebuilt.
"""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'multimedia.settings')
os.environ.setdefault('DJANGO_DEVELOPMENT_MODE', 'True')

import django  # noqa: E402

django.setup()

from multimedia.bible import models as bible  # noqa: E402
from multimedia.songs import models as songs  # noqa: E402
from multimedia.tatib import models as tatib  # noqa: E402

tatib.TataIbadah.objects.filter(name='Preview skeleton').delete()
template = tatib.TataIbadah.objects.create(name='Preview skeleton', is_active=True)
tatib.ServiceEntry.objects.create(
    tatib=template, kind=tatib.ServiceEntryKind.TEXT, order_number=1,
    title='Votum', text='Pertolongan kita adalah dalam nama Tuhan.')
for order, slot_kind, title in (
        (2, tatib.SlotKind.TEXT, 'Doa Syafaat'),
        (3, tatib.SlotKind.SONG, 'Lagu Pembuka'),
        (4, tatib.SlotKind.SCRIPTURE, 'Bacaan Pertama'),
        (5, tatib.SlotKind.MEDIA, 'Tayangan')):
    tatib.ServiceEntry.objects.create(
        tatib=template, kind=tatib.ServiceEntryKind.FILL_IN, fill_kind=slot_kind,
        title=title, order_number=order)

book, _ = songs.Book.objects.get_or_create(
    name='Nyanyikanlah Kidung Baru', short_name='NKB', defaults={'is_hymn_book': True})
song, _ = songs.Song.objects.get_or_create(
    book=book, number=152, defaults={'title': 'Ada Kuasa', 'key': 'c'})
for number in (1, 2, 3):
    songs.Verse.objects.get_or_create(song=song, number=number,
                                      defaults={'lyric': f'bait {number}'})

lang, _ = bible.Language.objects.get_or_create(name='Indonesia')
version, _ = bible.Version.objects.get_or_create(
    lang=lang, abbreviation='TB',
    defaults={'name': 'Terjemahan Baru'})
scripture_book, _ = bible.Book.objects.get_or_create(
    name='Mat', defaults={'testament': 'new', 'number_of_chapters': 28})
matius, _ = bible.BookTranslation.objects.get_or_create(
    version=version, book=scripture_book, defaults={'translation': 'Matius'})
for number in (13, 14, 15):
    bible.Verse.objects.get_or_create(
        book_translation=matius, chapter=5, verse=number,
        defaults={'text': f'Kamu adalah garam dunia {number}.'})

tatib.MediaIdentity.objects.get_or_create(
    sha256='f' * 64,
    defaults={'byte_count': 2048, 'family': 'image', 'display_filename': 'banner.png'})

print(f'/tatib/{template.pk}/')
