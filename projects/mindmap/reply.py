"""The active mint node contracts into the word Yellow in the actual prompt."""
from director import *
from math import *
PROMPT=['Discuss what these sources say about','Yellow, in the larger context of','Mixing light.']
REPLY=[('Red',643),(' and ',418),('green',643),(' subpixels',418)]
CONCLUSION=[('blend into ',418),('yellow',643),(' from afar.',418)]
QX=358
QY=416
QZ=76
RX=188
RY=936
RZ=92
WORD_MASK_SIZE=87
SCROLL=593
YELLOW=QX+wide('Yellow',QZ,410,-.003)*.5
RED=RX+wide(REPLY[0][0],RZ,REPLY[0][1],-.006)*.5
GREEN=RX+sum(wide(s,RZ,w,-.006) for s,w in REPLY[:2])+wide('green',RZ,REPLY[2][1],-.006)*.5
def maincap(c,t,x,y,z,color=0x232326,weight=418):
    label(c,t,x,y,z,color,weight,-.006,base=.341)
def draft(c,title=True):
    maincap(c,PROMPT[0],QX,QY,QZ,0x44484B)
    if title:
        ui.L(c,'Yellow',QX,QY+105,QZ,0x375DB1)
    maincap(c,PROMPT[1][6:],QX+wide('Yellow',QZ,410,-.003),QY+105,QZ,0x44484B)
    maincap(c,PROMPT[2],QX,QY+210,QZ,0x44484B)
def answer(c,omit=False):
    for line,y in [(REPLY,RY),(CONCLUSION,RY+121)]:
        x=RX
        for txt,w in line:
            if not (omit and txt in ('Red','green')):maincap(c,txt,x,y,RZ,0x26282B,w)
            x+=wide(txt,RZ,w,-.006)
    g.xf(c,RX,1248,4.19)
    ui.action(c,0.,0.,153.,'Save to note','save',fill=0xF0F1FB)
    for j,i in enumerate(('again','copy','up','down')):ui.icon(c,i,187.+45*j,0.,22.)
    c.restore()
def body_text():
    p,c=ui.page(1920,1216,1.875,None)
    c.translate(0,-276.)
    draft(c,False)
    answer(c,True)
    return ui.result(p)
def chatcap():
    p,c=ui.page(420,152,2,None)
    maincap(c,'Chat',46,74,75,0x1C1C1F,533)
    return ui.result(p)
def simul(s):
    p,c=ui.page(1920,1080,.5,0xCFECDE)
    panel=(90,50,1740,2100)
    g.rr(c,*panel,55,0xFFFFFF)
    g.xf(c,0,0)
    g.box(c,90,234,1740,980)
    c.translate(0.,-SCROLL*s)
    g.rr(c,250.,307.,1504.,430.,55,0xEEF0F8)
    g.rr(c,1600.,604.,154.,133.,0,0xEEF0F8)
    draft(c)
    if s==0:
        for i in range(3):g.disk(c,216+54*i,879,17,0xDAE1E3)
    else:answer(c)
    c.restore()
    maincap(c,'Chat',157,142,75,0x1C1C1F,533)
    g.line(c,90,234,1830,234,3.8,ui.rule)
    cv.imwrite(str(F/f'reply{s}.png'),ui.result(p)[:,:,:3][:,:,::-1])
def wordmask():
    p,c=ui.page(320,256,7,0)
    label(c,'Red',160.,64.,WORD_MASK_SIZE,0xffffff,643,-.006,.5,base=.341)
    label(c,'green',160.,192.,WORD_MASK_SIZE,0xffffff,643,-.006,.5,base=.341)
    return distance(ui.result(p)[:,:,0])
class Reply(Journey):
    extinction=1.
    def respond(self,b,j,v):
        self.draw(self.load('respond',('color.glsl','duet.glsl','response.frag')),self.play,
          {'graphType':self.texture('labels',labels,True),
           'replyBody':self.texture('body',body_text,True),
           'replyHead':self.texture('chat title',chatcap,True),
           'inkWords':self.texture('active words',wordmask)},
          time=b,jitter=j,weight=v,centers=(YELLOW,RED,GREEN),
          chatZoom=RZ/WORD_MASK_SIZE,chatScroll=float(SCROLL),extinction=self.extinction)
    def sample(self,b,j,v):
        if b<33.78:super().sample(b,j,v)
        else:self.respond(b,j,v)
if __name__=='__main__':
    print('Target origins:',YELLOW,RED,GREEN)
    simul(0)
    simul(1)

