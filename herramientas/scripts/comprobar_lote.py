#!/usr/bin/env python3
"""comprobar_lote.py LOTE.tsv [--jp]: ancho (≤36, nombres de carta ≤23), caracteres y nº de líneas frente al JP."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import textos
m = textos.charmap_main(); cartas = textos.nombres_de_carta()
jp = {l.split('\t')[0]: l.split('\t')[2] for l in (textos.RAIZ/'traduccion'/'textos_jp.tsv').read_text(encoding='utf-8').split('\n')[1:] if l}
mal = 0
modo_jp = '--jp' in sys.argv
import re
def ancho_jp(linea):
    # ancho en medias casillas del texto japonés: kana/kanji = 2, ASCII = 1, <SÍMBOLO> = 2 (RAMNAME 11, RAMNUM 5)
    w = 0
    for tok in re.findall(r'<[^>]+>|.', linea):
        if tok == '<RAMNAME>': w += 11
        elif tok == '<RAMNUM>': w += 5
        elif tok.startswith('<') and len(tok) > 1: w += 2
        else: w += 1 if ord(tok) < 128 else 2
    return w
for l in open([x for x in sys.argv[1:] if x != '--jp'][0], encoding='utf-8').read().split('\n'):
    if not l: continue
    e, es = l.split('\t')
    if e not in jp: print('DESCONOCIDA', e); mal += 1; continue
    try: ls = textos.tsv_a_lineas(es); toks = [textos.tokens(x, m) for x in ls]
    except textos.Error as x: print('ERROR', e, x); mal += 1; continue
    tope = 23 if e in cartas else 36
    for k, t in enumerate(toks):
        a, _, _ = textos.medir(t)
        if a > tope: print('ANCHO', e, k + 1, a, ls[k]); mal += 1
        elif modo_jp:
            lj = jp[e].split('\\n')
            wj = ancho_jp(lj[k]) if k < len(lj) else max(ancho_jp(x) for x in lj)
            if a > wj: print('ANCHOJP', e, k + 1, a, '>', wj, ls[k]); mal += 1
    nj = len(jp[e].split('\\n'))
    if nj != len(ls): print('LINEAS', e, len(ls), 'jp', nj)
print('problemas:', mal)
