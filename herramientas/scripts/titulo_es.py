#!/usr/bin/env python3
"""Subtítulo del título en castellano: «¡LLEGA EL / TEAM GR!» (sustituye a «GR団 参上!»)."""
from PIL import Image, ImageDraw, ImageFont
FUENTE = '/usr/share/fonts/opentype/urw-base35/NimbusSansNarrow-BoldOblique.otf'

def linea(texto, w, h, tam, ajuste_x=0, ajuste_y=0):
    f = ImageFont.truetype(FUENTE, tam)
    m = Image.new('1', (w * 2, h * 2), 0)
    d = ImageDraw.Draw(m); d.fontmode = '1'
    x0, y0, x1, y1 = d.textbbox((0, 0), texto, font=f)
    d.text(((w - (x1 - x0)) // 2 - x0 + ajuste_x, (h - (y1 - y0)) // 2 - y0 - 1 + ajuste_y), texto, font=f, fill=1)
    m = m.crop((0, 0, w, h))
    out = Image.new('L', (w, h), 255)
    for y in range(h):
        for x in range(w):
            if m.getpixel((x, y)):
                for dx, dy in ((1, 1), (2, 1)):
                    if x + dx < w and y + dy < h:
                        out.putpixel((x + dx, y + dy), 85)
    for y in range(h):
        for x in range(w):
            if m.getpixel((x, y)):
                out.putpixel((x, y), 0)
    return out, (x1 - x0, y1 - y0)

if __name__ == '__main__':
    import sys
    a, sa = linea('¡LLEGA EL', 128, 24, int(sys.argv[1]))
    b, sb = linea('TEAM GR!', 128, 32, int(sys.argv[2]))
    print(sa, sb)
    o = Image.new('L', (128, 56), 255); o.paste(a, (0, 0)); o.paste(b, (0, 24))
    o.resize((512, 224), Image.NEAREST).save(sys.argv[3])

def generar():
    import sys
    sys.path.insert(0, '/opt/codes/traduccion/tcg2/herramientas')
    import tilemap_comp as T
    G = '/opt/codes/traduccion/tcg2/traduccion/gfx_jp/'
    F = '/opt/codes/traduccion/tcg2/fuente/src/'
    ts = Image.open(G + 'title_screen.png').convert('L')
    def dec(n, w, h):
        return bytearray(T.descomprimir(open(G + 'tilemap%s.bin' % n, 'rb').read(), w * h * 2))
    m21f, m220 = dec('21F', 18, 3), dec('220', 18, 4)
    pool = []
    for d, w, h in ((m21f, 18, 3), (m220, 18, 4)):
        for r in range(h):
            for c in range(w):
                t = d[2 * r * w + c]
                if t != 0x61 and t not in pool:
                    pool.append(t)
    # $bc-$bf no llegan a la ROM (-x 4 en el Makefile)
    a, _ = linea('¡LLEGA EL', 128, 24, 26)
    b, _ = linea('TEAM GR!', 128, 32, 29, 0, -2)  # 3 filas de tiles: ahorra tiles para el logo
    usados = {}
    def asigna(img, d, w, h):
        for r in range(h):
            for c in range(w):
                d[2 * r * w + c] = 0x61; d[2 * r * w + w + c] = 0x0f
            for c in range(16):
                cel = img.crop((c * 8, r * 8, c * 8 + 8, r * 8 + 8))
                if set(cel.getdata()) == {255}:
                    continue
                k = cel.tobytes()
                if k not in usados:
                    t = pool.pop(0); usados[k] = t
                    ts.paste(cel, ((t % 16) * 8, (t // 16) * 8))
                d[2 * r * w + 1 + c] = usados[k]; d[2 * r * w + w + 1 + c] = 0x0d
    asigna(a, m21f, 18, 3)
    asigna(b, m220, 18, 4)
    # logo «ポケモンカード» -> logo «Pokémon» del TCG1 (cols 0-10, filas 0-3, paleta 6)
    # + franja roja «CARD» (fila 4, paleta 4); col. 11 = solo el arranque de la «G» de GB
    m21e = dec('21E', 20, 6)
    zona, fuera = set(), set()
    for r in range(6):
        for c in range(20):
            t = m21e[2 * r * 20 + c]
            (zona if (c <= 11 and r <= 4) else fuera).add(t)
    pool += sorted(zona - fuera - {0x61})
    lg, attr = logo_tcg1()
    # columna 11: la «G» de GB empieza en esta diagonal (x de su borde izquierdo por fila)
    borde = {1: [8, 8, 8, 7, 7, 6, 5, 5], 2: [5, 4, 4, 3, 3, 3, 3, 3], 3: [3, 4, 4, 5, 5, 6, 7, 8]}
    for r, xs in borde.items():
        t = m21e[2 * r * 20 + 11]
        for y in range(8):
            for x in range(xs[y], 8):
                lg.putpixel((88 + x, r * 8 + y), ts.getpixel(((t % 16) * 8 + x, (t // 16) * 8 + y)))
    vistos = {}
    for r in range(5):
        for c in range(12):
            cel = lg.crop((c * 8, r * 8, c * 8 + 8, r * 8 + 8))
            i = 2 * r * 20 + c
            if set(cel.getdata()) == {255}:
                m21e[i] = 0x61; m21e[i + 20] = 0x0f; continue
            k = cel.tobytes()
            if k not in vistos:
                t = pool.pop(0); vistos[k] = t
                ts.paste(cel, ((t % 16) * 8, (t // 16) * 8))
            m21e[i] = vistos[k]; m21e[i + 20] = attr(c, r)
    c = T.comprimir(bytes(m21e)); assert T.descomprimir(c, len(m21e)) == bytes(m21e)
    open(F + 'data/maps/tiles/tilemap21E.bin', 'wb').write(c)
    print('21E', len(c), 'original', len(open(G + 'tilemap21E.bin', 'rb').read()))
    for t in pool:  # tiles sobrantes: en blanco
        ts.paste(Image.new('L', (8, 8), 255), ((t % 16) * 8, (t // 16) * 8))
    ts.save(F + 'gfx/titlescreen/title_screen.png')
    for n, d in (('21F', m21f), ('220', m220)):
        c = T.comprimir(bytes(d)); assert T.descomprimir(c, len(d)) == bytes(d)
        open(F + 'data/maps/tiles/tilemap%s.bin' % n, 'wb').write(c)
    print('tiles usados', len(usados), 'sobrantes', len(pool))

def logo(t1='POKéMON', t2='CARD', tam1=19, tam2=19, pos1=(2, 0), pos2=(22, 19)):
    """Lienzo de 88x40 (columnas 1-11, filas 0-4 del tilemap 21E): amarillo con contorno negro."""
    w, h = 88, 40
    m = Image.new('1', (w, h), 0); d = ImageDraw.Draw(m); d.fontmode = '1'
    for t, tam, (x, y) in ((t1, tam1, pos1), (t2, tam2, pos2)):
        f = ImageFont.truetype(FUENTE, tam)
        bx = d.textbbox((0, 0), t, font=f)
        d.text((x - bx[0], y - bx[1] + 1), t, font=f, fill=1)
    out = Image.new('L', (w, h), 255)
    for y in range(h):
        for x in range(w):
            if any(0 <= x + dx < w and 0 <= y + dy < h and m.getpixel((x + dx, y + dy))
                   for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
                out.putpixel((x, y), 0)
    for y in range(h):
        for x in range(w):
            if m.getpixel((x, y)):
                out.putpixel((x, y), 170)
    return out


LOGO_TCG1 = '/opt/codes/traduccion/tcg2/traduccion/logo_pokemon_titulo.txt'


def logo_tcg1():
    """Lienzo 96x40 (cols 0-11, filas 0-4 de 21E) y función de atributo por casilla.
    Logo «Pokémon» del título del TCG1 (reducido a 88x32; Y relleno, B contorno, N sombra)
    con la paleta 6 de Palette167 (blanco, amarillo, azul, azul marino), que no usa nada más:
    las 1-3 las pisa la carta que pasa por el título y la 0 la usan los rellenos en blanco, y bajo él la franja
    «CARD» (paleta 4: blanco, amarillo, rojo, negro), como «TRADING CARD GAME» del TCG1."""
    import sys
    sys.path.insert(0, '/opt/codes/traduccion/tcg2/herramientas')
    import rotulos as R
    w, h = 96, 40
    out = Image.new('L', (w, h), 255)
    filas = open(LOGO_TCG1).read().split()
    for y, f in enumerate(filas):
        for x, ch in enumerate(f):
            if ch != '.':
                out.putpixel((x, y), {'Y': 170, 'B': 85, 'N': 0}[ch])
    # franja roja x 8..79 (casillas 1-9, ajustada a la rejilla); letras blancas de doble ancho
    x0, x1 = 8, 79
    for x in range(x0, x1 + 1):
        for y in range(32, 40):
            out.putpixel((x, y), 85)
    m = R.mapa('CARD')
    m = [[v for v in fila for _ in (0, 1)] for fila in m]  # doble ancho, como la franja del TCG1
    mw, mh = len(m[0]), len(m)
    mx = (x0 + x1 + 1 - mw) // 2; my = 33
    for y in range(mh):
        for x in range(mw):
            if m[y][x]:
                out.putpixel((mx + x, my + y), 255)
    def attr(c, r):
        return 0x0c if (r == 4 or c == 11) else 0x0e
    return out, attr
