#!/usr/bin/env python3
"""crear_parche.py — genera el parche BPS de la traducción.

  crear_parche.py ROM_JP ROM_ES SALIDA.bps

ROM_JP: Pokemon Card GB 2 - GR Dan Sanjou! (Japan), CRC32 6C933A14.
ROM_ES: la ROM compilada (fuente/poketcg2.gbc).
"""
import sys, zlib

JP_CRC = 0x6C933A14

def bps_create(src, dst):
    """BPS sencillo (SourceRead / TargetRead), válido para cualquier parcheador BPS (Flips, beat, Lunar IPS)."""
    def num(n):
        out = bytearray()
        while True:
            x = n & 0x7F; n >>= 7
            if n == 0: out.append(0x80 | x); return bytes(out)
            out.append(x); n -= 1
    out = bytearray(b'BPS1') + num(len(src)) + num(len(dst)) + num(0)
    i, n = 0, len(dst)
    while i < n:
        j = i
        while j < n and j < len(src) and src[j] == dst[j]: j += 1
        if j - i >= 4 or (j == n and j > i):
            out += num(((j - i - 1) << 2) | 0); i = j; continue      # SourceRead
        j = i
        while j < n and not (j + 4 <= len(src) and j + 4 <= n and src[j:j + 4] == dst[j:j + 4]): j += 1
        if j == i: j = i + 1
        out += num(((j - i - 1) << 2) | 1) + dst[i:j]; i = j               # TargetRead
    out += zlib.crc32(src).to_bytes(4, 'little') + zlib.crc32(dst).to_bytes(4, 'little')
    out += zlib.crc32(out).to_bytes(4, 'little')
    return bytes(out)

def bps_apply(patch, src):
    """Aplicador mínimo para verificar el parche generado."""
    p = 4
    def num():
        nonlocal p
        data, shift = 0, 1
        while True:
            x = patch[p]; p += 1
            data += (x & 0x7F) * shift
            if x & 0x80: return data
            shift <<= 7; data += shift
    ss, ts, ms = num(), num(), num(); p += ms
    out = bytearray(); end = len(patch) - 12
    while p < end:
        d = num(); act, ln = d & 3, (d >> 2) + 1
        if act == 0: out += src[len(out):len(out) + ln]
        elif act == 1: out += patch[p:p + ln]; p += ln
        else: raise ValueError('acción no soportada')
    return bytes(out)


def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    src = open(sys.argv[1], 'rb').read()
    dst = open(sys.argv[2], 'rb').read()
    if zlib.crc32(src) != JP_CRC:
        sys.exit('%s no es la ROM japonesa original (CRC32 %08X, se esperaba %08X).' % (sys.argv[1], zlib.crc32(src), JP_CRC))
    patch = bps_create(src, dst)
    assert bps_apply(patch, src) == dst, 'el parche BPS no reproduce la ROM'
    open(sys.argv[3], 'wb').write(patch)
    print('Parche: %s (%d KiB); ROM resultante CRC32 %08X' % (sys.argv[3], len(patch) // 1024, zlib.crc32(dst)))


if __name__ == '__main__':
    main()
