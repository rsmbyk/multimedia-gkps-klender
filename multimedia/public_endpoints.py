"""Core public operational and discovery endpoints (spec 297, routing R5)."""
from datetime import timezone as dt_timezone
import functools
import logging
import xml.etree.ElementTree as ET

from django.conf import settings
from django.db import connection
from django.http import Http404, HttpResponse, JsonResponse
from django.utils import timezone
from django.views.decorators.http import require_http_methods

from multimedia.bible import models as bible
from multimedia.songs import models as songs

logger = logging.getLogger(__name__)

RAILWAY_HEALTHCHECK_HOST = 'healthcheck.railway.app'


def _origin(request):
    """Return the request's public origin, honouring proxy TLS headers."""
    return f'{request.scheme}://{request.get_host()}'


def _get_or_head(view_func):
    """Restrict an endpoint to GET/HEAD and strip the body for HEAD requests."""

    @functools.wraps(view_func)
    @require_http_methods(['GET', 'HEAD'])
    def wrapper(request, *args, **kwargs):
        response = view_func(request, *args, **kwargs)
        if request.method == 'HEAD':
            response.content = b''
        return response

    return wrapper


class RailwayHealthcheckMiddleware:
    """Allow Railway's internal healthcheck Host header on /healthz only."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        host = request.META.get('HTTP_HOST', '').split(':', 1)[0].lower()
        if request.path == '/healthz' and host == RAILWAY_HEALTHCHECK_HOST:
            return healthz(request)
        return self.get_response(request)


@_get_or_head
def healthz(request):
    """Lightweight liveness probe with zero database queries."""
    response = JsonResponse({'status': 'ok'})
    response['Cache-Control'] = 'no-store'
    return response


def _read_version():
    return (settings.BASE_DIR / 'VERSION').read_text(encoding='utf-8').strip()


@_get_or_head
def status(request):
    """Readiness probe checking database connectivity and live version."""
    db_ok = True
    try:
        with connection.cursor() as cursor:
            cursor.execute('SELECT 1')
            cursor.fetchone()
    except Exception:
        logger.warning('Readiness check database probe failed', exc_info=True)
        db_ok = False

    payload = {
        'status': 'ok' if db_ok else 'degraded',
        'version': _read_version(),
        'maintenance': bool(settings.MAINTENANCE_MODE),
        'checks': {'database': 'ok' if db_ok else 'error'},
    }
    response = JsonResponse(payload, status=200 if db_ok else 503)
    response['Cache-Control'] = 'no-store'
    return response


_ROBOTS_ALLOW = (
    '/',
    '/bible/',
    '/songs/',
)

_ROBOTS_DISALLOW = (
    '/tatib/',
    '/admin/',
    '/api/',
    '/editor/',
    '/obs/',
    '/projector',
    '/media-library/',
    '/freshness/',
    '/archive/',
    '/search',
)


@_get_or_head
def robots_txt(request):
    """Crawler rules, blocking all routes by default when SITE_INDEXABLE is False."""
    if not settings.SITE_INDEXABLE:
        body = 'User-agent: *\nDisallow: /\n'
    else:
        lines = [
            'User-agent: *',
            *(f'Allow: {path}' for path in _ROBOTS_ALLOW),
            *(f'Disallow: {path}' for path in _ROBOTS_DISALLOW),
            '',
            f'Sitemap: {_origin(request)}/sitemap.xml',
        ]
        body = '\n'.join(lines) + '\n'
    response = HttpResponse(body, content_type='text/plain; charset=utf-8')
    response['Cache-Control'] = 'public, max-age=3600'
    return response


_SITEMAP_NS = 'http://www.sitemaps.org/schemas/sitemap/0.9'


def _append_sitemap_url(urlset, loc, lastmod=None):
    url_el = ET.SubElement(urlset, 'url')
    loc_el = ET.SubElement(url_el, 'loc')
    loc_el.text = loc
    if lastmod is not None:
        if timezone.is_naive(lastmod):
            lastmod = timezone.make_aware(lastmod, dt_timezone.utc)
        lastmod_el = ET.SubElement(url_el, 'lastmod')
        lastmod_el.text = lastmod.astimezone(dt_timezone.utc).isoformat()


@_get_or_head
def sitemap_xml(request):
    """Dynamic XML sitemap for active public Bible and song reading URLs."""
    if not settings.SITE_INDEXABLE:
        raise Http404()

    origin = _origin(request)
    urlset = ET.Element('urlset', {'xmlns': _SITEMAP_NS})

    _append_sitemap_url(urlset, f'{origin}/')
    _append_sitemap_url(urlset, f'{origin}/bible/')
    for book_id, chapter_count in bible.Book.objects.order_by('id').values_list(
        'id', 'number_of_chapters',
    ):
        _append_sitemap_url(urlset, f'{origin}/bible/{book_id}/')
        for chapter in range(1, chapter_count + 1):
            _append_sitemap_url(urlset, f'{origin}/bible/{book_id}/{chapter}/')

    _append_sitemap_url(urlset, f'{origin}/songs/')
    for book_id in songs.Book.objects.active().order_by('id').values_list('id', flat=True):
        _append_sitemap_url(urlset, f'{origin}/songs/book/{book_id}/')
    for song_id, modified in (
        songs.Song.objects.active()
        .filter(book__is_deleted=False)
        .order_by('id')
        .values_list('id', 'modified')
    ):
        _append_sitemap_url(urlset, f'{origin}/songs/{song_id}/', lastmod=modified)

    body = ET.tostring(urlset, encoding='utf-8', xml_declaration=True)
    response = HttpResponse(body, content_type='application/xml; charset=utf-8')
    response['Cache-Control'] = 'public, max-age=3600'
    return response


@functools.lru_cache(maxsize=1)
def _favicon_bytes():
    return (settings.BASE_DIR / 'static' / 'assets' / 'favicon.ico').read_bytes()


@_get_or_head
def favicon(request):
    """Serve the multi-size site ICO directly with zero database queries."""
    response = HttpResponse(_favicon_bytes(), content_type='image/x-icon')
    response['Cache-Control'] = 'public, max-age=86400'
    return response


_SECURITY_CONTACTS = (
    'mailto:ronaldsumbayak611@gmail.com',
    'https://github.com/rsmbyk/multimedia-gkps-klender/security/advisories/new',
)
_SECURITY_EXPIRES = '2027-12-31T23:59:59.000Z'
_SECURITY_LANGUAGES = 'id, en'


@_get_or_head
def security_txt(request):
    """RFC 9116 vulnerability disclosure contact document."""
    lines = [
        *(f'Contact: {contact}' for contact in _SECURITY_CONTACTS),
        f'Expires: {_SECURITY_EXPIRES}',
        f'Preferred-Languages: {_SECURITY_LANGUAGES}',
        f'Canonical: {_origin(request)}/.well-known/security.txt',
    ]
    body = '\n'.join(lines) + '\n'
    response = HttpResponse(body, content_type='text/plain; charset=utf-8')
    response['Cache-Control'] = 'public, max-age=86400'
    return response
