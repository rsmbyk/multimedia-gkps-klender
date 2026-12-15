from django.db import migrations


TESTAMENT_LABEL_BACKFILL = {
    'TB': ('Perjanjian Lama', 'Perjanjian Baru'),
    'SIM': ('Padan na Basaia', 'Padan na Baru'),
}


def backfill_testament_labels(apps, schema_editor):
    Version = apps.get_model('bible', 'Version')
    alias = schema_editor.connection.alias
    for abbr, (old_label, new_label) in TESTAMENT_LABEL_BACKFILL.items():
        Version.objects.using(alias).filter(abbreviation__iexact=abbr).update(
            old_testament_label=old_label,
            new_testament_label=new_label,
        )


def clear_testament_labels(apps, schema_editor):
    Version = apps.get_model('bible', 'Version')
    alias = schema_editor.connection.alias
    for abbr in TESTAMENT_LABEL_BACKFILL:
        Version.objects.using(alias).filter(abbreviation__iexact=abbr).update(
            old_testament_label='',
            new_testament_label='',
        )


class Migration(migrations.Migration):

    dependencies = [
        ('bible', '0005_version_testament_labels_and_created_at'),
    ]

    operations = [
        migrations.RunPython(backfill_testament_labels, clear_testament_labels),
    ]
