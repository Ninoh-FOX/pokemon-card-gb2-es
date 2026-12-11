import sys
sys.path.insert(0, '/opt/codes/traduccion/work/tools')
import emu
from PIL import Image
e = emu.Emu('/opt/codes/traduccion/tcg2/fuente/poketcg2.gbc')
e.run(10); e.load(sys.argv[1])
def press(b, f=20, h=5): e.run(h, [b]); e.run(f)
shots=[]
seq=sys.argv[3].split(',')
for tok in seq:
    if tok=='shot': shots.append(e.frame.copy()); continue
    b,n,f=tok.split(':') if tok.count(':')==2 else (tok.split(':')+['1','60'])[:3]
    for _ in range(int(n)): press(b,int(f))
shots.append(e.frame.copy())
e.save(sys.argv[2]+'.state')
w=sum(s.width for s in shots)+4*len(shots)
o=Image.new('RGB',(w,144),'white'); x=0
for s in shots: o.paste(s,(x,0)); x+=s.width+4
o.save(sys.argv[2]+'.png')
