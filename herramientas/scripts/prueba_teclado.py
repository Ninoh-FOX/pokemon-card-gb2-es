import sys
sys.path.insert(0, '/opt/codes/traduccion/work/tools')
import emu
from PIL import Image
rom, out = sys.argv[1], sys.argv[2]
e = emu.Emu(rom)
def press(b, f=20, h=5): e.run(h, [b]); e.run(f)
shots = []
def shot(n): shots.append(e.frame.copy())
# arranque hasta el teclado (misma secuencia que pruebas/g5.txt)
e.run(600); press('START',200); press('A',300); press('A',200); press('A',120); press('LEFT',30); press('A',400)
shot('vacio')
pos = [0, 0]
def sel():
    press('SELECT', 60, 1); pos[0] = pos[1] = 0
def go(r, c):
    while pos[0] < r: press('DOWN', 10); pos[0] += 1
    while pos[0] > r: press('UP', 10); pos[0] -= 1
    while pos[1] < c: press('RIGHT', 10); pos[1] += 1
    while pos[1] > c: press('LEFT', 10); pos[1] -= 1
    press('A', 20)
# «ÁlvaroNúñez» (11 letras)
go(3,0); sel()
for rc in [(1,2),(2,4),(0,0),(2,0),(1,6)]: go(*rc)
shot('minus')
sel(); go(1,4); sel()
for rc in [(3,4),(1,5),(0,4),(2,8)]: go(*rc)
shot('lleno')
go(0,8)          # 12.ª letra: sustituye la última (i)
shot('sustituye')
press('B',20)    # borra
go(2,8)          # vuelve a poner z
shot('final')
press('START',20); press('A',200); shot('ficha')
w = sum(s.width for s in shots) + 6*(len(shots)-1)
o = Image.new('RGB', (w, shots[0].height), 'white'); x = 0
for s in shots: o.paste(s, (x, 0)); x += s.width + 6
o.resize((o.width*3, o.height*3), Image.NEAREST).save(out)
