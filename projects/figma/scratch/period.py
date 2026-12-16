"""Check the period passes the descender cleanly as both clauses leave."""
from signoff import *
def path(pos,target=1460.08361328125,plan=1):
    cx=960.-.360375*645.*.911
    cy=498.
    if plan==0:
        p=timing(pos,.54,.07,.63,.914)
        return mix(target,cx,p),mix(703.5,cy,p)+124.*sin(pi*p),22.5+49.*p**1.69
    p=timing(step(pos,.13,1.),.43,.04,.68,.96)
    u=sin(pi*step(pos,0.,.37))**2
    x=mix(target,cx,p)+14.*u
    y=mix(703.5,cy,p)+(132. if plan==1 else 166.)*sin(pi*pos)*(1.-.73*ramp(pos,.62,1.))
    return x,y,22.5+49.*p**1.69

def verify():
    ls=-.041;zA=210.
    wA=width('Two frames',zA,'Display',ls)
    zB=(wA-1.6)/width('One rally',1.,'Display',ls)
    xx=(1920.-wA-53.)*.5
    target=xx+wA+21.
    w=1920;h=1080
    a=np.zeros((h,w,4),np.uint8)
    info=sk.ImageInfo.Make(w,h,sk.kBGRA_8888_ColorType,sk.kPremul_AlphaType)
    s=sk.Surface.MakeRasterDirect(info,a,w*4)
    c=s.getCanvas();c.clear(color(W))
    txt(c,'One rally',xx-6.,726.,zB,0,'Display',ls,0,base=0.)
    field=cv.distanceTransform((a[:,:,0]>148).astype(np.uint8),cv.DIST_L2,5)
    for mode in [0,1,2]:
        pts=[]
        for i in range(321):
            pos=i/320
            b=85.95+.96*pos
            leave=ramp(b,85.94,86.67)
            if leave>.98:break
            x,y,r=path(pos,target,mode)
            gap=field[round(y+101.*leave),round(x)]-r
            pts.append((b,gap))
        print(mode,min(pts,key=lambda p:p[1]))
if __name__=='__main__':verify()
