"""Traduce el texto del arte de los sobres (escenas 212-21D).

Solo cambia píxeles de los tilesets: los tilemaps (banco $50, lleno) no se tocan.
Los originales japoneses se leen de traduccion/gfx_jp/ (se copian ahí la
primera vez), así que el script se puede volver a ejecutar.
"""
import os, shutil, sys
sys.path.insert(0, os.path.dirname(__file__))
import sobres_base as S
import rotulos as R
LOGO_SOBRE = os.path.join(os.path.dirname(__file__), '..', 'traduccion', 'logo_pokemon_sobre.txt')

# Fuente de 3x5 (más anchas M, N, W). Fila 0 reservada para la tilde.
F35 = {
 'A': ['.#.', '#.#', '###', '#.#', '#.#'],
 'B': ['##.', '#.#', '##.', '#.#', '##.'],
 'C': ['.##', '#..', '#..', '#..', '.##'],
 'D': ['##.', '#.#', '#.#', '#.#', '##.'],
 'E': ['###', '#..', '##.', '#..', '###'],
 'F': ['###', '#..', '##.', '#..', '#..'],
 'G': ['.##', '#..', '#.#', '#.#', '.##'],
 'H': ['#.#', '#.#', '###', '#.#', '#.#'],
 'I': ['#', '#', '#', '#', '#'],
 'J': ['..#', '..#', '..#', '#.#', '.#.'],
 'K': ['#.#', '#.#', '##.', '#.#', '#.#'],
 'L': ['#..', '#..', '#..', '#..', '###'],
 'M': ['#...#', '##.##', '#.#.#', '#...#', '#...#'],
 'N': ['#..#', '##.#', '#.##', '#..#', '#..#'],
 'O': ['.#.', '#.#', '#.#', '#.#', '.#.'],
 'P': ['##.', '#.#', '##.', '#..', '#..'],
 'R': ['##.', '#.#', '##.', '#.#', '#.#'],
 'S': ['.##', '#..', '.#.', '..#', '##.'],
 'T': ['###', '.#.', '.#.', '.#.', '.#.'],
 'U': ['#.#', '#.#', '#.#', '#.#', '###'],
 'V': ['#.#', '#.#', '#.#', '#.#', '.#.'],
 'Y': ['#.#', '#.#', '.#.', '.#.', '.#.'],
 'Z': ['###', '..#', '.#.', '#..', '###'],
 '!': ['#', '#', '#', '.', '#'],
 '¡': ['#', '.', '#', '#', '#'],
 ' ': ['.', '.', '.', '.', '.'],
}
TILDES = {'Á': 'A', 'É': 'E', 'Í': 'I', 'Ó': 'O', 'Ú': 'U'}
# Minúsculas: cuerpo de 3 filas (filas 2-4), ascendentes de 5, descendente en fila 5.
# Formato: (filas desde la fila 0, descendente o None)
MIN = {
 'a': (['...', '...', '.##', '#.#', '.##'], None),
 'b': (['#..', '#..', '##.', '#.#', '##.'], None),
 'c': (['...', '...', '.##', '#..', '.##'], None),
 'd': (['..#', '..#', '.##', '#.#', '.##'], None),
 'e': (['...', '...', '.##', '##.', '.##'], None),
 'f': (['.#', '#.', '##', '#.', '#.'], None),
 'g': (['...', '...', '.##', '#.#', '.##'], '##.'),
 'h': (['#..', '#..', '##.', '#.#', '#.#'], None),
 'i': (['.', '#', '.', '#', '#'], None),
 'k': (['#..', '#..', '#.#', '##.', '#.#'], None),
 'l': (['#', '#', '#', '#', '#'], None),
 'm': (['.....', '.....', '####.', '#.#.#', '#.#.#'], None),
 'n': (['...', '...', '##.', '#.#', '#.#'], None),
 'o': (['...', '...', '.#.', '#.#', '.#.'], None),
 'p': (['...', '...', '##.', '#.#', '##.'], '#..'),
 'r': (['..', '..', '.#', '#.', '#.'], None),
 's': (['...', '...', '.##', '.#.', '##.'], None),
 't': (['.#.', '.#.', '###', '.#.', '.##'], None),
 'u': (['...', '...', '#.#', '#.#', '.##'], None),
 'v': (['...', '...', '#.#', '#.#', '.#.'], None),
 'y': (['...', '...', '#.#', '#.#', '.##'], '##.'),
 'z': (['...', '...', '##.', '.#.', '.##'], None),
}
TILDES_MIN = {'á': 'a', 'é': 'e', 'í': 'i', 'ó': 'o', 'ú': 'u'}


