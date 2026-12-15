"""Owner authentication, credential-bound session validation, and rate limiting."""

from datetime import datetime, timedelta, timezone as dt_timezone
import functools
import hashlib
import hmac
import time

from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.http import HttpResponse, HttpResponseRedirect, JsonResponse
from django.urls import reverse

from multimedia.app_settings import totp
from multimedia.app_settings.activity import extract_client_ip
from multimedia.app_settings.models import OwnerAuthState

OWNER_SESSION_KEY = 'app_settings_owner'
INACTIVITY_TIMEOUT_SECONDS = 24 * 60 * 60
RATE_LIMIT_MAX_FAILURES = 5
RATE_LIMIT_WINDOW_SECONDS = 15 * 60
RATE_LIMIT_LOCKOUT_SECONDS = 15 * 60
TOTP_REPLAY_KEY = 'totp:global'


def apply_no_store_headers(response):
    """Prevent shared caching and crawler indexing on all settings responses."""
    response['Cache-Control'] = 'no-store'
    response['X-Robots-Tag'] = 'noindex, nofollow'
    return response


def _now_epoch(now=None):
    return time.time() if now is None else float(now)


def _now_dt(now=None):
    if now is None:
        return datetime.now(dt_timezone.utc)
    if isinstance(now, (int, float)):
        return datetime.fromtimestamp(now, tz=dt_timezone.utc)
    return now


def _rate_key(request):
    ip = extract_client_ip(request)
    return f'ip:{ip}' if ip else 'ip:unknown'


def _locked_auth_state(key):
    try:
        return OwnerAuthState.objects.select_for_update().get(pk=key)
    except OwnerAuthState.DoesNotExist:
        try:
            with transaction.atomic():
                return OwnerAuthState.objects.create(pk=key)
        except IntegrityError:
            return OwnerAuthState.objects.select_for_update().get(pk=key)


def is_rate_limited(request, now=None):
    state = OwnerAuthState.objects.filter(pk=_rate_key(request)).first()
    if state is None or state.locked_until is None:
        return False
    return _now_dt(now) < state.locked_until


def record_auth_failure(request, now=None):
    """Increment client failure counter and return True if locked out after recording."""
    current_dt = _now_dt(now)
    key = _rate_key(request)
    with transaction.atomic():
        state = _locked_auth_state(key)
        if state.locked_until is not None and current_dt >= state.locked_until:
            state.failures = 0
            state.window_started_at = None
            state.locked_until = None
        window_delta = timedelta(seconds=RATE_LIMIT_WINDOW_SECONDS)
        if state.window_started_at is None or (current_dt - state.window_started_at) > window_delta:
            state.failures = 1
            state.window_started_at = current_dt
        else:
            state.failures += 1
        if state.failures >= RATE_LIMIT_MAX_FAILURES:
            state.locked_until = current_dt + timedelta(seconds=RATE_LIMIT_LOCKOUT_SECONDS)
        state.save(update_fields=['failures', 'window_started_at', 'locked_until'])
        return state.locked_until is not None and current_dt < state.locked_until


def clear_auth_failures(request):
    OwnerAuthState.objects.filter(pk=_rate_key(request)).update(
        failures=0, window_started_at=None, locked_until=None)


def password_fingerprint(user):
    raw = f'{user.pk}:{user.get_session_auth_hash()}'
    return hashlib.sha256(raw.encode('utf-8')).hexdigest()


def verify_and_consume_totp(code, now=None):
    """Verify code against APP_SETTINGS_TOTP_SECRET and reject immediate step replay."""
    secret = getattr(settings, 'APP_SETTINGS_TOTP_SECRET', '')
    matched_step = totp.verify_totp(secret, code, at_time=now)
    if matched_step is None:
        return False
    with transaction.atomic():
        state = _locked_auth_state(TOTP_REPLAY_KEY)
        if state.last_accepted_step is not None and matched_step <= state.last_accepted_step:
            return False
        state.last_accepted_step = matched_step
        state.save(update_fields=['last_accepted_step'])
        return True


def _current_fingerprint(method, user_id):
    if method == 'totp':
        return totp.totp_fingerprint(getattr(settings, 'APP_SETTINGS_TOTP_SECRET', ''))
    if method == 'password' and user_id is not None:
        user = get_user_model().objects.filter(pk=user_id).first()
        if user is None or not user.is_active or not user.is_superuser:
            return None
        return password_fingerprint(user)
    return None


def establish_owner_session(request, *, method, user=None, now=None):
    """Create a browser-close owner session bound to the verified credential fingerprint."""
    if method == 'totp':
        fingerprint = totp.totp_fingerprint(getattr(settings, 'APP_SETTINGS_TOTP_SECRET', ''))
        user_id = None
    elif method == 'password' and user is not None:
        fingerprint = password_fingerprint(user)
        user_id = user.pk
    else:
        raise ValueError('Invalid owner authentication method.')

    now_ts = int(_now_epoch(now))
    request.session.cycle_key()
    request.session.set_expiry(0)
    request.session[OWNER_SESSION_KEY] = {
        'method': method,
        'fingerprint': fingerprint,
        'user_id': user_id,
        'signed_in_at': now_ts,
        'last_activity_at': now_ts,
    }


def clear_owner_session(request):
    request.session.pop(OWNER_SESSION_KEY, None)
    request.session.cycle_key()


def get_owner_session(request, now=None):
    """Return active owner session dict if valid, fresh (< 24h), and credential-matched."""
    payload = request.session.get(OWNER_SESSION_KEY)
    if not isinstance(payload, dict):
        return None
    method = payload.get('method')
    stored_fp = payload.get('fingerprint')
    last_activity = payload.get('last_activity_at')
    if method not in ('totp', 'password') or not isinstance(stored_fp, str) or last_activity is None:
        request.session.pop(OWNER_SESSION_KEY, None)
        return None

    now_ts = int(_now_epoch(now))
    try:
        last_activity_int = int(last_activity)
    except (TypeError, ValueError):
        request.session.pop(OWNER_SESSION_KEY, None)
        return None

    if now_ts - last_activity_int > INACTIVITY_TIMEOUT_SECONDS:
        request.session.pop(OWNER_SESSION_KEY, None)
        return None

    expected_fp = _current_fingerprint(method, payload.get('user_id'))
    if not expected_fp or not hmac.compare_digest(stored_fp, expected_fp):
        request.session.pop(OWNER_SESSION_KEY, None)
        return None

    updated = dict(payload)
    if now_ts != last_activity_int:
        updated['last_activity_at'] = now_ts
        request.session[OWNER_SESSION_KEY] = updated
    return updated


def owner_required(write_only=False):
    """Require an active credential-verified owner session and enforce stealth headers."""
    def decorator(view_func):
        @functools.wraps(view_func)
        def wrapper(request, *args, **kwargs):
            session = get_owner_session(request)
            if session is None:
                if write_only or request.method not in ('GET', 'HEAD'):
                    if 'application/json' in request.headers.get('Accept', '') or write_only:
                        resp = JsonResponse({'detail': 'Authentication required.'}, status=403)
                    else:
                        resp = HttpResponse('Forbidden', status=403)
                    return apply_no_store_headers(resp)
                return apply_no_store_headers(HttpResponseRedirect(reverse('app-settings-signin')))
            request.owner_session = session
            response = view_func(request, *args, **kwargs)
            return apply_no_store_headers(response)
        return wrapper
    return decorator
