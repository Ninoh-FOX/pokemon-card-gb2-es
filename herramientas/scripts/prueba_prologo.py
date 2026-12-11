import sys
sys.path.insert(0, '/opt/codes/traduccion/work/tools')
import emu
from PIL import Image
e = emu.Emu('/opt/codes/traduccion/tcg2/fuente/poketcg2.gbc')
def press(b, f=20, h=5): e.run(h, [b]); e.run(f)
shots=[]
def shot(): shots.append(e.frame.copy())
e.run(600); press('START',200); press('A',300); press('A',200); press('A',120); press('LEFT',30); press('A',400)
pos=[0,0]
def go(r,c):
    while pos[0]<r: press('DOWN',10); pos[0]+=1
    while pos[0]>r: press('UP',10); pos[0]-=1
    while pos[1]<c: press('RIGHT',10); pos[1]+=1
    while pos[1]>c: press('LEFT',10); pos[1]-=1
    press('A',20)
def sel(): press('SELECT',60,1); pos[0]=pos[1]=0
go(3,0); sel()
for rc in [(1,2),(2,4),(0,0),(2,0),(1,6)]: go(*rc)
sel(); go(1,4); sel()
for rc in [(3,4),(1,5),(0,4),(2,8)]: go(*rc)
press('START'); press('A',200); press('LEFT',30); press('A',200); press('A',200); press('A',200)
for i in range(9):
    shot(); press('A',150)
e.save(sys.argv[1]+'.state')
w=sum(s.width for s in shots)+4*len(shots)
o=Image.new('RGB',(w,144),'white'); x=0
for s in shots: o.paste(s,(x,0)); x+=s.width+4
o.resize((o.width*2,o.height*2),Image.NEAREST).save(sys.argv[1]+'.png')
