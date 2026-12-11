"""Genera el teclado español de la pantalla de nombres (medio ancho).
Salida: bloque KeyboardData (bank06) y textos del teclado (text18).
Uso: python3 teclado_es.py tabla.asm textos.asm"""
import sys
MAYUS = ['ABCDEFGHI', 'JKLMNÑOPQ', 'RSTUVWXYZ', 'ÁÉÍÓÚÜ.,-', '012345678', "9!?¡¿&'/ "]
MINUS = ['abcdefghi', 'jklmnñopq', 'rstuvwxyz', 'áéíóúü.,-', '012345678', "9!?¡¿&'/ "]
assert all(len(r) == 9 for r in MAYUS + MINUS)
# teclas inferiores (iguales que el original): columna -> (x, función, desplazamientos)
ITEMS = ['16,  2, KEYBOARD_TOGGLE_1, 3, 2', '16,  2, KEYBOARD_TOGGLE_1, 2, 2', '16,  2, KEYBOARD_TOGGLE_1, 2, 3',
         '16,  7, KEYBOARD_TOGGLE_2, 2, 3', '16,  7, KEYBOARD_TOGGLE_2, 2, 2', '16, 12, KEYBOARD_TOGGLE_3, 2, 2',
         '16, 12, KEYBOARD_TOGGLE_3, 2, 2', '16, 16, KEYBOARD_DONE, 2, 2', '16, 16, KEYBOARD_DONE, 3, 3']
def q(c): return '"\\""' if c == '"' else ('"%s"' % c)
out = ['KeyboardData:', '; es: generado por herramientas/teclado_es.py (MAYÚS, minús; medio ancho)']
for col in range(9):
    out.append('\t; col %d' % col)
    for row in range(6):
        out.append('\tkbchar_es %2d, %2d, %s, %s' % (4 + 2 * row, 2 + 2 * col, q(MAYUS[row][col]), q(MINUS[row][col])))
    out.append('\tkbitem ' + ITEMS[col])
    out.append('')
out.append('\tdb  0,  0, $00, $00, $00, $00, $00, $00')
open(sys.argv[1], 'w', encoding='utf-8').write('\n'.join(out) + '\n')
def rows(name, R):
    lines = ['   '.join(r) for r in R]
    t = [name + ':', '\ttext "%s"' % lines[0].replace('"', '\\"')]
    t += ['\tline "%s"' % l.replace('"', '\\"') for l in lines[1:]]
    return '\n'.join(t + ['\tdone', ''])
open(sys.argv[2], 'w', encoding='utf-8').write(rows('UppercaseKeyboardText', MAYUS) + '\n' + rows('LowercaseKeyboardText', MINUS))
