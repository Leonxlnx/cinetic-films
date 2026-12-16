"""Step the tiny lower bevel at the exact pitch of the original piece."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import edge,film
from edge import *

def slab(c,x,y,variant=2):
    xf(c,ORIGIN[0]+x,ORIGIN[1]+y,FOUR_SCALE)
    colors=[tint(0x121314,0xADAFB1,(j/18.)**1.4) for j in range(19)]
    if variant==1:
        top=821.;bottom=821.+18*1.01;tip=18*1.95
        shape=polygon([(0.,top),(32.65,top),(32.65+tip,bottom),(tip,bottom)])
        c.drawPath(shape,gradient([(0.,top),(0.,bottom)],colors))
    elif variant>=7:
        top=821.;height=1.01;pitch=1.95
        if variant==7:
            pts=[];other=[]
            for j in range(1,19):
                y=top+height*j;x=pitch*j
                pts.extend(((x,y-height),(x,y)))
                other.extend(((x+30.44,y-height),(x+29.68,y)))
            q=polygon(pts+list(reversed(other)))
            c.drawPath(q,gradient([(0.,top),(0.,top+18*height)],colors))
        else:
            limit={8:3.3,9:2.9,10:3.8,11:2.725}[variant]
            start=top-.6
            tip=29.25+limit-.6*pitch/height
            q=polygon([(-2.,start),(tip,start),(tip+19*pitch,start+19*height),(-2.,start+19*height)])
            c.clipPath(q,doAntiAlias=True)
            for j in range(18,0,-1):
                c.drawRect(rect(pitch*j,top+j*height-27.,42.,27.),paint(colors[j]))
    else:
        allowance={2:.32,3:1.415,4:.0,5:1.1,6:1.1}[variant]
        start={2:820.38,3:820.,4:820.,5:819.75,6:819.75}[variant]
        c.clipRect(rect(-5.,start,84.,36.),doAntiAlias=variant==5)
        shape=polygon([(0.,821.),(29.25+allowance,821.),(46.5+allowance,798.),(0.,798.)])
        for j in range(18,0,-1):
            translated(c,shape,j*1.95,j*1.01,paint(colors[j]))
    c.restore()
def divide_variant(c,t,variant):
    a=ease(t,36.462,37.175,1.659)
    b=ease(t,36.549,37.021,1.673)
    d=ease(t,36.626,37.099,1.666)
    if b<1.:slab(c,-609.*b,812.*b,variant)
    if a<1.:
        x,y,u,theta=PIVOT
        aperture(c,x+1440.*a,y+1080.*a,u,theta,outline=foot())
    end=90.+2.71*(1.-ramp(a,0.,.004))
    if b<1.:offcut(c,-1276.,-134.,-SPAN+1.27,end,-609.*b,812.*b)
    if d<1.:offcut(c,SPAN-1.27,-134.,1344.,end,609.*d,-812.*d)
def render(c,val):
    t,k=val
    previous=edge.divide
    if k:edge.divide=lambda canvas,t:divide_variant(canvas,t,k)
    try:film.draw(c,t)
    finally:edge.divide=previous

def capture(t,k,w=183,h=94,origin=(835.,858.),scale=1.):
    guard.budget(PROJECT)
    s=sk.Surface(w,h)
    c=s.getCanvas()
    c.scale(scale,scale);c.translate(-origin[0],-origin[1])
    render(c,(t,k))
    return pixels(s)
def proof():
    original=capture(36.461999,0)
    parts=[]
    for k in (0,1,7,8,9,10,11):
        series=[]
        for t in (36.462001,36.46667,36.485,36.508,36.55):
            im=capture(t,k)
            if t==36.462001:
                d=cv.absdiff(original,im).max(axis=2)
                print(k,round(d.mean(),4),d.max(),int((d>45).sum()))
            series.append(im)
        if k in (0,1,7,8,9):parts.append(np.hstack(series))
    pic=np.vstack(parts)
    encode(S/'heel-options.png',cv.resize(pic,None,fx=1.5,fy=1.5,interpolation=cv.INTER_NEAREST))
if __name__=='__main__':proof()
