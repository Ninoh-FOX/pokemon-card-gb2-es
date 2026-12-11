import sys
sys.path.insert(0,'/opt/codes/traduccion/tcg2/herramientas')
from PIL import Image
import tilemap_comp as T
F='/opt/codes/traduccion/tcg2/fuente/'
pal=[[(31,31,31),(31,31,0),(17,12,0),(0,0,0)],[(31,31,31),(31,6,31),(0,31,31),(0,0,0)],[(31,31,0),(31,17,0),(31,4,0),(0,0,0)],
     [(31,31,31),(31,13,0),(22,0,0),(0,0,0)],[(31,31,31),(0,24,31),(8,10,18),(0,0,0)],[(31,31,31),(22,22,18),(8,13,0),(0,0,0)]]
ts=Image.open(F+'src/gfx/slots/slots_bg_icons.png').convert('L')
def tile(t,a):
    p=pal[a&7]; im=Image.new('RGB',(8,8))
    for y in range(8):
        for x in range(8):
            v=3-ts.getpixel(((t%16)*8+x,(t//16)*8+y))//85
            im.putpixel((x,y),tuple(c*8 for c in p[v]))
    return im
def render(n,w,h,sz):
    d=T.descomprimir(open(F+'src/data/maps/tiles/tilemap%d.bin'%n,'rb').read(),sz)
    rows=[d[i:i+w] for i in range(0,sz,w)]
    im=Image.new('RGB',(w*8,(len(rows)+1)//2*8))
    for r in range(0,len(rows),2):
        at=rows[r+1] if r+1<len(rows) else rows[1]
        for c in range(w): im.paste(tile(rows[r][c],at[c]),(c*8,r//2*8))
    return im
out=Image.new('RGB',(160,72+40),'gray')
out.paste(render(227,20,18,360),(0,0)); out.paste(render(228,16,3,48),(0,80)); out.paste(render(229,16,3,48),(0,96))
out.resize((out.width*4,out.height*4),Image.NEAREST).save(sys.argv[1])
