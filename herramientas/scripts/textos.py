#!/usr/bin/env python3
"""Textos de Pokémon Card GB2 (rama es de tcg2/fuente). Se traduce del japonés (columna jp).

  textos.py extraer SALIDA.tsv
      etiqueta, fichero, jp, es (vacío), nota, desde traduccion/base_jp/text1-17.asm.
  textos.py insertar TRADUCCION.tsv
      Valida todo el TSV y, solo si no hay errores, regenera src/text/text1-17.asm desde
      traduccion/base_jp/ (copia japonesa intacta) quitando los bloques traducidos y escribe
      src/text/text_es.asm con secciones de bancos fijos $81-$FF de como mucho $3F00 bytes
      (cada cadena entera en un banco). text18.asm (textos del motor) no se toca.
  textos.py verificar
      Tras compilar: todos los destinos de TextOffsets quedan después de la tabla, en un banco
      <= $FF, con desplazamiento representable, y la cabecera cubre el último banco usado.

Convención del TSV (UTF-8, tabuladores, 5 columnas): en jp/es, «\\n» (barra y n) separa líneas
y «\\\\» es una barra invertida; no se admiten saltos reales dentro de una celda. Los espacios
iniciales y finales de «es» se conservan. Marcadores: <RAMNAME>, <RAMTEXT>, <RAMNUM> y los
símbolos <NOMBRE> del charmap main (TX_SYMBOL: <Lv>, <HP>, <FIRE>…). Las comillas son ” (no ").
"""
import sys, re, pathlib

RAIZ = pathlib.Path(__file__).resolve().parent.parent          # tcg2/
FUENTE = RAIZ / 'fuente'
SRC = FUENTE / 'src' / 'text'
BASE = RAIZ / 'traduccion' / 'base_jp'
CHARMAPS = FUENTE / 'src' / 'constants' / 'charmaps.asm'
CARTAS = sorted((FUENTE / 'src' / 'data').glob('cards*.asm'))
SYM = FUENTE / 'poketcg2.sym'
ROM = FUENTE / 'poketcg2.gbc'

COLUMNAS = ['etiqueta', 'fichero', 'jp', 'es', 'nota']
ANCHO = 36          # medias casillas por línea en la ventana de diálogo (18 casillas interiores)
SECCION = 0x3f00    # tope por sección (margen bajo $4000)
PRIMER_BANCO = 0x81 # $80 = Text 18; los punteros son desplazamientos positivos desde TextOffsets
ANCHO_RAM = {'RAMNAME': 11, 'RAMNUM': 5, 'RAMTEXT': None}
MACROS = ('textfw', 'linefw', 'text', 'line')

class Error(Exception):
    pass

# ---------------------------------------------------------------- análisis del asm
def _lexer_linea(raw):
    """Separa código y comentario respetando cadenas. Devuelve (código, comentario)."""
    dentro = esc = False
    for i, ch in enumerate(raw):
        if dentro:
            if esc: esc = False
            elif ch == '\\': esc = True
            elif ch == '"': dentro = False
        elif ch == '"': dentro = True
        elif ch == ';': return raw[:i].rstrip(), raw[i + 1:].strip()
    if dentro: raise Error(f'cadena sin cerrar: {raw!r}')
    return raw.rstrip(), ''

_ESC_ASM = {'\\': '\\', '"': '"', '{': '{', '}': '}', 'n': '\n'}

def _cadena_asm(lit):
    """Decodifica un literal RGBDS "..." (sin interpolación) a texto."""
    if len(lit) < 2 or lit[0] != '"' or lit[-1] != '"': raise Error(f'literal no válido: {lit}')
    out, i, s = [], 0, lit[1:-1]
    while i < len(s):
        if s[i] == '\\':
            if i + 1 >= len(s) or s[i + 1] not in _ESC_ASM: raise Error(f'escape desconocido en {lit}')
            out.append(_ESC_ASM[s[i + 1]]); i += 2
        elif s[i] == '{': raise Error(f'interpolación en {lit}')
        else: out.append(s[i]); i += 1
    return ''.join(out)

RE_ETIQ = re.compile(r'^([A-Za-z_][A-Za-z0-9_]*)::?$')   # local o exportada
RE_MACRO = re.compile(r'^\s+(textfw|linefw|text|line)\s+("(?:[^"\\]|\\.)*")$')

