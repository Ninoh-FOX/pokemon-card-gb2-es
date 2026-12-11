#!/usr/bin/env python3
"""envolver.py ENTRADA.tsv SALIDA.tsv [ANCHO=36] [MAXLIN=7]
Reparte cada texto (etiqueta<TAB>texto sin saltos) en líneas de ≤ANCHO medias casillas,
cortando por espacios; respeta los «\\n» ya escritos. Avisa si pasa de MAXLIN líneas."""
import sys, re
ANCHOS = {'<RAMNAME>': 11, '<RAMNUM>': 5, '<RAMTEXT>': 23}
def ancho(s):
    n = 0
    for m in re.finditer(r'<[A-Z_]+>|.', s):
        t = m.group(0); n += ANCHOS.get(t, 2 if len(t) > 1 else 1)
    return n
def envolver(texto, w):
    out = []
    for parrafo in texto.split('\\n'):
        linea = ''
        for pal in parrafo.split(' '):
            prueba = pal if not linea else linea + ' ' + pal
            if ancho(prueba) <= w: linea = prueba
            else:
                if linea: out.append(linea)
                linea = pal
        out.append(linea)
    return out
ent, sal = sys.argv[1], sys.argv[2]
w = int(sys.argv[3]) if len(sys.argv) > 3 else 36
mx = int(sys.argv[4]) if len(sys.argv) > 4 else 7
SALTO = chr(92) + 'n'
res = []
for l in open(ent, encoding='utf-8'):
    l = l.rstrip('\n')
    if not l: continue
    e, t = l.split('\t', 1)
    ls = envolver(t.strip(), w)
    if len(ls) > mx: print(f'LARGO {e}: {len(ls)} líneas')
    for x in ls:
        if ancho(x) > w: print(f'ANCHO {e}: {x}')
    res.append(e + '\t' + SALTO.join(ls))
open(sal, 'w', encoding='utf-8').write('\n'.join(res) + '\n')
print(len(res), 'filas')
