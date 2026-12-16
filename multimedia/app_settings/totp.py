"""Zero-dependency RFC 6238 TOTP helpers (SHA-1, 6 digits, 30 s step)."""

import base64
import hashlib
import hmac
import re
import secrets
import struct
import time
from urllib.parse import quote

TOTP_PERIOD = 30
TOTP_DIGITS = 6
MIN_SECRET_BYTES = 16
DEFAULT_ISSUER = 'Multimedia GKPS Klender'
DEFAULT_ACCOUNT = ''

_BASE32_RE = re.compile(r'^[A-Z2-7]+$')
_CODE_RE = re.compile(r'^[0-9]{6}$')


def _decode_secret_bytes(raw_secret):
    if not isinstance(raw_secret, str):
        return None, None
    cleaned = re.sub(r'[\s\-]+', '', raw_secret).upper()
    if not cleaned or not _BASE32_RE.fullmatch(cleaned):
        return None, None
    padded = cleaned + ('=' * ((8 - len(cleaned) % 8) % 8))
    try:
        decoded = base64.b32decode(padded, casefold=False)
    except Exception:
        return None, None
    if len(decoded) < MIN_SECRET_BYTES:
        return None, None
    canonical = base64.b32encode(decoded).decode('ascii').rstrip('=')
    if canonical != cleaned:
        return None, None
    return canonical, decoded


def normalize_secret(raw_secret):
    """Return canonical uppercase unpadded Base32 secret, or None if invalid/short."""
    canonical, _ = _decode_secret_bytes(raw_secret)
    return canonical


def is_totp_configured(raw_secret):
    return normalize_secret(raw_secret) is not None


def totp_fingerprint(raw_secret):
    """SHA-256 fingerprint bound into owner sessions so secret rotation revokes them."""
    canonical = normalize_secret(raw_secret)
    if canonical is None:
        return None
    return hashlib.sha256(canonical.encode('ascii')).hexdigest()


def generate_secret():
    """Generate a fresh 160-bit Base32 TOTP secret (32 characters, unpadded)."""
    return base64.b32encode(secrets.token_bytes(20)).decode('ascii').rstrip('=')


def format_manual_key(secret):
    """Group a Base32 secret into 4-character blocks for manual authenticator entry."""
    canonical = normalize_secret(secret)
    if canonical is None:
        return ''
    return ' '.join(canonical[i:i + 4] for i in range(0, len(canonical), 4))


def build_otpauth_uri(secret, account=DEFAULT_ACCOUNT, issuer=DEFAULT_ISSUER):
    canonical = normalize_secret(secret)
    if canonical is None:
        raise ValueError('Invalid TOTP secret.')
    clean_issuer = (issuer or '').strip()
    clean_account = (account or '').strip()
    if not clean_issuer and not clean_account:
        raise ValueError('TOTP URI requires a non-empty issuer or account label.')
    if clean_issuer and clean_account:
        encoded_issuer = quote(clean_issuer, safe='')
        label = f'{encoded_issuer}:{quote(clean_account, safe="")}'
        issuer_param = f'&issuer={encoded_issuer}'
    else:
        label = quote(clean_issuer or clean_account, safe='')
        issuer_param = ''
    return (
        f'otpauth://totp/{label}'
        f'?secret={canonical}'
        f'{issuer_param}'
        f'&algorithm=SHA1'
        f'&digits={TOTP_DIGITS}'
        f'&period={TOTP_PERIOD}'
    )


def hotp(secret_bytes, counter, digits=TOTP_DIGITS):
    msg = struct.pack('>Q', counter)
    digest = hmac.new(secret_bytes, msg, hashlib.sha1).digest()
    offset = digest[-1] & 0x0F
    code_int = struct.unpack('>I', digest[offset:offset + 4])[0] & 0x7FFFFFFF
    return str(code_int % (10 ** digits)).zfill(digits)


def totp_code(raw_secret, at_time=None):
    _, secret_bytes = _decode_secret_bytes(raw_secret)
    if secret_bytes is None:
        raise ValueError('Invalid TOTP secret.')
    now = time.time() if at_time is None else at_time
    step = int(now // TOTP_PERIOD)
    return hotp(secret_bytes, step)


def verify_totp(raw_secret, code, at_time=None, window=1):
    """Verify a 6-digit code within +/- window steps; return matched step or None."""
    _, secret_bytes = _decode_secret_bytes(raw_secret)
    if secret_bytes is None or not isinstance(code, str):
        return None
    normalized_code = re.sub(r'\s+', '', code)
    if not _CODE_RE.fullmatch(normalized_code):
        return None
    now = time.time() if at_time is None else at_time
    current_step = int(now // TOTP_PERIOD)
    matched_step = None
    for delta in range(-window, window + 1):
        step = current_step + delta
        if step < 0:
            continue
        candidate = hotp(secret_bytes, step)
        if hmac.compare_digest(candidate, normalized_code):
            matched_step = step
    return matched_step
