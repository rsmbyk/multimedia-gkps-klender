from datetime import date, datetime, timedelta, timezone as dt_timezone
import html as html_lib
from io import StringIO
import json
import re
import time
from urllib.parse import parse_qs, urlparse
import xml.etree.ElementTree as ET

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.db import connection
from django.test import Client, RequestFactory, SimpleTestCase, TestCase, override_settings
from django.test.utils import CaptureQueriesContext

from multimedia.app_settings import activity, formatting, qr, totp
from multimedia.app_settings.models import ActivityAction, ActivityLog, ActivityObjectType
from multimedia.bible import models as bible_models
from multimedia.songs import models as song_models
from multimedia.tatib import models as tatib_models

# RFC 6238 test secret ("12345678901234567890" -> 20 bytes)
RFC_SECRET = 'GEZDGNBVGY3TQOJQGEZDGNBVGY3TQOJQ'

# ISO/IEC 18004 Table C.1 masked BCH(15, 5) format strings for ECC Level M (0b00)
_ISO18004_FORMAT_M = {
    0: 0x5412,
    1: 0x5125,
    2: 0x5E7C,
    3: 0x5B4B,
    4: 0x45F9,
    5: 0x40CE,
    6: 0x4F97,
    7: 0x4AA0,
}

# ISO/IEC 18004 Figure 25 top-left perimeter format coordinates, MSB-first (bit 14 -> bit 0)
_FORMAT_COORDS_TL = (
    (8, 0), (8, 1), (8, 2), (8, 3), (8, 4), (8, 5), (8, 7), (8, 8),
    (7, 8), (5, 8), (4, 8), (3, 8), (2, 8), (1, 8), (0, 8),
)


def _format_coords_split(dim):
    """ISO/IEC 18004 Figure 25 split format coordinates, MSB-first (bit 14 -> bit 0)."""
    return (
        (dim - 1, 8), (dim - 2, 8), (dim - 3, 8), (dim - 4, 8),
        (dim - 5, 8), (dim - 6, 8), (dim - 7, 8),
        (8, dim - 8), (8, dim - 7), (8, dim - 6), (8, dim - 5),
        (8, dim - 4), (8, dim - 3), (8, dim - 2), (8, dim - 1),
    )


def _read_format_copies(matrix):
    """Read both ISO/IEC 18004 Figure 25 15-bit format strips MSB-first."""
    dim = len(matrix)
    fmt_tl = 0
    for r, c in _FORMAT_COORDS_TL:
        fmt_tl = (fmt_tl << 1) | (1 if matrix[r][c] else 0)
    fmt_split = 0
    for r, c in _format_coords_split(dim):
        fmt_split = (fmt_split << 1) | (1 if matrix[r][c] else 0)
    return fmt_tl, fmt_split


def _gf_eval(poly_bytes, alpha_exp):
    """Evaluate polynomial sum(c * alpha^(power * alpha_exp)) in GF(256)."""
    val = 0
    exp_tbl, log_tbl = qr._GF_EXP, qr._GF_LOG
    for byte in poly_bytes:
        val = (val ^ 0) if val == 0 else exp_tbl[log_tbl[val] + alpha_exp]
        val ^= byte
    return val


def _decode_svg_qr(svg_text):
    """Independent ISO/IEC 18004 SVG raster parser + Reed-Solomon syndrome verifier."""
    root = ET.fromstring(svg_text)
    view_box = [int(v) for v in root.attrib['viewBox'].split()]
    total = view_box[2]
    bitmap = [[False] * total for _ in range(total)]
    for child in root:
        if child.tag.endswith('path'):
            for x_s, y_s, w_s in re.findall(r'M(\d+),(\d+)h(\d+)v1h-\d+z', child.attrib['d']):
                x, y, w = int(x_s), int(y_s), int(w_s)
                for dx in range(w):
                    bitmap[y][x + dx] = True

    quiet = 4
    for r in range(total):
        for c in range(total):
            if r < quiet or r >= total - quiet or c < quiet or c >= total - quiet:
                assert not bitmap[r][c], f'Non-white quiet-zone pixel at ({r}, {c})'

    dim = total - 2 * quiet
    version = (dim - 17) // 4
    assert 17 + 4 * version == dim
    matrix = [[bitmap[r + quiet][c + quiet] for c in range(dim)] for r in range(dim)]

    assert matrix[dim - 8][8] is True, f'Fixed dark module at ({dim - 8}, 8) must be dark'

    # Verify both ISO/IEC 18004 Figure 25 format copies MSB-first against Table C.1
    fmt_tl, fmt_split = _read_format_copies(matrix)
    assert fmt_tl == fmt_split, f'Format copies disagree: {fmt_tl:#017b} != {fmt_split:#017b}'
    fmt_unmasked = fmt_tl ^ 0x5412
    rem = fmt_unmasked
    while rem.bit_length() >= 11:
        rem ^= 0x537 << (rem.bit_length() - 11)
    assert rem == 0, f'Format BCH check failed: {rem}'
    ecc_bits = (fmt_unmasked >> 13) & 0b11
    mask_id = (fmt_unmasked >> 10) & 0b111
    assert ecc_bits == 0b00
    assert fmt_tl == _ISO18004_FORMAT_M[mask_id]

    # Verify BCH(18, 6) version bits if V >= 7
    if version >= 7:
        ver_raw = 0
        for i in range(18):
            r = i // 3
            c = dim - 11 + (i % 3)
            ver_raw |= (1 if matrix[r][c] else 0) << i
        rem = ver_raw
        while rem.bit_length() >= 13:
            rem ^= 0x1F25 << (rem.bit_length() - 13)
        assert rem == 0 and (ver_raw >> 12) == version

    _, reserved = qr._build_base_matrix(version)
    bits = []
    direction = -1
    col = dim - 1
    while col > 0:
        if col == 6:
            col -= 1
        row = (dim - 1) if direction == -1 else 0
        while 0 <= row < dim:
            for dx in (0, -1):
                c = col + dx
                if not reserved[row][c]:
                    val = matrix[row][c]
                    if qr._mask_condition(mask_id, row, c):
                        val = not val
                    bits.append(1 if val else 0)
            row += direction
        direction *= -1
        col -= 2

    data_cw_total, group_specs, _ = qr._VERSION_SPECS_M[version]
    ecc_cw_per_block = group_specs[0][2]
    total_cw = sum(cnt * (dcw + ecw) for cnt, dcw, ecw in group_specs)
    codewords = []
    for i in range(total_cw):
        val = 0
        for b in bits[i * 8:(i + 1) * 8]:
            val = (val << 1) | b
        codewords.append(val)

    block_defs = []
    for cnt, dcw, ecw in group_specs:
        for _ in range(cnt):
            block_defs.append([dcw, ecw, []])
    idx = 0
    max_data = max(b[0] for b in block_defs)
    for col_i in range(max_data):
        for b in block_defs:
            if col_i < b[0]:
                b[2].append(codewords[idx])
                idx += 1
    max_ecc = max(b[1] for b in block_defs)
    for col_i in range(max_ecc):
        for b in block_defs:
            if col_i < b[1]:
                b[2].append(codewords[idx])
                idx += 1

    data_bytes_out = []
    for dcw, ecw, blk in block_defs:
        for power in range(ecw):
            assert _gf_eval(blk, power) == 0, f'Reed-Solomon syndrome non-zero at root {power}'
        data_bytes_out.extend(blk[:dcw])

    bitstream = []
    for byte in data_bytes_out:
        for shift in range(7, -1, -1):
            bitstream.append((byte >> shift) & 1)

    def read_bits(offset, n):
        out = 0
        for j in range(n):
            out = (out << 1) | bitstream[offset + j]
        return out

    mode = read_bits(0, 4)
    assert mode == 0b0100
    count_bits = 8 if version <= 9 else 16
    length = read_bits(4, count_bits)
    pos = 4 + count_bits
    payload = bytes(read_bits(pos + 8 * i, 8) for i in range(length))
    return payload.decode('utf-8')


