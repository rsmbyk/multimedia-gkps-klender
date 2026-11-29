"""Seed one template with all four slot shapes for the spec 260 live preview.

Run with the derived DATABASE_URL:
  export DATABASE_URL=$(python specs/260-slot-entry-titles/preview/db_url.py)
  python specs/260-slot-entry-titles/preview/seed.py
"""
import os
import pathlib
import sys

import django

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'multimedia.settings')
django.setup()

from multimedia.tatib.models import (MediaIdentity, ServiceEntry, ServiceEntryKind,
                                     SlotKind, TataIbadah)

NAME = 'Spec 260 — slot titles'
TataIbadah.objects.filter(name=NAME).delete()
template = TataIbadah.objects.create(name=NAME)

ServiceEntry.objects.create(tatib=template, order_number=1,
                            kind=ServiceEntryKind.FILL_IN, fill_kind=SlotKind.TEXT,
                            title='Doa Pembuka')
ServiceEntry.objects.create(tatib=template, order_number=2,
                            kind=ServiceEntryKind.FILL_IN, fill_kind=SlotKind.MEDIA,
                            title='Liturgi')

text_choice = ServiceEntry.objects.create(tatib=template, order_number=3,
                                          kind=ServiceEntryKind.CHOICE,
                                          fill_kind=SlotKind.TEXT,
                                          title='Penutup')
for order, title, text in [(4, 'Ops A', 'Terima kasih, Tuhan.'),
                           (5, 'Ops B', 'Tuhan memberkati kami.')]:
    ServiceEntry.objects.create(tatib=template, order_number=order, parent=text_choice,
                                kind=ServiceEntryKind.TEXT, title=title, text=text)

media_choice = ServiceEntry.objects.create(tatib=template, order_number=6,
                                           kind=ServiceEntryKind.CHOICE,
                                           fill_kind=SlotKind.MEDIA,
                                           title='Gambar Penutup')
media, _ = MediaIdentity.objects.get_or_create(
    sha256='f' * 64,
    defaults=dict(byte_count=2048, family='image', display_filename='spec260.png'))
ServiceEntry.objects.create(tatib=template, order_number=7, parent=media_choice,
                            kind=ServiceEntryKind.MEDIA, title='Gambar Opsi',
                            media=media, media_filename='spec260.png')

print(f'template_pk={template.pk}')
print(f'url=http://127.0.0.1:8780/tatib/{template.pk}/')
