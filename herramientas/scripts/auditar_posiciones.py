#!/usr/bin/env python3
"""Textos impresos en posición fija desde el código: lb de, X, Y  +  ldtx hl, TEXTO  +  call *Print*/*ProcessText*.
Avisa si el ES (línea más larga) acaba más a la derecha que el JP y además pasa de la columna 20."""
import glob, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from auditar_textitems import filas, ancho_es, ancho_jp, lineas, T
n = 0
for f in sorted(glob.glob(T + '/fuente/src/engine/**/*.asm', recursive=True)):
    src = open(f, encoding='utf-8').read().split('\n')
    for i, l in enumerate(src):
        if not re.search(r'call\s+\w*(Print|ProcessText)\w*|farcall\s+\w*(Print|ProcessText)\w*', l): continue
        ven = src[max(0, i - 5):i]
        de = [re.search(r'lb de,\s*(\d+),\s*(\d+)', v) for v in ven]; de = [m for m in de if m]
        tx = [re.search(r'ldtx hl,\s*(\w+)', v) for v in ven]; tx = [m for m in tx if m]
        if not de or not tx: continue
        x, y = int(de[-1].group(1)), int(de[-1].group(2)); et = tx[-1].group(1)
        if et not in filas: continue
        jp, es = filas[et]
        we = max(ancho_es(s) for s in lineas(es)); wj = max(ancho_jp(s) for s in lineas(jp))
        if x + we > 20 and we > wj:
            n += 1
            print(f'{os.path.relpath(f, T)}:{i + 1} {et} x={x} y={y} es={we} jp={wj} fin={x + we} «{es[:60]}»')
print('avisos:', n)