class TotpAndQrTests(SimpleTestCase):
    def test_totp_verify_accepts_valid_current_and_adjacent_steps(self):
        # RFC 6238 Appendix B SHA-1 vector at t=59s is 94287082 -> 6 digits = 287082
        expected = totp.totp_code(RFC_SECRET, at_time=59)
        self.assertEqual(expected, '287082')
        self.assertEqual(totp.verify_totp(RFC_SECRET, '287082', at_time=59), 1)
        # Adjacent -1 step allowed (t=89s -> step 2 checking step 1 code)
        self.assertEqual(totp.verify_totp(RFC_SECRET, '287082', at_time=89), 1)
        # Adjacent +1 step allowed (t=29s -> step 0 checking step 1 code)
        self.assertEqual(totp.verify_totp(RFC_SECRET, '287082', at_time=29), 1)
        # Outside +/-1 step rejected
        self.assertIsNone(totp.verify_totp(RFC_SECRET, '287082', at_time=120))
        # Whitespace inside input ignored; bad digits rejected
        self.assertEqual(totp.verify_totp(RFC_SECRET, ' 287 082 ', at_time=59), 1)
        self.assertIsNone(totp.verify_totp(RFC_SECRET, '000000', at_time=59))

    def test_totp_verify_fails_closed_when_secret_unset_or_malformed(self):
        for bad_secret in ('', '   ', 'NOTVALID!1', 'AAAA', 'MFRGGZDFMZTWQ==='):
            self.assertFalse(totp.is_totp_configured(bad_secret))
            self.assertIsNone(totp.totp_fingerprint(bad_secret))
            self.assertIsNone(totp.verify_totp(bad_secret, '000000', at_time=59))

    def test_build_otpauth_uri_default_uses_single_label_without_suffix_or_issuer_param(self):
        self.assertEqual(totp.DEFAULT_ISSUER, 'Multimedia GKPS Klender')
        self.assertEqual(totp.DEFAULT_ACCOUNT, '')
        uri = totp.build_otpauth_uri(RFC_SECRET)
        self.assertEqual(
            uri,
            f'otpauth://totp/Multimedia%20GKPS%20Klender?secret={RFC_SECRET}&algorithm=SHA1&digits=6&period=30',
        )
        self.assertNotIn(':settings', uri)
        self.assertNotIn('&issuer=', uri)

    def test_build_otpauth_uri_handles_overrides_escaping_and_empty_labels(self):
        # Explicit issuer + account
        self.assertEqual(
            totp.build_otpauth_uri(RFC_SECRET, account='owner', issuer='GKPS Klender Service'),
            f'otpauth://totp/GKPS%20Klender%20Service:owner?secret={RFC_SECRET}&issuer=GKPS%20Klender%20Service&algorithm=SHA1&digits=6&period=30',
        )
        # Whitespace trimming
        self.assertEqual(
            totp.build_otpauth_uri(RFC_SECRET, account='  owner  ', issuer='  GKPS  '),
            f'otpauth://totp/GKPS:owner?secret={RFC_SECRET}&issuer=GKPS&algorithm=SHA1&digits=6&period=30',
        )
        # Issuer-only (blank/whitespace account)
        self.assertEqual(
            totp.build_otpauth_uri(RFC_SECRET, account='   ', issuer='  Multimedia GKPS Klender  '),
            f'otpauth://totp/Multimedia%20GKPS%20Klender?secret={RFC_SECRET}&algorithm=SHA1&digits=6&period=30',
        )
        # Account-only (empty/whitespace/None issuer)
        for blank_issuer in ('', '   ', None):
            self.assertEqual(
                totp.build_otpauth_uri(RFC_SECRET, account='Multimedia GKPS Klender', issuer=blank_issuer),
                f'otpauth://totp/Multimedia%20GKPS%20Klender?secret={RFC_SECRET}&algorithm=SHA1&digits=6&period=30',
            )
        # Reserved URI characters ':' and '/' escaped with safe=''
        self.assertEqual(
            totp.build_otpauth_uri(RFC_SECRET, account='', issuer='GKPS:Klender/Main'),
            f'otpauth://totp/GKPS%3AKlender%2FMain?secret={RFC_SECRET}&algorithm=SHA1&digits=6&period=30',
        )
        self.assertEqual(
            totp.build_otpauth_uri(RFC_SECRET, account='a/b:c', issuer='X/Y:Z'),
            f'otpauth://totp/X%2FY%3AZ:a%2Fb%3Ac?secret={RFC_SECRET}&issuer=X%2FY%3AZ&algorithm=SHA1&digits=6&period=30',
        )
        # Both empty/whitespace/None fail closed
        for bad_issuer, bad_account in (('', ''), ('   ', '  '), (None, None), ('', None), (None, '   ')):
            with self.assertRaises(ValueError):
                totp.build_otpauth_uri(RFC_SECRET, account=bad_account, issuer=bad_issuer)

    def test_totp_generate_secret_and_management_command_output(self):
        secret = totp.generate_secret()
        self.assertEqual(len(secret), 32)
        self.assertTrue(totp.is_totp_configured(secret))
        self.assertEqual(len(totp.format_manual_key(secret).split()), 8)

        out = StringIO()
        call_command('generate_settings_totp', stdout=out)
        output = out.getvalue()
        self.assertIn('APP_SETTINGS_TOTP_SECRET=', output)
        self.assertIn('otpauth://totp/', output)
        match = re.search(r'APP_SETTINGS_TOTP_SECRET=([A-Z2-7]{32})', output)
        self.assertIsNotNone(match)
        self.assertIn(f'secret={match.group(1)}', output)
        self.assertIn(
            f'Provisioning URI: otpauth://totp/Multimedia%20GKPS%20Klender?secret={match.group(1)}&algorithm=SHA1&digits=6&period=30',
            output,
        )
        self.assertNotIn(':settings', output)
        self.assertNotIn('&issuer=', output)

        out_custom = StringIO()
        call_command('generate_settings_totp', '--issuer', 'GKPS Klender Service', '--label', 'owner', stdout=out_custom)
        custom_output = out_custom.getvalue()
        custom_match = re.search(r'APP_SETTINGS_TOTP_SECRET=([A-Z2-7]{32})', custom_output)
        self.assertIsNotNone(custom_match)
        self.assertIn(
            f'Provisioning URI: otpauth://totp/GKPS%20Klender%20Service:owner?secret={custom_match.group(1)}&issuer=GKPS%20Klender%20Service&algorithm=SHA1&digits=6&period=30',
            custom_output,
        )

    def test_qr_svg_round_trip_encodes_valid_iso18004_matrix(self):
        for uri in (
            totp.build_otpauth_uri(RFC_SECRET),
            totp.build_otpauth_uri(totp.generate_secret(), account='owner', issuer='GKPS Klender Service'),
        ):
            svg_markup = qr.render_qr_svg(uri, size_px=192)
            self.assertIn('width="192"', svg_markup)
            self.assertIn('height="192"', svg_markup)
            self.assertIn('fill="#FFFFFF"', svg_markup)
            self.assertIn('fill="#111111"', svg_markup)
            self.assertEqual(_decode_svg_qr(svg_markup), uri)

    def test_qr_format_bits_match_iso18004_table_c1_for_all_masks(self):
        for version in (1, 7, 9):
            for mask_id, expected_fmt in _ISO18004_FORMAT_M.items():
                modules, _ = qr._build_base_matrix(version)
                qr._apply_format_bits(modules, version, mask_id)
                fmt_tl, fmt_split = _read_format_copies(modules)
                self.assertEqual(fmt_tl, expected_fmt, f'V{version} mask {mask_id} TL mismatch')
                self.assertEqual(fmt_split, expected_fmt, f'V{version} mask {mask_id} split mismatch')

    def test_qr_format_bits_preserve_dark_module_for_all_masks(self):
        for version in range(1, 11):
            for mask_id, expected_fmt in _ISO18004_FORMAT_M.items():
                modules, _ = qr._build_base_matrix(version)
                size = len(modules)
                qr._apply_format_bits(modules, version, mask_id)
                self.assertTrue(modules[size - 8][8], f'V{version} mask {mask_id} cleared dark module')
                bit7 = bool((expected_fmt >> 7) & 1)
                self.assertEqual(modules[8][8], bit7, f'V{version} mask {mask_id} TL bit 7 mismatch')
                self.assertEqual(modules[8][size - 8], bit7, f'V{version} mask {mask_id} split bit 7 mismatch')

    def test_qr_svg_round_trip_across_versions_1_to_10(self):
        version_payloads = [
            (1, 'hello'),
            (2, 'https://example.com/hello'),
            (3, 'X' * 35),
            (4, 'A' * 55),
            (5, 'Y' * 75),
            (6, 'Z' * 95),
            (7, totp.build_otpauth_uri('JBSWY3DPEHPK3PXPJBSWY3DPEHPK3PXP')),
            (8, 'C' * 140),
            (9, totp.build_otpauth_uri('JBSWY3DPEHPK3PXPJBSWY3DPEHPK3PXP', account='settings')),
            (10, 'D' * 200),
        ]
        for expected_version, text in version_payloads:
            svg_markup = qr.render_qr_svg(text)
            root = ET.fromstring(svg_markup)
            total = int(root.attrib['viewBox'].split()[2])
            self.assertEqual((total - 8 - 17) // 4, expected_version)
            self.assertEqual(_decode_svg_qr(svg_markup), text)

        utf8_text = 'GKPS Klender — Ibadah & Kidung ♫'
        self.assertEqual(_decode_svg_qr(qr.render_qr_svg(utf8_text)), utf8_text)

    def test_qr_capacity_limit_raises_value_error(self):
        max_payload = 'M' * 213
        self.assertEqual(_decode_svg_qr(qr.render_qr_svg(max_payload)), max_payload)
        with self.assertRaises(ValueError):
            qr.render_qr_svg('M' * 214)

    def test_qr_svg_decoder_rejects_broken_format_or_dark_module(self):
        def render_matrix_svg(matrix, quiet_modules=4):
            dim = len(matrix)
            total = dim + 2 * quiet_modules
            commands = []
            for r, row in enumerate(matrix):
                c = 0
                while c < dim:
                    if not row[c]:
                        c += 1
                        continue
                    start = c
                    while c < dim and row[c]:
                        c += 1
                    commands.append(f'M{start + quiet_modules},{r + quiet_modules}h{c - start}v1h-{c - start}z')
            return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {total} {total}"><path d="{"".join(commands)}"/></svg>'

        base = qr.encode_qr_matrix('hello')
        dim = len(base)

        # 1. Bit-reversed format strips (the spec 298 defect)
        reversed_mat = [row[:] for row in base]
        fmt_tl, _ = _read_format_copies(base)
        for idx in range(15):
            bit = bool((fmt_tl >> idx) & 1)
            r1, c1 = _FORMAT_COORDS_TL[idx]
            r2, c2 = _format_coords_split(dim)[idx]
            reversed_mat[r1][c1] = bit
            reversed_mat[r2][c2] = bit
        with self.assertRaises(AssertionError):
            _decode_svg_qr(render_matrix_svg(reversed_mat))

        # 2. Split-copy mismatch at (8, dim - 8)
        split_broken = [row[:] for row in base]
        split_broken[8][dim - 8] = not split_broken[8][dim - 8]
        with self.assertRaises(AssertionError):
            _decode_svg_qr(render_matrix_svg(split_broken))

        # 3. Cleared dark module at (dim - 8, 8)
        dark_cleared = [row[:] for row in base]
        dark_cleared[dim - 8][8] = False
        with self.assertRaises(AssertionError):
            _decode_svg_qr(render_matrix_svg(dark_cleared))


@override_settings(
    STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage',
    APP_SETTINGS_TOTP_SECRET=RFC_SECRET,
)
@override_settings(ALLOWED_HOSTS=['*'])
class SettingsAuthTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        User = get_user_model()
        cls.owner = User.objects.create_superuser(
            username='site-owner', email='owner@example.com', password='correct-owner-pass')
        cls.staff = User.objects.create_user(
            username='staff-member', password='staff-pass', is_staff=True, is_superuser=False)

    def test_unauthenticated_get_settings_renders_minimal_totp_signin_without_internal_terms(self):
        resp = self.client.get('/settings/')
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp['Cache-Control'], 'no-store')
        self.assertEqual(resp['X-Robots-Tag'], 'noindex, nofollow')
        html = resp.content.decode('utf-8')
        self.assertIn('<meta name="robots" content="noindex, nofollow">', html)
        self.assertIn('Authentication code', html)
        self.assertIn('Sign in with password', html)
        self.assertNotIn('superuser', html.lower())
        self.assertNotIn('django', html.lower())

    def test_unauthenticated_subpage_get_redirects_and_writes_reject(self):
        for path in (
            '/settings/general/',
            '/settings/bible-translations/',
            '/settings/hymn-books/',
            '/settings/activity-logs/',
            '/settings/security/',
        ):
            resp = self.client.get(path)
            self.assertEqual(resp.status_code, 302, path)
            self.assertEqual(resp['Location'], '/settings/')
            self.assertEqual(resp['Cache-Control'], 'no-store')
            self.assertEqual(resp['X-Robots-Tag'], 'noindex, nofollow')
        for write_path in ('/settings/logout/', '/settings/security/totp-qr/'):
            resp = self.client.post(write_path)
            self.assertEqual(resp.status_code, 403, write_path)

    def test_totp_login_establishes_owner_session_and_blocks_step_replay(self):
        code = totp.totp_code(RFC_SECRET, at_time=time.time())
        resp = self.client.post('/settings/', {'mode': 'totp', 'code': code})
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(resp['Location'], '/settings/general/')
        self.assertEqual(self.client.get('/settings/general/').status_code, 200)

        self.client.post('/settings/logout/')
        replay = self.client.post('/settings/', {'mode': 'totp', 'code': code})
        self.assertEqual(replay.status_code, 200)
        self.assertContains(replay, 'Invalid code. Please try again.')
        self.assertEqual(self.client.get('/settings/general/').status_code, 302)

    @override_settings(APP_SETTINGS_TOTP_SECRET='')
    def test_superuser_password_fallback_works_even_when_totp_secret_unset(self):
        resp = self.client.post('/settings/', {
            'mode': 'password',
            'username': 'site-owner',
            'password': 'correct-owner-pass',
        })
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(resp['Location'], '/settings/general/')
        self.assertEqual(self.client.get('/settings/general/').status_code, 200)

    def test_non_superuser_ordinary_django_login_and_invalid_credentials_rejected(self):
        staff_resp = self.client.post('/settings/', {
            'mode': 'password',
            'username': 'staff-member',
            'password': 'staff-pass',
        })
        self.assertEqual(staff_resp.status_code, 200)
        self.assertContains(staff_resp, 'Invalid credentials. Please try again.')
        self.assertNotIn('superuser', staff_resp.content.decode('utf-8').lower())

        bad_totp = self.client.post('/settings/', {'mode': 'totp', 'code': '000000'})
        self.assertEqual(bad_totp.status_code, 200)
        self.assertContains(bad_totp, 'Invalid code. Please try again.')

        # Pre-existing ordinary Django login never grants /settings/ access
        self.client.force_login(self.owner)
        self.assertEqual(self.client.get('/settings/general/').status_code, 302)

    def test_shared_rate_limit_blocks_repeated_totp_and_password_failures(self):
        ip = '198.51.100.44'
        for i in range(4):
            payload = (
                {'mode': 'totp', 'code': '000000'}
                if i % 2 == 0
                else {'mode': 'password', 'username': 'site-owner', 'password': 'wrong'}
            )
            resp = self.client.post('/settings/', payload, REMOTE_ADDR=ip)
            self.assertEqual(resp.status_code, 200)

        locked = self.client.post(
            '/settings/', {'mode': 'totp', 'code': '000000'}, REMOTE_ADDR=ip)
        self.assertEqual(locked.status_code, 429)
        self.assertContains(locked, 'Too many attempts. Try again in a few minutes.', status_code=429)

        # Even valid password credentials fail while rate-limited
        blocked_valid = self.client.post('/settings/', {
            'mode': 'password',
            'username': 'site-owner',
            'password': 'correct-owner-pass',
        }, REMOTE_ADDR=ip)
        self.assertEqual(blocked_valid.status_code, 429)

    @override_settings(MAINTENANCE_MODE=True)
    def test_settings_remains_accessible_under_maintenance_mode(self):
        self.assertEqual(self.client.get('/').status_code, 503)
        status_payload = json.loads(self.client.get('/status').content)
        self.assertTrue(status_payload['maintenance'])
        self.assertEqual(self.client.get('/settings/').status_code, 200)
        code = totp.totp_code(RFC_SECRET, at_time=time.time())
        resp = self.client.post('/settings/', {'mode': 'totp', 'code': code})
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(self.client.get('/settings/general/').status_code, 200)

    def test_csrf_enforced_and_proxy_https_origin_accepted(self):
        csrf_client = Client(enforce_csrf_checks=True)
        host = 'settings.example.org'
        no_csrf = csrf_client.post('/settings/', {
            'mode': 'password',
            'username': 'site-owner',
            'password': 'correct-owner-pass',
        }, HTTP_HOST=host)
        self.assertEqual(no_csrf.status_code, 403)

        page = csrf_client.get('/settings/', HTTP_HOST=host, HTTP_X_FORWARDED_PROTO='https')
        self.assertEqual(page.status_code, 200)
        token = csrf_client.cookies['csrftoken'].value
        ok = csrf_client.post(
            '/settings/',
            {
                'csrfmiddlewaretoken': token,
                'mode': 'password',
                'username': 'site-owner',
                'password': 'correct-owner-pass',
            },
            HTTP_HOST=host,
            HTTP_X_FORWARDED_PROTO='https',
            HTTP_ORIGIN=f'https://{host}',
            HTTP_REFERER=f'https://{host}/settings/',
        )
        self.assertEqual(ok.status_code, 302)
        self.assertEqual(ok['Location'], '/settings/general/')


