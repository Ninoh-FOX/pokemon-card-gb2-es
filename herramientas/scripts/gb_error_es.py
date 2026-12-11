#!/usr/bin/env python3
"""Logo de la pantalla «solo Game Boy Color» (titlescreen/gb_error.png + tilemap 223):
ポケモンカード -> POKéMON CARD, copiando las celdas del logo ya traducido del título (21E,
columnas 1-11, filas 0-4). Mismo esquema de ids que 21E; el blanco aquí es $cf.
El banco $50 del tilemap tenía 45 bytes libres (2026-12-11): se admite crecer como mucho 16."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import tilemap_comp as T
from PIL import Image
D = os.path.join(os.path.dirname(__file__), '..')
G, F = D + '/traduccion/gfx_jp/', D + '/fuente/src/'
tt = Image.open(F + 'gfx/titlescreen/title_screen.png').convert('L')
d21e = T.descomprimir(open(F + 'data/maps/tiles/tilemap21E.bin', 'rb').read(), 240)
ge = Image.open(G + "gb_error.png").convert("L"); n = 70  # el Makefile recorta las 10 últimas (-x 10)
orig = open(G + 'tilemap223.bin', 'rb').read()
g = bytearray(T.descomprimir(orig, 240))
BL = 0xcf
celda = lambda im, t: im.crop(((t % 16) * 8, (t // 16) * 8, (t % 16) * 8 + 8, (t // 16) * 8 + 8))
zona = {(r, c) for r in range(5) for c in range(1, 12)}
fuera = {g[2 * r * 20 + c] for r in range(6) for c in range(20) if (r, c) not in zona}
dentro = {g[2 * r * 20 + c] for r, c in zona}
pool = sorted((dentro - fuera - {BL}) | (set(range(n)) - dentro - fuera))
vistos = {}
for r, c in sorted(zona):
    t = d21e[2 * r * 20 + c]
    cel = celda(tt, t) if t != 0x61 else Image.new('L', (8, 8), 255)
    i = 2 * r * 20 + c
    if sum(v != 255 for v in cel.getdata()) <= 1:  # 1 píxel suelto de contorno: no hay tile para él
        g[i] = BL; continue
    k = cel.tobytes()
    if k not in vistos:
        nt = pool.pop(0); vistos[k] = nt
        ge.paste(cel, ((nt % 16) * 8, (nt // 16) * 8))
    g[i] = vistos[k]
for t in pool: ge.paste(Image.new('L', (8, 8), 255), ((t % 16) * 8, (t // 16) * 8))
c = T.comprimir(bytes(g)); assert T.descomprimir(c, 240) == bytes(g)
print('tilemap 223:', len(c), 'bytes; original', len(orig), '; tiles libres', len(pool))
if len(c) > len(orig) + 16: raise SystemExit('el tilemap crece demasiado para el banco $50')
open(F + 'data/maps/tiles/tilemap223.bin', 'wb').write(c)
ge.save(F + 'gfx/titlescreen/gb_error.png')
