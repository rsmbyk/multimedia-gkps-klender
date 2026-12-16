import functools

from django.conf import settings
from django.contrib.auth import authenticate
from django.core.paginator import Paginator
from django.db.models import Count, F, Q
from django.http import HttpResponseRedirect, JsonResponse, QueryDict
from django.shortcuts import render
from django.urls import reverse
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.http import require_http_methods, require_POST

from multimedia.app_settings import activity as activity_log, qr, totp
from multimedia.app_settings.models import ActivityAction, ActivityLog, ActivityObjectType
from multimedia.app_settings.auth import (
    apply_no_store_headers,
    clear_auth_failures,
    clear_owner_session,
    establish_owner_session,
    get_owner_session,
    is_rate_limited,
    owner_required,
    record_auth_failure,
    verify_and_consume_totp,
)
from multimedia.app_settings.formatting import format_jakarta_dt, format_utc_epoch
from multimedia.bible import models as bible_models
from multimedia.songs import models as song_models


def _with_no_store(view_func):
    @functools.wraps(view_func)
    def wrapper(request, *args, **kwargs):
        return apply_no_store_headers(view_func(request, *args, **kwargs))
    return wrapper


def _render_signin(request, *, mode='totp', error='', username='', totp_invalid=False, pw_invalid=False,
                   rate_limited=False, status=200):
    resp = render(
        request,
        'app_settings/signin.html',
        {
            'active_mode': 'password' if mode == 'password' else 'totp',
            'error_message': error,
            'username_value': username,
            'totp_invalid': totp_invalid,
            'pw_invalid': pw_invalid,
            'rate_limited': rate_limited,
        },
        status=status,
    )
    return apply_no_store_headers(resp)


@_with_no_store
@csrf_protect
@require_http_methods(['GET', 'HEAD', 'POST'])
def signin_view(request):
    if get_owner_session(request) is not None:
        return apply_no_store_headers(HttpResponseRedirect(reverse('app-settings-general')))

    if request.method in ('GET', 'HEAD'):
        requested_mode = 'password' if request.GET.get('mode') == 'password' else 'totp'
        return _render_signin(request, mode=requested_mode)

    mode = 'password' if request.POST.get('mode') == 'password' else 'totp'
    username = (request.POST.get('username') or '').strip()

    if is_rate_limited(request):
        return _render_signin(
            request,
            mode=mode,
            username=username if mode == 'password' else '',
            error='Too many attempts. Try again in a few minutes.',
            rate_limited=True,
            status=429,
        )

    if mode == 'password':
        password = request.POST.get('password') or ''
        user = authenticate(request, username=username, password=password) if username and password else None
        if user is not None and user.is_active and user.is_superuser:
            clear_auth_failures(request)
            establish_owner_session(request, method='password', user=user)
            return apply_no_store_headers(HttpResponseRedirect(reverse('app-settings-general')))
        locked = record_auth_failure(request)
        if locked:
            return _render_signin(
                request,
                mode='password',
                username=username,
                error='Too many attempts. Try again in a few minutes.',
                rate_limited=True,
                status=429,
            )
        return _render_signin(
            request,
            mode='password',
            username=username,
            error='Invalid credentials. Please try again.',
            pw_invalid=True,
        )

    code = request.POST.get('code') or ''
    if verify_and_consume_totp(code):
        clear_auth_failures(request)
        establish_owner_session(request, method='totp')
        return apply_no_store_headers(HttpResponseRedirect(reverse('app-settings-general')))

    locked = record_auth_failure(request)
    if locked:
        return _render_signin(
            request,
            mode='totp',
            error='Too many attempts. Try again in a few minutes.',
            rate_limited=True,
            status=429,
        )
    return _render_signin(
        request,
        mode='totp',
        error='Invalid code. Please try again.',
        totp_invalid=True,
    )


@csrf_protect
@owner_required(write_only=True)
@require_POST
def logout_view(request):
    clear_owner_session(request)
    return apply_no_store_headers(HttpResponseRedirect(reverse('app-settings-signin')))


@owner_required()
@require_http_methods(['GET', 'HEAD'])
def general_view(request):
    return render(request, 'app_settings/general.html', {'active_nav': 'general'})


@owner_required()
@require_http_methods(['GET', 'HEAD'])
def bible_translations_view(request):
    versions = bible_models.Version.objects.order_by(
        F('created_at').asc(nulls_first=True), 'id')
    rows = [
        {
            'name': v.name,
            'code': (v.abbreviation or '').strip(),
            'old_label': (v.old_testament_label or '').strip() or '—',
            'new_label': (v.new_testament_label or '').strip() or '—',
            'added': format_jakarta_dt(v.created_at),
        }
        for v in versions
    ]
    return render(request, 'app_settings/bible_translations.html', {
        'active_nav': 'bible',
        'translations': rows,
    })


@owner_required()
@require_http_methods(['GET', 'HEAD'])
def hymn_books_view(request):
    books = (
        song_models.Book.objects.active()
        .filter(is_hymn_book=True)
        .annotate(
            song_count=Count('song', filter=Q(song__is_deleted=False), distinct=True),
            verse_count=Count(
                'song__verse',
                filter=Q(song__is_deleted=False, song__verse__is_deleted=False),
                distinct=True,
            ),
        )
        .order_by(F('created_at').asc(nulls_first=True), 'id')
    )
    rows = [
        {
            'name': book.name,
            'short_name': (book.short_name or '').strip(),
            'songs': book.song_count,
            'verses': book.verse_count,
            'added': format_jakarta_dt(book.created_at),
        }
        for book in books
    ]
    return render(request, 'app_settings/hymn_books.html', {
        'active_nav': 'hymns',
        'hymn_books': rows,
    })