@override_settings(
    STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage',
    APP_SETTINGS_TOTP_SECRET=RFC_SECRET,
)
class SettingsVisibilityAndAdminRemovalTests(TestCase):
    def _sign_in_owner(self):
        code = totp.totp_code(RFC_SECRET, at_time=time.time())
        resp = self.client.post('/settings/', {'mode': 'totp', 'code': code})
        self.assertEqual(resp.status_code, 302)

    def test_settings_never_exposed_in_public_ui_robots_or_sitemap(self):
        home = self.client.get('/')
        self.assertEqual(home.status_code, 200)
        self.assertNotIn('/settings', home.content.decode('utf-8'))

        with override_settings(SITE_INDEXABLE=False):
            robots_off = self.client.get('/robots.txt').content.decode('utf-8')
            self.assertNotIn('/settings', robots_off)
            self.assertEqual(self.client.get('/sitemap.xml').status_code, 404)

        with override_settings(SITE_INDEXABLE=True):
            robots_on = self.client.get('/robots.txt').content.decode('utf-8')
            sitemap = self.client.get('/sitemap.xml').content.decode('utf-8')
            self.assertNotIn('/settings', robots_on)
            self.assertIn('Disallow: /admin/', robots_on)
            self.assertNotIn('/settings', sitemap)

    def test_every_settings_and_qr_response_carries_nostore_and_noindex(self):
        signin_resp = self.client.get('/settings/')
        self.assertEqual(signin_resp['Cache-Control'], 'no-store')
        self.assertEqual(signin_resp['X-Robots-Tag'], 'noindex, nofollow')
        self.assertIn('<meta name="robots" content="noindex, nofollow">', signin_resp.content.decode('utf-8'))

        put_resp = self.client.put('/settings/')
        self.assertEqual(put_resp.status_code, 405)
        self.assertEqual(put_resp['Cache-Control'], 'no-store')
        self.assertEqual(put_resp['X-Robots-Tag'], 'noindex, nofollow')

        self._sign_in_owner()
        for path in (
            '/settings/general/',
            '/settings/bible-translations/',
            '/settings/hymn-books/',
            '/settings/activity-logs/',
            '/settings/security/',
        ):
            resp = self.client.get(path)
            self.assertEqual(resp['Cache-Control'], 'no-store', path)
            self.assertEqual(resp['X-Robots-Tag'], 'noindex, nofollow', path)

        qr_get = self.client.get('/settings/security/totp-qr/')
        self.assertEqual(qr_get.status_code, 405)
        self.assertEqual(qr_get['Cache-Control'], 'no-store')
        self.assertEqual(qr_get['X-Robots-Tag'], 'noindex, nofollow')

        qr_post = self.client.post('/settings/security/totp-qr/')
        self.assertEqual(qr_post['Cache-Control'], 'no-store')
        self.assertEqual(qr_post['X-Robots-Tag'], 'noindex, nofollow')

        logout_resp = self.client.post('/settings/logout/')
        self.assertEqual(logout_resp.status_code, 302)
        self.assertEqual(logout_resp['Cache-Control'], 'no-store')
        self.assertEqual(logout_resp['X-Robots-Tag'], 'noindex, nofollow')

    @override_settings(DEBUG=False)
    def test_unmatched_settings_paths_and_django_admin_return_custom_404(self):
        for path in ('/admin/', '/admin/login/', '/admin/songs/book/', '/settings/nonexistent/', '/settings/general/extra/'):
            html_resp = self.client.get(path, HTTP_ACCEPT='text/html')
            self.assertEqual(html_resp.status_code, 404, path)
            html = html_resp.content.decode('utf-8')
            self.assertIn('404', html)
            self.assertNotIn('settings', html.lower())

            json_resp = self.client.get(path)
            self.assertEqual(json_resp.status_code, 404, path)
            self.assertEqual(json.loads(json_resp.content)['detail'], 'Not found.')


@override_settings(
    STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage',
    APP_SETTINGS_TOTP_SECRET=RFC_SECRET,
)
@override_settings(ALLOWED_HOSTS=['*'])
class SettingsSessionLifecycleTests(TestCase):
    def _sign_in_totp(self, client=None):
        c = client or self.client
        code = totp.totp_code(RFC_SECRET, at_time=time.time())
        resp = c.post('/settings/', {'mode': 'totp', 'code': code})
        self.assertEqual(resp.status_code, 302)
        return resp

    def test_logout_requires_csrf_post_clears_owner_session_and_redirects(self):
        self._sign_in_totp()
        self.assertEqual(self.client.get('/settings/logout/').status_code, 405)

        csrf_client = Client(enforce_csrf_checks=True)
        host = 'settings.example.org'
        page = csrf_client.get('/settings/', HTTP_HOST=host)
        token = page.cookies['csrftoken'].value
        User = get_user_model()
        User.objects.create_superuser(username='csrf-owner', password='pw')
        login_resp = csrf_client.post('/settings/', {
            'csrfmiddlewaretoken': token,
            'mode': 'password',
            'username': 'csrf-owner',
            'password': 'pw',
        }, HTTP_HOST=host)
        self.assertEqual(login_resp.status_code, 302)

        no_csrf = csrf_client.post('/settings/logout/', HTTP_HOST=host)
        self.assertEqual(no_csrf.status_code, 403)
        self.assertEqual(csrf_client.get('/settings/general/', HTTP_HOST=host).status_code, 200)

        token_after = csrf_client.cookies['csrftoken'].value
        out = csrf_client.post(
            '/settings/logout/',
            {'csrfmiddlewaretoken': token_after},
            HTTP_HOST=host,
        )
        self.assertEqual(out.status_code, 302)
        self.assertEqual(out['Location'], '/settings/')
        self.assertEqual(csrf_client.get('/settings/general/', HTTP_HOST=host).status_code, 302)

    def test_session_expires_on_24h_inactivity_and_sets_browser_close_cookie(self):
        resp = self._sign_in_totp()
        session = self.client.session
        self.assertTrue(session.get_expire_at_browser_close())
        cookie = resp.cookies.get('sessionid')
        self.assertIsNotNone(cookie)
        self.assertEqual(cookie['expires'], '')
        self.assertTrue(cookie['httponly'])

        payload = dict(session['app_settings_owner'])
        payload['last_activity_at'] = int(time.time()) - (24 * 60 * 60 + 5)
        session['app_settings_owner'] = payload
        session.save()

        expired = self.client.get('/settings/general/')
        self.assertEqual(expired.status_code, 302)
        self.assertEqual(expired['Location'], '/settings/')

    def test_totp_secret_rotation_immediately_invalidates_totp_sessions(self):
        self._sign_in_totp()
        self.assertEqual(self.client.get('/settings/general/').status_code, 200)

        with override_settings(APP_SETTINGS_TOTP_SECRET=totp.generate_secret()):
            rotated = self.client.get('/settings/general/')
            self.assertEqual(rotated.status_code, 302)
            self.assertEqual(rotated['Location'], '/settings/')

    def test_password_change_or_superuser_revocation_invalidates_password_sessions(self):
        User = get_user_model()
        owner_a = User.objects.create_superuser(username='owner-a', password='old-password')
        resp = self.client.post('/settings/', {
            'mode': 'password', 'username': 'owner-a', 'password': 'old-password',
        })
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(self.client.get('/settings/general/').status_code, 200)

        owner_a.set_password('new-password')
        owner_a.save()
        self.assertEqual(self.client.get('/settings/general/').status_code, 302)

        owner_b = User.objects.create_superuser(username='owner-b', password='pw-b')
        self.assertEqual(self.client.post('/settings/', {
            'mode': 'password', 'username': 'owner-b', 'password': 'pw-b',
        }).status_code, 302)
        owner_b.is_superuser = False
        owner_b.save()
        self.assertEqual(self.client.get('/settings/general/').status_code, 302)

        owner_c = User.objects.create_superuser(username='owner-c', password='pw-c')
        self.assertEqual(self.client.post('/settings/', {
            'mode': 'password', 'username': 'owner-c', 'password': 'pw-c',
        }).status_code, 302)
        owner_c.is_active = False
        owner_c.save()
        self.assertEqual(self.client.get('/settings/general/').status_code, 302)


