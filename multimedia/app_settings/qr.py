"""Pure-Python ISO/IEC 18004 Byte-mode ECC-M QR code encoder outputting crisp SVG."""

import html

# ISO/IEC 18004 Level M parameters for Versions 1..10:
# (data_codewords_total, [(num_blocks, data_cw_per_block, ecc_cw_per_block), ...], alignment_centers)
_VERSION_SPECS_M = {
    1: (16, [(1, 16, 10)], ()),
    2: (28, [(1, 28, 16)], (6, 18)),
    3: (44, [(1, 44, 26)], (6, 22)),
    4: (64, [(2, 32, 18)], (6, 26)),
    5: (86, [(2, 43, 24)], (6, 30)),
    6: (108, [(4, 27, 16)], (6, 34)),
    7: (124, [(4, 31, 18)], (6, 22, 38)),
    8: (154, [(2, 38, 22), (2, 39, 22)], (6, 24, 42)),
    9: (182, [(3, 36, 22), (2, 37, 22)], (6, 26, 46)),
    10: (216, [(4, 43, 26), (1, 44, 26)], (6, 28, 50)),
}

_FORMAT_ECC_M = 0b00  # ISO 18004 Table 12: L=01, M=00, Q=11, H=10
_FORMAT_MASK = 0x5412


def _init_gf256():
    exp = [0] * 512
    log = [0] * 256
    val = 1
    for i in range(255):
        exp[i] = val
        exp[i + 255] = val
        log[val] = i
        val <<= 1
        if val & 0x100:
            val ^= 0x11D
    return exp, log


_GF_EXP, _GF_LOG = _init_gf256()


def _gf_mul(a, b):
    if a == 0 or b == 0:
        return 0
    return _GF_EXP[_GF_LOG[a] + _GF_LOG[b]]


def _rs_generator(ecc_count):
    poly = [1]
    for i in range(ecc_count):
        nxt = [0] * (len(poly) + 1)
        factor = _GF_EXP[i]
        for idx, coeff in enumerate(poly):
            nxt[idx] ^= coeff
            nxt[idx + 1] ^= _gf_mul(coeff, factor)
        poly = nxt
    return poly


def _rs_remainder(data, ecc_count):
    gen = _rs_generator(ecc_count)
    rem = list(data) + [0] * ecc_count
    for i in range(len(data)):
        lead = rem[i]
        if lead != 0:
            for j in range(1, len(gen)):
                rem[i + j] ^= _gf_mul(gen[j], lead)
    return rem[len(data):]


def _pick_version(payload_len):
    for version in range(1, 11):
        data_cw_total = _VERSION_SPECS_M[version][0]
        count_bits = 8 if version <= 9 else 16
        capacity_bytes = (data_cw_total * 8 - 4 - count_bits) // 8
        if payload_len <= capacity_bytes:
            return version
    raise ValueError('QR payload exceeds Version 10 capacity.')


def _encode_data_codewords(payload_bytes, version):
    data_cw_total = _VERSION_SPECS_M[version][0]
    count_bits = 8 if version <= 9 else 16
    bits = []

    def append_bits(value, length):
        for shift in range(length - 1, -1, -1):
            bits.append((value >> shift) & 1)

    append_bits(0b0100, 4)  # Byte mode
    append_bits(len(payload_bytes), count_bits)
    for byte in payload_bytes:
        append_bits(byte, 8)

    capacity_bits = data_cw_total * 8
    terminator_len = min(4, capacity_bits - len(bits))
    append_bits(0, terminator_len)
    while len(bits) % 8 != 0:
        bits.append(0)

    codewords = []
    for i in range(0, len(bits), 8):
        byte = 0
        for bit in bits[i:i + 8]:
            byte = (byte << 1) | bit
        codewords.append(byte)

    pad_bytes = (0xEC, 0x11)
    pad_idx = 0
    while len(codewords) < data_cw_total:
        codewords.append(pad_bytes[pad_idx % 2])
        pad_idx += 1
    return codewords


def _interleave_codewords(data_cw, group_specs):
    data_blocks = []
    ecc_blocks = []
    offset = 0
    for count, data_len, ecc_len in group_specs:
        for _ in range(count):
            block = data_cw[offset:offset + data_len]
            offset += data_len
            data_blocks.append(block)
            ecc_blocks.append(_rs_remainder(block, ecc_len))

    stream = []
    max_data = max(len(b) for b in data_blocks)
    for col in range(max_data):
        for block in data_blocks:
            if col < len(block):
                stream.append(block[col])
    max_ecc = max(len(b) for b in ecc_blocks)
    for col in range(max_ecc):
        for block in ecc_blocks:
            if col < len(block):
                stream.append(block[col])
    return stream


