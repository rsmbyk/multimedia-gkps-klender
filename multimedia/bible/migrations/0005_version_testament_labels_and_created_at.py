from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('bible', '0004_add_booktranslation_abbreviation'),
    ]

    operations = [
        migrations.AddField(
            model_name='version',
            name='old_testament_label',
            field=models.CharField(blank=True, default='', max_length=64),
        ),
        migrations.AddField(
            model_name='version',
            name='new_testament_label',
            field=models.CharField(blank=True, default='', max_length=64),
        ),
        migrations.AddField(
            model_name='version',
            name='created_at',
            field=models.DateTimeField(blank=True, null=True),
        ),
        migrations.AlterField(
            model_name='version',
            name='created_at',
            field=models.DateTimeField(auto_now_add=True, blank=True, null=True),
        ),
    ]