@override_settings(
    STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage',
    APP_SETTINGS_TOTP_SECRET=RFC_SECRET,
)
@override_settings(ALLOWED_HOSTS=['*'])
class SettingsDirectoryAndSecurityTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        User = get_user_model()
        cls.owner = User.objects.create_superuser(username='dir-owner', password='dir-password')

    def _sign_in_totp(self):
        code = totp.totp_code(RFC_SECRET, at_time=time.time())
        resp = self.client.post('/settings/', {'mode': 'totp', 'code': code})
        self.assertEqual(resp.status_code, 302)

    def _sign_in_password(self):
        resp = self.client.post('/settings/', {
            'mode': 'password', 'username': 'dir-owner', 'password': 'dir-password',
        })
        self.assertEqual(resp.status_code, 302)

    def test_general_overview_and_sidebar_order_render_cleanly(self):
        self._sign_in_totp()
        resp = self.client.get('/settings/general/')
        self.assertEqual(resp.status_code, 200)
        html = resp.content.decode('utf-8')
        self.assertIn('<meta name="robots" content="noindex, nofollow">', html)
        self.assertIn('No general settings are configured here yet.', html)
        nav_labels = ['General', 'Bible translations', 'Hymn books', 'Activity logs', 'Security']
        positions = [html.index(f'<span>{label}</span>') for label in nav_labels]
        self.assertEqual(positions, sorted(positions))
        self.assertIn('Sign out', html)
        self.assertIn('/settings/logout/', html)
        self.assertIn('Back to site', html)

    def test_bible_translations_table_sorting_jakarta_dates_and_empty_state(self):
        self._sign_in_totp()
        bible_models.Version.objects.all().delete()
        empty_resp = self.client.get('/settings/bible-translations/')
        self.assertEqual(empty_resp.status_code, 200)
        self.assertContains(empty_resp, 'No Bible translations available yet.')
        self.assertNotContains(empty_resp, '<tbody')

        lang = bible_models.Language.objects.create(name='id')
        sim = bible_models.Version.objects.create(
            lang=lang, name='Bibel', abbreviation='SIM',
            old_testament_label='Padan na Basaia', new_testament_label='Padan na Baru')
        tb = bible_models.Version.objects.create(
            lang=lang, name='Terjemahan Baru', abbreviation='TB',
            old_testament_label='Perjanjian Lama', new_testament_label='Perjanjian Baru')
        bible_models.Version.objects.filter(pk__in=[sim.pk, tb.pk]).update(created_at=None)

        later = bible_models.Version.objects.create(
            lang=lang, name='New Edition Later', abbreviation='',
            old_testament_label='', new_testament_label='')
        earlier = bible_models.Version.objects.create(
            lang=lang, name='New Edition Earlier', abbreviation='NEE',
            old_testament_label='Old', new_testament_label='New')
        bible_models.Version.objects.filter(pk=later.pk).update(
            created_at=datetime(2026, 12, 15, 14, 20, tzinfo=dt_timezone.utc))
        bible_models.Version.objects.filter(pk=earlier.pk).update(
            created_at=datetime(2026, 12, 15, 10, 5, tzinfo=dt_timezone.utc))

        resp = self.client.get('/settings/bible-translations/')
        self.assertEqual(resp.status_code, 200)
        html = resp.content.decode('utf-8')
        for header in ('Name', 'Short code', 'Old Testament', 'New Testament', 'Added'):
            self.assertIn(f'>{header}</th>', html)
        order = [html.index(n) for n in ('Bibel', 'Terjemahan Baru', 'New Edition Earlier', 'New Edition Later')]
        self.assertEqual(order, sorted(order))
        self.assertIn('2026-12-15 17:05', html)
        self.assertIn('2026-12-15 21:20', html)
        self.assertNotIn('2026-12-15 14:20', html)
        tbody_match = re.search(r'<tbody[^>]*>(.*?)</tbody>', html, re.DOTALL)
        self.assertIsNotNone(tbody_match)
        tbody = tbody_match.group(1)
        self.assertNotIn('WIB', tbody)
        self.assertNotIn('UTC', tbody)

    def test_hymn_books_table_active_counts_sorting_jakarta_dates_and_empty_state(self):
        self._sign_in_totp()
        song_models.Book.objects.create(name='Ordinary Book', short_name='OB', is_hymn_book=False)
        deleted_hymn = song_models.Book.objects.create(name='Deleted Hymn', short_name='DH', is_hymn_book=True)
        deleted_hymn.soft_delete()

        empty_resp = self.client.get('/settings/hymn-books/')
        self.assertEqual(empty_resp.status_code, 200)
        self.assertContains(empty_resp, 'No hymn books available yet.')
        self.assertNotContains(empty_resp, '<tbody')

        pkj = song_models.Book.objects.create(
            name='Pelengkap Kidung Jemaat', short_name='PKJ', is_hymn_book=True)
        nkb = song_models.Book.objects.create(
            name='Nyanyikanlah Kidung Baru', short_name='NKB', is_hymn_book=True)
        song_models.Book.objects.filter(pk__in=[pkj.pk, nkb.pk]).update(created_at=None)

        s_active = song_models.Song.objects.create(book=pkj, number=1, title='Active Song')
        s_deleted = song_models.Song.objects.create(book=pkj, number=2, title='Deleted Song')
        song_models.Verse.objects.create(song=s_active, number=1, lyric='v1')
        song_models.Verse.objects.create(song=s_active, number=2, lyric='v2')
        v_deleted = song_models.Verse.objects.create(song=s_active, number=3, lyric='v3')
        v_deleted.soft_delete()
        song_models.Verse.objects.create(song=s_deleted, number=1, lyric='deleted song verse')
        s_deleted.soft_delete()

        newer = song_models.Book.objects.create(
            name='New Hymn Book', short_name='NHB', is_hymn_book=True)
        song_models.Book.objects.filter(pk=newer.pk).update(
            created_at=datetime(2026, 12, 15, 14, 35, tzinfo=dt_timezone.utc))

        resp = self.client.get('/settings/hymn-books/')
        self.assertEqual(resp.status_code, 200)
        html = resp.content.decode('utf-8')
        self.assertNotIn('Ordinary Book', html)
        self.assertNotIn('Deleted Hymn', html)
        order = [html.index(n) for n in ('Pelengkap Kidung Jemaat', 'Nyanyikanlah Kidung Baru', 'New Hymn Book')]
        self.assertEqual(order, sorted(order))
        self.assertIn('2026-12-15 21:35', html)
        tbody_match = re.search(r'<tbody[^>]*>(.*?)</tbody>', html, re.DOTALL)
        self.assertIsNotNone(tbody_match)
        tbody = tbody_match.group(1)
        self.assertNotIn('WIB', tbody)
        self.assertNotIn('UTC', tbody)

        # PKJ row should show 1 active song and 2 active verses (excluding deleted song's verse & deleted verse)
        pkj_row = re.search(r'<tr[^>]*>.*?Pelengkap Kidung Jemaat.*?</tr>', tbody, re.DOTALL)
        self.assertIsNotNone(pkj_row)
        nums = re.findall(r'class="settings-table__num"[^>]*>(\d+)<', pkj_row.group(0))
        self.assertEqual(nums, ['1', '2'])

    def test_security_page_and_on_demand_totp_qr_popup_endpoint(self):
        self._sign_in_totp()
        sec = self.client.get('/settings/security/')
        self.assertEqual(sec.status_code, 200)
        html = sec.content.decode('utf-8')
        self.assertIn('Session &amp; authentication', html)
        self.assertIn('Authentication', html)
        self.assertIn('Signed in', html)
        self.assertIn('Last activity', html)
        self.assertNotIn('Session expiry', html)
        self.assertNotIn('Django admin', html)
        session_card = html.split('Session &amp; authentication', 1)[1].split('Authenticator app', 1)[0]
        self.assertNotIn('Sign out', session_card)
        self.assertIn('TOTP status', html)
        self.assertIn('Configured', html)
        self.assertIn('Show QR code', html)
        self.assertNotIn(RFC_SECRET, html)
        self.assertNotIn('otpauth://', html)
        self.assertNotIn('GEZD GNBV', html)

        self.assertEqual(self.client.get('/settings/security/totp-qr/').status_code, 405)
        csrf_client = Client(enforce_csrf_checks=True)
        host = 'settings.example.org'
        signin_get = csrf_client.get('/settings/', HTTP_HOST=host)
        csrf_client.post('/settings/', {
            'csrfmiddlewaretoken': signin_get.cookies['csrftoken'].value,
            'mode': 'password', 'username': 'dir-owner', 'password': 'dir-password',
        }, HTTP_HOST=host)
        no_csrf_qr = csrf_client.post('/settings/security/totp-qr/', HTTP_HOST=host)
        self.assertEqual(no_csrf_qr.status_code, 403)

        qr_resp = self.client.post('/settings/security/totp-qr/')
        self.assertEqual(qr_resp.status_code, 200)
        self.assertEqual(qr_resp['Cache-Control'], 'no-store')
        data = json.loads(qr_resp.content)
        self.assertEqual(data['manual_key'], totp.format_manual_key(RFC_SECRET))
        decoded_uri = _decode_svg_qr(data['svg'])
        self.assertEqual(
            decoded_uri,
            f'otpauth://totp/Multimedia%20GKPS%20Klender?secret={RFC_SECRET}&algorithm=SHA1&digits=6&period=30',
        )
        self.assertNotIn(':settings', decoded_uri)
        self.assertNotIn('&issuer=', decoded_uri)

        # Unconfigured state hides Show QR code & fails closed on POST /totp-qr/
        self.client.post('/settings/logout/')
        with override_settings(APP_SETTINGS_TOTP_SECRET=''):
            self._sign_in_password()
            unconf = self.client.get('/settings/security/')
            self.assertEqual(unconf.status_code, 200)
            unconf_html = unconf.content.decode('utf-8')
            self.assertIn('Not configured', unconf_html)
            self.assertNotIn('id="securityShowQr"', unconf_html)
            self.assertIn('manage.py generate_settings_totp', unconf_html)
            self.assertIn('APP_SETTINGS_TOTP_SECRET', unconf_html)
            fail_qr = self.client.post('/settings/security/totp-qr/')
            self.assertEqual(fail_qr.status_code, 409)
            self.assertNotIn('svg', json.loads(fail_qr.content))


