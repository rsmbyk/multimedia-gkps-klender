"""Check the generated rows' titles on whichever worktree's cwd this is run from.

  export DATABASE_URL=$(python preview/db_url.py)
  /path/to/venv/python specs/260-slot-entry-titles/preview/check_generate.py

Uses the real generate endpoint through Django's test client; no test doubles.
"""
import json
import os
import sys

import django

sys.path.insert(0, os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'multimedia.settings')
django.setup()

from django.db import transaction
from django.test import Client
from django.urls import reverse

from multimedia.tatib.models import ServiceEntry, ServiceEntryKind, TataIbadah

NAME = 'Spec 260 — slot titles'
template = TataIbadah.objects.get(name=NAME)
slots = list(template.service_entries.order_by('order_number'))
text_fill, media_fill, text_choice, media_choice = slots[0], slots[1], slots[2], slots[5]
text_option = text_choice.options.order_by('order_number').first()
media_option = media_choice.options.order_by('order_number').first()
payload = {
    'name': 'Spec260 generated ' + os.path.basename(os.getcwd()),
    'date': '2026-12-06',
    'slots': [
        {'entry': text_fill.pk,
         'data': {'kind': str(int(ServiceEntryKind.TEXT)), 'title': 'HACKED',
                  'text': 'Doa dari slot.'}},
        {'entry': media_fill.pk,
         'data': {'kind': str(int(ServiceEntryKind.MEDIA)), 'title': 'HACKED',
                  'media': str(media_option.media_id), 'media_filename': 'spec260.png'}},
        {'entry': text_choice.pk, 'option': text_option.pk},
        {'entry': media_choice.pk, 'option': media_option.pk},
    ],
}
with transaction.atomic():
    response = Client().post(reverse('web-tatib-generate', args=[template.pk]),
                             data=json.dumps(payload), content_type='application/json')
print('status', response.status_code)
if response.status_code == 201:
    service = TataIbadah.objects.get(pk=response.json()['id'])
    for row in service.service_entries.order_by('order_number'):
        print(json.dumps({'kind': row.get_kind_display(), 'title': row.title,
                          'text': (row.text or '')[:24]}, ensure_ascii=False))
else:
    print(response.content.decode()[:400])
