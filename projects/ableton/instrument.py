"""The active pattern extrudes from Live. The same geometry carries all accents."""
from cinema import *
from clockwork import *
from sync import attack
from geometry import Mesh
from editor import surface_color,DX,DY
PITCH=DY/DX

@lru_cache(maxsize=256)
def linear_key(color):
    # Invert the shader's sRGB transfer and highlight shoulder.
    def linear(channel):
        v=channel/255.
        y=v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
        if y<=.47:return y
        return min(3.41,.47-log(max(.0001,(1.-y)/.53))/1.887)
    return tuple(linear(color>>k&255) for k in (16,8,0))

def soft_pad(quality,active):
    m=Mesh();n=7 if quality else 5
    m.block((DX-4)/DX,70./DX,-.158,0.,4./DX,.019,13 if active else 16,n)
    return m
def gasket(quality):
    m=Mesh();m.block(.995,.602,-.34,-.16,.045,.011,RUBBER)
    return m
def rail(quality,length=16):
    m=Mesh();m.block(length+.37,PITCH-.004,-.51,-.196,.061,.013,15)
    for j in range(2):
        m.ring(.045,-.229,-.184,.005,STEEL,18,inside=.021,pos=((-1 if j==0 else 1)*(length/2+.093),0,0))
    return m
def deck(quality):
    m=Mesh()
    m.block(17.92,4.36,-.77,-.346,.31,.033,15)
    m.block(17.948,4.376,-.844,-.741,.314,.021,6)
    m.block(17.822,4.225,-1.072,-.82,.21,.023,15)
    for x in [-8.561,8.561]:
        for y in [-1.77,1.77]:
            m.ring(.128,-.369,-.341,.005,RUBBER,44,pos=(x,y,0))
            m.ring(.101,-.36,-.327,.006,7,44,inside=.046,pos=(x,y,0))
            m.ring(.044,-.357,-.338,.001,BLACK,6,pos=(x,y,0))
    for j in range(16):
        for k in range(5):
            w=.037 if k else .084
            pen=Mesh();pen.block(.011,w,-.351,-.345,.004,.002,7)
            m.include(pen,(j-7.964+k/5.,-1.339-w/2.,0.))
    return m

def fit(studio):
    studio.factories.update(active=lambda q:soft_pad(q,True),silent=lambda q:soft_pad(q,False),
                             gasket=gasket,rail=rail,seven=lambda q:rail(q,7),deck=deck)

def pads(b,opening=1.,height=1.,scan=1.,position=None,flat=0.):
    if position is None:position=transform()
    ob=[Item('deck',position)]
    for i in range(4):
        y=(1.5-i)*PITCH
        count=span(b,i);now=playhead(display_beat(b),i)
        ob.append(Item('seven' if count==7 else 'rail',position@transform(((count-16.)*.5,y,0))))
        for j in range(count):
            x=j-7.5
            v=velocity(b,i,j);strike=attack(b,i,j,.47) if v else 0.
            wave=clamp(soft(opening*2.7,.0+.062*(j+i),1.2+.062*(j+i)))
            depth=.35+.524*v/127.
            t1=(b-LAUNCH)*4.-floor((b-LAUNCH)/16.)*64.
            distance=abs((j-(t1%count)+count/2.)%count-count/2.)
            near=exp(-sqr(distance/1.056)) if scan else 0.
            selected=near*scan
            if v:
                peak=1.+.82*strike+.196*selected
                z=height*wave*depth*(1.-.67*strike)
                shade=(peak*.986,peak*.396+.106*strike,.004+.177*strike)
            else:
                z=wave*.044*selected
                w=.135*(j//4%2)+.835*near
                shade=(w,w,w)
            q=position@transform((x,y,z))
            match=None
            if flat>0.:
                optical=attack(b,i,j,.31)*.76 if b<30. else attack(b,i,j)*.46
                match=linear_key(surface_color(v,now==j,j,optical))
            ob.append(Item('active' if v else 'silent',q,shade,match=match))
            ob.append(Item('gasket',position@transform((x,y,0))))
            if v:
                from switches import stems
                ob.extend(stems(q,position,x,y,z))
    return ob
def sqr(v):return v*v

