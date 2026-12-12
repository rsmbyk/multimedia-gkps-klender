#!/usr/bin/env python3
"""Print a DATABASE_URL for a host-side manage.py run in this worktree.

The URL is read from the running compose web container at call time; credentials are
never written to a file. Override the database name with the first argument.
"""
import shlex
import subprocess
import sys
import urllib.parse as urlparse

MAIN = "/home/rsmbyk/Projects/multimedia-gkps-klender"
INSPECT = (
    "import os,sys,urllib.parse as u; p=u.urlsplit(os.environ['DATABASE_URL']); "
    "sys.stdout.write(u.urlunsplit(p))"
)
raw = subprocess.check_output(
    ["docker", "compose", "exec", "-T", "web", "python", "-c", INSPECT],
    cwd=MAIN,
    text=True,
).strip()
parts = urlparse.urlsplit(raw)
port_line = subprocess.check_output(
    ["docker", "compose", "port", "db", "5432"], cwd=MAIN, text=True
).strip().splitlines()[-1]
port = port_line.rsplit(":", 1)[-1]
userinfo = parts.netloc.rsplit("@", 1)[0] if "@" in parts.netloc else ""
netloc = "{}@127.0.0.1:{}".format(userinfo, port)
name = sys.argv[1] if len(sys.argv) > 1 else parts.path.lstrip("/")
print("export DATABASE_URL=" + shlex.quote(urlparse.urlunsplit(
    (parts.scheme, netloc, "/" + name, parts.query, parts.fragment))))
