#!/usr/bin/env python3
"""Run manage.py in this slice's worktree against the compose Postgres, without printing secrets.

Reads the database URL from the (exited) compose web container's environment, points it at the
published db port, and hands it to manage.py. Nothing secret is written or printed.
"""
import os
import subprocess
import sys
from urllib.parse import urlsplit, urlunsplit

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
VENV_PY = '/home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python'
PORT = subprocess.check_output(
    ['docker', 'port', 'multimedia-gkps-klender-db-1', '5432/tcp'],
    text=True).splitlines()[-1].split(':')[-1].strip()
env_lines = subprocess.check_output(
    ['docker', 'inspect', '-f', '{{range .Config.Env}}{{println .}}{{end}}',
     'multimedia-gkps-klender-web-1'],
    text=True).splitlines()
database_url = next(line.split('=', 1)[1] for line in env_lines
                   if line.startswith('DATABASE_URL='))
parts = urlsplit(database_url)
database = os.environ.get('GKPS_DB') or parts.path.lstrip('/')
netloc = f'{parts.username}:{parts.password}@127.0.0.1:{PORT}'
env = dict(os.environ, DATABASE_URL=urlunsplit(
    (parts.scheme, netloc, f'/{database}', '', '')))
os.chdir(REPO)
sys.exit(subprocess.call([VENV_PY, 'manage.py', *sys.argv[1:]], env=env))