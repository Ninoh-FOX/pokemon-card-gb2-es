#!/usr/bin/env python3
"""Genera src/gfx/duel/box_messages.png en castellano (7 cajas de 80x32)."""
import sys
sys.path.insert(0, '/opt/codes/traduccion/tcg2/herramientas')
from PIL import Image
import rotulos as R
RUTA = '/opt/codes/traduccion/tcg2/fuente/src/gfx/duel/box_messages.png'
ORIG = '/opt/codes/traduccion/tcg2/traduccion/gfx_jp/box_messages.png'
CAJAS = [  # BOXMSG_*: líneas
    ['Tu turno'],                 # じぶんの番
    ['Turno rival'],              # あいての番
    ['Revisión', 'Pokémon'],      # ポケモンチェック
    ['¿Quién', 'gana?'],          # 勝敗チェック
    ['Pokémon', 'a la Banca'],    # ポケモン・セット ベンチ
    ['Pokémon', 'Activo'],        # ポケモン・セット バトル場
    ['¿Quién', 'empieza?'],       # せんこう・こうこう けってい
]
src = Image.open(ORIG).convert('L')
caja = src.crop((0, 0, 80, 32))
fila = caja.crop((0, 5, 80, 6))
for y in range(5, 28):
    caja.paste(fila, (0, y))
out = Image.new('L', (80, 32 * len(CAJAS)))
for n, lineas in enumerate(CAJAS):
    im = caja.copy()
    if len(lineas) == 1:
        R.texto(im, 40, 8, lineas[0], escala_y=2, escala_x=2)
    else:
        R.texto(im, 40, 4, lineas[0], escala_x=2, escala_y=1.25)
        R.texto(im, 40, 16, lineas[1], escala_x=2, escala_y=1.25)
    out.paste(im, (0, 32 * n))
out.save(RUTA)

# check_locations.png: 20 tiles verticales (jugador: ACT×3, P, B, 1-5; rival igual).
# Rótulos girados copiados de la columna del TCG1 español (captura de RetroArch):
# ACT y PBn ocupan 3 tiles cada uno; la última fila del rótulo es una separación.
# '#' = fondo, 'o' = tinta, '.' = separación (blanco).
TCG1 = {
    'A': ['########', '########', '########', '#ooooo##', '###o##o#', '###o##o#', '###o##o#', '#ooooo##'],
    'C': ['########', '##oooo##', '#o####o#', '#o####o#', '#o####o#', '########', '######o#', '######o#'],
    'T': ['#oooooo#', '######o#', '######o#', '########', '########', '########', '########', '........'],
    'P': ['########', '########', '########', '#oooooo#', '###o##o#', '###o##o#', '###o##o#', '####oo##'],
    'B': ['########', '#oooooo#', '#o##o#o#', '#o##o#o#', '#o##o#o#', '##oo#o##', '########', '########'],
    '1': ['########', '#o##o###', '#o###o##', '#oooooo#', '#o######', '#o######', '########', '........'],
    '2': ['#o###o##', '#oo###o#', '#o#o##o#', '#o#o##o#', '#o##o#o#', '#o###o##', '########', '........'],
    '3': ['##o##o##', '#o####o#', '#o##o#o#', '#o##o#o#', '#o##o#o#', '##oo#o##', '########', '........'],
    '4': ['##oo####', '##o#o###', '##o##o##', '##o###o#', '#oooooo#', '##o#####', '########', '........'],
    '5': ['##o##oo#', '#o##o#o#', '#o##o#o#', '#o##o#o#', '#o##o#o#', '##oo##o#', '########', '........'],
}
def tile(c, fondo, tinta):
    t = Image.new('L', (8, 8))
    for y, fila in enumerate(TCG1[c]):
        for x, p in enumerate(fila):
            t.putpixel((x, y), {'#': fondo, 'o': tinta, '.': 255}[p])
    return t
loc = Image.new('L', (8, 160))
grupos = [('ACT', 0, 255), ('PB', 0, 255), ('12345', 0, 255),
          ('ACT', 170, 0), ('PB', 85, 0), ('12345', 85, 0)]
n = 0
for letras, fondo, tinta in grupos:
    for c in letras:
        loc.paste(tile(c, fondo, tinta), (0, 8 * n)); n += 1
loc.save('/opt/codes/traduccion/tcg2/fuente/src/gfx/duel/check_locations.png')

# special_rules.png: 80x16, texto claro (170) con sombra negra sobre blanco
sr = Image.open('/opt/codes/traduccion/tcg2/traduccion/gfx_jp/special_rules.png').convert('L')
for y in range(3, 13):
    for x in range(6, 74):
        sr.putpixel((x, y), 255)
m = R.mapa('Reglas especiales')
w, h = len(m[0]), len(m)
x0 = 6 + (68 - (w + 1)) // 2; y0 = 3 + (10 - (h + 1)) // 2
for y in range(h):
    for x in range(w):
        if m[y][x]:
            for dx, dy, c in ((1, 1, 0), (0, 0, 170)):
                sr.putpixel((x0 + x + dx, y0 + y + dy), c)
# la sombra no debe tapar la tinta
for y in range(h):
    for x in range(w):
        if m[y][x]:
            sr.putpixel((x0 + x, y0 + y), 170)
sr.save('/opt/codes/traduccion/tcg2/fuente/src/gfx/duel/special_rules.png')

# deck_diagnosis.png: 64x32, tinta negra con contorno gris oscuro sobre blanco
def rotulo_contorno(img, cx, y, s, tinta, borde, **k):
    m = R.mapa(s, **k)
    w, h = len(m[0]), len(m)
    x0 = cx - w // 2
    for yy in range(-1, h + 1):
        for xx in range(-1, w + 1):
            if 0 <= yy - 1 < h and 0 <= xx - 1 < w and m[yy - 1][xx - 1]:
                img.putpixel((x0 + xx, y + 1 + yy), borde)
    for yy in range(h):
        for xx in range(w):
            if m[yy][xx]:
                img.putpixel((x0 + xx, y + 1 + yy), tinta)
dd = Image.open('/opt/codes/traduccion/tcg2/traduccion/gfx_jp/deck_diagnosis.png').convert('L')
for y in range(2, 30):
    for x in range(2, 62):
        dd.putpixel((x, y), 255)
rotulo_contorno(dd, 32, 2, 'Dr. Ooyama', 0, 255, escala_y=1.5, espacio=2)
rotulo_contorno(dd, 32, 16, 'Diagnóstico', 0, 255, escala_y=1.5, espacio=2)
dd.save('/opt/codes/traduccion/tcg2/fuente/src/gfx/duel/deck_diagnosis.png')
