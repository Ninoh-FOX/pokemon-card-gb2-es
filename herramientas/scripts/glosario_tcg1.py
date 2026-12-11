#!/usr/bin/env python3
"""Glosario TCG1: empareja las etiquetas de pret/poketcg (USA) con los textos en
español de la ROM europea (En,Es,It), alineando por contenido el inglés USA con el
inglés europeo (la europea tiene más textos y los IDs no coinciden).
Uso: glosario_tcg1.py ROM_EU USA.gbc USA.sym text_offsets.asm SALIDA.tsv"""
import sys, re, difflib
eu_path, us_path, sym_path, offs_path, out = sys.argv[1:6]
eu = open(eu_path, 'rb').read(); us = open(us_path, 'rb').read()
def v(d, p): return d[p] | d[p+1] << 8 | d[p+2] << 16
def raw(d, T, i):
    p = T + v(d, T + 3*i)
    e = d.index(b'\0', p)
    return d[p:e]
def clean(b):
    return ''.join(chr(c) if c >= 0x20 or c == 0x0a else '' for c in b)
# acentos de la ROM española (todo en mayúsculas): minúsculas = letras especiales
ES = str.maketrans({'b': 'Á', 'e': 'É', 'g': 'Í', 'j': 'Ó', 'm': 'Ú', 'h': 'Ñ', 'r': '¡', 's': '¿', 'n': 'Ü'})
def es_text(b): return clean(b).translate(ES)
# tabla USA
T_us = None
for l in open(sym_path):
    m = re.match(r'([0-9a-f]+):([0-9a-f]+) TextOffsets$', l.strip())
    if m:
        bank, addr = int(m.group(1), 16), int(m.group(2), 16)
        T_us = bank * 0x4000 + addr - 0x4000 if bank else addr
labels = {}
for l in open(offs_path):
    m = re.search(r'textpointer (\w+)\s*; 0x([0-9a-f]+)', l)
    if m: labels[int(m.group(2), 16)] = m.group(1)
n_us = max(labels) + 1
T_EN, T_ES, N_EU = 0x100000, 0x1a8000, 3307
def norm(s): return re.sub(r'\s+', ' ', s.upper().replace('É', 'E').replace('é', 'E')).strip()
us_txt = [norm(clean(raw(us, T_us, i))) if i in labels else '' for i in range(n_us)]
en_txt = []
for i in range(N_EU):
    try: en_txt.append(norm(clean(raw(eu, T_EN, i))))
    except Exception: en_txt.append('')
sm = difflib.SequenceMatcher(None, us_txt, en_txt, autojunk=False)
pares = {}
for a, b, n in sm.get_matching_blocks():
    for k in range(n): pares[a+k] = b+k
# huecos con la misma longitud: emparejar por posición (texto cambiado entre versiones)
for tag, a1, a2, b1, b2 in sm.get_opcodes():
    if tag == 'replace' and a2 - a1 == b2 - b1:
        for k in range(a2 - a1): pares[a1+k] = b1+k
# resto: búsqueda aproximada entre los vecinos emparejados (textos retocados entre versiones)
usados = set(pares.values())
for i in sorted(labels):
    if i in pares: continue
    a = max([k for k in pares if k < i], default=0); b = min([k for k in pares if k > i], default=n_us)
    lo, hi = pares.get(a, 0) + 1, pares.get(b, N_EU)
    best, bj = 0, None
    for j in range(lo, hi):
        if j in usados: continue
        r = difflib.SequenceMatcher(None, us_txt[i], en_txt[j]).ratio()
        if r > best: best, bj = r, j
    if bj is not None and best >= 0.5:
        pares[i] = bj; usados.add(bj)
with open(out, 'w') as f:
    f.write('id_us\tetiqueta\tid_eu\tingles_eu\tespañol\n')
    for i in range(1, n_us):
        if i not in labels: continue
        j = pares.get(i)
        es = es_text(raw(eu, T_ES, j)).replace('\n', '\\n') if j is not None else ''
        en = en_txt[j] if j is not None else ''
        f.write(f'{i:#06x}\t{labels[i]}\t{"" if j is None else hex(j)}\t{en}\t{es}\n')
print('USA', n_us - 1, 'emparejados', sum(1 for i in labels if i in pares), 'de', len(labels))
