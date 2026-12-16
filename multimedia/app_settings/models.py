from django.db import models


class ActivityObjectType(models.TextChoices):
    SONGBOOK = 'songbook', 'Songbook'
    SONG = 'song', 'Song'
    SONG_VERSE = 'song_verse', 'Song verse'
    SERVICE = 'service', 'Service'
    SERVICE_ENTRY = 'service_entry', 'Service entry'
    CHOICE_OPTION = 'choice_option', 'Choice option'


class ActivityAction(models.TextChoices):
    CREATE = 'create', 'Created'
    EDIT = 'edit', 'Edited'
    DELETE = 'delete', 'Deleted'


class ActivityLog(models.Model):
    """Persistent chronological audit entry captured across web and API writes (spec 298)."""

    created_at = models.DateTimeField(auto_now_add=True, editable=False, db_index=True)
    object_type = models.CharField(
        max_length=24, choices=ActivityObjectType.choices, db_index=True)
    action = models.CharField(
        max_length=12, choices=ActivityAction.choices, db_index=True)
    object_id = models.PositiveBigIntegerField()
    object_label = models.CharField(max_length=255)
    ip_address = models.GenericIPAddressField(null=True, blank=True, db_index=True)

    class Meta:
        ordering = ('-created_at', '-id')
        indexes = [
            models.Index(fields=['-created_at', '-id'], name='app_settings_act_recent_idx'),
        ]

    def __str__(self):
        return f'{self.get_object_type_display()} {self.get_action_display()}: {self.object_label}'


class OwnerAuthState(models.Model):
    """DB-backed rate limiting and TOTP step-replay state for /settings/ auth."""

    key = models.CharField(max_length=80, primary_key=True)
    failures = models.PositiveIntegerField(default=0)
    window_started_at = models.DateTimeField(null=True, blank=True)
    locked_until = models.DateTimeField(null=True, blank=True)
    last_accepted_step = models.BigIntegerField(null=True, blank=True)

    def __str__(self):
        return self.key
