#!/usr/bin/env python3
"""Audita los textos colocados con `textitem x, y, Texto` en el motor.

Para cada grupo (hasta textitems_end) calcula el ancho en tiles del texto ES y del JP
y avisa si el ES se sale de la caja (menubox_params previo) o pisa el siguiente
textitem de la misma fila, cuando el JP sí cabía.
Uso: auditar_textitems.py [--todos]
"""
import glob, math, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
import textos as X

T = os.path.join(os.path.dirname(__file__), '..')
mapa = X.charmap_main()
filas = {}
for l in open(T + '/traduccion/textos_es.tsv', encoding='utf-8').read().split('\n')[1:]:
    if l:
        c = l.split('\t'); filas[c[0]] = (c[2], c[3])


def ancho_es(linea):
    try:
        w, _, _ = X.medir(X.tokens(linea, mapa))
    except Exception:
        w = len(linea)
    return math.ceil(w / 2)


def ancho_jp(linea):
    linea = re.sub(r'<[A-Z]+>', 'XXXXXX', linea)
    return math.ceil(sum(0.5 if ord(ch) < 128 and ch != ' ' else 1 for ch in linea))


def lineas(celda):
    return celda.split('\\n')


todos = '--todos' in sys.argv
avisos = 0
for f in sorted(glob.glob(T + '/fuente/src/engine/**/*.asm', recursive=True)):
    src = open(f, encoding='utf-8').read().split('\n')
    i = 0
    while i < len(src):
        m = re.match(r'\s*textitem\s+(\d+),\s*(\d+),\s*(\w+)', src[i])
        if not m:
            i += 1; continue
        ini = i; grupo = []
        while i < len(src) and not re.match(r'\s*textitems_end', src[i]):
            m = re.match(r'\s*textitem\s+(\d+),\s*(\d+),\s*(\w+)', src[i])
            if m: grupo.append((int(m.group(1)), int(m.group(2)), m.group(3), i + 1))
            i += 1
        caja = None
        for k in range(ini - 1, max(ini - 8, -1), -1):
            mb = re.match(r'\s*menubox_params\s+\w+,\s*(\d+),\s*(\d+)', src[k])
            if mb: caja = (int(mb.group(1)), int(mb.group(2))); break
            if re.match(r'\s*textitems_end', src[k]) or re.match(r'^\S.*:', src[k]): break
        for x, y, et, ln in grupo:
            if et not in filas: continue
            jp, es = filas[et]
            for k, (lj, le) in enumerate(zip(lineas(jp), lineas(es))):
                we, wj = ancho_es(le), ancho_jp(lj)
                fila = y + k
                lim, motivo = 20 - x, 'pantalla'
                for x2, y2, et2, _ in grupo:
                    n2 = len(lineas(filas.get(et2, ('', ''))[1]))
                    if x2 > x and y2 <= fila < y2 + max(n2, 1) and x2 - x < lim:
                        lim, motivo = x2 - x, et2
                if caja and caja[0] - 1 - x < lim:
                    lim, motivo = caja[0] - 1 - x, 'caja de %d' % caja[0]
                if (we > lim and we > wj) or todos:
                    avisos += 1
                    print(f'{os.path.relpath(f, T)}:{ln} {et} x={x} y={fila} es={we} jp={wj} límite={lim} ({motivo}) «{le}»')
print('avisos:', avisos)