def _bch_format_bits(ecc_bits, mask_id):
    data = (ecc_bits << 3) | mask_id
    d = data << 10
    gen = 0x537
    while d.bit_length() >= 11:
        d ^= gen << (d.bit_length() - 11)
    return ((data << 10) | d) ^ _FORMAT_MASK


def _bch_version_bits(version):
    d = version << 12
    gen = 0x1F25
    while d.bit_length() >= 13:
        d ^= gen << (d.bit_length() - 13)
    return (version << 12) | d


def _build_base_matrix(version):
    size = 17 + 4 * version
    modules = [[False] * size for _ in range(size)]
    reserved = [[False] * size for _ in range(size)]

    def set_fn(row, col, dark):
        modules[row][col] = dark
        reserved[row][col] = True

    def place_finder(top, left):
        for dr in range(-1, 8):
            for dc in range(-1, 8):
                r, c = top + dr, left + dc
                if not (0 <= r < size and 0 <= c < size):
                    continue
                is_dark = (
                    0 <= dr <= 6 and 0 <= dc <= 6 and (
                        dr in (0, 6) or dc in (0, 6) or (2 <= dr <= 4 and 2 <= dc <= 4)
                    )
                )
                set_fn(r, c, is_dark)

    place_finder(0, 0)
    place_finder(0, size - 7)
    place_finder(size - 7, 0)

    centers = _VERSION_SPECS_M[version][2]
    for cy in centers:
        for cx in centers:
            if reserved[cy][cx]:
                continue
            for dr in range(-2, 3):
                for dc in range(-2, 3):
                    is_dark = max(abs(dr), abs(dc)) != 1
                    set_fn(cy + dr, cx + dc, is_dark)

    for i in range(8, size - 8):
        if not reserved[6][i]:
            set_fn(6, i, i % 2 == 0)
        if not reserved[i][6]:
            set_fn(i, 6, i % 2 == 0)

    set_fn(size - 8, 8, True)  # Dark module

    # Reserve format info cells
    for i in range(9):
        if i != 6:
            reserved[8][i] = True
            reserved[i][8] = True
    for i in range(8):
        reserved[8][size - 1 - i] = True
        reserved[size - 1 - i][8] = True

    # Version info for V >= 7
    if version >= 7:
        vbits = _bch_version_bits(version)
        for i in range(18):
            bit = bool((vbits >> i) & 1)
            r = i // 3
            c = size - 11 + (i % 3)
            set_fn(r, c, bit)
            set_fn(c, r, bit)

    return modules, reserved


# ISO/IEC 18004 Figure 25 top-left format coordinates, ordered MSB-first (bit 14 -> bit 0).
_FORMAT_COORDS_TL = (
    (8, 0), (8, 1), (8, 2), (8, 3), (8, 4), (8, 5), (8, 7), (8, 8),
    (7, 8), (5, 8), (4, 8), (3, 8), (2, 8), (1, 8), (0, 8),
)


def _apply_format_bits(modules, version, mask_id):
    size = 17 + 4 * version
    fmt = _bch_format_bits(_FORMAT_ECC_M, mask_id)
    # Stop the vertical split at size - 7 so the fixed dark module (size - 8, 8) stays intact.
    coords_split = (
        (size - 1, 8), (size - 2, 8), (size - 3, 8), (size - 4, 8),
        (size - 5, 8), (size - 6, 8), (size - 7, 8),
        (8, size - 8), (8, size - 7), (8, size - 6), (8, size - 5),
        (8, size - 4), (8, size - 3), (8, size - 2), (8, size - 1),
    )
    for idx in range(15):
        bit = bool((fmt >> (14 - idx)) & 1)
        r1, c1 = _FORMAT_COORDS_TL[idx]
        r2, c2 = coords_split[idx]
        modules[r1][c1] = bit
        modules[r2][c2] = bit


def _place_codewords(modules, reserved, final_cw):
    size = len(modules)
    bit_stream = []
    for byte in final_cw:
        for shift in range(7, -1, -1):
            bit_stream.append(bool((byte >> shift) & 1))

    bit_idx = 0
    direction = -1
    col = size - 1
    while col > 0:
        if col == 6:
            col -= 1
        row = (size - 1) if direction == -1 else 0
        while 0 <= row < size:
            for dx in (0, -1):
                c = col + dx
                if not reserved[row][c]:
                    val = bit_stream[bit_idx] if bit_idx < len(bit_stream) else False
                    modules[row][c] = val
                    bit_idx += 1
            row += direction
        direction *= -1
        col -= 2


