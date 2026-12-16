"""Read the actual before, after and tested source for the code surfaces."""
from interface import *
from difflib import SequenceMatcher

def source_lines(name):
    return (ROOT/'wave'/name).read_text(encoding='utf-8').rstrip().splitlines()

BEFORE=source_lines('waveform.before.js')
AFTER=source_lines('waveform.js')
PLAYER=source_lines('player.js')
TESTS=source_lines('waveform.test.js')
change=SequenceMatcher(None,BEFORE,AFTER,autojunk=False)
ADDED,DELETED=0,0
for tag_,a0,a1,b0,b1 in change.get_opcodes():
    if tag_=='equal':continue
    ADDED+=b1-b0
    DELETED+=a1-a0
COUNTS=f'Added {ADDED} lines, removed {DELETED} line'+('' if DELETED==1 else 's')
assert AFTER[16].strip()=='if (dragging) player.seek(x)'
assert BEFORE[11].strip()=='preview(x)'

def ui_tree(c,x,y,size,color,alpha=1.,plane=None):
    c.box(x,y-size*.64,size*.054,size*.66,color,alpha,plane=plane)
    c.box(x,y-size*.036,size*.49,size*.054,color,alpha,plane=plane)
def status(c,x,y,size=50.,active=1.,alpha=1.,plane=None):
    hit=sin(pi*clamp(active))
    c.dot(x,y,size*(.52+.08*hit),mix('CCCCCA',CLI_DONE,active),alpha,plane=plane)
    if hit>.001:c.dot(x,y,size*.74,CLI_DONE,.30*alpha*hit,soft=size*.24,plane=plane)
def tool(c,label,filename,x,y,size=58.,alpha=1.,active=1.,child='',show=1.,plane=None):
    """Claude Code's compact tool receipt, in the dark terminal colorway."""
    p=plane or c.plane
    status(c,x+.3*size,y,size,active,alpha,p)
    line=x+1.14*size
    base=y+size*.335
    c.mono(label,line,base,size,CLI_COMMAND,alpha,weight=565,align='baseline',plane=p)
    c.mono('('+filename+')',line+cells(label,size),base,size,CLI_TEXT,alpha,align='baseline',plane=p)
    if child and show>.001:
        ui_tree(c,line-.63*size,base+size*1.04,size*.77,CLI_TIP,alpha*show,p)
        c.mono(child,line+.08*size,base+size*1.21,size*.746,CLI_TIP,alpha*show,
               align='baseline',plane=p,resolution=90)

class CutEdge:
    def __init__(self,c):
        self.c=c
        self.shader=program(c.gl,'flat','substrate')
        self.surface=c.gl.vertex_array(self.shader,[])
    def draw(self,plane,half=16.,emission=1.,rise=0.,matte=.0,lamp=X,pool=.35,wrist=.4,shine=.74,
             top='EF7A54',bottom='FFAF76',base='1B181A',face='2B2425'):
        c=self.c
        c.flush()
        sh=self.shader
        u={
            'uOrigin':plane.p,'uRight':plane.a,'uDown':plane.b,
            'uSlot':(half,emission,rise,matte),
            'uOptics':(lamp,pool,wrist,shine),
            'uTop':rgb(top),'uBottom':rgb(bottom),'uInk':rgb(base),'uFace':rgb(face)}
        for k,v in u.items():sh[k]=v
        self.surface.render(gl.TRIANGLE_STRIP,vertices=4)
def cut(c,*args,**kwargs):
    if not hasattr(c,'cutEdge'):c.cutEdge=CutEdge(c)
    c.cutEdge.draw(*args,**kwargs)

def paint_line(c,text,x,y,size,tint,alpha=1.,pl=None,res=86,blur=(0.,0.),soft=0.,clip=FULL):
    if alpha<.004 or not text:return
    c.mono(text,x,y+.34*size,size,tint,alpha,align='baseline',plane=pl,resolution=res,blur=blur,soft=soft,clip=clip)

def projected(c,pl,line,y,size=45.,x=300.,number=None,alpha=1.,focus=1.,accent=0.,soft=0.,res=86):
    if not line and number is None:return
    left,right=pl.raw(x,y),pl.raw(x+cells(line,size),y)
    if left[2]<.16 or right[2]<.16:return
    if max(left[1]/left[2],right[1]/right[2])< -185:return
    if min(left[1]/left[2],right[1]/right[2])>1265:return
    tint=mix(mix('797678','EFEBDE',focus),FLAME,accent)
    if number is not None:
        paint_line(c,f'{number:2d}',x-4.45*UNIT*size,y,size*.91,mix('646262','ACADA8',focus),alpha*.76,pl,res=66,soft=soft)
    paint_line(c,line,x,y,size,tint,alpha,pl,res=res,soft=soft)

if __name__=='__main__':
    print('Before / after',len(BEFORE),len(AFTER),COUNTS)
    print('Player',len(PLAYER),'tests',len(TESTS))

