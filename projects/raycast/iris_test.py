"""Choose the impact cut using simulated 2D contact surfaces. No image output."""
from clearance import *
from dataclasses import replace
def before(t):return jump.vault(t)
def virtual(t):return dog.contact_point(*before(t),32.)
def reg(cut):
    q=bp.AVATAR
    old=virtual(cut)
    s=relay.STAGE[q]
    a,b,_=relay.muzzle(q,cut,s)
    return replace(s,x=s.x+old[0]-a,y=s.y+old[1]-b)
def probe(cut):
    slot=reg(cut)
    after=lambda t:relay.place(bp.AVATAR,t,slot)
    p0=1399.,716.,21.,0
    a,b,c=relay.muzzle(bp.AVATAR,1380,slot)
    p1=a,b,32,c
    flying=lambda t:relay.airborne(t,1284,1380,p0,p1,344)
    def line(t):
        pose=before(t)if t<cut else after(t)
        orb=flying(t)
        d=projection(pose,orb)[0]
        return round(float(d),2),round(float(t),2)
    incoming=[line(t)for t in np.arange(1366,1380,.25)]
    strike=projection(after(1380),p1)
    print(cut,'circle',round(slot.cx,2),round(slot.cy,2),'right',round(slot.right,2),
           'contact',round(a,2),round(b,2),[round(x,3)for x in strike[:3]])
    print('margin',min(incoming),'sequence',[line(t)[0]for t in range(1374,1381)])
    print('facial alignment',tuple(round(u-v,1)for u,v in zip(face(before(cut)),face(after(cut)))))
def movement():
    print('f, scale, support gap, nose, eye, paw, r, shadow strength')
    for t in range(1366,1385):
        body=relay.close_up(t)
        p=face(body)
        x,y,z,g,e=body
        upper=projection(body,relay.track(t))
        cx,cy,rr=relay.iris_bounds(t)
        clr=rr-hypot(p[0]-cx,p[1]-cy)-22.9*z
        print(t,round(z,3),round(upper[0],2),*(round(n,1)for n in p),
                   round(x+z*g.chest.near.x),round(y+z*g.chest.near.y),
                   round(rr),round(1-relay.smooth(t,1372,1376),2),'margin',round(clr,1))
    print('support',support(*INTERVALS[2]))
    print('face',handoff(relay.close_up(1380-1e-8),at_relay(bp.AVATAR,1380),True))
if __name__=='__main__':
    if 'cuts' in sys.argv:
        for t in (1374,1376,1378,1379,1380):probe(t)
    else:movement()
