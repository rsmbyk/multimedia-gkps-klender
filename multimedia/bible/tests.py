from uuid import uuid4

from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.test import TransactionTestCase


class BibleVersionMetadataMigrationTests(TransactionTestCase):
    migrate_from = ('bible', '0004_add_booktranslation_abbreviation')
    migrate_to = ('bible', '0006_backfill_version_testament_labels')

    def _restore_leaf_migrations(self):
        executor = MigrationExecutor(connection)
        executor.migrate(executor.loader.graph.leaf_nodes())

    def test_version_migration_backfills_tb_sim_labels_with_null_created_at_and_timestamps_new_versions(self):
        self.addCleanup(self._restore_leaf_migrations)
        executor = MigrationExecutor(connection)
        executor.migrate([self.migrate_from])
        old_apps = executor.loader.project_state([self.migrate_from]).apps
        Language = old_apps.get_model('bible', 'Language')
        Version = old_apps.get_model('bible', 'Version')

        suffix = uuid4().hex[:6]
        lang_id = Language.objects.create(name=f'id-{suffix}').pk
        lang_sim = Language.objects.create(name=f'sim-{suffix}').pk
        sim_pre = Version.objects.create(lang_id=lang_sim, name='Bibel', abbreviation='SIM')
        tb_pre = Version.objects.create(lang_id=lang_id, name='Terjemahan Baru', abbreviation='TB')
        other_pre = Version.objects.create(lang_id=lang_id, name='Other Edition', abbreviation='OTH')

        executor = MigrationExecutor(connection)
        executor.migrate([self.migrate_to])
        new_apps = executor.loader.project_state([self.migrate_to]).apps
        NewVersion = new_apps.get_model('bible', 'Version')

        sim = NewVersion.objects.get(pk=sim_pre.pk)
        tb = NewVersion.objects.get(pk=tb_pre.pk)
        other = NewVersion.objects.get(pk=other_pre.pk)
        self.assertEqual((sim.old_testament_label, sim.new_testament_label), ('Padan na Basaia', 'Padan na Baru'))
        self.assertEqual((tb.old_testament_label, tb.new_testament_label), ('Perjanjian Lama', 'Perjanjian Baru'))
        self.assertEqual((other.old_testament_label, other.new_testament_label), ('', ''))
        self.assertIsNone(sim.created_at)
        self.assertIsNone(tb.created_at)
        self.assertIsNone(other.created_at)

        from multimedia.bible import models as live_bible
        fresh = live_bible.Version.objects.create(
            lang_id=lang_id,
            name='Fresh Translation',
            abbreviation='FRSH',
            old_testament_label='Old',
            new_testament_label='New',
        )
        self.assertIsNotNone(fresh.created_at)