@owner_required()
@require_http_methods(['GET', 'HEAD'])
def activity_logs_view(request):
    valid_objects = {choice.value for choice in ActivityObjectType}
    valid_actions = {choice.value for choice in ActivityAction}
    selected_objects = list(dict.fromkeys(
        val for val in request.GET.getlist('object') if val in valid_objects))
    selected_actions = list(dict.fromkeys(
        val for val in request.GET.getlist('action') if val in valid_actions))

    selected_ips = []
    seen_ips = set()
    for raw_ip in request.GET.getlist('ip'):
        token = 'none' if raw_ip == 'none' else activity_log.parse_ip(raw_ip)
        if token is None or token in seen_ips:
            continue
        seen_ips.add(token)
        selected_ips.append(token)

    qs = ActivityLog.objects.order_by('-created_at', '-id')
    if selected_objects:
        qs = qs.filter(object_type__in=selected_objects)
    if selected_actions:
        qs = qs.filter(action__in=selected_actions)
    if selected_ips:
        include_none = 'none' in seen_ips
        real_ips = [ip for ip in selected_ips if ip != 'none']
        if include_none and real_ips:
            qs = qs.filter(Q(ip_address__in=real_ips) | Q(ip_address__isnull=True))
        elif include_none:
            qs = qs.filter(ip_address__isnull=True)
        else:
            qs = qs.filter(ip_address__in=real_ips)

    paginator = Paginator(qs, 50)
    page_obj = paginator.get_page(request.GET.get('page'))
    page_items = list(page_obj.object_list)
    total_count = paginator.count
    has_filters = bool(selected_objects or selected_actions or selected_ips)

    rows = [
        {
            'time': format_jakarta_dt(item.created_at),
            'ip': str(item.ip_address) if item.ip_address else '—',
            'object_label': item.get_object_type_display(),
            'action': item.action,
            'action_label': item.get_action_display(),
            'target': item.object_label,
        }
        for item in page_items
    ]

    page_ip_keys = {
        'none' if item.ip_address is None else str(item.ip_address)
        for item in page_items
    }
    all_ip_keys = page_ip_keys | seen_ips
    ip_options = [
        {'value': ip_val, 'label': ip_val, 'mono': True, 'checked': ip_val in seen_ips}
        for ip_val in sorted(k for k in all_ip_keys if k != 'none')
    ]
    if 'none' in all_ip_keys:
        ip_options.append({
            'value': 'none',
            'label': '— (Unknown)',
            'mono': False,
            'checked': 'none' in seen_ips,
        })

    selected_object_set = set(selected_objects)
    object_options = [
        {'value': choice.value, 'label': choice.label, 'checked': choice.value in selected_object_set}
        for choice in ActivityObjectType
    ]
    selected_action_set = set(selected_actions)
    action_options = [
        {'value': choice.value, 'label': choice.label, 'checked': choice.value in selected_action_set}
        for choice in ActivityAction
    ]

    def _page_url(page_num):
        params = QueryDict(mutable=True)
        params.setlist('ip', selected_ips)
        params.setlist('object', selected_objects)
        params.setlist('action', selected_actions)
        params['page'] = str(page_num)
        return '?' + params.urlencode()

    if total_count > 0:
        noun = 'log' if total_count == 1 else 'logs'
        summary_text = (
            f'Showing {page_obj.start_index()}\u2013{page_obj.end_index()} of '
            f'{total_count} {noun} (Page {page_obj.number} of {paginator.num_pages})'
        )
    elif has_filters:
        summary_text = '0 matching logs'
    else:
        summary_text = ''

    return render(request, 'app_settings/activity_logs.html', {
        'active_nav': 'activity',
        'rows': rows,
        'total_count': total_count,
        'has_filters': has_filters,
        'show_top_bar': total_count > 0 or has_filters,
        'show_bottom_bar': total_count > 0,
        'show_table': total_count > 0 or has_filters,
        'summary_text': summary_text,
        'prev_url': _page_url(page_obj.previous_page_number()) if page_obj.has_previous() else '',
        'next_url': _page_url(page_obj.next_page_number()) if page_obj.has_next() else '',
        'ip_options': ip_options,
        'ip_count': len(selected_ips),
        'object_options': object_options,
        'object_count': len(selected_objects),
        'action_options': action_options,
        'action_count': len(selected_actions),
    })


@owner_required()
@require_http_methods(['GET', 'HEAD'])
def security_view(request):
    session = request.owner_session
    configured = totp.is_totp_configured(getattr(settings, 'APP_SETTINGS_TOTP_SECRET', ''))
    return render(request, 'app_settings/security.html', {
        'active_nav': 'security',
        'auth_method': (
            'TOTP authenticator app (RFC 6238)'
            if session.get('method') == 'totp'
            else 'Password'
        ),
        'signed_in_display': format_utc_epoch(session.get('signed_in_at')),
        'last_activity_display': format_utc_epoch(session.get('last_activity_at')),
        'totp_configured': configured,
    })


@csrf_protect
@owner_required(write_only=True)
@require_POST
def totp_qr_view(request):
    secret = totp.normalize_secret(getattr(settings, 'APP_SETTINGS_TOTP_SECRET', ''))
    if secret is None:
        return JsonResponse({'detail': 'TOTP authenticator is not configured.'}, status=409)
    uri = totp.build_otpauth_uri(secret)
    return JsonResponse({
        'svg': qr.render_qr_svg(uri, size_px=192),
        'manual_key': totp.format_manual_key(secret),
    })
