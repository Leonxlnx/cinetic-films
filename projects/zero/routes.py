"""Single still of compositional ideas. These are thumb sketches only."""
from pathlib import Path
import math,sys
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import guard
guard.gentle()
from vector import *
from PIL import Image
w,h=480,270
s=sk.Surface((w+10)*3+10,(h+40)*3+14)
c=s.getCanvas()
c.clear(color(0xe4e4e6))

def petal(c,x,y,theta,size,tone=0xf998ba):
    with move(c,x,y,size,theta):
        p=sk.Path().moveTo(0,0).cubicTo(64,-18,46,-84,1,-120)
        p.cubicTo(-41,-90,-62,-21,0,0).close()
        c.drawPath(p,pen(tone))
        for t in range(-4,5):
            lineart(c,[(0,-2),(t*13,-56,t*9,-71,0,-118)],0x71304f,.6,.51)
def lotus(c,x,y,z,n=9,spread=1):
    with move(c,x,y,z):
        segment(c,0,0,0,158,0x44654e,3.8)
        for k in range(n):
            angle=(-1,1)[k%2]*spread*(n-k)*13
            petal(c,0,0,angle,.93-.04*k,blend(0xf389a8,0xfef1f4,k/n))
def slit(c,r):
    for i in (-1,1):
        with move(c,240,135,1,45 if i<0 else -135):
            p=sk.Path().moveTo(-430,-5-r).quadTo(-90,57-r,430,10-r).lineTo(430,-440).lineTo(-430,-440).close()
            c.drawPath(p,pen(0xf9d9e3))
            for v in range(18):
                p=sk.Path().moveTo(-430,-v*16-r).quadTo(-90,57-v*19-r,430,10-v*12-r)
                c.drawPath(p,pen(0xf488ab,.5,1.4))

def question(c):
    slit(c,130)
    circle(c,355,98,10,ROSE)
    circle(c,351,94,4,WHITE)
    label(c,"Can a website bloom?",240,135,19,BLACK,450,-.035)
def surface(c):
    with move(c,157,236,2.4,39):
        petal(c,0,0,0,1.15,0xf7b7cf)
        for j,word in enumerate(["float curve = open * t;","vec3 v = bend(q);","return lean(v);"]):
            label(c,word,0,-84+10*j,5,BLACK,450,-.025)
    panel(c,0,0,135,270,WHITE)
    stamp(c,"v0",37,33,33)
    label(c,"Building the lotus…",17,67,11,MUTED,400,-.018,0)
def final(c):
    slit(c,184)
    stamp(c,"v0",240,135,68)
def atlas(c):
    c.drawColor(color(0xf2efe5))
    lotus(c,240,184,1.12,10,.4)
    for j in range(9):segment(c,88,77+j*11,88+(10 if j%4==0 else 6),77+j*11,0x3a6957,.7)
    label(c,"Nelumbo nucifera",110,240,13,BARK,450)
def pigment(c):
    c.drawColor(color(BARK))
    lotus(c,240,179,1.6)
    with move(c):
        cut(c,0,0,250,270)
        c.drawColor(color(0xf2efe5))
        lotus(c,240,179,1.6)
    p=sk.Path().moveTo(241,-1).quadTo(268,129,231,275)
    c.drawPath(p,pen(0x0c210f,1,3))
def star(c):
    for j in range(23):
        a=j*2*math.pi/23
        p=1+3*j/23
        circle(c,240+54*math.cos(a),135+54*math.sin(a),p,0xe29aa8,.83)
    stamp(c,"v0",240,135,68)
def responsive(c):
    panel(c,173,9,134,252,BARK,0)
    lotus(c,240,149,1.17,9,.82)
    panel(c,182,224,116,29,BARK)
    segment(c,186,238,294,238,ROSE,2.)
    circle(c,262,238,4.7,ROSE)
def grouped(c):
    for x,n,f in [(68,122,.24),(227,188,.59),(403,140,.875)]:
        with move(c):
            cut(c,x-n/2,36,n,198)
            panel(c,x-n/2,36,n,198,BARK)
            lotus(c,x,157,.74,10,f)
def icon(c):
    for i in (-1,1):
        panel(c,240+i*225-17,0,35,270,BARK)
    stamp(c,"v0",240,135,68)

for j,items in enumerate([[question,surface,final],[atlas,pigment,star],[responsive,grouped,icon]]):
    for k,item in enumerate(items):
        with move(c,10+k*(w+10),12+j*(h+40)):
            title=["A   /   Living question","B   /   Botanical plate","C   /   Propagation"][j] if k==0 else ["","Transfer","Into the signature"][k]
            label(c,title,0,10,14,BLACK,450,align=0)
            c.translate(0,26);cut(c,0,0,w,h)
            c.drawColor(color(WHITE))
            item(c)
Image.fromarray(s.makeImageSnapshot().toarray(colorType=sk.ColorType.kRGBA_8888_ColorType)).convert("RGB").save(D/"review"/"routes.jpg",quality=95,subsampling=0)
