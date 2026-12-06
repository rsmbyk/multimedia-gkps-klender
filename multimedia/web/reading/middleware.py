"""Response rules for the reading shell (spec 267).

``PrivateHtmlCacheMiddleware`` keeps a page that carries the reader's
coarse IP coordinates out of shared caches. It touches only HTML responses
whose request carried a valid coordinate pair and that do not already carry a
``Cache-Control`` header.
"""

from multimedia.web.reading.context_processors import read_ip_position


class PrivateHtmlCacheMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if response.has_header('Cache-Control'):
            return response
        if read_ip_position(request) is None:
            return response
        content_type = response.get('Content-Type', '')
        if content_type.split(';', 1)[0].strip().lower() != 'text/html':
            return response
        response['Cache-Control'] = 'private, max-age=0, must-revalidate'
        return response
