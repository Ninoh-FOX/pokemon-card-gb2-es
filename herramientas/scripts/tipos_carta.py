#!/usr/bin/env python3
"""tipos_carta.py: clasifica los textos usados en src/data/cards*.asm.
Salida TSV: id<TAB>tipos (carta, ataque, categoria, pokedex, desc) separados por comas."""
import re, glob, collections, os
RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fuente')
def tipos():
    t = collections.defaultdict(set)
    for f in sorted(glob.glob(os.path.join(RAIZ, 'src/data/cards*.asm'))):
        prev = ''
        for l in open(f, encoding='utf-8'):
            m = re.match(r'\s*(tx|dw)\s+(\w+)\s*;\s*(.*)', l)
            if m and m.group(2) != 'NONE':
                op, ident, c = m.groups(); c = c.strip()
                if c == 'name':
                    t[ident].add('carta' if prev.startswith('gfx') else 'ataque')
                elif c == 'category':
                    t[ident].add('categoria')
                elif c.startswith('description'):
                    t[ident].add('pokedex' if (op == 'tx' and prev.startswith('weight')) else 'desc')
            s = l.strip()
            if s and not s.startswith(';'):
                prev = s
    return t
if __name__ == '__main__':
    for k, v in sorted(tipos().items()):
        print(f"{k}\t{','.join(sorted(v))}")