def mapa35m(s):
    """Mayúsculas y minúsculas 3x5; devuelve 6 filas (5 + descendente)."""
    cols = []
    for i, ch in enumerate(s):
        if ch in MIN or ch in TILDES_MIN:
            g, d = MIN[TILDES_MIN.get(ch, ch)]
            g = [list(r) for r in g]
            if ch in TILDES_MIN:
                w = len(g[0]); g[1] = ['.'] * w; g[0] = ['.'] * w
                g[0][w // 2 if w < 3 else 2] = '#'
            rows = g + [d or '.' * len(g[0])]
        else:
            rows = F35[ch] + ['.' * len(F35[ch][0])]
        for x in range(len(rows[0])):
            cols.append([rows[y][x] == '#' for y in range(6)])
        if i < len(s) - 1:
            cols.append([False] * 6)
    return [[c[y] for c in cols] for y in range(6)]


def mapa35(s):
    """Devuelve filas de bools (6 de alto: tilde + 5) para s en la fuente 3x5."""
    cols = []
    for i, ch in enumerate(s):
        base = TILDES.get(ch, ch)
        g = F35[base]
        w = len(g[0])
        tilde = [False] * w
        if ch in TILDES:
            tilde[w // 2] = True
        for x in range(w):
            cols.append([tilde[x]] + [g[y][x] == '#' for y in range(5)])
        if i < len(s) - 1:
            cols.append([False] * 6)
    return [[c[y] for c in cols] for y in range(6)]


def pinta(s, bm, x0, y0, color, contorno=None):
    h, w = len(bm), len(bm[0])
    if contorno is not None:
        for y in range(h):
            for x in range(w):
                if bm[y][x]:
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            yy, xx = y0 + y + dy, x0 + x + dx
                            if 0 <= yy < 96 and 0 <= xx < 64:
                                s['idx'][yy][xx] = contorno
    for y in range(h):
        for x in range(w):
            if bm[y][x]:
                s['idx'][y0 + y][x0 + x] = color


def rellena(s, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            s['idx'][y][x] = color


def etiqueta(s, lineas, fondo, tinta, contorno=None):
    """Etiqueta inferior: interior x 2..61, y 82..93."""
    rellena(s, 2, 82, 61, 93, fondo)
    rellena(s, 2, 81, 61, 81, 0)  # quita el adorno de la etiqueta JP
    if len(lineas) == 1 and contorno is not None:
        # una línea: fuente del juego (8 de alto con tilde) y contorno
        bm = R.mapa(lineas[0])
        w = len(bm[0])
        pinta(s, bm, 2 + (60 - w) // 2, 83 + (10 - len(bm)) // 2 + 1, tinta, contorno)
        return
    bms = [mapa35m(l) for l in lineas]
    y = 82 if len(bms) == 2 else 85
    for bm in bms:
        w = len(bm[0])
        pinta(s, bm, 2 + (60 - w) // 2, y, tinta)
        y += 6


ETIQUETAS = {
    'beginning': (['Primeros', 'Pokémon'], 1, 2),
    'legendary': (['Poder', 'Legendario'], 1, 0),
    'fossil':    (['Isla de los', 'Fósiles'], 1, 0),
    'psychic':   (['Superbatalla'], 2, 1, 3),
    'flying':    (['Pokémon', 'Voladores'], 1, 2),
    'rocket':    (['¡Somos el', 'Team Rocket!'], 2, 1),
    'ambition':  (['Ambición', 'Team Rocket'], 1, 0),
    'present':   (['Sobre Regalo'], 2, 1, 3),
}


def mapa_juego(texto, hueco=3):
    """Fuente del juego (7 filas) con espacios estrechos."""
    bms = [R.mapa(w) for w in texto.split(' ')]
    h = max(len(b) for b in bms)
    bms = [[[False] * len(b[0])] * (h - len(b)) + b for b in bms]
    out = [[] for _ in range(h)]
    for i, b in enumerate(bms):
        for y in range(h):
            out[y] += b[y] + ([False] * hueco if i < len(bms) - 1 else [])
    return out


def dist(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b))


def placa(s, lineas, x0, x1, y0, y1, ref=(44, 22), juego=True):
    """Placa blanca redondeada con el texto; color JP si todas las paletas lo tienen."""
    rgb_tinta = S.color(s, ref[0], ref[1], 1)
    rgb_placa = S.color(s, ref[0], ref[1], 0)
    orig = [r[:] for r in s['idx']]
    bms = [mapa_juego(l) if juego else mapa35m(l) for l in lineas]
    alto = sum(len(b) for b in bms) + len(bms) - 1
    y = y0 + (y1 - y0 + 1 - alto) // 2
    pix = []
    for bm in bms:
        w = len(bm[0])
        bx = x0 + (x1 - x0 + 1 - w) // 2
        pix += [(bx + xx, y + yy) for yy in range(len(bm)) for xx in range(w) if bm[yy][xx]]
        y += len(bm) + 1
    exacto = all(dist(S.color(s, x, yy, S.indice_cercano(s, x, yy, rgb_tinta)), rgb_tinta) < 30
                 for x, yy in pix)
    if not exacto:
        rgb_tinta = S.color(s, ref[0], ref[1], 3)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            s['idx'][y][x] = S.indice_cercano(s, x, y, rgb_placa)
    for x, y in ((x0, y0), (x0, y1), (x1, y0), (x1, y1)):
        s['idx'][y][x] = orig[y][x]
    for x, y in pix:
        s['idx'][y][x] = S.indice_cercano(s, x, y, rgb_tinta)
    return exacto


CABECERA = {k: (['Juego de cartas'], 3, 61, 20, 28) for k in ETIQUETAS}  # bajo el logo del TCG1 (19 px)
CABECERA['rocket'] = (['Juego de', 'cartas'], 17, 61, 20, 32, (44, 22), False)


# Logo «POKéMON» dibujado a mano: trazo de 2 px, 11 de alto.
LOGO = {
 'P': ['#####.', '##..##', '##..##', '##..##', '#####.', '##....', '##....', '##....', '##....', '##....', '##....'],
 'O': ['.#####.', '##...##', '##...##', '##...##', '##...##', '##...##', '##...##', '##...##', '##...##', '##...##', '.#####.'],
 'K': ['##..##', '##..##', '##.##.', '##.##.', '####..', '###...', '####..', '##.##.', '##.##.', '##..##', '##..##'],
 'é': ['......', '...##.', '..##..', '......', '.####.', '##..##', '######', '##....', '##....', '##..##', '.####.'],
 'M': ['##....##', '###..###', '########', '##.##.##', '##.##.##', '##....##', '##....##', '##....##', '##....##', '##....##', '##....##'],
 'N': ['##...##', '###..##', '###..##', '####.##', '##.#.##', '##.#.##', '##.####', '##..###', '##..###', '##...##', '##...##'],
}


def mapa_logo(texto='POKéMON'):
    cols = []
    for i, ch in enumerate(texto):
        g = LOGO[ch]
        for x in range(len(g[0])):
            cols.append([g[y][x] == '#' for y in range(11)])
        if i < len(texto) - 1:
            cols.append([False] * 11)
    return [[c[y] for c in cols] for y in range(11)]


def logo(s, rects, cx, y0, relleno=2, contorno=3, fondo=0):
    """Borra el logo JP (rects en blanco) y dibuja POKéMON centrado en cx."""
    for x0, y0r, x1, y1 in rects:
        rellena(s, x0, y0r, x1, y1, fondo)
    bm = mapa_logo()
    w = len(bm[0])
    pinta(s, bm, cx - w // 2, y0 + 1, relleno, contorno)


INTRO_LOGO = {
    'intro_base':   ([(1, 4, 60, 19)], 31, 2),
    'intro_jungle': ([(4, 3, 56, 6), (1, 7, 62, 18)], 31, 2),
    'intro_fossil': ([(3, 3, 56, 6), (1, 7, 57, 18)], 30, 2),
    'intro_rocket': ([(0, 74, 63, 95)], 32, 75),
}


def logo_tcg1_fondo(s, rects, cx, y0, *_):
    """Borra el logo JP (rects con el color de fondo de cada tile) y dibuja el logo «Pokémon»
    de los sobres del TCG1 con el color más parecido de la paleta de cada tile:
    relleno amarillo, contorno azul y borde azul marino."""
    for x0, y0r, x1, y1 in rects:
        for y in range(y0r, y1 + 1):
            for x in range(x0, x1 + 1):
                s['idx'][y][x] = S.indice_cercano(s, x, y, (0, 0, 4))
    filas = open(LOGO_SOBRE).read().split()
    w, h = len(filas[0]), len(filas)
    lx = cx - w // 2
    marca = {}
    for y, f in enumerate(filas):
        for x, ch in enumerate(f):
            if ch != '.':
                marca[(lx + x, y0 + y)] = ch
    for (x, y) in list(marca):
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                p = (x + dx, y + dy)
                if p not in marca and 0 <= p[0] < 64 and 0 <= p[1] < 96:
                    marca[p] = 'N'
    rgb = {'Y': (31, 26, 0), 'B': (7, 9, 18), 'N': (0, 0, 4)}
    for (x, y), ch in marca.items():
        if 0 <= x < 64 and 0 <= y < 96:
            s['idx'][y][x] = S.indice_cercano(s, x, y, rgb[ch])


def intro(k):
    s = S.carga(k)
    logo_tcg1_fondo(s, *INTRO_LOGO[k])
    if k == 'intro_fossil':
        # 化石の秘密 -> FÓSIL (nombre de la ampliación en España), anchura doble
        rellena(s, 12, 39, 54, 43, 2)
        rellena(s, 14, 44, 18, 44, 2)
        bm = mapa35('FÓSIL')
        bm = [[v for v in fila for _ in (0, 1)] for fila in bm]
        pinta(s, bm, 34 - len(bm[0]) // 2, 38, 0)
    if k == 'intro_rocket':
        # ロケット団 -> Team Rocket (blanco sobre negro)
        rellena(s, 2, 19, 59, 28, 3)
        bm = R.mapa('Team Rocket')
        pinta(s, bm, 31 - len(bm[0]) // 2, 21, 0)
        # カードゲーム -> JUEGO DE CARTAS bajo el logo
        bm = mapa35m('JUEGO DE CARTAS')
        pinta(s, bm, 32 - len(bm[0]) // 2, 89, 2)
    return s


def logo_oam():
    """Sprite que se superpone a los 8 sobres (pack_oam.png, 64x24, 23 tiles en orden de lectura):
    ポケットモンスター -> logo «Pokémon» de los sobres del TCG1 (traduccion/logo_pokemon_sobre.txt:
    Y relleno -> 2, B contorno -> 1) con borde oscuro -> 3 alrededor; fondo transparente 0.
    Colores en la paleta OBJ 0 de Palette160 (azul, amarillo y azul marino del TCG1)."""
    from PIL import Image
    filas = open(LOGO_SOBRE).read().split()
    lz = [[0] * 64 for _ in range(24)]
    x0, y0 = 3, 0
    for y, f in enumerate(filas):
        for x, ch in enumerate(f):
            if ch != '.':
                lz[y0 + y][x0 + x] = {'Y': 2, 'B': 1}[ch]
    borde = [[0] * 64 for _ in range(24)]
    for y in range(24):
        for x in range(64):
            if lz[y][x] == 0 and any(0 <= y + dy < 24 and 0 <= x + dx < 64 and lz[y + dy][x + dx]
                                     for dy in (-1, 0, 1) for dx in (-1, 0, 1)):
                borde[y][x] = 3
    for y in range(24):
        for x in range(64):
            lz[y][x] = lz[y][x] or borde[y][x]
    # el tile de abajo a la derecha no existe en el sprite (23 tiles)
    assert all(lz[y][x] == 0 for y in range(16, 24) for x in range(56, 64))
    im = Image.new('L', (64, 24))
    for y in range(24):
        for x in range(64):
            im.putpixel((x, y), (3 - lz[y][x]) * 85)
    im.save(S.F + 'gfx/booster_packs/pack_oam.png')


def asegura_originales():
    for n, png in S.SOBRES.values():
        dst = S.JP + os.path.basename(png) + '.png'
        if not os.path.exists(dst):
            shutil.copy(S.F + 'gfx/' + png + '.png', dst)


if __name__ == '__main__':
    asegura_originales()
    for k, v in ETIQUETAS.items():
        s = S.carga(k)
        etiqueta(s, v[0], *v[1:])
        print(k, 'color JP' if placa(s, *CABECERA[k]) else 'tinta oscura')
        S.guarda(s)
    logo_oam()
    for k in INTRO_LOGO:
        s = intro(k)
        S.guarda(s)
        print(k, 'ok')