class ActivityLogModelAndIpExtractionTests(TestCase):
    def test_extract_client_ip_prefers_leftmost_valid_xff_with_remote_addr_fallback(self):
        rf = RequestFactory()
        req1 = rf.get('/', HTTP_X_FORWARDED_FOR='203.0.113.42, 10.0.0.1', REMOTE_ADDR='127.0.0.1')
        self.assertEqual(activity.extract_client_ip(req1), '203.0.113.42')

        req2 = rf.get('/', HTTP_X_FORWARDED_FOR='garbage, 2001:db8::5, 198.51.100.2', REMOTE_ADDR='127.0.0.1')
        self.assertEqual(activity.extract_client_ip(req2), '2001:db8::5')

        req3 = rf.get('/', HTTP_X_FORWARDED_FOR='not-an-ip', REMOTE_ADDR='192.0.2.77')
        self.assertEqual(activity.extract_client_ip(req3), '192.0.2.77')

        req4 = rf.get('/', REMOTE_ADDR='198.51.100.88')
        self.assertEqual(activity.extract_client_ip(req4), '198.51.100.88')

        req5 = rf.get('/', HTTP_X_FORWARDED_FOR='invalid', REMOTE_ADDR='also-invalid')
        self.assertIsNone(activity.extract_client_ip(req5))
        self.assertIsNone(activity.extract_client_ip(None))

    def test_activity_log_timestamps_store_utc_and_format_jakarta_without_suffix(self):
        entry = ActivityLog.objects.create(
            object_type=ActivityObjectType.SERVICE,
            action=ActivityAction.CREATE,
            object_id=42,
            object_label='Christmas Eve Service (2026-12-24)',
            ip_address='198.51.100.19',
        )
        utc_dt = datetime(2026, 12, 15, 14, 46, tzinfo=dt_timezone.utc)
        ActivityLog.objects.filter(pk=entry.pk).update(created_at=utc_dt)
        entry.refresh_from_db()

        self.assertEqual(entry.created_at.utcoffset().total_seconds(), 0)
        self.assertEqual((entry.created_at.hour, entry.created_at.minute), (14, 46))
        rendered = formatting.format_jakarta_dt(entry.created_at)
        self.assertEqual(rendered, '2026-12-15 21:46')
        self.assertNotIn('WIB', rendered)
        self.assertNotIn('UTC', rendered)
        self.assertEqual(formatting.format_jakarta_dt(None), '—')


