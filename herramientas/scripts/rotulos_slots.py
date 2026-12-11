#!/usr/bin/env python3
"""Rótulos de la tragaperras en castellano (slots_bg_icons.png, tilemap227/228).

Cada fila de tilemap = ancho bytes de tiles + ancho bytes de atributos.
$00 y $41 son idénticos (negro): el marco pasa a usar $00 y el $41 queda
para la columna p5 del rótulo de bonus (antes repetía $47 con p11).
"""
import sys
sys.path.insert(0, '/opt/codes/traduccion/tcg2/herramientas')
from PIL import Image
import rotulos as R, tilemap_comp as T
G = '/opt/codes/traduccion/tcg2/traduccion/gfx_jp/'
F = '/opt/codes/traduccion/tcg2/fuente/src/'
ts = Image.open(G + 'slots_bg_icons.png').convert('L')
RELLENO, SOMBRA, FONDO = 170, 85, 0

def lienzo(w, s):
    """Texto de 14 filas en un lienzo de w x 16 (filas 2-15), sombra a la derecha."""
    c = Image.new('L', (w, 16), FONDO)
    m = R.mapa(s, escala_x=2, escala_y=2, espacio=2)
    mw, mh = len(m[0]), len(m)
    assert mh <= 14 and mw + 1 <= w, (s, mw, mh)
    x0 = (w - mw - 1) // 2; y0 = 2 + (14 - mh) // 2
    for y in range(mh):
        for x in range(mw):
            if m[y][x]:
                c.putpixel((x0 + x + 1, y0 + y), SOMBRA)
    for y in range(mh):
        for x in range(mw):
            if m[y][x]:
                c.putpixel((x0 + x, y0 + y), RELLENO)
    return c

def pon(t, img, arriba=0, abajo=0, origen=None):
    """Escribe el tile t; conserva las filas de luces del tile origen (por defecto t)."""
    o = t if origen is None else origen
    ox, oy = (o % 16) * 8, (o // 16) * 8
    luces = [[ts.getpixel((ox + xx, oy + yy)) for xx in range(8)] for yy in range(8)]
    x, y = (t % 16) * 8, (t // 16) * 8
    for yy in range(8):
        for xx in range(8):
            v = luces[yy][xx] if (yy < arriba or yy >= 8 - abajo) else img.getpixel((xx, yy))
            ts.putpixel((x + xx, y + yy), v)

NEGRO = Image.new('L', (8, 8), FONDO)

def banner(cols, texto):
    """cols: lista de (tile_fila0, tile_fila1, tile_fila2, tile_luces_fila0)."""
    c = lienzo(8 * len(cols), texto)
    hechos = set()
    for i, (t0, t1, t2, l0) in enumerate(cols):
        pon(t0, c.crop((i * 8, 0, i * 8 + 8, 8)), arriba=2, origen=l0)
        pon(t1, c.crop((i * 8, 8, i * 8 + 8, 16)))
        if t2 not in hechos:
            pon(t2, NEGRO, abajo=2); hechos.add(t2)

# スロットマシーン (229 y 227): columnas p1..p14
banner([(0x12 + i, 0x22 + i, 0x32 + i, 0x12 + i) for i in range(14)], 'TRAGAPERRAS')

# ボーナスゲーム (228): columnas p2..p13
f0 = [0x44, 0x45, 0x46, 0x41, 0x48, 0x49, 0x4a, 0x4b, 0x4c, 0x47, 0x4e, 0x4f]
l0 = [0x44, 0x45, 0x46, 0x47, 0x48, 0x49, 0x4a, 0x4b, 0x4c, 0x47, 0x4e, 0x4f]
f1 = list(range(0x54, 0x60))
f2 = [0x64, 0x65, 0x66, 0x67, 0x68, 0x69, 0x6a, 0x6b, 0x6c, 0x66, 0x6e, 0x6f]
banner(list(zip(f0, f1, f2, l0)), '¡RONDA EXTRA!')
ts.save(F + 'gfx/slots/slots_bg_icons.png')

def tilemap(n, w, h, cambio):
    d = bytearray(T.descomprimir(open(G + 'tilemap%d.bin' % n, 'rb').read(), w * h * 2))
    cambio(d, w)
    open(F + 'data/maps/tiles/tilemap%d.bin' % n, 'wb').write(T.comprimir(bytes(d)))

def c227(d, w):
    for r in range(18):
        for i in range(w):
            if d[2 * r * w + i] == 0x41:
                d[2 * r * w + i] = 0x00
def c228(d, w):
    d[2 + 3] = 0x41                      # fila 0, p5
    assert d[2 * w + 1] == 0x41; d[2 * w + 1] = 0x00   # fila 1, p1
# 227: basta cambiar el literal $41 (byte 33 del flujo original) por $00
o = bytearray(open(G + 'tilemap227.bin', 'rb').read()); assert o[33] == 0x41; o[33] = 0
d = bytearray(T.descomprimir(open(G + 'tilemap227.bin', 'rb').read(), 720)); c227(d, 20)
assert T.descomprimir(bytes(o), 720) == bytes(d)
open(F + 'data/maps/tiles/tilemap227.bin', 'wb').write(bytes(o))
tilemap(228, 16, 3, c228)