def analizar(path):
    """Bloques de un textN.asm: dict(etiqueta, inicio, fin (índices de línea, inclusivos),
    lineas [(macro, texto)], comentario). Lo de fuera de los bloques (ds, vacías) se conserva."""
    bloques, cur = [], None
    for n, raw in enumerate(path.read_text(encoding='utf-8').splitlines()):
        donde = f'{path.name}:{n + 1}'
        try:
            cod, com = _lexer_linea(raw)
        except Error as e:
            raise Error(f'{donde}: {e}')
        m = RE_ETIQ.match(cod)
        if m:
            if cur is not None:
                raise Error(f'{donde}: etiqueta {m.group(1)} dentro del bloque {cur["etiqueta"]} '
                            '(alias sin cuerpo o bloque sin done)')
            cur = dict(etiqueta=m.group(1), inicio=n, fin=None, lineas=[], comentario=com)
            continue
        if cur is None:
            continue                       # fuera de bloque: se conserva tal cual
        if not cod.strip():                # comentario o línea vacía dentro del bloque
            if com: cur['comentario'] = (cur['comentario'] + ' ' + com).strip()
            continue
        if cod.strip() == 'done':
            cur['fin'] = n; bloques.append(cur); cur = None; continue
        m = RE_MACRO.match(cod)
        if not m:
            raise Error(f'{donde}: línea desconocida en el bloque {cur["etiqueta"]}: {raw.strip()}')
        try:
            cur['lineas'].append((m.group(1), _cadena_asm(m.group(2))))
        except Error as e:
            raise Error(f'{donde}: {e}')
    if cur is not None:
        raise Error(f'{path.name}: el bloque {cur["etiqueta"]} no termina en done')
    return bloques

# ---------------------------------------------------------------- charmap main
def charmap_main():
    """{clave: nº de bytes} del charmap main, con los símbolos <X> de txsymbol."""
    mapa, nombres = {}, set()
    for raw in CHARMAPS.read_text(encoding='utf-8').splitlines():
        if raw.startswith('NEWCHARMAP'): break
        m = re.match(r'^\s*charmap\s+("(?:[^"\\]|\\.)*")\s*,\s*(.+?)\s*(;.*)?$', raw)
        if m:
            mapa[_clave(m.group(1))] = m.group(2).count(',') + 1
    for raw in CHARMAPS.read_text(encoding='utf-8').splitlines():
        m = re.match(r'^\s*txsymbol\s+"([^"]+)"', raw)
        if m: mapa[f'<{m.group(1)}>'] = 2
    mapa.pop('\n', None)                  # los saltos se emiten con «line»
    return mapa

def _clave(lit):
    s = lit[1:-1]
    return _cadena_asm('"' + s.replace('\\{', '\x00') + '"').replace('\x00', '{')

# ---------------------------------------------------------------- convención del TSV
def tsv_a_lineas(celda):
    """«\\n» separa líneas, «\\\\» es una barra. Devuelve [str]."""
    lineas, cur, i = [], [], 0
    while i < len(celda):
        c = celda[i]
        if c == '\\':
            sig = celda[i + 1] if i + 1 < len(celda) else ''
            if sig == 'n': lineas.append(''.join(cur)); cur = []
            elif sig == '\\': cur.append('\\')
            else: raise Error(f'barra invertida sin «n» ni «\\\\» (posición {i + 1})')
            i += 2
        elif c in '\r\n\t': raise Error('salto de línea o tabulador real dentro de la celda')
        else: cur.append(c); i += 1
    lineas.append(''.join(cur))
    return lineas

def lineas_a_tsv(lineas):
    return '\\n'.join(l.replace('\\', '\\\\') for l in lineas)

RE_TOK = re.compile(r'<([A-Za-z0-9_]+)>')

def tokens(linea, mapa):
    """[(clave, bytes)] de una línea en medio ancho; error si algo no está en el charmap."""
    out, i = [], 0
    while i < len(linea):
        m = RE_TOK.match(linea, i)
        if m:
            k = m.group(0)
            if k not in mapa: raise Error(f'marcador desconocido {k}')
            out.append((k, mapa[k])); i = m.end(); continue
        c = linea[i]
        if c not in mapa or mapa[c] != 1:
            raise Error(f'carácter {c!r} (U+{ord(c):04X}) fuera del charmap main'
                        + (' (usa ”)' if c == '"' else ''))
        out.append((c, 1)); i += 1
    return out

def medir(toks):
    """(medias casillas, bytes, avisos) como ProcessText en medio ancho."""
    ancho = nbytes = 0; avisos = []
    for k, b in toks:
        nbytes += b
        if k.startswith('<') and k[1:-1] in ANCHO_RAM:
            w = ANCHO_RAM[k[1:-1]]
            if w is None: avisos.append('<RAMTEXT> de ancho variable: revisar en pantalla')
            else: ancho += w
        elif b == 2:                       # TX_SYMBOL: cierra la media casilla y ocupa una casilla
            ancho += (ancho & 1) + 2
        else:
            ancho += 1
    return ancho, nbytes, avisos

