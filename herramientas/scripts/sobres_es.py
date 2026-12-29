"""Traduce el texto del arte de los sobres (escenas 212-21D).

Los originales japoneses (tilesets y tilemaps) se leen de traduccion/gfx_jp/ (se copian
ahí la primera vez), así que el script se puede volver a ejecutar. El sobre Rocket
usa 72 tiles (RocketPackGfx en gfx.asm); los tilemaps de los 8 sobres se recomprimen.
"""
import os, shutil, sys
sys.path.insert(0, os.path.dirname(__file__))
import sobres_base as S
import rotulos as R
import tilemap_comp as T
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


# --- Rótulos de los 8 sobres: colores, contorno y sitio del original japonés ---
# 10 filas: mayúsculas 0-7, minúsculas 2-7, descendente 8-9, tilde 0
A = {
'P':'##.|#.#|#.#|##.|#..|#..|#..|#..','L':'#..|#..|#..|#..|#..|#..|#..|###','I':'#|#|#|#|#|#|#|#',
'F':'###|#..|#..|##.|#..|#..|#..|#..','S':'.##|#..|#..|.#.|..#|..#|..#|##.','V':'#.#|#.#|#.#|#.#|#.#|#.#|.#.|.#.',
'A':'.#.|#.#|#.#|#.#|###|#.#|#.#|#.#','R':'##.|#.#|#.#|##.|#.#|#.#|#.#|#.#','T':'###|.#.|.#.|.#.|.#.|.#.|.#.|.#.',
'J':'..#|..#|..#|..#|..#|..#|#.#|.#.','!':'#|#|#|#|#|.|.|#','¡':'#|.|.|#|#|#|#|#',
'b':'#..|#..|##.|#.#|#.#|#.#|#.#|##.','d':'..#|..#|.##|#.#|#.#|#.#|#.#|.##','k':'#..|#..|#.#|#.#|##.|#.#|#.#|#.#',
'l':'#|#|#|#|#|#|#|#','t':'.#.|.#.|###|.#.|.#.|.#.|.#.|..#','i':'#|.|#|#|#|#|#|#',
'a':'...|...|##.|..#|.##|#.#|#.#|.##','c':'...|...|.##|#..|#..|#..|#..|.##','e':'...|...|.#.|#.#|###|#..|#..|.##',
'é':'..#|...|.#.|#.#|###|#..|#..|.##','ó':'..#|...|.#.|#.#|#.#|#.#|#.#|.#.','o':'...|...|.#.|#.#|#.#|#.#|#.#|.#.',
'm':'.....|.....|####.|#.#.#|#.#.#|#.#.#|#.#.#|#.#.#','n':'...|...|##.|#.#|#.#|#.#|#.#|#.#','r':'..|..|.#|#.|#.|#.|#.|#.',
's':'...|...|.##|#..|.#.|..#|..#|##.','u':'...|...|#.#|#.#|#.#|#.#|#.#|.##',
'g':'...|...|.##|#.#|#.#|#.#|#.#|.##|..#|##.','p':'...|...|##.|#.#|#.#|#.#|#.#|##.|#..|#..',' ':'..|..|..|..|..|..|..|..'}

def mapa(t, esp=2):
    cols=[]
    for i,ch in enumerate(t):
        if ch==' ':
            cols+=[[False]*10]*(esp-1); continue
        g=A[ch].split('|'); g+=['.'*len(g[0])]*(10-len(g))
        cols+=[[g[y][x]=='#' for y in range(10)] for x in range(len(g[0]))]+([] if t[i:i+2]=='Fó' else [[False]*10])
    cols=cols[:-1]
    return [(x,y) for x,c in enumerate(cols) for y in range(10) if c[y]], len(cols)

VEC=[(a,b) for a in(-1,0,1) for b in(-1,0,1)]
d2=lambda a,b:sum((p-q)**2 for p,q in zip(a,b))
# nombre, tinta, contorno, fondo (los del rótulo japonés); tinta de «Juego de cartas»
B={'beginning':('Primeros Pokémon',0,2,1),'legendary':('Poder Legendario',0,1,2),'fossil':('Isla de los Fósiles',0,2,1),
'psychic':('Superbatalla',1,3,2),'flying':('Pokémon Volador',0,2,1),'rocket':('¡Somos Rocket!',1,3,2),
'ambition':('Ambición Rocket',0,2,1),'present':('Sobre Regalo',1,3,2)}

