"""Readers and writers for the Build engine formats the game uses (RFF, ART, palette)."""
import struct


def _crypt(data, key):
    return bytes(b ^ ((key + (i >> 1)) & 0xFF) for i, b in enumerate(data))


def read_rff(path):
    """Return {NAME.TYP: (id, flags, bytes)} for a version 3.x resource file."""
    with open(path, 'rb') as f:
        data = f.read()
    magic, version, _, offset, count = struct.unpack_from('<4sHHII', data)
    if magic != b'RFF\x1a':
        raise ValueError(f'{path}: not an RFF file')
    table = data[offset:offset + count * 48]
    if version & 0xFF00 == 0x300 and version & 0xFF:
        table = _crypt(table, offset * (version & 0xFF))
    out = {}
    for i in range(count):
        e = table[i * 48:i * 48 + 48]
        pos, size = struct.unpack_from('<II', e, 16)
        flags = e[32]
        typ, name = e[33:36], e[36:44]
        ident = struct.unpack_from('<i', e, 44)[0]
        body = data[pos:pos + size]
        if flags & 0x10:
            body = _crypt(body[:256], 0) + body[256:]
        key = (name.rstrip(b'\0 ') + b'.' + typ.rstrip(b'\0 ')).decode('latin-1').upper()
        out[key] = (ident, flags, body)
    return out


def read_art(path):
    """Return {tile number: (width, height, picanm, column-major palette indices)}."""
    with open(path, 'rb') as f:
        data = f.read()
    _, _, first, last = struct.unpack_from('<4i', data)
    n = last - first + 1
    w = struct.unpack_from(f'<{n}h', data, 16)
    h = struct.unpack_from(f'<{n}h', data, 16 + n * 2)
    anm = struct.unpack_from(f'<{n}i', data, 16 + n * 4)
    pos = 16 + n * 8
    out = {}
    for i in range(n):
        size = w[i] * h[i]
        if size:
            out[first + i] = (w[i], h[i], anm[i], data[pos:pos + size])
        pos += size
    return out
