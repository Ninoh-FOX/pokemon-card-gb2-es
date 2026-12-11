"""Animación de resultado del duelo (gfx/duel/anims/result.png, 6 tiles de ancho):
かち -> GANA, まけ -> PIERDE (dentro de la explosión), ひきわけ -> EMPATE.
Los tiles laterales $08/$09/$18/$19 son comunes a las dos explosiones: solo se vacían igual en ambas."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import rotulos as R
from PIL import Image
T = os.path.join(os.path.dirname(__file__), '..')
im = Image.open(T + '/traduccion/gfx_jp/result.png').convert('L')
get = lambda t, x, y: 3 - im.getpixel(((t % 6) * 8 + x, (t // 6) * 8 + y)) // 85
def put(t, x, y, v): im.putpixel(((t % 6) * 8 + x, (t // 6) * 8 + y), (3 - v) * 85)

def lienzo(filas):
    h = len(filas) * 8; w = 48
    c = [[0] * w for _ in range(h)]
    for r, ids in enumerate(filas):
        for k, t in enumerate(ids):
            if t is None: continue
            for y in range(8):
                for x in range(8): c[r * 8 + y][k * 8 + x] = get(t, x, y)
    return c

def vuelca(c, filas):
    for r, ids in enumerate(filas):
        for k, t in enumerate(ids):
            if t is None: continue
            for y in range(8):
                for x in range(8): put(t, x, y, c[r * 8 + y][k * 8 + x])

def fuera(c):
    """Píxeles conectados al exterior por fondo (0)."""
    h, w = len(c), len(c[0]); vis = set(); pila = [(y, x) for y in range(h) for x in (0, w - 1)] + [(y, x) for x in range(w) for y in (0, h - 1)]
    while pila:
        y, x = pila.pop()
        if (y, x) in vis or not (0 <= y < h and 0 <= x < w) or c[y][x] != 0: continue
        vis.add((y, x)); pila += [(y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)]
    return vis

NEGRITA = {
 'G': ['.####.', '##..##', '##....', '##....', '##.###', '##..##', '##..##', '##..##', '##..##', '.####.'],
 'A': ['.####.', '##..##', '##..##', '##..##', '######', '##..##', '##..##', '##..##', '##..##', '##..##'],
 'N': ['##..##', '###.##', '###.##', '######', '##.###', '##.###', '##..##', '##..##', '##..##', '##..##'],
 'P': ['####.', '##.##', '##.##', '##.##', '####.', '##...', '##...', '##...', '##...', '##...'],
 'I': ['##'] * 10,
 'E': ['####', '##..', '##..', '##..', '###.', '##..', '##..', '##..', '##..', '####'],
 'R': ['####.', '##.##', '##.##', '##.##', '####.', '###..', '##.#.', '##.##', '##.##', '##.##'],
 'D': ['####.', '##.##', '##.##', '##.##', '##.##', '##.##', '##.##', '##.##', '##.##', '####.'],
 'M': ['##....##', '###..###', '########', '##.##.##', '##.##.##', '##....##', '##....##', '##....##', '##....##', '##....##'],
 'T': ['######'] + ['..##..'] * 9,
}

def negrita(s):
    cols = []
    for i, ch in enumerate(s):
        g = NEGRITA[ch]
        for x in range(len(g[0])): cols.append([g[y][x] == '#' for y in range(10)])
        if i < len(s) - 1: cols.append([False] * 10)
    return [[c[y] for c in cols] for y in range(10)]

def texto(c, s, cx, cy, relleno, contorno, x0=0, x1=48):
    bm = negrita(s)
    h, w = len(bm), len(bm[0]); ox, oy = cx - w // 2, cy - h // 2
    assert x0 <= ox - 1 and ox + w + 1 <= x1, (s, ox, w)
    for y in range(h):
        for x in range(w):
            if bm[y][x]:
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        if not bm[y + dy][x + dx] if 0 <= y + dy < h and 0 <= x + dx < w else True:
                            c[oy + y + dy][ox + x + dx] = contorno
    for y in range(h):
        for x in range(w):
            if bm[y][x]: c[oy + y][ox + x] = relleno

def explosion(filas, palabra):
    c = lienzo(filas); out = fuera(c); h = len(c)
    borde = {(y, x) for y in range(h) for x in range(48) if (y, x) not in out and any((y + dy, x + dx) in out for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
    for y in range(h):
        for x in range(48):
            if (y, x) not in out and (y, x) not in borde: c[y][x] = 1
    texto(c, palabra, 24, 16, 3, 2, 8, 40)
    vuelca(c, filas)

GANA = [[None, 0x00, 0x01, 0x02, 0x03, None], [0x08, 0x10, 0x11, 0x12, 0x13, 0x09], [0x18, 0x20, 0x21, 0x22, 0x23, 0x19], [None, 0x30, 0x31, 0x32, 0x33, None]]
PIERDE = [[None, 0x04, 0x05, 0x06, 0x07, None], [0x08, 0x14, 0x15, 0x16, 0x17, 0x09], [0x18, 0x24, 0x25, 0x26, 0x27, 0x19], [None, 0x34, 0x35, 0x28, 0x29, None]]
explosion(GANA, 'GANA')
explosion(PIERDE, 'PIERDE')
EMPATE = [[0x0a, 0x0b, 0x0c, 0x0d, 0x0e, 0x0f], [0x1a, 0x1b, 0x1c, 0x1d, 0x1e, 0x1f], [0x2a, 0x2b, 0x2c, 0x2d, 0x2e, 0x2f]]
c = [[0] * 48 for _ in range(24)]
texto(c, 'EMPATE', 24, 12, 2, 3)
vuelca(c, EMPATE)
im.save(T + '/fuente/src/gfx/duel/anims/result.png')
