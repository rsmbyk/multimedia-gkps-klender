#!/usr/bin/env python3
"""Run manage.py against the compose DB without printing or storing credentials."""
import os
import shlex
import subprocess
import sys
from urllib.parse import quote, unquote, urlsplit, urlunsplit

WT = '/home/rsmbyk/.hermes/worktrees/multimedia-gkps-klender/multimedia-gkps-klender-266'
PY = '/home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python'
WEB = 'multimedia-gkps-klender-web-1'


def database_url():
    raw = subprocess.check_output(
        ['docker', 'exec', '-i', WEB, 'python', '-c',
         'import os;print(os.environ["DATABASE_URL"])'], text=True).strip()
    u = urlsplit(raw)
    port = subprocess.check_output(
        ['docker', 'port', 'multimedia-gkps-klender-db-1', '5432/tcp'], text=True).strip().splitlines()[-1]
    port = port.rsplit(':', 1)[-1]
    auth = u.username or ''
    if u.password:
        auth += ':' + quote(unquote(u.password), safe='')
    if auth:
        auth += '@'
    return urlunsplit((u.scheme, auth + '127.0.0.1:' + port, u.path, u.query, ''))


args = sys.argv[1:] or ['runserver', '0.0.0.0:8796', '--noreload']
env = os.environ.copy()
env['DATABASE_URL'] = database_url()
os.chdir(WT)
os.execve(PY, [PY, 'manage.py', *args], env)
