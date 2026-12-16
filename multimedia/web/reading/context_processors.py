"""Template context for the reading shell (spec 005).

The sidebar editor controls are rendered only when editing is allowed, which is
one setting away from staff-only -- see ``reading.editors.editors_allowed``.

Spec 267 adds the reader's coarse IP position, sourced only from the hosting
platform's edge headers. The value is validated once, cached on the request,
and never stored, logged, or forwarded.
"""

import math

from multimedia.web.reading import editors

# The hosting platform's edge headers. Vercel supplied these; Railway does not, so
# the reader's coarse position is absent there and on local runs.
_LAT_HEADER = 'HTTP_X_VERCEL_IP_LATITUDE'
_LON_HEADER = 'HTTP_X_VERCEL_IP_LONGITUDE'
_CACHE_ATTR = '_gkps_ip_position'


def read_ip_position(request):
    """The reader's public-IP coordinates, or ``None``.

    Both platform headers must parse as finite numbers inside their ranges;
    anything else resolves to ``None``. The result is cached on the request so
    the context processor and the cache middleware cannot disagree.
    """
    cached = getattr(request, _CACHE_ATTR, _CACHE_ATTR)
    if cached is not _CACHE_ATTR:
        return cached
    value = _parse_ip_position(request)
    setattr(request, _CACHE_ATTR, value)
    return value


def _parse_ip_position(request):
    lat = _read_number(request.META.get(_LAT_HEADER), -90.0, 90.0)
    lon = _read_number(request.META.get(_LON_HEADER), -180.0, 180.0)
    if lat is None or lon is None:
        return None
    # One decimal degree, rendered as a string so the template carries no more
    # precision than the browser-side cache (spec 267 FR-021/FR-022).
    return {'lat': format(lat, '.1f'), 'lon': format(lon, '.1f')}


def _read_number(raw, low, high):
    if raw is None or raw == '':
        return None
    try:
        value = float(raw)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(value) or value < low or value > high:
        return None
    return round(value, 1)


def sidebar_editors(request):
    return {'editor_enabled': editors.editors_allowed(request)}


def reading_position(request):
    return {'ip_position': read_ip_position(request)}
