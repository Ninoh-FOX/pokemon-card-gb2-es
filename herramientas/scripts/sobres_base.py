"""Carga/guarda los sobres (escenas 8x12) como imagen de índices de color 64x96."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import tilemap_comp as T
from PIL import Image
RAIZ = os.path.join(os.path.dirname(__file__), '..')
F = RAIZ + '/fuente/src/'
JP = RAIZ + '/traduccion/gfx_jp/'
SOBRES = {
 'beginning': ('212', 'booster_packs/beginning_pack'),
 'legendary': ('213', 'booster_packs/legendary_pack'),
 'fossil':    ('214', 'booster_packs/fossil_pack'),
 'psychic':   ('215', 'booster_packs/psychic_pack'),
 'flying':    ('216', 'booster_packs/flying_pack'),
 'rocket':    ('217', 'booster_packs/rocket_pack'),
 'ambition':  ('218', 'booster_packs/ambition_pack'),
 'present':   ('219', 'booster_packs/present_pack'),
 'intro_base':   ('21A', 'titlescreen/booster_packs/intro_base_set'),
 'intro_jungle': ('21B', 'titlescreen/booster_packs/intro_jungle'),
 'intro_fossil': ('21C', 'titlescreen/booster_packs/intro_fossil'),
 'intro_rocket': ('21D', 'titlescreen/booster_packs/intro_team_rocket'),
}

def png_jp(png):
    p = JP + os.path.basename(png) + '.png'
    return p if os.path.exists(p) else F + 'gfx/' + png + '.png'

def carga(nombre):
    n, png = SOBRES[nombre]
    ts = Image.open(png_jp(png)).convert('L')
    w = ts.width // 8
    tm = JP + 'tilemap%s.bin' % n
    if not os.path.exists(tm):
        tm = F + 'data/maps/tiles/tilemap%s.bin' % n
    d = T.descomprimir(open(tm, 'rb').read(), 192)
    idx = [[0] * 64 for _ in range(96)]
    tiles = [[0] * 8 for _ in range(12)]
    attrs = [[0] * 8 for _ in range(12)]
    for r in range(12):
        for c in range(8):
            t = d[16 * r + c]; tiles[r][c] = t; attrs[r][c] = d[16 * r + 8 + c]
            for y in range(8):
                for x in range(8):
                    idx[r * 8 + y][c * 8 + x] = 3 - ts.getpixel(((t % w) * 8 + x, (t // w) * 8 + y)) // 85
    return dict(nombre=nombre, png=png, ts=ts, w=w, idx=idx, tiles=tiles, attrs=attrs)

def guarda(s):
    ts = s['ts'].copy(); w = s['w']; hecho = {}
    for r in range(12):
        for c in range(8):
            t = s['tiles'][r][c]
            blk = tuple(s['idx'][r * 8 + y][c * 8 + x] for y in range(8) for x in range(8))
            if t in hecho and hecho[t] != blk:
                raise SystemExit('%s: tile %02x repetido con contenido distinto (%d,%d)' % (s['nombre'], t, r, c))
            hecho[t] = blk
            for y in range(8):
                for x in range(8):
                    ts.putpixel(((t % w) * 8 + x, (t // w) * 8 + y), (3 - blk[y * 8 + x]) * 85)
    ts.save(F + 'gfx/' + s['png'] + '.png')

import re as _re
PALETAS = dict(zip(SOBRES, ['154', '155', '156', '157', '158', '159', '15A', '15B', '15C', '15D', '15E', '15F']))

def paletas(nombre):
    src = open(F + 'data/palettes2.asm').read()
    blk = src.split('Palette%s::' % PALETAS[nombre])[1].split('\nPalette')[0]
    c = [tuple(int(v) for v in m) for m in _re.findall(r'rgb\s+(\d+),\s*(\d+),\s*(\d+)', blk)]
    return [c[i * 4:i * 4 + 4] for i in range(len(c) // 4)]

def color(s, x, y, i):
    """Color RGB real del índice i en el tile que contiene (x, y)."""
    if 'pals' not in s:
        s['pals'] = paletas(s['nombre'])
    return s['pals'][(s['attrs'][y // 8][x // 8] & 7) - 2][i]

def indice_cercano(s, x, y, rgb):
    pal = [color(s, x, y, i) for i in range(4)]
    return min(range(4), key=lambda i: sum((a - b) ** 2 for a, b in zip(pal[i], rgb)))
