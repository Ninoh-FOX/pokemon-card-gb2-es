#!/usr/bin/env python3
"""normalizar.py LOTE.tsv... — unifica términos del glosario en lotes (etiqueta<TAB>es)."""
import sys, re
SUST = [
    ('Castillo del GR', 'Castillo GR'),
    ('Bastión del GR', 'Fortaleza del GR'),
    ('Challenge Machine', 'Máquina de Retos'),
    ('Challenge Cup', 'Copa Reto'),
    ('Challenge Hall', 'Sala de Retos'),
    ('fragmentos de moneda GR', 'Fragmentos de Moneda GR'),
    ('fragmento de moneda GR', 'Fragmento de Moneda GR'),
    ('Resistencia Baja', 'Resistencia Reducida'),
    ('Venganza GR3', 'Venganza contra GR3'),
]
for p in sys.argv[1:]:
    s = open(p, encoding='utf-8').read()
    o = s
    for a, b in SUST:
        s = s.replace(a, b)
    s = re.sub(r'«([^»]*)»', r'”\1”', s)
    if s != o:
        open(p, 'w', encoding='utf-8').write(s)
        print('normalizado', p)