@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class ActivityLogsWebAndApiCaptureTests(TestCase):
    def _xff(self, ip='203.0.113.42'):
        return {'HTTP_X_FORWARDED_FOR': f'{ip}, 10.0.0.1'}

    def test_web_editor_and_verse_writes_log_songbook_song_verse_and_service_events(self):
        # Create, edit songbook
        r_book_new = self.client.post('/editor/songbook/new/save/', {'name': 'Evening Songs'}, **self._xff('203.0.113.10'))
        self.assertEqual(r_book_new.status_code, 200)
        book_id = r_book_new.json()['id']

        r_book_edit = self.client.post(f'/editor/songbook/{book_id}/save/', {'name': 'Evening Worship'}, **self._xff('203.0.113.10'))
        self.assertEqual(r_book_edit.status_code, 200)

        # Create, edit song
        r_song_new = self.client.post('/editor/song/new/save/', {'book': book_id, 'title': 'Light of Grace'}, **self._xff('203.0.113.11'))
        self.assertEqual(r_song_new.status_code, 200)
        song_id = r_song_new.json()['id']

        r_song_edit = self.client.post(f'/editor/song/{song_id}/save/', {'title': 'Light of Eternal Grace'}, **self._xff('203.0.113.11'))
        self.assertEqual(r_song_edit.status_code, 200)

        # Create, edit, reorder, delete verses via verses.py
        r_v1 = self.client.post('/editor/verse/new/save/', {'song': song_id, 'lyric': 'Verse one line'}, **self._xff('203.0.113.12'))
        self.assertEqual(r_v1.status_code, 200)
        v1_id = r_v1.json()['verse']

        r_v2 = self.client.post('/editor/verse/new/save/', {'song': song_id, 'lyric': 'Verse two line'}, **self._xff('203.0.113.12'))
        self.assertEqual(r_v2.status_code, 200)
        v2_id = r_v2.json()['verse']

        r_v1_edit = self.client.post(f'/editor/verse/{v1_id}/save/', {'lyric': 'Verse one updated'}, **self._xff('203.0.113.12'))
        self.assertEqual(r_v1_edit.status_code, 200)

        r_vreorder = self.client.post(
            '/editor/verse/reorder/',
            data=json.dumps({'song': song_id, 'ordered_ids': [v2_id, v1_id]}),
            content_type='application/json',
            **self._xff('203.0.113.13'),
        )
        self.assertEqual(r_vreorder.status_code, 200)

        r_v1_del = self.client.post(f'/editor/verse/{v1_id}/delete/', **self._xff('203.0.113.14'))
        self.assertEqual(r_v1_del.status_code, 200)
        r_v2_del = self.client.post(f'/editor/verse/{v2_id}/delete/', **self._xff('203.0.113.14'))
        self.assertEqual(r_v2_del.status_code, 200)

        # Service + template create, edit, delete via editor_save / editor_delete
        r_svc_new = self.client.post('/editor/tatib/new/save/', {
            'kind': tatib_models.TataIbadahKind.SERVICE,
            'name': 'Sunday Morning',
            'date': '2026-12-20',
        }, **self._xff('198.51.100.5'))
        self.assertEqual(r_svc_new.status_code, 200)
        svc_id = r_svc_new.json()['id']

        r_svc_edit = self.client.post(f'/editor/tatib/{svc_id}/save/', {
            'name': 'Sunday Evening',
            'date': '2026-12-20',
        }, **self._xff('198.51.100.5'))
        self.assertEqual(r_svc_edit.status_code, 200)

        r_tmpl_new = self.client.post('/editor/tatib/new/save/', {
            'kind': tatib_models.TataIbadahKind.TEMPLATE,
            'name': 'Sunday Pattern',
        }, **self._xff('198.51.100.6'))
        self.assertEqual(r_tmpl_new.status_code, 200)
        tmpl_id = r_tmpl_new.json()['id']

        r_svc_del = self.client.post(f'/editor/tatib/{svc_id}/delete/', **self._xff('198.51.100.7'))
        self.assertEqual(r_svc_del.status_code, 200)
        r_tmpl_del = self.client.post(f'/editor/template/{tmpl_id}/delete/', **self._xff('198.51.100.7'))
        self.assertEqual(r_tmpl_del.status_code, 200)
        r_song_del = self.client.post(f'/editor/song/{song_id}/delete/', **self._xff('203.0.113.15'))
        self.assertEqual(r_song_del.status_code, 200)
        r_book_del = self.client.post(f'/editor/songbook/{book_id}/delete/', **self._xff('203.0.113.15'))
        self.assertEqual(r_book_del.status_code, 200)

        logs = list(ActivityLog.objects.order_by('id'))
        self.assertEqual(len(logs), 17)
        tuples = [(row.object_type, row.action, row.object_id, row.ip_address) for row in logs]
        self.assertEqual(tuples, [
            (ActivityObjectType.SONGBOOK, ActivityAction.CREATE, book_id, '203.0.113.10'),
            (ActivityObjectType.SONGBOOK, ActivityAction.EDIT, book_id, '203.0.113.10'),
            (ActivityObjectType.SONG, ActivityAction.CREATE, song_id, '203.0.113.11'),
            (ActivityObjectType.SONG, ActivityAction.EDIT, song_id, '203.0.113.11'),
            (ActivityObjectType.SONG_VERSE, ActivityAction.CREATE, v1_id, '203.0.113.12'),
            (ActivityObjectType.SONG_VERSE, ActivityAction.CREATE, v2_id, '203.0.113.12'),
            (ActivityObjectType.SONG_VERSE, ActivityAction.EDIT, v1_id, '203.0.113.12'),
            (ActivityObjectType.SONG, ActivityAction.EDIT, song_id, '203.0.113.13'),
            (ActivityObjectType.SONG_VERSE, ActivityAction.DELETE, v1_id, '203.0.113.14'),
            (ActivityObjectType.SONG_VERSE, ActivityAction.DELETE, v2_id, '203.0.113.14'),
            (ActivityObjectType.SERVICE, ActivityAction.CREATE, svc_id, '198.51.100.5'),
            (ActivityObjectType.SERVICE, ActivityAction.EDIT, svc_id, '198.51.100.5'),
            (ActivityObjectType.SERVICE, ActivityAction.CREATE, tmpl_id, '198.51.100.6'),
            (ActivityObjectType.SERVICE, ActivityAction.DELETE, svc_id, '198.51.100.7'),
            (ActivityObjectType.SERVICE, ActivityAction.DELETE, tmpl_id, '198.51.100.7'),
            (ActivityObjectType.SONG, ActivityAction.DELETE, song_id, '203.0.113.15'),
            (ActivityObjectType.SONGBOOK, ActivityAction.DELETE, book_id, '203.0.113.15'),
        ])
        self.assertEqual(logs[0].object_label, 'Evening Songs')
        self.assertIn('Light of Eternal Grace · Verse 1', logs[4].object_label)
        self.assertEqual(logs[10].object_label, 'Sunday Morning (2026-12-20)')
        self.assertEqual(logs[12].object_label, 'Sunday Pattern (Template)')

    def test_web_tatib_entries_choices_slots_generate_copy_reorder_and_legacy_items_log_accurately(self):
        tmpl = tatib_models.TataIbadah.objects.create(name='Sunday Pattern')
        legacy_svc = tatib_models.TataIbadah.objects.create(name='Legacy Service', date=date(2026, 12, 20))
        old_item = tatib_models.TataIbadahItem.objects.create(
            tatib=legacy_svc, item_type=tatib_models.TataIbadahItemType.TEXT,
            title='Legacy Call', text='Opening words', order_number=1,
        )

        # Create & edit a top-level TEXT service entry, plus edit screen breaks
        r_e1 = self.client.post(f'/editor/entry/new/save/?tatib={tmpl.pk}', {
            'kind': tatib_models.ServiceEntryKind.TEXT,
            'title': 'Opening Prayer',
            'text': 'Line A\nLine B\nLine C',
            'default_screen_mode': tatib_models.TextScreenMode.MULTI_LINE,
        }, **self._xff('203.0.113.20'))
        self.assertEqual(r_e1.status_code, 200)
        e1_id = r_e1.json()['id']

        r_e1_edit = self.client.post(f'/editor/entry/{e1_id}/save/', {
            'kind': tatib_models.ServiceEntryKind.TEXT,
            'title': 'Opening Call',
            'text': 'Line A\nLine B\nLine C',
            'default_screen_mode': tatib_models.TextScreenMode.MULTI_LINE,
        }, **self._xff('203.0.113.20'))
        self.assertEqual(r_e1_edit.status_code, 200)

        e1 = tatib_models.ServiceEntry.objects.get(pk=e1_id)
        from multimedia.web.reading.views import _screen_state_signature, _text_signature
        r_e1_breaks = self.client.post(
            f'/editor/entry/{e1_id}/screen-breaks/',
            data=json.dumps({
                'text_signature': _text_signature(e1.text),
                'screen_state_signature': _screen_state_signature(e1),
                'default_screen_mode': tatib_models.TextScreenMode.MULTI_LINE,
                'breaks': [1],
            }),
            content_type='application/json',
            **self._xff('203.0.113.21'),
        )
        self.assertEqual(r_e1_breaks.status_code, 200)

        # Create CHOICE slot + FILL_IN slot
        r_choice = self.client.post(f'/editor/entry/new/save/?tatib={tmpl.pk}', {
            'kind': tatib_models.ServiceEntryKind.CHOICE,
            'title': 'Opening Choice',
            'fill_kind': tatib_models.SlotKind.TEXT,
        }, **self._xff('203.0.113.22'))
        self.assertEqual(r_choice.status_code, 200)
        choice_id = r_choice.json()['id']

        r_fill = self.client.post(f'/editor/entry/new/save/?tatib={tmpl.pk}', {
            'kind': tatib_models.ServiceEntryKind.FILL_IN,
            'title': 'Sermon Fill',
            'fill_kind': tatib_models.SlotKind.TEXT,
        }, **self._xff('203.0.113.22'))
        self.assertEqual(r_fill.status_code, 200)
        fill_id = r_fill.json()['id']

        # Create two choice options, edit option 1 (+ screen breaks), delete option 2
        r_opt1 = self.client.post(f'/editor/entry/new/save/?tatib={tmpl.pk}&parent={choice_id}', {
            'kind': tatib_models.ServiceEntryKind.TEXT,
            'title': 'Option A',
            'text': 'Alpha line\nBeta line',
            'default_screen_mode': tatib_models.TextScreenMode.MULTI_LINE,
        }, **self._xff('203.0.113.23'))
        self.assertEqual(r_opt1.status_code, 200)
        opt1_id = r_opt1.json()['id']

        r_opt1_edit = self.client.post(f'/editor/entry/{opt1_id}/save/', {
            'kind': tatib_models.ServiceEntryKind.TEXT,
            'title': 'Option A Revised',
            'text': 'Alpha line\nBeta line',
            'default_screen_mode': tatib_models.TextScreenMode.MULTI_LINE,
        }, **self._xff('203.0.113.23'))
        self.assertEqual(r_opt1_edit.status_code, 200)

        opt1 = tatib_models.ServiceEntry.objects.get(pk=opt1_id)
        r_opt1_breaks = self.client.post(
            f'/editor/entry/{opt1_id}/screen-breaks/',
            data=json.dumps({
                'text_signature': _text_signature(opt1.text),
                'screen_state_signature': _screen_state_signature(opt1),
                'default_screen_mode': tatib_models.TextScreenMode.MULTI_LINE,
                'breaks': [1],
            }),
            content_type='application/json',
            **self._xff('203.0.113.23'),
        )
        self.assertEqual(r_opt1_breaks.status_code, 200)

        r_opt2 = self.client.post(f'/editor/entry/new/save/?tatib={tmpl.pk}&parent={choice_id}', {
            'kind': tatib_models.ServiceEntryKind.TEXT,
            'title': 'Option B',
            'text': 'Temp option',
            'default_screen_mode': tatib_models.TextScreenMode.MULTI_LINE,
        }, **self._xff('203.0.113.23'))
        self.assertEqual(r_opt2.status_code, 200)
        opt2_id = r_opt2.json()['id']

        r_opt2_del = self.client.post(f'/editor/entry/{opt2_id}/delete/', **self._xff('203.0.113.24'))
        self.assertEqual(r_opt2_del.status_code, 200)

        # Reorder template entries -> single SERVICE edit
        r_reorder = self.client.post(
            '/editor/entry/reorder/',
            data=json.dumps({
                'tatib': tmpl.pk,
                'entries': [{'entry': fill_id, 'order_number': 1}, {'entry': e1_id, 'order_number': 2}],
            }),
            content_type='application/json',
            **self._xff('203.0.113.25'),
        )
        self.assertEqual(r_reorder.status_code, 200)

        # Generate service from template -> single SERVICE create
        r_gen = self.client.post(
            f'/tatib/{tmpl.pk}/generate/',
            data=json.dumps({
                'name': 'Christmas Morning',
                'date': '2026-12-25',
                'slots': [
                    {'entry': choice_id, 'option': opt1_id},
                    {
                        'entry': fill_id,
                        'data': {
                            'kind': str(tatib_models.ServiceEntryKind.TEXT),
                            'title': 'Sermon Fill',
                            'text': 'Settled sermon note',
                            'default_screen_mode': tatib_models.TextScreenMode.MULTI_LINE,
                        },
                    },
                ],
            }),
            content_type='application/json',
            **self._xff('198.51.100.30'),
        )
        self.assertEqual(r_gen.status_code, 201)
        gen_id = r_gen.json()['id']

        # Copy service as template -> single SERVICE create
        r_copy = self.client.post(
            f'/tatib/{gen_id}/copy-as-template/',
            data=json.dumps({'name': 'Christmas Pattern'}),
            content_type='application/json',
            **self._xff('198.51.100.31'),
        )
        self.assertEqual(r_copy.status_code, 201)
        copy_id = r_copy.json()['id']

        # Deleting parent CHOICE (with remaining opt1 child) logs SINGLE service_entry delete
        r_choice_del = self.client.post(f'/editor/entry/{choice_id}/delete/', **self._xff('203.0.113.26'))
        self.assertEqual(r_choice_del.status_code, 200)

        # Legacy item save & delete
        r_old_save = self.client.post(f'/editor/item/{old_item.pk}/save/', {
            'title': 'Legacy Call Edited',
            'text': 'Opening words updated',
        }, **self._xff('203.0.113.27'))
        self.assertEqual(r_old_save.status_code, 200)

        r_old_del = self.client.post(f'/editor/item/{old_item.pk}/delete/', **self._xff('203.0.113.27'))
        self.assertEqual(r_old_del.status_code, 200)

        logs = list(ActivityLog.objects.order_by('id'))
        summary = [(row.object_type, row.action, row.object_id) for row in logs]
        self.assertEqual(summary, [
            (ActivityObjectType.SERVICE_ENTRY, ActivityAction.CREATE, e1_id),
            (ActivityObjectType.SERVICE_ENTRY, ActivityAction.EDIT, e1_id),
            (ActivityObjectType.SERVICE_ENTRY, ActivityAction.EDIT, e1_id),
            (ActivityObjectType.SERVICE_ENTRY, ActivityAction.CREATE, choice_id),
            (ActivityObjectType.SERVICE_ENTRY, ActivityAction.CREATE, fill_id),
            (ActivityObjectType.CHOICE_OPTION, ActivityAction.CREATE, opt1_id),
            (ActivityObjectType.CHOICE_OPTION, ActivityAction.EDIT, opt1_id),
            (ActivityObjectType.CHOICE_OPTION, ActivityAction.EDIT, opt1_id),
            (ActivityObjectType.CHOICE_OPTION, ActivityAction.CREATE, opt2_id),
            (ActivityObjectType.CHOICE_OPTION, ActivityAction.DELETE, opt2_id),
            (ActivityObjectType.SERVICE, ActivityAction.EDIT, tmpl.pk),
            (ActivityObjectType.SERVICE, ActivityAction.CREATE, gen_id),
            (ActivityObjectType.SERVICE, ActivityAction.CREATE, copy_id),
            (ActivityObjectType.SERVICE_ENTRY, ActivityAction.DELETE, choice_id),
            (ActivityObjectType.SERVICE_ENTRY, ActivityAction.EDIT, old_item.pk),
            (ActivityObjectType.SERVICE_ENTRY, ActivityAction.DELETE, old_item.pk),
        ])

    def test_rest_api_writes_log_all_five_viewsets_and_reorder(self):
        # BookViewSet
        b_post = self.client.post(
            '/api/songs/books',
            data=json.dumps({'name': 'API Book', 'short_name': 'ABK'}),
            content_type='application/json',
            REMOTE_ADDR='192.0.2.88',
        )
        self.assertEqual(b_post.status_code, 201)
        book_id = b_post.json()['id']
        self.assertEqual(self.client.patch(
            f'/api/songs/books/{book_id}',
            data=json.dumps({'name': 'API Book v2'}),
            content_type='application/json',
            REMOTE_ADDR='192.0.2.88',
        ).status_code, 200)

        # SongViewSet
        s_post = self.client.post(
            '/api/songs/songs',
            data=json.dumps({'book_id': book_id, 'title': 'API Song'}),
            content_type='application/json',
            REMOTE_ADDR='192.0.2.89',
        )
        self.assertEqual(s_post.status_code, 201)
        song_id = s_post.json()['id']
        self.assertEqual(self.client.patch(
            f'/api/songs/songs/{song_id}',
            data=json.dumps({'title': 'API Song v2'}),
            content_type='application/json',
            REMOTE_ADDR='192.0.2.89',
        ).status_code, 200)

        # VerseViewSet
        v_post = self.client.post(
            '/api/songs/verses',
            data=json.dumps({'song': song_id, 'number': 1, 'lyric': 'API Lyric'}),
            content_type='application/json',
            REMOTE_ADDR='192.0.2.90',
        )
        self.assertEqual(v_post.status_code, 201)
        verse_id = v_post.json()['id']
        self.assertEqual(self.client.patch(
            f'/api/songs/verses/{verse_id}',
            data=json.dumps({'lyric': 'API Lyric v2'}),
            content_type='application/json',
            REMOTE_ADDR='192.0.2.90',
        ).status_code, 200)
        self.assertEqual(self.client.delete(f'/api/songs/verses/{verse_id}', REMOTE_ADDR='192.0.2.90').status_code, 204)
        self.assertEqual(self.client.delete(f'/api/songs/songs/{song_id}', REMOTE_ADDR='192.0.2.89').status_code, 204)
        self.assertEqual(self.client.delete(f'/api/songs/books/{book_id}', REMOTE_ADDR='192.0.2.88').status_code, 204)

        # TataIbadahViewSet + TataIbadahItemViewSet (+ reorder)
        t_post = self.client.post(
            '/api/tatib/tatibs',
            data=json.dumps({'name': 'API Service', 'date': '2026-12-27'}),
            content_type='application/json',
            REMOTE_ADDR='192.0.2.91',
        )
        self.assertEqual(t_post.status_code, 201)
        tatib_id = t_post.json()['id']
        self.assertEqual(self.client.patch(
            f'/api/tatib/tatibs/{tatib_id}',
            data=json.dumps({'name': 'API Service v2'}),
            content_type='application/json',
            REMOTE_ADDR='192.0.2.91',
        ).status_code, 200)

        i1 = self.client.post(
            '/api/tatib/items',
            data=json.dumps({'tatib': tatib_id, 'item_type': tatib_models.TataIbadahItemType.TEXT, 'title': 'One', 'text': 'Body 1'}),
            content_type='application/json',
            REMOTE_ADDR='192.0.2.92',
        )
        self.assertEqual(i1.status_code, 201)
        i1_id = i1.json()['id']
        i2 = self.client.post(
            '/api/tatib/items',
            data=json.dumps({'tatib': tatib_id, 'item_type': tatib_models.TataIbadahItemType.TEXT, 'title': 'Two', 'text': 'Body 2'}),
            content_type='application/json',
            REMOTE_ADDR='192.0.2.92',
        )
        self.assertEqual(i2.status_code, 201)
        i2_id = i2.json()['id']

        self.assertEqual(self.client.patch(
            f'/api/tatib/items/{i1_id}',
            data=json.dumps({'title': 'One Updated'}),
            content_type='application/json',
            REMOTE_ADDR='192.0.2.92',
        ).status_code, 200)

        r_reorder = self.client.post(
            '/api/tatib/items/reorder',
            data=json.dumps({'items': [{'item': i2_id, 'order_number': 1}, {'item': i1_id, 'order_number': 2}]}),
            content_type='application/json',
            REMOTE_ADDR='192.0.2.93',
        )
        self.assertEqual(r_reorder.status_code, 200)

        self.assertEqual(self.client.delete(f'/api/tatib/items/{i1_id}', REMOTE_ADDR='192.0.2.92').status_code, 204)
        self.assertEqual(self.client.delete(f'/api/tatib/items/{i2_id}', REMOTE_ADDR='192.0.2.92').status_code, 204)
        self.assertEqual(self.client.delete(f'/api/tatib/tatibs/{tatib_id}', REMOTE_ADDR='192.0.2.91').status_code, 204)

        logs = list(ActivityLog.objects.order_by('id'))
        self.assertEqual(
            [(row.object_type, row.action, row.object_id, row.ip_address) for row in logs],
            [
                (ActivityObjectType.SONGBOOK, ActivityAction.CREATE, book_id, '192.0.2.88'),
                (ActivityObjectType.SONGBOOK, ActivityAction.EDIT, book_id, '192.0.2.88'),
                (ActivityObjectType.SONG, ActivityAction.CREATE, song_id, '192.0.2.89'),
                (ActivityObjectType.SONG, ActivityAction.EDIT, song_id, '192.0.2.89'),
                (ActivityObjectType.SONG_VERSE, ActivityAction.CREATE, verse_id, '192.0.2.90'),
                (ActivityObjectType.SONG_VERSE, ActivityAction.EDIT, verse_id, '192.0.2.90'),
                (ActivityObjectType.SONG_VERSE, ActivityAction.DELETE, verse_id, '192.0.2.90'),
                (ActivityObjectType.SONG, ActivityAction.DELETE, song_id, '192.0.2.89'),
                (ActivityObjectType.SONGBOOK, ActivityAction.DELETE, book_id, '192.0.2.88'),
                (ActivityObjectType.SERVICE, ActivityAction.CREATE, tatib_id, '192.0.2.91'),
                (ActivityObjectType.SERVICE, ActivityAction.EDIT, tatib_id, '192.0.2.91'),
                (ActivityObjectType.SERVICE_ENTRY, ActivityAction.CREATE, i1_id, '192.0.2.92'),
                (ActivityObjectType.SERVICE_ENTRY, ActivityAction.CREATE, i2_id, '192.0.2.92'),
                (ActivityObjectType.SERVICE_ENTRY, ActivityAction.EDIT, i1_id, '192.0.2.92'),
                (ActivityObjectType.SERVICE, ActivityAction.EDIT, tatib_id, '192.0.2.93'),
                (ActivityObjectType.SERVICE_ENTRY, ActivityAction.DELETE, i1_id, '192.0.2.92'),
                (ActivityObjectType.SERVICE_ENTRY, ActivityAction.DELETE, i2_id, '192.0.2.92'),
                (ActivityObjectType.SERVICE, ActivityAction.DELETE, tatib_id, '192.0.2.91'),
            ],
        )

    def test_failed_conflict_rollback_and_noop_writes_record_zero_activity_logs(self):
        book = song_models.Book.objects.create(name='Ord Book', is_hymn_book=False)
        hymn = song_models.Book.objects.create(name='Hymn Book', short_name='HB', is_hymn_book=True)
        song = song_models.Song.objects.create(book=book, title='Ord Song')
        hymn_song = song_models.Song.objects.create(book=hymn, number=1, title='Hymn Song')
        verse = song_models.Verse.objects.create(song=song, number=1, lyric='Original line')

        svc = tatib_models.TataIbadah.objects.create(name='Service One', date=date(2026, 12, 20))
        entry = tatib_models.ServiceEntry.objects.create(
            tatib=svc, kind=tatib_models.ServiceEntryKind.TEXT, order_number=1,
            title='Notice', text='Notice body',
        )
        song_entry = tatib_models.ServiceEntry.objects.create(
            tatib=svc, kind=tatib_models.ServiceEntryKind.SONG, order_number=2,
            song=song, verses=[verse.pk],
        )
        old_item = tatib_models.TataIbadahItem.objects.create(
            tatib=svc, item_type=tatib_models.TataIbadahItemType.TEXT,
            title='Old Title', text='Old Text', order_number=3,
        )
        tmpl = tatib_models.TataIbadah.objects.create(name='Rollback Template')
        choice_slot = tatib_models.ServiceEntry.objects.create(
            tatib=tmpl, kind=tatib_models.ServiceEntryKind.CHOICE, order_number=1,
            title='Pick One', fill_kind=tatib_models.SlotKind.TEXT,
        )

        ActivityLog.objects.all().delete()

        # 400 validation errors
        self.assertEqual(self.client.post('/editor/songbook/new/save/', {'name': ''}).status_code, 400)
        self.assertEqual(self.client.post('/editor/verse/new/save/', {'song': song.pk, 'lyric': '   '}).status_code, 400)
        self.assertEqual(self.client.post('/api/songs/books', data=json.dumps({'name': ''}), content_type='application/json').status_code, 400)

        # 403 forbidden
        self.assertEqual(self.client.post('/editor/verse/new/save/', {'song': hymn_song.pk, 'lyric': 'Denied'}).status_code, 403)
        with override_settings(SIDEBAR_EDITORS_REQUIRE_LOGIN=True):
            self.assertEqual(self.client.post('/editor/songbook/new/save/', {'name': 'Denied'}).status_code, 403)

        # Referenced deletes refused with 400
        self.assertEqual(self.client.post(f'/editor/song/{song.pk}/delete/').status_code, 400)
        self.assertEqual(self.client.post(f'/editor/songbook/{book.pk}/delete/').status_code, 400)
        self.assertEqual(self.client.post(f'/editor/verse/{verse.pk}/delete/').status_code, 400)

        # 409 version conflicts
        self.assertEqual(self.client.post(f'/editor/songbook/{book.pk}/save/', {'name': 'Conflict', 'expected_version': book.version + 99}).status_code, 409)
        self.assertEqual(self.client.post(f'/editor/verse/{verse.pk}/save/', {'lyric': 'Conflict', 'expected_version': verse.version + 99}).status_code, 409)
        self.assertEqual(self.client.post(f'/editor/entry/{entry.pk}/delete/', {'expected_version': entry.version + 99}).status_code, 409)

        # Rolled-back tatib_generate (_GenerateError)
        self.assertEqual(self.client.post(
            f'/tatib/{tmpl.pk}/generate/',
            data=json.dumps({'name': 'Failed Gen', 'date': '2026-12-25', 'slots': [{'entry': choice_slot.pk, 'option': 999999}]}),
            content_type='application/json',
        ).status_code, 400)

        # No-op edits & no-op reorders (web + API)
        self.assertEqual(self.client.post(f'/editor/songbook/{book.pk}/save/', {'name': book.name}).status_code, 200)
        self.assertEqual(self.client.post(f'/editor/verse/{verse.pk}/save/', {'lyric': verse.lyric}).status_code, 200)
        self.assertEqual(self.client.post(f'/editor/entry/{entry.pk}/save/', {
            'kind': tatib_models.ServiceEntryKind.TEXT,
            'title': entry.title,
            'text': entry.text,
            'default_screen_mode': entry.default_screen_mode,
        }).status_code, 200)
        from multimedia.web.reading.views import _screen_state_signature, _text_signature
        self.assertEqual(self.client.post(
            f'/editor/entry/{entry.pk}/screen-breaks/',
            data=json.dumps({
                'text_signature': _text_signature(entry.text),
                'screen_state_signature': _screen_state_signature(entry),
                'default_screen_mode': entry.default_screen_mode,
                'breaks': entry.screen_breaks,
            }),
            content_type='application/json',
        ).status_code, 200)
        self.assertEqual(self.client.post(f'/editor/item/{old_item.pk}/save/', {'title': old_item.title, 'text': old_item.text}).status_code, 200)
        self.assertEqual(self.client.post(
            '/editor/verse/reorder/',
            data=json.dumps({'song': song.pk, 'ordered_ids': [verse.pk]}),
            content_type='application/json',
        ).status_code, 200)
        self.assertEqual(self.client.post(
            '/editor/entry/reorder/',
            data=json.dumps({'tatib': svc.pk, 'entries': [{'entry': entry.pk, 'order_number': 1}, {'entry': song_entry.pk, 'order_number': 2}]}),
            content_type='application/json',
        ).status_code, 200)
        self.assertEqual(self.client.patch(
            f'/api/songs/books/{book.pk}',
            data=json.dumps({'name': book.name}),
            content_type='application/json',
        ).status_code, 200)
        self.assertEqual(self.client.post(
            '/api/tatib/items/reorder',
            data=json.dumps({'items': [{'item': old_item.pk, 'order_number': old_item.order_number}]}),
            content_type='application/json',
        ).status_code, 200)

        self.assertEqual(ActivityLog.objects.count(), 0)

    def test_deleted_targets_preserve_activity_log_target_snapshots(self):
        book_resp = self.client.post('/editor/songbook/new/save/', {'name': 'Temp Book'}, **self._xff())
        book_id = book_resp.json()['id']
        song_resp = self.client.post('/editor/song/new/save/', {'book': book_id, 'title': 'Temp Song'}, **self._xff())
        song_id = song_resp.json()['id']
        verse_resp = self.client.post('/editor/verse/new/save/', {'song': song_id, 'lyric': 'Temp verse'}, **self._xff())
        verse_id = verse_resp.json()['verse']
        tmpl_resp = self.client.post('/editor/tatib/new/save/', {'kind': tatib_models.TataIbadahKind.TEMPLATE, 'name': 'Temp Tmpl'}, **self._xff())
        tmpl_id = tmpl_resp.json()['id']
        choice_resp = self.client.post(f'/editor/entry/new/save/?tatib={tmpl_id}', {
            'kind': tatib_models.ServiceEntryKind.CHOICE, 'title': 'Temp Choice', 'fill_kind': tatib_models.SlotKind.TEXT,
        }, **self._xff())
        choice_id = choice_resp.json()['id']
        opt_resp = self.client.post(f'/editor/entry/new/save/?tatib={tmpl_id}&parent={choice_id}', {
            'kind': tatib_models.ServiceEntryKind.TEXT, 'title': 'Temp Opt', 'text': 'Body',
            'default_screen_mode': tatib_models.TextScreenMode.MULTI_LINE,
        }, **self._xff())
        opt_id = opt_resp.json()['id']

        self.client.post(f'/editor/entry/{opt_id}/delete/', **self._xff())
        self.client.post(f'/editor/entry/{choice_id}/delete/', **self._xff())
        self.client.post(f'/editor/template/{tmpl_id}/delete/', **self._xff())
        self.client.post(f'/editor/verse/{verse_id}/delete/', **self._xff())
        self.client.post(f'/editor/song/{song_id}/delete/', **self._xff())
        self.client.post(f'/editor/songbook/{book_id}/delete/', **self._xff())

        delete_logs = ActivityLog.objects.filter(action=ActivityAction.DELETE).order_by('id')
        self.assertEqual(delete_logs.count(), 6)
        for row in delete_logs:
            self.assertTrue(row.object_label and row.object_label != '—')
        labels = {row.object_type: row.object_label for row in delete_logs}
        self.assertEqual(labels[ActivityObjectType.SONGBOOK], 'Temp Book')
        self.assertEqual(labels[ActivityObjectType.SONG], 'Temp Book — Temp Song')
        self.assertEqual(labels[ActivityObjectType.SONG_VERSE], 'Temp Book — Temp Song · Verse 1')
        self.assertEqual(labels[ActivityObjectType.SERVICE], 'Temp Tmpl (Template)')
        self.assertIn('Temp Choice', labels[ActivityObjectType.SERVICE_ENTRY])
        self.assertIn('Temp Opt', labels[ActivityObjectType.CHOICE_OPTION])


