"""Run the Playwright E2E suite in parallel against a reusable local test DB.

Usage:
    python scripts/run_e2e.py
    python scripts/run_e2e.py tests.e2e.test_reading -v 2
    python scripts/run_e2e.py --workers 2

Defaults: all `tests/e2e` tests, `--tag=e2e`, `--parallel=<workers>` (at most
4), `--keepdb`, `--noinput`, and SQLite through `DJANGO_DEVELOPMENT_MODE` when
`DATABASE_URL` is not set.  Extra arguments are passed to `manage.py test`.
"""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VALUE_OPTIONS = {
    '-v', '--verbosity', '-p', '--pattern', '-t', '--top-level-directory',
    '-k', '--tag', '--exclude-tag', '--parallel', '--testrunner', '--settings',
    '--pythonpath',
}


def default_workers():
    return max(1, min(4, os.cpu_count() or 1))


def parse_args(argv):
    workers = default_workers()
    keepdb = True
    extra = []
    i = 0
    while i < len(argv):
        arg = argv[i]
        if arg == '--workers':
            if i + 1 >= len(argv):
                raise SystemExit('--workers needs a number')
            workers = int(argv[i + 1])
            i += 2
            continue
        if arg.startswith('--workers='):
            workers = int(arg.split('=', 1)[1])
            i += 1
            continue
        if arg == '--no-keepdb':
            keepdb = False
            i += 1
            continue
        if arg in ('-h', '--help'):
            print(__doc__.strip())
            raise SystemExit(0)
        extra.append(arg)
        i += 1
    return extra, workers, keepdb


def _has_label(extra):
    i = 0
    while i < len(extra):
        arg = extra[i]
        if arg in VALUE_OPTIONS:
            i += 2
            continue
        if not arg.startswith('-'):
            return True
        i += 1
    return False


def build_command(extra_args, workers, keepdb=True, manage_py=None):
    manage_py = manage_py or str(ROOT / 'manage.py')
    extra = list(extra_args)
    cmd = [sys.executable, manage_py, 'test']
    if not _has_label(extra):
        cmd.append('tests/e2e')
    cmd.extend(extra)

    has_tag_option = any(
        a == '--tag' or a.startswith('--tag=') or a == '--exclude-tag'
        or a.startswith('--exclude-tag=')
        for a in extra
    )
    if not has_tag_option:
        cmd.append('--tag=e2e')
    has_parallel = any(
        a == '--parallel' or a.startswith('--parallel=') for a in extra
    )
    if not has_parallel and workers > 1:
        cmd.append(f'--parallel={workers}')
    if keepdb and '--keepdb' not in extra:
        cmd.append('--keepdb')
    if '--noinput' not in extra:
        cmd.append('--noinput')
    return cmd


def build_env(base=None):
    env = dict(os.environ if base is None else base)
    if not env.get('DATABASE_URL'):
        env.setdefault('DJANGO_DEVELOPMENT_MODE', 'True')
    return env


def main(argv=None):
    extra, workers, keepdb = parse_args(sys.argv[1:] if argv is None else argv)
    cmd = build_command(extra, workers, keepdb)
    env = build_env()
    print('$ ' + ' '.join(cmd), flush=True)
    return subprocess.call(cmd, cwd=ROOT, env=env)


if __name__ == '__main__':
    raise SystemExit(main())