def franja(s,t,ink,out,bg):
    for y in range(82,94):
        for x in range(2,62): s['idx'][y][x]=bg
    px,w=min((mapa(t,e) for e in (4,3,2)),key=lambda m:(m[1]>58,-m[1] if m[1]<=58 else m[1]))
    x0=2+(61-w)//2; P={(x0+x,83+y) for x,y in px}
    for x,y in P:
        for dx,dy in VEC:
            if 2<=x+dx<=61 and 82<=y+dy<=93: s['idx'][y+dy][x+dx]=out
    for x,y in P: s['idx'][y][x]=ink

def cabecera(s,rgb,rwh,y0=20):
    idx=s['idx']; C=lambda x,y:S.color(s,x,y,idx[y][x])
    # 1) quitar el rótulo japonés (tinta + 1 px de contorno) y rellenar con el dibujo vecino
    ink={(x,y) for y in range(17,29) for x in range(18,62) if C(x,y)==rgb}
    # solo componentes que tocan el contorno por varios lados
    M={(x+dx,y+dy) for x,y in ink for dx,dy in VEC if 17<=y+dy<=29 and 17<=x+dx<=61 and ((x+dx,y+dy) in ink or C(x+dx,y+dy)==rwh)}
    osc=lambda v: sum(v)<=10
    for _ in range(3):
        M|={(x+dx,y+dy) for x,y in M for dx,dy in VEC if 17<=y+dy<=20 and 17<=x+dx<=61 and osc(C(x+dx,y+dy))}
    col={(x,y):C(x,y) for y in range(8,40) for x in range(2,62) if (x,y) not in M}
    # paleta de la cabecera para la columna 1 (x 8-15), si el dibujo no pierde color
    pal=s['attrs'][2][4]; info=[]
    for r in (2,3):
        for c in (1,):
            if min(d2(S.color(s,c*8,r*8,i),rgb) for i in range(4))==0: continue
            viejo=[[S.color(s,c*8+x,r*8+y,idx[r*8+y][c*8+x]) for x in range(8)] for y in range(8)]
            s['attrs'][r][c]=pal; e=0
            for y in range(8):
                for x in range(8):
                    i=S.indice_cercano(s,c*8+x,r*8+y,viejo[y][x]); idx[r*8+y][c*8+x]=i; e+=d2(S.color(s,c*8+x,r*8+y,i),viejo[y][x])
            info.append((r,c,round(e/64)))
    pend=set(M)
    for x,y in sorted(M):          # arriba: seguir la trama del fondo (periodo 4)
        if y<=20 and (x,y-4) in col and (x,y-4) not in M: col[(x,y)]=col[(x,y-4)]; pend.discard((x,y))
    while pend:
        cap={}
        for x,y in pend:
            v=[col[q] for q in ((x,y+1),(x-1,y),(x+1,y),(x,y-1)) if q in col]
            if v: cap[(x,y)]=v[0]
        if not cap: break
        col.update(cap); pend-=set(cap)
    for x,y in M: idx[y][x]=S.indice_cercano(s,x,y,col.get((x,y),rwh))
    # 2) rótulo nuevo, sin placa: tinta y contorno originales
    px,w=mapa('Juego de cartas',3); x0=62-w; P={(x0+x,y0+y) for x,y in px}
    peor=0
    for x,y in P:
        for dx,dy in VEC:
            if (x+dx,y+dy) not in P and x+dx<=61: idx[y+dy][x+dx]=S.indice_cercano(s,x+dx,y+dy,rwh)
    for x,y in P:
        i=S.indice_cercano(s,x,y,rgb); idx[y][x]=i; peor=max(peor,d2(S.color(s,x,y,i),rgb))
    return x0,info,peor

def vista(s):
    from PIL import Image
    im=Image.new('RGB',(64,96))
    for y in range(96):
        for x in range(64): im.putpixel((x,y),tuple(v*8 for v in S.color(s,x,y,s['idx'][y][x])))
    return im
