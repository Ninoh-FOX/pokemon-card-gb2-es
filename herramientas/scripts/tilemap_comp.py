#!/usr/bin/env python3
"""Compresión de tilemaps de TCG2 (home/decompress.asm)."""
def descomprimir(data, n):
    buf = bytearray(256); wp = 0xef  # LOW(wDecompressionSecondaryBufferStart) se ajusta abajo
    out = []; pos = 0; bits = 1; cmd = 0; toggle = 0; lens = 0; rep = 0; off = 0
    buf = bytearray(256); wp = START
    while len(out) < n:
        if rep:
            rep -= 1
            a = buf[off]; off = (off + 1) & 255
            buf[wp] = a; wp = (wp + 1) & 255; out.append(a); continue
        bits -= 1
        if bits == 0:
            bits = 8; cmd = data[pos]; pos += 1
        bit = (cmd >> 7) & 1; cmd = (cmd << 1) & 255
        a = data[pos]; pos += 1
        if bit:
            buf[wp] = a; wp = (wp + 1) & 255; out.append(a); continue
        off = a
        if not toggle:
            toggle = 1; lens = data[pos]; pos += 1; rep = ((lens >> 4) & 15) + 1
        else:
            toggle = 0; rep = (lens & 15) + 1
        # repite un byte ahora (como .repeat_byte), el resto en las siguientes llamadas
        a = buf[off]; off = (off + 1) & 255
        buf[wp] = a; wp = (wp + 1) & 255; out.append(a)
    return bytes(out)

def comprimir_literal(data):
    out = bytearray()
    for i in range(0, len(data), 8):
        out.append(0xff); out += data[i:i + 8]
    return bytes(out)
START = 0xef

def comprimir(data):
    """Compresor voraz compatible con DecompressData (repeticiones de 2-17 bytes)."""
    buf = bytearray(256); wp = START
    cmds = []          # lista de ('L', byte) o ('R', off, largo)
    i = 0; n = len(data); tog = 0
    while i < n:
        mejor_len, mejor_off = 0, 0
        for off in range(256):
            # simula la copia con solapamiento
            l = 0; b = bytearray(buf); w = wp; o = off
            while i + l < n and l < 17:
                v = b[o]
                if v != data[i + l]: break
                b[w] = v; w = (w + 1) & 255; o = (o + 1) & 255; l += 1
            if l > mejor_len:
                mejor_len, mejor_off = l, off
                if l == 17: break
        if mejor_len >= (2 if tog else 3):
            tog ^= 1
            cmds.append(('R', mejor_off, mejor_len))
            o = mejor_off
            for _ in range(mejor_len):
                v = buf[o]; buf[wp] = v; wp = (wp + 1) & 255; o = (o + 1) & 255
            i += mejor_len
        else:
            cmds.append(('L', data[i]))
            buf[wp] = data[i]; wp = (wp + 1) & 255; i += 1
    out = bytearray(); toggle = 0; pend = None
    for k in range(0, len(cmds), 8):
        grupo = cmds[k:k + 8]
        cb = 0
        for j, c in enumerate(grupo):
            if c[0] == 'L': cb |= 0x80 >> j
        if len(grupo) < 8:
            cb |= (0xff >> len(grupo))  # bits sobrantes: literales (no se leen)
        out.append(cb)
        for c in grupo:
            if c[0] == 'L':
                out.append(c[1])
            elif not toggle:
                out.append(c[1]); pend = len(out); out.append((c[2] - 2) << 4); toggle = 1
            else:
                out.append(c[1]); out[pend] |= (c[2] - 2); toggle = 0
    return bytes(out)
