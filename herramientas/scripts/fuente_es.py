"""Amplía la fuente de medio ancho (half_width.png, $20-$7F) hasta $FF y dibuja
los caracteres españoles en sus posiciones ISO-8859-1.
Uso: python3 fuente_es.py original.png salida.png [muestra.png]"""
import sys
from PIL import Image

src = Image.open(sys.argv[1]).convert('L'); px = src.load()

def glyph(code):
    i = code - 0x20; x0, y0 = (i % 8) * 8, (i // 8) * 8
    return ['' .join('#' if px[x0 + x, y0 + y] < 128 else '.' for x in range(4)) for y in range(8)]

def squeeze(rows, drop):
    """filas 2-7 (minúscula) o 1-7 (mayúscula) -> 5 filas quitando las indicadas"""
    return [r for i, r in enumerate(rows) if i not in drop]

BLANK = '....'
def accented(base, mark, upper):
    g = glyph(ord(base))
    if upper:
        # mayúscula: 7 filas -> 6 (sin perder la barra de A/E), acento en la fila 0
        body = squeeze(g[1:8], {2} if base in 'AE' else {3})
        assert len(body) == 6, (base, body)
        return [mark, BLANK] + body
    # minúscula: 6 filas -> 5, acento en la fila 1 (como la é original)
    body = squeeze(g[2:8], {2})
    assert len(body) == 5, (base, body)
    return [BLANK, mark, BLANK] + body

ACUTE, DIER, TILDE = '.##.', '#.#.', '###.'
NEW = {}
for low, up, mark in (('a', 'A', ACUTE), ('e', 'E', ACUTE), ('i', 'I', ACUTE), ('o', 'O', ACUTE),
                      ('u', 'U', ACUTE), ('n', 'N', TILDE), ('u', 'U', DIER)):
    lc = {ACUTE: {'a': 0xE1, 'e': 0xE9, 'i': 0xED, 'o': 0xF3, 'u': 0xFA}, TILDE: {'n': 0xF1}, DIER: {'u': 0xFC}}[mark][low]
    NEW[lc] = accented(low, mark, False)
    NEW[lc - 0x20] = accented(up, mark, True)
# las originales ya existentes: é=$60, É=$40 -> se copian tal cual a $E9/$C9
NEW[0xE9] = glyph(0x60)  # É ($C9) se redibuja con el estilo nuevo
# ¿ y ¡: ? y ! girados 180°
def rot(code): return [r[2::-1] + '.' for r in glyph(code)[::-1]][::1]
def shift_down(rows): return [BLANK] + rows[:-1]
NEW[0xBF] = shift_down(rot(ord('?')))
NEW[0xA1] = shift_down(rot(ord('!')))
# « » (comillas latinas) y º ª
NEW[0xAB] = [BLANK, BLANK, BLANK, '.#.#', '#.#.', '.#.#', BLANK, BLANK]
NEW[0xAB] = [BLANK, BLANK, BLANK, '..#.', '.#..', '#...', '.#..', '..#.']  # «  (3 px, sin pisar el hueco)
NEW[0xBB] = [BLANK, BLANK, BLANK, '#...', '.#..', '..#.', '.#..', '#...']  # »
NEW[0xBA] = [BLANK, '.#..', '#.#.', '.#..', BLANK, '###.', BLANK, BLANK]   # º
NEW[0xAA] = [BLANK, '##..', '.##.', '###.', BLANK, '###.', BLANK, BLANK]   # ª

out = Image.new('L', (64, 224), 255); po = out.load()
out.paste(src, (0, 0))
for code, rows in NEW.items():
    i = code - 0x20; x0, y0 = (i % 8) * 8, (i // 8) * 8
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            po[x0 + x, y0 + y] = 0 if ch == '#' else 255
out.save(sys.argv[2])

if len(sys.argv) > 3:   # muestra: texto en pares, como en la consola
    sample = ['¿Qué tal? ¡Hola, Ñoño! «Pingüino»', 'á é í ó ú ñ ü Á É Í Ó Ú Ñ Ü 1º 2ª',
              'Energía Psíquica: 30 de daño.', 'Elige tu baraja y lánzate al duelo.']
    op = out.load()
    W = max(len(s) for s in sample) * 4
    im = Image.new('L', (W + 8, len(sample) * 16 + 8), 255); pi = im.load()
    for li, s in enumerate(sample):
        for ci, ch in enumerate(s.encode('latin-1')):
            i = (0x60 if ch == 0xE9 and False else ch) - 0x20; x0, y0 = (i % 8) * 8, (i // 8) * 8
            for y in range(8):
                for x in range(4):
                    if op[x0 + x, y0 + y] == 0: pi[4 + ci * 4 + x, 4 + li * 16 + y] = 0
    im.resize((im.size[0] * 5, im.size[1] * 5), Image.NEAREST).save(sys.argv[3])
