"""Print a DATABASE_URL for local runs against the compose Postgres.

The compose web container holds the canonical URL; this machine reaches its `db`
service through the published host port instead of the container hostname. Nothing
is written to disk and no credential is printed by this script's callers: source it
with `export DATABASE_URL=$(python preview/db_url.py)` from a shell in the repo.

The compose stack lives in the main checkout, not in a slice worktree, so compose
commands run with that checkout as their project directory.
"""
import os
import pathlib
import subprocess
import sys
import urllib.parse as urlparse

WORKTREE = pathlib.Path(__file__).resolve().parents[3]
MAIN = pathlib.Path(os.environ.get(
    'GKPS_MAIN_CHECKOUT', WORKTREE.parent / 'multimedia-gkps-klender'))


def compose(*args):
    return subprocess.check_output(
        ['docker', 'compose', *args], cwd=MAIN, text=True).strip()


def main():
    url = compose('exec', '-T', 'web', 'python', '-c',
                  "import os; print(os.environ['DATABASE_URL'])")
    parts = urlparse.urlsplit(url)
    published = compose('port', 'db', '5432').splitlines()[-1]
    host, port = published.rsplit(':', 1)
    host = '127.0.0.1' if host in ('0.0.0.0', '[::]', '') else host.strip('[]')
    password = urlparse.unquote(parts.password or '')
    path = parts.path
    if len(sys.argv) > 1:
        path = '/' + sys.argv[1]
    print(urlparse.urlunsplit((
        parts.scheme,
        f'{parts.username}:{password}@{host}:{port}',
        path, parts.query, parts.fragment)))


if __name__ == '__main__':
    main()
