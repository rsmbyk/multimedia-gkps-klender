"""Serve this slice's live preview: python3 specs/284-media-link-download/preview/probe.py

Binds 127.0.0.1:8767 and serves preview/index.html, the Add from link dialog built from
the Media Library page's own classes and tokens. The state buttons simulate parse
outcomes; the implemented feature fetches through the companion instead.
"""

from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

if __name__ == '__main__':
    handler = partial(SimpleHTTPRequestHandler, directory=str(Path(__file__).parent))
    server = ThreadingHTTPServer(('127.0.0.1', 8767), handler)
    print('live preview at http://127.0.0.1:8767/')
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
