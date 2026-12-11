#!/usr/bin/env python3
"""Carteles de torneo de los mapas (texto incrustado en tilesets).
- Salón de Desafíos (tilemap 034): ポケモンカード/チャレンジカップ -> Cartas Pokémon / Copa Reto
- Salón GR (056, variante 057): グレートロケット団/チャレンジカップ|キングカップ -> Team GR / Copa Reto|Copa del Rey
- Cúpula Pokémon (0B8, variante 0B9): ポケモンドーム/ファイナルカップ|グランドマスター杯 -> Cúpula Pokémon / Copa Final|Copa G. Maestros
Los tilemaps de mapa van por filas: ancho ids + ancho atributos; id t -> tile (t-$80)&$ff del tileset.
Se parte siempre de traduccion/gfx_jp/<tileset>.png. Solo se tocan tiles que no aparecen fuera
de las zonas editadas; si un tile se comparte entre carteles, su contenido debe coincidir."""
import os, re, sys, glob
sys.path.insert(0, os.path.dirname(__file__))
import tilemap_comp as T, rotulos as R
from PIL import Image
D = os.path.join(os.path.dirname(__file__), '..')
F = D + '/fuente/src/'

dims = {}
for f in glob.glob(F + 'data/maps/tilemaps*.asm'):
    for m in re.finditer(r'Tilemap(\w+)::\n\tdb (\d+) ; width\n\tdb (\d+)', open(f).read()):
        dims[m.group(1)] = (int(m.group(2)), int(m.group(3)))
map_gfx = re.findall(r'map_gfx TILEMAP_(\w+), TILESET_(\w+),', open(F + 'data/map_gfx.asm').read())

def tilemap(tm):
    w, h = dims[tm]
    d = T.descomprimir(open(F + 'data/maps/tiles/tilemap%s.bin' % tm, 'rb').read(), w * h * 2)
    return w, h, [[(d[2 * r * w + c], d[2 * r * w + w + c]) for c in range(w)] for r in range(h)]

# (tileset png, constante TILESET, tilemaps extra cargados por script,
#  carteles: (tilemap, fila0, col0, [(línea, x0, x1, y)]) con coordenadas en píxeles relativas a fila0/col0,
#  zona: (x0, x1, y0, y1) a limpiar, color fondo, color tinta)
CARTELES = [
    ('tcg_challenge_hall', 'TCG_CHALLENGE_HALL', ['038'], 1, 3, [
        ('034', 1, 10, (16, 77, 8, 24, (77, 80, 16, 21)), [('Cartas Pokémon', 8), ('Copa Reto', 16)]),
    ]),
    ('gr_challenge_hall1', 'GR_CHALLENGE_HALL', ['057'], 2, 0, [
        ('056', 0, 10, (16, 80, 16, 32), [('Team GR', 16), ('Copa Reto', 24)]),
        ('057', 0, 0, (16, 80, 16, 32), [('Team GR', 16), ('Copa del Rey', 24)]),
    ]),
    ('pokemon_dome_back', 'POKEMON_DOME_BACK', ['0B9'], 1, 3, [
        ('0B8', 1, 10, (12, 82, 4, 28, (82, 84, 16, 27)), [('Cúpula Pokémon', 6), ('Copa Final', 18)]),
        ('0B9', 1, 0, (12, 82, 4, 28, (82, 84, 16, 27)), [('Cúpula Pokémon', 6), ('Copa G. Maestros', 18)]),
    ]),
]

def procesa(nombre, cte, extra, fondo, tinta, carteles):
    ts = Image.open(D + '/traduccion/gfx_jp/%s.png' % nombre).convert('L'); tw = ts.width // 8
    idx = lambda t: (t - 0x80) & 0xff
    def tile_px(i):
        return [3 - ts.getpixel(((i % tw) * 8 + x, (i // tw) * 8 + y)) // 85 for y in range(8) for x in range(8)]
    nuevos = {}   # tile -> contenido
    zonas = set() # (tilemap, fila, col) editadas
    for tm, r0, c0, zona, lineas in carteles:
        x0, x1, y0, y1 = zona[:4]; extra_r = zona[4:]
        w, h, m = tilemap(tm)
        ancho_px = 12 * 8
        filas = (max([y1] + [e[3] for e in extra_r]) + 7) // 8; cols = 12
        cv = [[0] * ancho_px for _ in range(filas * 8)]
        for r in range(filas):
            for c in range(cols):
                t, a = m[r0 + r][c0 + c]
                assert not a & 0x60, 'tile volteado en cartel'
                px = tile_px(idx(t))
                for i, v in enumerate(px): cv[r * 8 + i // 8][c * 8 + i % 8] = v
        for y in range(y0, y1):
            for x in range(x0, x1): cv[y][x] = fondo
        for ex0, ex1, ey0, ey1 in extra_r:
            for y in range(ey0, ey1):
                for x in range(ex0, ex1): cv[y][x] = fondo
        for s, yy in lineas:
            bm = R.mapa(s); an = len(bm[0])
            assert an <= x1 - x0, (s, an, x1 - x0)
            xs = x0 + (x1 - x0 - an) // 2
            if len(bm) == 7: yy += 1
            for y, fila in enumerate(bm):
                for x, v in enumerate(fila):
                    if v: cv[yy + y][xs + x] = tinta
        for r in range(filas):
            for c in range(cols):
                if not any(c * 8 < b and c * 8 + 8 > a and r * 8 < d and r * 8 + 8 > e
                           for a, b, e, d in [(x0, x1, y0, y1)] + list(extra_r)): continue
                t = m[r0 + r][c0 + c][0]
                blk = [cv[r * 8 + y][c * 8 + x] for y in range(8) for x in range(8)]
                if blk == tile_px(idx(t)) and t not in nuevos: continue
                if t in nuevos and nuevos[t] != blk:
                    raise SystemExit(f'{nombre}: tile {t:02x} compartido con contenido distinto ({tm} f{r} c{c})')
                nuevos[t] = blk; zonas.add((tm, r0 + r, c0 + c))
    # el tile no puede aparecer en ningún otro sitio
    usos = [tm for tm, t in map_gfx if t == cte] + extra
    for tm in usos:
        w, h, m = tilemap(tm)
        for r in range(h):
            for c in range(w):
                t = m[r][c][0]
                if t in nuevos and (tm, r, c) not in zonas and nuevos[t] != tile_px(idx(t)):
                    raise SystemExit(f'{nombre}: tile {t:02x} también se usa en {tm} f{r} c{c}')
    for t, blk in nuevos.items():
        i = idx(t)
        for k, v in enumerate(blk): ts.putpixel(((i % tw) * 8 + k % 8, (i // tw) * 8 + k // 8), (3 - v) * 85)
    ts.save(F + 'gfx/tilesets/%s.png' % nombre)
    print(nombre, 'tiles cambiados:', len(nuevos))

for c in CARTELES: procesa(*c)