TINTA={'beginning':(25,5,22),'legendary':(4,12,0),'fossil':(29,10,0),'psychic':(24,0,10),'flying':(0,0,8),'rocket':(20,0,0),'ambition':(5,6,6),'present':(0,13,31)}

def guarda_sobre(s):
    """Escribe el tileset y, si hace falta, tiles nuevos y el tilemap."""
    from PIL import Image
    w=s['w']; n=w*(s['ts'].height//8); pix={}; nuevo=0
    usados={t for f in s['tiles'] for t in f}; libres=[t for t in range(n) if t not in usados]
    for r in range(12):
        for c in range(8):
            t=s['tiles'][r][c]; b=tuple(s['idx'][r*8+y][c*8+x] for y in range(8) for x in range(8))
            if t in pix and pix[t]!=b:
                y=[k for k,v in pix.items() if v==b]
                if y: t=y[0]
                elif libres: t=libres.pop()
                else: t=n+nuevo; nuevo+=1
                s['tiles'][r][c]=t
            pix[t]=b
    filas=(n+nuevo+w-1)//w; im=Image.new('L',(w*8,filas*8),255); im.paste(s['ts'],(0,0))
    for t,b in pix.items():
        for k,v in enumerate(b): im.putpixel(((t%w)*8+k%8,(t//w)*8+k//8),(3-v)*85)
    im.save(S.F+'gfx/'+s['png']+'.png')
    m=S.F+'data/maps/tiles/tilemap%s.bin'%S.SOBRES[s['nombre']][0]; ant=open(m,'rb').read()
    d=bytes(v for r in range(12) for v in s['tiles'][r]+s['attrs'][r]); assert len(d)==192
    if d!=T.descomprimir(ant,192):
        z=T.comprimir(d); assert T.descomprimir(z,192)==d; open(m,'wb').write(z); print('   tilemap',len(ant),'->',len(z))
    return nuevo,w*filas


# --- Sobres de la intro y logo ---
INTRO_LOGO = {
    'intro_base':   ([(1, 4, 60, 19)], 31, 2),
    'intro_jungle': ([(4, 3, 56, 6), (1, 7, 62, 18)], 31, 2),
    'intro_fossil': ([(3, 3, 56, 6), (1, 7, 57, 18)], 30, 2),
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


def panel_rocket(s):
    """Panel inferior blanco del sobre Team Rocket, como el japonés: logo rojo con contorno
    oscuro (16 filas, y 74-89) y «JUEGO DE CARTAS» en rojo debajo. Índices de su paleta:
    0 blanco, 2 rojo, 3 oscuro."""
    rellena(s, 0, 74, 63, 95, 0)
    filas = open(LOGO_SOBRE).read().split()
    filas = [f for i, f in enumerate(filas) if i not in (2, 11, 18)]  # 19 -> 16 filas
    for y, f in enumerate(filas):
        for x, ch in enumerate(f):
            if ch != '.':
                s['idx'][74 + y][4 + x] = {'Y': 2, 'B': 3}[ch]
    bm = mapa35m('JUEGO DE CARTAS')[:5]
    pinta(s, bm, 32 - len(bm[0]) // 2, 91, 2)


def intro(k):
    s = S.carga(k)
    if k in INTRO_LOGO:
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
        panel_rocket(s)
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
        for org, dst in ((S.F + 'gfx/' + png + '.png', S.JP + os.path.basename(png) + '.png'),
                         (S.F + 'data/maps/tiles/tilemap%s.bin' % n, S.JP + 'tilemap%s.bin' % n)):
            if not os.path.exists(dst):
                shutil.copy(org, dst)


if __name__ == '__main__':
    asegura_originales()
    for k in B:
        s = S.carga(k)
        cabecera(s, TINTA[k], S.color(s, 44, 22, 0))
        franja(s, *B[k])
        nuevos, total = guarda_sobre(s)
        print(k, 'ok, tiles nuevos:', nuevos, 'total:', total)
    logo_oam()
    for k in ('intro_base', 'intro_jungle', 'intro_fossil', 'intro_rocket'):
        S.guarda(intro(k))
        print(k, 'ok')
