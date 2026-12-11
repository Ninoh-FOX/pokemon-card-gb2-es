"""Pantallita de la Game Boy del menú Card Pop! (link/card_pop_menu.png, tilemap 22A):
カードポン! -> «Card / Pop!» en dos líneas. Interior de la pantalla: x 12..35, y 7..26 del
recorte filas 3-6 / columnas 1-6 del tilemap."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import tilemap_comp as T, rotulos as R
from PIL import Image
D = os.path.join(os.path.dirname(__file__), '..')
ts = Image.open(D + '/traduccion/gfx_jp/card_pop_menu.png').convert('L'); w = ts.width // 8
d = T.descomprimir(open(D + '/fuente/src/data/maps/tiles/tilemap22A.bin', 'rb').read(), 720)
tile = lambda r, c: d[2 * r * 20 + c]
uso = {}
for r in range(18):
    for c in range(20): uso[tile(r, c)] = uso.get(tile(r, c), 0) + 1
# lienzo filas 3..6, columnas 1..6
cv = [[3 - ts.getpixel(((tile(3 + y // 8, 1 + x // 8) % w) * 8 + x % 8, (tile(3 + y // 8, 1 + x // 8) // w) * 8 + y % 8)) // 85
       for x in range(48)] for y in range(32)]
for y in range(7, 27):
    for x in range(12, 36): cv[y][x] = 0
yy = 8
for linea in ('Card', 'Pop!'):
    bm = R.mapa(linea); ancho = len(bm[0]); x0 = 12 + (24 - ancho) // 2
    for y, fila in enumerate(bm):
        for x, v in enumerate(fila):
            if v: cv[yy + y][x0 + x] = 3
    yy += len(bm) + 3
hecho = {}
for r in range(4):
    for c in range(6):
        t = tile(3 + r, 1 + c)
        blk = [cv[r * 8 + y][c * 8 + x] for y in range(8) for x in range(8)]
        if t in hecho and hecho[t] != blk: raise SystemExit(f'tile {t:02x} compartido con contenido distinto')
        if uso[t] > 1 and blk != [3 - ts.getpixel(((t % w) * 8 + x, (t // w) * 8 + y)) // 85 for y in range(8) for x in range(8)]:
            raise SystemExit(f'tile {t:02x} se usa {uso[t]} veces y cambiaría')
        hecho[t] = blk
for t, blk in hecho.items():
    for i, v in enumerate(blk): ts.putpixel(((t % w) * 8 + i % 8, (t // w) * 8 + i // 8), (3 - v) * 85)
ts.save(D + '/fuente/src/gfx/link/card_pop_menu.png')
print('ok')