@override_settings(
    STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage',
    APP_SETTINGS_TOTP_SECRET=RFC_SECRET,
)
class ActivityLogsViewAndFiltersTests(TestCase):
    def _sign_in_totp(self):
        code = totp.totp_code(RFC_SECRET)
        resp = self.client.post('/settings/', {'mode': 'totp', 'code': code})
        self.assertEqual(resp.status_code, 302)

    def _seed_timestamp(self, row, utc_dt):
        ActivityLog.objects.filter(pk=row.pk).update(created_at=utc_dt)

    def test_activity_logs_table_columns_newest_first_order_and_top_bottom_50_pagination(self):
        self._sign_in_totp()
        base_dt = datetime(2026, 12, 15, 0, 0, tzinfo=dt_timezone.utc)
        rows = []
        for idx in range(55):
            row = ActivityLog.objects.create(
                object_type=ActivityObjectType.SONG,
                action=ActivityAction.EDIT,
                object_id=100 + idx,
                object_label=f'Target Log #{idx:02d}',
                ip_address='203.0.113.42',
            )
            # Last two share the exact same timestamp to test -id tie-breaking
            dt = datetime(2026, 12, 15, 14, 46, tzinfo=dt_timezone.utc) if idx >= 53 else base_dt + timedelta(minutes=idx)
            self._seed_timestamp(row, dt)
            rows.append(row)

        resp1 = self.client.get('/settings/activity-logs/')
        self.assertEqual(resp1.status_code, 200)
        html1 = resp1.content.decode('utf-8')
        headers = re.findall(r'<th\b[^>]*>(.*?)</th>', html1, re.DOTALL)
        header_texts = [re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', h)).strip() for h in headers]
        # Strip filter badge counts like "0" inside header buttons
        self.assertEqual(len(header_texts), 5)
        self.assertEqual(header_texts[0], 'Time')
        self.assertTrue(header_texts[1].startswith('IP address'))
        self.assertTrue(header_texts[2].startswith('Object'))
        self.assertTrue(header_texts[3].startswith('Action'))
        self.assertEqual(header_texts[4], 'Target')

        tbody1 = re.search(r'<tbody[^>]*>(.*?)</tbody>', html1, re.DOTALL).group(1)
        tr_rows1 = re.findall(r'<tr>.*?</tr>', tbody1, re.DOTALL)
        self.assertEqual(len(tr_rows1), 50)
        self.assertIn('Target Log #54', tr_rows1[0])
        self.assertIn('Target Log #53', tr_rows1[1])
        self.assertIn('2026-12-15 21:46', tr_rows1[0])
        self.assertNotIn('WIB', tbody1)
        self.assertNotIn('UTC', tbody1)
        self.assertIn('Target Log #05', tr_rows1[-1])
        self.assertNotIn('Target Log #04', tbody1)

        # Synchronized top & bottom pagination summaries and controls
        self.assertEqual(html1.count('Showing 1–50 of 55 logs (Page 1 of 2)'), 2)
        self.assertIn('href="?page=2"', html1)
        top_part = html1.split('id="activityPaginationTop"', 1)[1].split('<table', 1)[0]
        bottom_part = html1.split('id="activityPaginationBottom"', 1)[1]
        self.assertIn('href="?page=2"', top_part)
        self.assertIn('href="?page=2"', bottom_part)

        resp2 = self.client.get('/settings/activity-logs/?page=2')
        self.assertEqual(resp2.status_code, 200)
        html2 = resp2.content.decode('utf-8')
        tbody2 = re.search(r'<tbody[^>]*>(.*?)</tbody>', html2, re.DOTALL).group(1)
        tr_rows2 = re.findall(r'<tr>.*?</tr>', tbody2, re.DOTALL)
        self.assertEqual(len(tr_rows2), 5)
        self.assertIn('Target Log #04', tr_rows2[0])
        self.assertIn('Target Log #00', tr_rows2[-1])
        self.assertEqual(html2.count('Showing 51–55 of 55 logs (Page 2 of 2)'), 2)
        self.assertIn('href="?page=1"', html2)

    def test_activity_logs_multiselect_ip_object_action_or_and_filtering_and_pagination_links(self):
        self._sign_in_totp()
        # Noise rows that should never match the multi-filter
        ActivityLog.objects.create(
            object_type=ActivityObjectType.SONGBOOK, action=ActivityAction.CREATE,
            object_id=1, object_label='Noise Songbook Create', ip_address='203.0.113.10',
        )
        ActivityLog.objects.create(
            object_type=ActivityObjectType.SONG, action=ActivityAction.EDIT,
            object_id=2, object_label='Noise Song Edit', ip_address='203.0.113.10',
        )
        ActivityLog.objects.create(
            object_type=ActivityObjectType.SONG, action=ActivityAction.CREATE,
            object_id=3, object_label='Noise Other IP', ip_address='198.51.100.77',
        )

        # 54 matching rows across multi-select OR values -> spans 2 pages under filter
        for idx in range(54):
            ActivityLog.objects.create(
                object_type=ActivityObjectType.SONG if idx % 2 == 0 else ActivityObjectType.SONG_VERSE,
                action=ActivityAction.CREATE if idx % 3 == 0 else ActivityAction.DELETE,
                object_id=1000 + idx,
                object_label=f'Match Row #{idx:02d}',
                ip_address='203.0.113.10' if idx % 2 == 0 else None,
            )

        url = '/settings/activity-logs/?ip=203.0.113.10&ip=none&object=song&object=song_verse&action=create&action=delete'
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)
        html = resp.content.decode('utf-8')
        self.assertNotIn('Noise Songbook Create', html)
        self.assertNotIn('Noise Song Edit', html)
        self.assertNotIn('Noise Other IP', html)
        self.assertEqual(html.count('Showing 1–50 of 54 logs (Page 1 of 2)'), 2)
        self.assertIn('Clear filters', html)
        clear_btn = re.search(r'<a[^>]*id="activityClearFilters"[^>]*>', html)
        self.assertIsNotNone(clear_btn)
        self.assertNotIn('hidden', clear_btn.group(0))
        self.assertIn('&mdash;' if False else '—', html)

        # Check preserved filter params on both top & bottom Next links
        next_hrefs = re.findall(r'<a[^>]*class="settings-page-btn"[^>]*href="([^"]+)"[^>]*>Next</a>', html)
        self.assertEqual(len(next_hrefs), 2)
        parsed = urlparse(html_lib.unescape(next_hrefs[0]))
        qs = parse_qs(parsed.query)
        self.assertEqual(qs.get('page'), ['2'])
        self.assertEqual(set(qs.get('object', [])), {'song', 'song_verse'})
        self.assertEqual(set(qs.get('action', [])), {'create', 'delete'})
        self.assertEqual(set(qs.get('ip', [])), {'203.0.113.10', 'none'})
        self.assertEqual(next_hrefs[0], next_hrefs[1])

    def test_ip_filter_uses_only_current_page_ips_without_full_table_distinct_query(self):
        self._sign_in_totp()
        base_dt = datetime(2026, 12, 15, 0, 0, tzinfo=dt_timezone.utc)
        # Oldest 5 (page 2) have 198.51.100.9; newest 50 (page 1) have 203.0.113.1
        for idx in range(55):
            ip_val = '198.51.100.9' if idx < 5 else '203.0.113.1'
            row = ActivityLog.objects.create(
                object_type=ActivityObjectType.SERVICE,
                action=ActivityAction.EDIT,
                object_id=500 + idx,
                object_label=f'Svc #{idx}',
                ip_address=ip_val,
            )
            self._seed_timestamp(row, base_dt + timedelta(minutes=idx))

        with CaptureQueriesContext(connection) as ctx:
            resp = self.client.get('/settings/activity-logs/')
        self.assertEqual(resp.status_code, 200)
        act_queries = [q['sql'] for q in ctx.captured_queries if 'app_settings_activitylog' in q['sql']]
        self.assertEqual(len(act_queries), 2, msg=f'Expected COUNT + LIMIT queries only, got: {act_queries}')
        for q in ctx.captured_queries:
            self.assertNotIn('DISTINCT', q['sql'].upper())

        html = resp.content.decode('utf-8')
        ip_menu = html.split('id="activityIpOptions"', 1)[1].split('id="activityObjectDropdown"', 1)[0]
        self.assertIn('203.0.113.1', ip_menu)
        self.assertNotIn('198.51.100.9', ip_menu)

        # Active valid ?ip=198.51.100.9 remains listed & checked even if no rows match another AND filter
        active_empty = self.client.get('/settings/activity-logs/?ip=198.51.100.9&object=choice_option')
        self.assertEqual(active_empty.status_code, 200)
        active_html = active_empty.content.decode('utf-8')
        active_ip_menu = active_html.split('id="activityIpOptions"', 1)[1].split('id="activityObjectDropdown"', 1)[0]
        self.assertIn('value="198.51.100.9"', active_ip_menu)
        self.assertIn('checked', active_ip_menu)

    def test_activity_logs_ignores_malformed_filters_clamps_pages_and_renders_empty_states(self):
        self._sign_in_totp()
        empty_resp = self.client.get('/settings/activity-logs/')
        self.assertEqual(empty_resp.status_code, 200)
        empty_html = empty_resp.content.decode('utf-8')
        self.assertIn('No activity logs recorded yet.', empty_html)
        self.assertRegex(empty_html, r'<table[^>]*id="activityTable"[^>]*\bhidden\b')
        self.assertRegex(empty_html, r'id="activityPaginationTop"[^>]*\bhidden\b')
        self.assertRegex(empty_html, r'id="activityPaginationBottom"[^>]*\bhidden\b')

        ActivityLog.objects.create(
            object_type=ActivityObjectType.SONG,
            action=ActivityAction.CREATE,
            object_id=77,
            object_label='Single Saved Song',
            ip_address='203.0.113.50',
        )

        # Filtered empty keeps table & headers visible, shows "0 matching logs", Clear filters, and No IPs on this page
        fempty = self.client.get('/settings/activity-logs/?object=choice_option')
        self.assertEqual(fempty.status_code, 200)
        fempty_html = fempty.content.decode('utf-8')
        self.assertIn('No activity logs match the selected filters.', fempty_html)
        table_tag = re.search(r'<table[^>]*id="activityTable"[^>]*>', fempty_html).group(0)
        self.assertNotIn('hidden', table_tag)
        self.assertIn('0 matching logs', fempty_html)
        self.assertIn('No IPs on this page.', fempty_html)
        ip_dd = fempty_html.split('id="activityIpDropdown"', 1)[1].split('id="activityObjectDropdown"', 1)[0]
        self.assertIn('disabled', ip_dd)

        # Malformed filters ignored & out-of-range page clamped cleanly
        malformed = self.client.get('/settings/activity-logs/?ip=not-an-ip&ip=999.999.999.999&object=bogus&action=nope&page=abc')
        self.assertEqual(malformed.status_code, 200)
        self.assertIn('Single Saved Song', malformed.content.decode('utf-8'))

        for page_val in ('999', '0', '-5'):
            clamped = self.client.get(f'/settings/activity-logs/?page={page_val}')
            self.assertEqual(clamped.status_code, 200)
            self.assertIn('Single Saved Song', clamped.content.decode('utf-8'))