def literal_rgbds(toks):
    """Argumentos del macro: cadena RGBDS escapada (los símbolos <X> van dentro, el charmap
    main los convierte en TX_SYMBOL,SYM_X)."""
    s = ''.join(k.replace('\\', '\\\\').replace('"', '\\"').replace('{', '\\{').replace('}', '\\}')
                if len(k) == 1 else k for k, _ in toks)
    return f'"{s}"'

# ---------------------------------------------------------------- extraer
def nombres_de_carta():
    """Etiquetas usadas como nombre de carta (el tx que sigue a gfx en los datos de carta)."""
    out = set()
    for p in CARTAS:
        prev = ''
        for raw in p.read_text(encoding='utf-8').splitlines():
            m = re.match(r'^\s*tx\s+([A-Za-z0-9_]+)', raw)
            if m and re.match(r'^\s*gfx\b', prev): out.add(m.group(1))
            if raw.strip(): prev = raw
    return out

def extraer(dest):
    cartas = nombres_de_carta()
    n = 0
    with open(dest, 'w', newline='', encoding='utf-8') as f:
        f.write('\t'.join(COLUMNAS) + '\n')
        for i in range(1, 18):
            p = BASE / f'text{i}.asm'
            for b in analizar(p):
                if not b['lineas']: continue          # bloque vacío (solo done): no se traduce
                notas = []
                if {m for m, _ in b['lineas']} <= {'text', 'line'}: notas.append('YA EN MEDIO ANCHO')
                if b['etiqueta'] in cartas: notas.append('NOMBRE DE CARTA')
                if b['comentario']: notas.append(b['comentario'])
                f.write('\t'.join([b['etiqueta'], p.name, lineas_a_tsv([t for _, t in b['lineas']]), '',
                                    ' '.join(notas).replace('\t', ' ')]) + '\n')
                n += 1
    print('textos:', n, '→', dest)

# ---------------------------------------------------------------- insertar
def leer_tsv(tsv, base):
    errores, filas = [], []
    with open(tsv, newline='', encoding='utf-8') as f:
        lineas = f.read().split('\n')
    if lineas and lineas[-1] == '': lineas.pop()
    if not lineas or lineas[0].split('\t') != COLUMNAS:
        raise Error(f'cabecera esperada: {"	".join(COLUMNAS)}')
    vistas = set()
    for n, raw in enumerate(lineas[1:], 2):
        cols = raw.split('\t')
        if len(cols) != len(COLUMNAS):
            errores.append(f'fila {n}: {len(cols)} columnas (deben ser {len(COLUMNAS)})'); continue
        f = dict(zip(COLUMNAS, cols))
        lab = f['etiqueta']
        if lab in vistas: errores.append(f'fila {n}: etiqueta repetida {lab}'); continue
        vistas.add(lab)
        if lab not in base: errores.append(f'fila {n}: etiqueta desconocida {lab}'); continue
        if base[lab][0] != f['fichero']:
            errores.append(f'fila {n}: {lab} está en {base[lab][0]}, no en {f["fichero"]}'); continue
        f['fila'] = n
        filas.append(f)
    return filas, errores

