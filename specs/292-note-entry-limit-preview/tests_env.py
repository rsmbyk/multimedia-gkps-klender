#!/usr/bin/env python3
"""Emit a shell-quoted DATABASE_URL for spec 292's throwaway test database.

Reads the DATABASE_URL from the 8771 dev server process (the compose stack's web
service may be down), changes only the database path, and prints an export line.
Redirect that line to a mode-600 file or eval it in the same command; it carries a
password, so do not leave it in a log or echo it to tool output.
"""
import argparse
import shlex
import subprocess
from urllib.parse import urlsplit, urlunsplit

PORT = "8771"


def dev_server_pid() -> int:
    out = subprocess.check_output(
        ["pgrep", "-f", f"manage.py runserver 0.0.0.0:{PORT}"], text=True)
    return int(out.split()[0])


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", default="/gkps292",
                        help="database path for the emitted URL (default: the test DB)")
    args = parser.parse_args()
    env = open(f"/proc/{dev_server_pid()}/environ", "rb").read().split(b"\0")
    url = next(
        item.split(b"=", 1)[1].decode()
        for item in env
        if item.startswith(b"DATABASE_URL=")
    )
    parsed = urlsplit(url)
    parsed = parsed._replace(path=args.db)
    print(f"export DATABASE_URL={shlex.quote(urlunsplit(parsed))}")


if __name__ == "__main__":
    main()