def _mask_condition(mask_id, r, c):
    if mask_id == 0:
        return (r + c) % 2 == 0
    if mask_id == 1:
        return r % 2 == 0
    if mask_id == 2:
        return c % 3 == 0
    if mask_id == 3:
        return (r + c) % 3 == 0
    if mask_id == 4:
        return ((r // 2) + (c // 3)) % 2 == 0
    if mask_id == 5:
        return ((r * c) % 2 + (r * c) % 3) == 0
    if mask_id == 6:
        return (((r * c) % 2 + (r * c) % 3) % 2) == 0
    return (((r + c) % 2 + (r * c) % 3) % 2) == 0


def _penalty_score(modules):
    size = len(modules)
    score = 0

    for line in modules:
        run_val = line[0]
        run_len = 1
        for val in line[1:]:
            if val == run_val:
                run_len += 1
            else:
                if run_len >= 5:
                    score += 3 + (run_len - 5)
                run_val = val
                run_len = 1
        if run_len >= 5:
            score += 3 + (run_len - 5)

    for c in range(size):
        run_val = modules[0][c]
        run_len = 1
        for r in range(1, size):
            val = modules[r][c]
            if val == run_val:
                run_len += 1
            else:
                if run_len >= 5:
                    score += 3 + (run_len - 5)
                run_val = val
                run_len = 1
        if run_len >= 5:
            score += 3 + (run_len - 5)

    for r in range(size - 1):
        row_a, row_b = modules[r], modules[r + 1]
        for c in range(size - 1):
            if row_a[c] == row_a[c + 1] == row_b[c] == row_b[c + 1]:
                score += 3

    pattern_a = (True, False, True, True, True, False, True, False, False, False, False)
    pattern_b = (False, False, False, False, True, False, True, True, True, False, True)
    for r in range(size):
        row = modules[r]
        for c in range(size - 10):
            seg = tuple(row[c:c + 11])
            if seg == pattern_a or seg == pattern_b:
                score += 40
    for c in range(size):
        for r in range(size - 10):
            seg = tuple(modules[r + k][c] for k in range(11))
            if seg == pattern_a or seg == pattern_b:
                score += 40

    dark_count = sum(1 for row in modules for cell in row if cell)
    total = size * size
    pct = (dark_count * 100) / total
    prev_mult = int(pct // 5) * 5
    next_mult = prev_mult + 5
    score += min(abs(prev_mult - 50) // 5, abs(next_mult - 50) // 5) * 10
    return score


def encode_qr_matrix(text):
    """Encode UTF-8 text into a boolean QR module matrix (ISO/IEC 18004 Byte mode ECC-M)."""
    payload = text.encode('utf-8')
    version = _pick_version(len(payload))
    _, group_specs, _ = _VERSION_SPECS_M[version]
    data_cw = _encode_data_codewords(payload, version)
    final_cw = _interleave_codewords(data_cw, group_specs)

    base_modules, reserved = _build_base_matrix(version)
    _place_codewords(base_modules, reserved, final_cw)

    size = len(base_modules)
    best_score = None
    best_matrix = None
    for mask_id in range(8):
        cand = [row[:] for row in base_modules]
        for r in range(size):
            for c in range(size):
                if not reserved[r][c] and _mask_condition(mask_id, r, c):
                    cand[r][c] = not cand[r][c]
        _apply_format_bits(cand, version, mask_id)
        score = _penalty_score(cand)
        if best_score is None or score < best_score:
            best_score = score
            best_matrix = cand
    return best_matrix


def render_qr_svg(text, size_px=192, quiet_modules=4, label='Authenticator QR code'):
    """Render a scannable monochrome SVG QR code with white quiet-zone modules."""
    matrix = encode_qr_matrix(text)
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
            width = c - start
            commands.append(f'M{start + quiet_modules},{r + quiet_modules}h{width}v1h-{width}z')
    path_data = ''.join(commands)
    escaped_label = html.escape(label, quote=True)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" class="settings-qr__svg" '
        f'viewBox="0 0 {total} {total}" width="{int(size_px)}" height="{int(size_px)}" '
        f'role="img" aria-label="{escaped_label}" shape-rendering="crispEdges">'
        f'<rect width="{total}" height="{total}" fill="#FFFFFF"/>'
        f'<path fill="#111111" d="{path_data}"/>'
        f'</svg>'
    )
