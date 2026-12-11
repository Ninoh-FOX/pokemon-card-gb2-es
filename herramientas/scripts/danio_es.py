"""Sprites de la animación de daño: 弱点 -> «Débil», 抵抗力 -> «Resist.» (gfx/duel/anims/damage.png).
Debilidad: tiles $0b-$0d (arriba) y $0e-$10 (abajo), 24x16. Resistencia: $11-$14 / $15-$18, 32x16.
Estilo del original: relleno claro (1) con contorno oscuro (3) sobre transparente (0)."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import rotulos as R
from PIL import Image
T = os.path.join(os.path.dirname(__file__), '..')
im = Image.open(T + '/traduccion/gfx_jp/damage.png').convert('L')

def bloque(texto, ancho, tildes=()):
    bm = R.mapa(texto, escala_y=2)
    for x in tildes:  # tilde de 1 px en la fila de las mayúsculas, sobre una minúscula
        bm[0][x] = 1
    w, h = len(bm[0]), len(bm)
    lz = [[0] * ancho for _ in range(16)]
    x0, y0 = (ancho - w) // 2, (16 - h) // 2
    for y in range(h):
        for x in range(w):
            if bm[y][x]:
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        yy, xx = y0 + y + dy, x0 + x + dx
                        if 0 <= yy < 16 and 0 <= xx < ancho and lz[yy][xx] == 0:
                            lz[yy][xx] = 3
    for y in range(h):
        for x in range(w):
            if bm[y][x]:
                lz[y0 + y][x0 + x] = 1
    return lz

def coloca(lz, arriba, abajo):
    for fila, tiles in ((0, arriba), (1, abajo)):
        for i, t in enumerate(tiles):
            for y in range(8):
                for x in range(8):
                    im.putpixel(((t % 5) * 8 + x, (t // 5) * 8 + y), (3 - lz[fila * 8 + y][i * 8 + x]) * 85)

# «Débil»: en «Debil» la e ocupa x 4-6; la tilde va en x 5-6 de la fila 0 (16 px no dan para la é del rótulo)
coloca(bloque('Debil', 24, tildes=(5, 6)), [0x0b, 0x0c, 0x0d], [0x0e, 0x0f, 0x10])
coloca(bloque('Resist.', 32), [0x11, 0x12, 0x13, 0x14], [0x15, 0x16, 0x17, 0x18])
im.save(T + '/fuente/src/gfx/duel/anims/damage.png')