def insertar(tsv):
    mapa = charmap_main()
    cartas = nombres_de_carta()
    analizados = {i: analizar(BASE / f'text{i}.asm') for i in range(1, 18)}
    base = {b['etiqueta']: (f'text{i}.asm', b) for i, bl in analizados.items() for b in bl}
    filas, errores = leer_tsv(tsv, base)
    avisos, trad = [], {}
    for f in filas:
        if f['es'] == '': continue        # solo la celda vacía es «sin traducir»
        lab, n = f['etiqueta'], f['fila']
        bloque = base[lab][1]
        if not bloque['lineas']:
            errores.append(f'fila {n}: {lab} es un bloque vacío; no se traduce'); continue
        try:
            lineas = tsv_a_lineas(f['es'])
            toks = [tokens(l, mapa) for l in lineas]
        except Error as e:
            errores.append(f'fila {n} ({lab}): {e}'); continue
        total = 2 + (len(lineas) - 1)          # TX_HALFWIDTH + TX_END + TX_LINE por salto
        for k, t in enumerate(toks):
            a, b, av = medir(t)
            total += b
            if a > ANCHO: avisos.append(f'{lab}: línea {k + 1} de {a} medias casillas (> {ANCHO}): {lineas[k]}')
            avisos += [f'{lab}: línea {k + 1}: {x}' for x in av]
        njp = len(bloque['lineas'])
        if len(lineas) != njp:
            par = ' (cambia la paginación de dos en dos)' if len(lineas) % 2 != njp % 2 else ''
            avisos.append(f'{lab}: {len(lineas)} líneas frente a {njp} en japonés{par}')
        if lab in cartas and (len(lineas) > 1 or any(len(k) > 1 for k, _ in toks[0])):
            errores.append(f'fila {n} ({lab}): un nombre de carta es una sola línea de glifos de medio ancho')
        if total > SECCION:
            errores.append(f'fila {n} ({lab}): {total} bytes, más que una sección (${SECCION:X})')
        trad[lab] = (toks, total)
    # reparto en secciones (antes de escribir nada)
    secciones, actual, tam = [], [], 0
    for lab, (_, total) in trad.items():
        if actual and tam + total > SECCION:
            secciones.append(actual); actual, tam = [], 0
        actual.append(lab); tam += total
    if actual: secciones.append(actual)
    if PRIMER_BANCO + len(secciones) - 1 > 0xFF:
        errores.append(f'{len(secciones)} secciones no caben en los bancos ${PRIMER_BANCO:X}-$FF')
    print(f'traducidos: {len(trad)} de {len(base)}; secciones ES: {len(secciones)}')
    for a in avisos[:300]: print('AVISO', a)
    if len(avisos) > 300: print(f'AVISO … y {len(avisos) - 300} avisos más')
    if errores:
        for e in errores: print('ERROR', e)
        print('No se ha escrito nada.'); sys.exit(1)
    # escritura
    for i, bloques in analizados.items():
        src = (BASE / f'text{i}.asm').read_text(encoding='utf-8').splitlines()
        quitar = set()
        for b in bloques:
            if b['etiqueta'] in trad: quitar.update(range(b['inicio'], b['fin'] + 1))
        out = [l for k, l in enumerate(src) if k not in quitar]
        (SRC / f'text{i}.asm').write_text('\n'.join(out) + '\n', encoding='utf-8')
    out = ['; generado por herramientas/textos.py insertar: no editar a mano', '']
    for n, labs in enumerate(secciones):
        out.append(f'SECTION "Text ES {n + 1}", ROMX, BANK[${PRIMER_BANCO + n:02X}]')
        for lab in labs:
            toks = trad[lab][0]
            out.append(f'{lab}:')
            out.append(f'\ttext {literal_rgbds(toks[0])}')
            for t in toks[1:]: out.append(f'\tline {literal_rgbds(t)}')
            out.append('\tdone'); out.append('')
    (SRC / 'text_es.asm').write_text('\n'.join(out) + '\n', encoding='utf-8')

# ---------------------------------------------------------------- verificar
def verificar():
    sym = {}
    for raw in SYM.read_text(encoding='utf-8').splitlines():
        m = re.match(r'^([0-9a-fA-F]{2}):([0-9a-fA-F]{4}) (\S+)$', raw)
        if m: sym[m.group(3)] = (int(m.group(1), 16), int(m.group(2), 16))
    def lineal(bk, ad): return bk * 0x4000 + (ad - 0x4000) if bk else ad
    t_bk, t_ad = sym['TextOffsets']
    base = lineal(t_bk, t_ad)
    destinos = re.findall(r'^\s*textpointer\s+([A-Za-z0-9_]+)',
                          (SRC / 'text_offsets.asm').read_text(encoding='utf-8'), re.M)
    fin_tabla = 4 * (len(destinos) + 1)   # entrada reservada 0 + una de 4 bytes por texto
    errores, ultimo = [], 0
    for lab in destinos:
        if lab not in sym: errores.append(f'{lab}: no está en {SYM.name}'); continue
        bk, ad = sym[lab]
        off = lineal(bk, ad) - base
        if bk > 0xFF or not 0x4000 <= ad < 0x8000: errores.append(f'{lab}: {bk:02X}:{ad:04X} fuera de ROMX')
        if off < fin_tabla: errores.append(f'{lab}: {bk:02X}:{ad:04X} no está después del final de TextOffsets')
        if off >= 1 << 22: errores.append(f'{lab}: desplazamiento ${off:X} no representable')
        ultimo = max(ultimo, bk)
    rom = ROM.read_bytes()
    cubre = (0x8000 << rom[0x148]) // 0x4000
    if ultimo >= cubre or len(rom) < (ultimo + 1) * 0x4000:
        errores.append(f'la cabecera/ROM cubre {cubre} bancos y el texto llega al ${ultimo:X}')
    print(f'verificados {len(destinos)} punteros; último banco de texto ${ultimo:X}; ROM {len(rom) // 1024} KiB')
    for e in errores: print('ERROR', e)
    if errores: sys.exit(1)

if __name__ == '__main__':
    try:
        cmd = sys.argv[1] if len(sys.argv) > 1 else ''
        if cmd == 'extraer': extraer(sys.argv[2])
        elif cmd == 'insertar': insertar(sys.argv[2])
        elif cmd == 'verificar': verificar()
        else: sys.exit(__doc__)
    except Error as e:
        sys.exit(f'ERROR {e}')
