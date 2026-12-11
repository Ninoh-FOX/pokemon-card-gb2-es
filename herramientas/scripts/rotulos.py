#!/usr/bin/env python3
"""Rótulos gráficos en castellano a partir de la fuente de medio ancho del juego.

Glifo de la fuente: tile (código ISO-8859-1 - 0x20), 8 por fila en half_width.png.
texto(img, x, y, s, escala_y, negrita): dibuja en negro con contorno blanco.
"""
from PIL import Image
FUENTE = '/opt/codes/traduccion/tcg2/fuente/src/gfx/fonts/half_width.png'
_f = Image.open(FUENTE).convert('L')
NEGRO, OSCURO, CLARO, BLANCO = 0, 85, 170, 255

def glifo(c):
    if c in 'áéíóú':
        b = glifo('aeiou'['áéíóú'.index(c)])
        w = len(b[0]); m = w // 2
        tilde = [[False] * w for _ in range(2)]
        tilde[0][min(w - 1, m + 1)] = True
        tilde[1][m] = True
        return tilde + [[False] * w] + b[3:]
    n = ord(c) - 0x20
    t = _f.crop(((n % 8) * 8, (n // 8) * 8, (n % 8) * 8 + 8, (n // 8) * 8 + 8))
    px = [[t.getpixel((x, y)) < 128 for x in range(8)] for y in range(8)]
    cols = [x for x in range(8) if any(px[y][x] for y in range(8))]
    if not cols:
        return [[False] * 3 for _ in range(8)]
    a, b = min(cols), max(cols)
    return [r[a:b + 1] for r in px]

def mapa(s, escala_y=1, negrita=False, espacio=1, escala_x=1):
    """Devuelve la matriz de píxeles (True = tinta) del texto."""
    filas = round(8 * escala_y)
    out = [[] for _ in range(filas)]
    for i, c in enumerate(s):
        g = glifo(c)
        if negrita and c != ' ':
            g = [r + [False] for r in g]
            g = [[r[x] or (x > 0 and r[x - 1]) for x in range(len(r))] for r in g]
        g = [[v for v in r for _ in range(escala_x)] for r in g]
        for y in range(filas):
            out[y] += g[min(7, int(y * 8 / filas))] + [False] * (espacio if i < len(s) - 1 else 0)
    # quita filas vacías arriba y abajo
    while out and not any(out[0]): out.pop(0)
    while out and not any(out[-1]): out.pop()
    return out

def ancho(s, **k):
    return len(mapa(s, **k)[0]) + 2

def texto(img, cx, y, s, **k):
    """Centra en cx; y = fila superior del contorno."""
    m = mapa(s, **k)
    w, h = len(m[0]), len(m)
    x0 = cx - (w + 2) // 2 + 1
    y0 = y + 1
    for yy in range(-1, h + 1):
        for xx in range(-1, w + 1):
            vec = any(0 <= yy + dy < h and 0 <= xx + dx < w and m[yy + dy][xx + dx]
                      for dy in (-1, 0, 1) for dx in (-1, 0, 1))
            if vec and not (0 <= yy < h and 0 <= xx < w and m[yy][xx]):
                img.putpixel((x0 + xx, y0 + yy), BLANCO)
    for yy in range(h):
        for xx in range(w):
            if m[yy][xx]:
                img.putpixel((x0 + xx, y0 + yy), NEGRO)
    return w + 2, h + 2
