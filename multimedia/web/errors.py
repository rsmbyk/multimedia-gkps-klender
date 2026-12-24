"""Site-wide custom error pages (spec 294).

The five handlers Django routes to from the root URLconf. Each answers
the one standalone card (`reading/error.html`) at its honest status for
browser navigations; a request whose Accept does not include text/html
(a fetch, curl, an unmatched /api/ address) gets a JSON detail at the
same status instead (research D3).
"""
from django.http import HttpResponse, JsonResponse
from django.template import loader

COPY = {
    400: ('Bad request', 'The request sent could not be understood.'),
    403: ('Access denied', 'You do not have permission to view this page.'),
    404: ('Page not found', 'The address you opened does not exist on this site.'),
    410: ('Gone', 'This page is no longer available on this site.'),
    500: ('Something went wrong', 'We ran into a problem processing your request. Please try again.'),
}


DETAIL = {
    400: 'Bad request.',
    403: 'Forbidden.',
    404: 'Not found.',
    410: 'Gone.',
    500: 'Internal server error.',
}


def _respond(request, status):
    """Answer `status` for this request's audience.

    Browser navigations (Accept includes text/html) get the card,
    rendered without a request context — no context processors, so the
    500 answer renders even when the machinery around it is what failed
    (research D2). Everyone else gets the JSON detail.
    """
    if 'text/html' not in request.META.get('HTTP_ACCEPT', ''):
        return JsonResponse({'detail': DETAIL[status]}, status=status)
    title, lead = COPY[status]
    html = loader.get_template('reading/error.html').render({
        'error_status': status,
        'error_title': title,
        'error_lead': lead,
        # A "Back to home" link on the home page itself reloads the page the
        # visitor is already on — useless there (spec 301). The CSRF refusal
        # renders through 403_csrf.html without this context; the template
        # hides the link only on an explicit False, so it keeps the link.
        'error_home': request.path != '/',
    })
    return HttpResponse(html, status=status)


def bad_request(request, exception=None):
    return _respond(request, 400)


def permission_denied(request, exception=None):
    return _respond(request, 403)


def page_not_found(request, exception=None):
    return _respond(request, 404)


def gone(request, exception=None):
    return _respond(request, 410)


def server_error(request):
    return _respond(request, 500)
