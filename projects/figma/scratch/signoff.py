"""A single full stop, both stops or the existing fade into the unaltered lockup."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
import rally
from types import SimpleNamespace
def periods(pos,target,cx,cy,plan):
    p=timing(pos,.54,.07,.63,.914)
    if plan==3:p=timing(step(pos,.13,1.),.43,.04,.68,.96)
    if plan==4:p=timing(step(pos,.10,1.),.59,.05,.74,1.)
    kick=0. if plan==2 else 31.*sin(pi*step(pos,0.,.37))**2
    dy1=(251. if plan==2 else 277.)*sin(pi*pos)
    dy2=(181. if plan==2 else 210.)*sin(pi*pos)
    x=mix(target,cx,p)+kick
    y1=mix(433.,cy,p)-dy1
    y2=mix(703.5,cy,p)+dy2
    return (x,y1,17.9+43.*p**1.69),(x,y2,22.5+39.*p**1.69)
def signature(c,b,kind=1):
    c.clear(color(W))
    ls=-.041
    ink=0x09090B
    zA=210.
    wordA,wordB='Two frames','One rally'
    wA=width(wordA,zA,'Display',ls)
    zB=(wA-1.6)/width(wordB,1.,'Display',ls)
    xx=(1920.-wA-53.)*.5
    target=xx+wA+21.
    land=86.91
    if b<land:
        leave=ramp(b,85.94,86.67)
        pos=step(b,85.95,land)
        p=timing(pos,.54,.07,.63,.914)
        top=449.-103.*leave if kind==1 else 449.-6*leave
        lower=726.-101.*leave if kind==1 else 726.+7*leave
        alpha=1.-leave
        txt(c,wordA,xx,top,zA,ink,'Display',ls,0,o=alpha,base=0.)
        txt(c,wordB,xx-6.,lower,zB,ink,'Display',ls,0,o=alpha,base=0.)
        cx=960.-.360375*645.*.911
        cy=498.
        x=mix(target,cx,p)
        if kind==1:
            disk(c,target,top-16.,17.9,ink,alpha)
            y=mix(703.5,cy,p)+124.*sin(pi*p)
            disk(c,x,y,22.5+49.*p**1.69,ink)
        else:
            for dx,dy,dr in periods(pos,target,cx,cy,kind):disk(c,dx,dy,dr,ink)
    else:
        u=arrival(b,land,88.86)
        lockup(c,960,432.+(1.-u)*66.,645*mix(.911,1.,u))
        txt(c,'Smart animate',960,739+39*(1-arrival(b,87.75,89.81)),65,0x16161A,'Display',-.039,o=ramp(b,87.75,88.89))

def prove():
    times=(85.96,86.18,86.29,86.4,86.50,86.64,86.76,86.89,86.95,87.52)
    w=352;h=198
    sheet=np.full(((h+6)*6-6,(w+6)*5-6,4),197,np.uint8)
    for k in range(3):
        for j,b in enumerate(times):
            guard.budget(ROOT)
            a=np.empty((h,w,4),np.uint8)
            info=sk.ImageInfo.Make(w,h,sk.kBGRA_8888_ColorType,sk.kPremul_AlphaType)
            s=sk.Surface.MakeRasterDirect(info,a,w*4)
            c=s.getCanvas()
            c.scale(w/1920.,w/1920.)
            if k:signature(c,b,k+2)
            else:rally.closing(SimpleNamespace(c=c,fg=c),b)
            x=(j%5)*(w+6)
            y=(k*2+j//5)*(h+6)
            sheet[y:y+h,x:x+w]=a
    cv.imwrite(str(S/'last-dot-2.png'),sheet[:,:,:3])
if __name__=='__main__':prove()
