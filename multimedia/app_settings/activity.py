"""Activity log capture helpers, IP extraction, and target snapshot formatters (spec 298)."""

import ipaddress

from django.db import transaction

from multimedia.app_settings.models import ActivityAction, ActivityLog

_EXCLUDED_SNAPSHOT_FIELDS = frozenset({
    'id',
    'version',
    'modified',
    'created_at',
    'is_deleted',
    'deleted_at',
    'deleted_by',
})


def tracked_field_snapshot(instance):
    """Capture mutable model fields for no-op update detection inside API ViewSets."""
    snap = {}
    for field in instance._meta.concrete_fields:
        if field.name in _EXCLUDED_SNAPSHOT_FIELDS:
            continue
        value = getattr(instance, field.attname)
        if isinstance(value, list):
            value = list(value)
        snap[field.name] = value
    return snap


class ActivityLoggedViewSetMixin:
    """Record atomic CREATE/EDIT/DELETE ActivityLog entries on DRF ModelViewSets."""

    activity_object_type = None
    activity_label_fn = None

    def get_activity_object_type(self, instance):
        return self.activity_object_type

    def get_activity_label(self, instance):
        return self.activity_label_fn(instance)

    def perform_create(self, serializer):
        with transaction.atomic():
            instance = serializer.save()
            log_activity(
                self.request,
                object_type=self.get_activity_object_type(instance),
                action=ActivityAction.CREATE,
                object_id=instance.pk,
                object_label=self.get_activity_label(instance),
            )

    def perform_update(self, serializer):
        with transaction.atomic():
            before = tracked_field_snapshot(serializer.instance)
            instance = serializer.save()
            if tracked_field_snapshot(instance) != before:
                log_activity(
                    self.request,
                    object_type=self.get_activity_object_type(instance),
                    action=ActivityAction.EDIT,
                    object_id=instance.pk,
                    object_label=self.get_activity_label(instance),
                )

    def perform_destroy(self, instance):
        with transaction.atomic():
            obj_type = self.get_activity_object_type(instance)
            obj_id = instance.pk
            obj_label = self.get_activity_label(instance)
            instance.delete()
            log_activity(
                self.request,
                object_type=obj_type,
                action=ActivityAction.DELETE,
                object_id=obj_id,
                object_label=obj_label,
            )


def parse_ip(raw_value):
    """Normalize a single IPv4/IPv6 token, or return None if invalid."""
    if not raw_value or not isinstance(raw_value, str):
        return None
    token = raw_value.strip()
    if not token:
        return None
    try:
        return str(ipaddress.ip_address(token))
    except ValueError:
        return None


def extract_client_ip(request):
    """Return leftmost valid IP from X-Forwarded-For, falling back to REMOTE_ADDR."""
    if request is None:
        return None
    xff = request.META.get('HTTP_X_FORWARDED_FOR', '')
    if xff:
        for candidate in xff.split(','):
            parsed = parse_ip(candidate)
            if parsed is not None:
                return parsed
    return parse_ip(request.META.get('REMOTE_ADDR', ''))


def truncate_label(text, max_len=255):
    cleaned = ' '.join(str(text or '').split())
    if not cleaned:
        return '—'
    if len(cleaned) <= max_len:
        return cleaned
    return cleaned[:max_len - 1] + '…'


def label_songbook(book):
    return truncate_label(book.name)


def label_song(song):
    title = song.title or f'Song #{song.pk}'
    return truncate_label(f'{song.book.name} — {title}')


def label_song_verse(verse):
    title = verse.song.title or f'Song #{verse.song_id}'
    return truncate_label(f'{verse.song.book.name} — {title} · Verse {verse.number}')


def label_service(service):
    if service.date:
        return truncate_label(f'{service.name} ({service.date:%Y-%m-%d})')
    return truncate_label(f'{service.name} (Template)')


def label_service_entry(entry):
    kind_label = entry.get_kind_display()
    detail = (entry.citation() or '').strip()
    if not detail and (entry.text or '').strip():
        detail = ' '.join(entry.text.strip().split())[:48]
    if detail:
        return truncate_label(f'{entry.tatib.name} — {kind_label} ({detail})')
    return truncate_label(f'{entry.tatib.name} — {kind_label}')


def label_legacy_item(item):
    detail = (item.title or '').strip()
    if not detail and (item.text or '').strip():
        detail = ' '.join(item.text.strip().split())[:48]
    if not detail:
        detail = f'Item #{item.order_number}'
    return truncate_label(f'{item.tatib.name} — {detail}')


def label_choice_option(entry):
    parent = entry.parent
    slot_label = (parent.title or parent.get_kind_display()) if parent is not None else 'Choice'
    detail = (entry.citation() or '').strip()
    if not detail and (entry.text or '').strip():
        detail = ' '.join(entry.text.strip().split())[:48]
    if not detail:
        detail = entry.get_kind_display()
    return truncate_label(f'{entry.tatib.name} · {slot_label} · {detail}')


def log_activity(request, *, object_type, action, object_id, object_label):
    """Persist an ActivityLog row within the active transaction."""
    return ActivityLog.objects.create(
        object_type=object_type,
        action=action,
        object_id=int(object_id),
        object_label=truncate_label(object_label),
        ip_address=extract_client_ip(request),
    )
