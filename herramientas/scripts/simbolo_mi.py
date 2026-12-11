#!/usr/bin/env python3
"""Cambia el símbolo SYM_Lv ($11) de la fuente de símbolos por «MI», como en el TCG1 español."""
from PIL import Image
RUTA = '/opt/codes/traduccion/tcg2/fuente/src/gfx/fonts/symbols.png'
ORIG = '/opt/codes/traduccion/tcg2/traduccion/gfx_jp/symbols.png'
MI = ['........',
      '#.#.###.',
      '#.#..#..',
      '###..#..',
      '###..#..',
      '###..#..',
      '#.#..#..',
      '#.#.###.']
im = Image.open(ORIG).convert('L')
w = im.size[0] // 8
x0, y0 = (0x11 % w) * 8, (0x11 // w) * 8
for y, fila in enumerate(MI):
    for x, c in enumerate(fila):
        im.putpixel((x0 + x, y0 + y), 0 if c == '#' else 255)
im.save(RUTA)
