"""Command-building tests for the parallel E2E runner script."""

from django.test import SimpleTestCase

from scripts.run_e2e import build_command, build_env, parse_args


class RunE2ECommandTests(SimpleTestCase):
    def test_default_command_runs_e2e_tagged_parallel_keepdb(self):
        cmd = build_command([], workers=4)
        self.assertIn('test', cmd)
        self.assertIn('tests/e2e', cmd)
        self.assertIn('--tag=e2e', cmd)
        self.assertIn('--parallel=4', cmd)
        self.assertIn('--keepdb', cmd)
        self.assertIn('--noinput', cmd)

    def test_focused_label_and_extra_options_are_kept(self):
        cmd = build_command(['tests.e2e.test_reading', '-v', '2'], workers=2)
        self.assertIn('tests.e2e.test_reading', cmd)
        self.assertNotIn('tests/e2e', cmd)
        self.assertIn('-v', cmd)
        self.assertIn('2', cmd)
        self.assertIn('--parallel=2', cmd)

    def test_explicit_parallel_and_tag_are_not_duplicated(self):
        cmd = build_command(['--parallel=8', '--tag=e2e'], workers=2)
        self.assertEqual(cmd.count('--parallel=8'), 1)
        self.assertNotIn('--parallel=2', cmd)
        self.assertEqual(cmd.count('--tag=e2e'), 1)

    def test_no_keepdb_omits_keepdb(self):
        extra, workers, keepdb = parse_args(['--no-keepdb', '--workers', '3'])
        self.assertFalse(keepdb)
        self.assertEqual(workers, 3)
        cmd = build_command(extra, workers, keepdb)
        self.assertNotIn('--keepdb', cmd)

    def test_local_sqlite_mode_is_default_without_database_url(self):
        env = build_env({'PATH': 'x'})
        self.assertEqual(env['DJANGO_DEVELOPMENT_MODE'], 'True')
        env = build_env({'DATABASE_URL': 'postgres://example/db'})
        self.assertNotIn('DJANGO_DEVELOPMENT_MODE', env)
