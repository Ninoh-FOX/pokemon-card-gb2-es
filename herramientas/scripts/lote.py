#!/usr/bin/env python3
"""lote.py LOTE.tsv [TRADUCCION.tsv]: copia las traducciones de un lote (etiqueta<TAB>es)
a la columna es del TSV de traducción (por defecto traduccion/textos_es.tsv)."""
import sys, pathlib
RAIZ = pathlib.Path(__file__).resolve().parent.parent
lote = sys.argv[1]
dest = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else RAIZ / 'traduccion' / 'textos_es.tsv'
T = {}
for n, l in enumerate(open(lote, encoding='utf-8').read().split('\n'), 1):
    if not l: continue
    c = l.split('\t')
    if len(c) != 2: sys.exit(f'{lote}:{n}: deben ser 2 columnas')
    if c[0] in T: sys.exit(f'{lote}:{n}: {c[0]} repetida')
    T[c[0]] = c[1]
filas = dest.read_text(encoding='utf-8').split('\n')
for i, l in enumerate(filas[1:], 1):
    c = l.split('\t')
    if c[0] in T: c[3] = T.pop(c[0]); filas[i] = '\t'.join(c)
if T: sys.exit('etiquetas desconocidas: ' + ', '.join(T))
dest.write_text('\n'.join(filas), encoding='utf-8')
print('aplicadas', sum(1 for _ in open(lote, encoding='utf-8') if _.strip()), 'traducciones a', dest.name)
