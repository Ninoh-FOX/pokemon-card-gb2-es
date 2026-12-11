#!/usr/bin/env python3
"""Rótulos de Card Pop! en castellano (escenas normal y rara)."""
import sys
sys.path.insert(0, '/opt/codes/traduccion/tcg2/herramientas')
from PIL import Image, ImageDraw, ImageFont
import tilemap_comp as T
G = '/opt/codes/traduccion/tcg2/traduccion/gfx_jp/'
F = '/opt/codes/traduccion/tcg2/fuente/src/'
FUENTE = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FONDO, RELLENO, BORDE, SOMBRA = 255, 85, 170, 0

def rotulo(lineas, w, h):
    """lineas: [(texto, tamaño, y_centro)] -> lienzo w x h."""
    m = Image.new('1', (w, h), 0); d = ImageDraw.Draw(m); d.fontmode = '1'
    for t, tam, yc in lineas:
        f = ImageFont.truetype(FUENTE, tam)
        b = d.textbbox((0, 0), t, font=f)
        d.text(((w - (b[2] - b[0])) // 2 - b[0], yc - (b[3] - b[1]) // 2 - b[1]), t, font=f, fill=1)
    o = Image.new('L', (w, h), FONDO)
    px = lambda x, y: 0 <= x < w and 0 <= y < h and m.getpixel((x, y))
    for y in range(h):
        for x in range(w):
            if not px(x, y) and any(px(x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
                o.putpixel((x, y), BORDE)
    for y in range(h):
        for x in range(w):
            if not px(x, y) and o.getpixel((x, y)) == FONDO and px(x - 2, y - 2):
                o.putpixel((x, y), SOMBRA)
            if px(x, y):
                o.putpixel((x, y), RELLENO)
    return o

def aplica(n, png, ancho_png, max_tile, filas, cols, lienzo, blanco, attr, conservar=()):
    ts = Image.open(G + png).convert('L')
    d = bytearray(T.descomprimir(open(G + 'tilemap%s.bin' % n, 'rb').read(), 720))
    zona, fuera = set(), set()
    for r in range(18):
        for c in range(20):
            t = d[2 * r * 20 + c]
            (zona if (r in filas and c in cols and (r, c) not in conservar) else fuera).add(t)
    pool = sorted(t for t in zona - fuera - {blanco} if t < max_tile)
    vistos = {}
    for i, r in enumerate(filas):
        for j, c in enumerate(cols):
            if (r, c) in conservar:
                continue
            cel = lienzo.crop((j * 8, i * 8, j * 8 + 8, i * 8 + 8))
            k = 2 * r * 20 + c
            if set(cel.getdata()) == {FONDO}:
                d[k] = blanco; continue
            key = cel.tobytes()
            if key not in vistos:
                t = pool.pop(0); vistos[key] = t
                ts.paste(cel, ((t % ancho_png) * 8, (t // ancho_png) * 8))
            d[k] = vistos[key]; d[k + 20] = attr[r] if isinstance(attr, dict) else attr
    print(n, 'tiles', len(vistos), 'sobran', len(pool))
    ts.save(F + 'gfx/link/' + png)
    c = T.comprimir(bytes(d)); assert T.descomprimir(c, 720) == bytes(d)
    print(n, 'tamaño', len(c), 'original', len(open(G + 'tilemap%s.bin' % n, 'rb').read()))
    open(F + 'data/maps/tiles/tilemap%s.bin' % n, 'wb').write(c)

if __name__ == '__main__':
    # Card Pop! normal: filas 2-4, columnas 2-17
    lz = rotulo([('Card Pop!', 20, 12)], 128, 24)
    aplica('22B', 'card_pop_scene.png', 16, 103, [2, 3, 4], list(range(2, 18)), lz, 0x10, 0x0a)
    # Card Pop! raro: «★ RARO ★» (filas 0-2, estrellas conservadas) y «Card Pop!» (filas 3-5)
    estrellas = {(r, c) for r in (1, 2) for c in (3, 4, 5, 14, 15, 16)}
    lz = rotulo([('RARO', 18, 15), ('Card Pop!', 20, 32)], 128, 48)
    aplica('22D', 'rare_card_pop_scene.png', 4, 124, list(range(6)), list(range(2, 18)), lz, 0x3b,
           {0: 0x0b, 1: 0x0b, 2: 0x0b, 3: 0x0a, 4: 0x0a, 5: 0x0a}, estrellas)
