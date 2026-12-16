from datetime import datetime, timezone as dt_timezone
from zoneinfo import ZoneInfo

JAKARTA_TZ = ZoneInfo('Asia/Jakarta')


def _ensure_aware_utc(dt):
    if dt.tzinfo is None:
        return dt.replace(tzinfo=dt_timezone.utc)
    return dt.astimezone(dt_timezone.utc)


def format_jakarta_dt(dt):
    """Format a datetime in Asia/Jakarta as YYYY-MM-DD HH:MM without a timezone suffix."""
    if dt is None:
        return '—'
    return _ensure_aware_utc(dt).astimezone(JAKARTA_TZ).strftime('%Y-%m-%d %H:%M')


def format_utc_dt(dt):
    """Format a datetime in UTC with explicit UTC suffix for session metadata."""
    if dt is None:
        return '—'
    return _ensure_aware_utc(dt).strftime('%Y-%m-%d %H:%M UTC')


def format_utc_epoch(epoch_seconds):
    """Format a Unix timestamp in UTC with explicit UTC suffix."""
    if epoch_seconds is None:
        return '—'
    dt = datetime.fromtimestamp(int(epoch_seconds), tz=dt_timezone.utc)
    return dt.strftime('%Y-%m-%d %H:%M UTC')
