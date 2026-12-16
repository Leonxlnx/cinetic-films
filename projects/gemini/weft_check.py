"""Check the crossed surfaces and the 12 returning ribs in artwork space."""
from pathlib import Path
import math,sys,json
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import guard
guard.gentle()
import numpy as np

def sat(x):return np.clip(x,.0,1.)
def sm(a,b,x):
    v=sat((x-a)/(b-a))
    return v*v*(3.-2.*v)
def ease(x):
    v=sat(x)
    return v**3*(v*(6.*v-15.)+10.)
def bounce(x):return np.where(x>.0,np.sin(14.41*x)*np.exp(-6.7*x)*sm(.0,.069,x),.0)
def gauge(warp,open,v,k):
    size=(1.-open)*(42. if warp else 32.)+open*(146. if warp else 53.25)
    w=.5*size-(.33 if warp else 1.027)*(1.-open)
    return (k-1.5)*size+w*v

def sample(time,column,row,hk,vk,hv,vv):
    c=column;r=row
    xc=(c-1.)*598.;yc=-122.+r*227.
    phase=time-(27.678,28.058,28.443)[c]
    enter=ease((phase+.381-.027*(vk-1.5))/.821)
    tip=986.-1407.*enter-41.21*bounce(phase-.419)
    va=time-28.912-.135*c
    vLift=ease((va+.097)/.337);vOpen=ease((va+.031)/.324)
    vr=4.7*(1.-vLift)+.0001*vLift
    vT=(1.-vLift)*sm(27.192,27.962,time)
    vx=xc+gauge(True,vOpen,vv,vk)
    flex=24.71*np.exp(-np.abs(phase-.014)*2.71)
    x=vx
    # Plane intersection, alternating the two smooth lateral displacements.
    for _ in range(4):
        ha=time-28.912-.376*sat((x+894.)/1788.)-.051*r
        hLift=ease((ha+.097)/.337);hOpen=ease((ha+.031)/.324)
        hT=(1.-hLift)*sm(27.192,27.962,time)
        y=yc+gauge(False,hOpen,hv,hk)+hT*11.73*np.sin(5.41*time-.0068*x+.101*hk)
        nx=vx+vT*flex*np.sin(11.74*phase-.0059*y+.012*vk)
        err=abs(x-nx);x=nx
    lead=y-tip
    cut=sm(.073,.476,vOpen)
    height=np.abs(y-yc)-106.5
    in_play=(lead>=.0)&~((lead>186.)&(height<(-106.5*(1.-cut)+12.*cut)))
    # This sign tells us which carrier is meant to appear above the other.
    order=1 if (r+c)%2==0 else -1
    over=(1.-2.*(r%2))*np.cos(np.pi*(x/598.+1.))
    pulse=1.+.167*np.exp(-((time-27.958-.214*r)*5.31)**2)
    hz=92.*over*(1.-hLift)*pulse+7.1*hLift+25.*hT*np.sin(.0062*x+time*3.4+r)
    vz=-(1.-2.*(c%2))*92.*np.cos(np.pi*((y+122.)/227.))*(1.-vLift)-7.1*vLift
    vz+=103.*(1.-enter)*np.exp(-lead*.0031)
    vz-=163.*sm(.31,.731,vOpen)*sm(177.,227.,lead)*(1.-sm(29.71,29.907,time))
    vz+=23.83*vT*np.sin(7.43*phase+vk*.7+.0078*y)
    hRadius=(4.7*(1.-hLift)+.0001*hLift)*(1.-hv*hv)**(.337*.5)
    vRadius=vr*(1.-vv*vv)**(.337*.5)*sm(.0,7.,lead)
    gap=(hz-vz)*order-hRadius-vRadius
    return (gap,in_play,err,x,y,lead)
def report(samples=120):
    u=np.array([-.999,-.642,.0,.642,.999],dtype='f4')
    k=np.repeat(np.arange(4,dtype='f4'),len(u))
    v=np.tile(u,4)
    t=np.arange(27.192,29.784,1./samples,dtype='f4')[:,None,None]
    result={}
    for c in range(3):
        for r in range(3):
            values=sample(t,c,r,k[None,:,None],k[None,None,:],v[None,:,None],v[None,None,:])
            gap,in_play,err,x,y,lead=values
            def span(m):
                a=np.where(m&in_play,gap,np.inf)
                if not np.any(np.isfinite(a)):return None
                p=np.unravel_index(a.argmin(),a.shape)
                return dict(samples=int(np.isfinite(a).sum()),gap=round(float(a[p]),3),
                      time=round(float(t[p[0],0,0]),4),x=round(float(x[p]),3),y=round(float(y[p]),3),
                      overlap=int((a<0).sum()),convergence=round(float(err.max()),4))
            result[chr(c+65)+str(r+2)]=dict(
                weave=span(t<28.807),opening=span(t>=28.807))
    angle=np.linspace(.0,np.pi,9001)
    radius=(45.-1.3*np.sin(angle))*np.abs(np.cos(angle))+(1.1+11.8*np.sin(angle))*np.sin(angle)
    # For adjacent plies with the same wave, the difference between
    # their lateral excursions is bounded by 2*amplitude*sin(phase/2).
    # Lift completes before width expansion. Divide by the remaining
    # opening fraction to keep this bound meaningful near flat contact.
    adjacent=dict(horizontal=2.*(1.027-11.73*math.sin(.101*.5)),vertical=2.*(.33-24.71*math.sin(.012*.5)))
    return dict(sample_hz=samples,radial=u.tolist(),crossings=result,
                minimum_adjacent_coefficients=adjacent,largest_turn_half_height=float(radius.max()))
if __name__=='__main__':
    data=report()
    for k,item in data['crossings'].items():
        print(k,[(f,v['gap'],v['time'],v['overlap']) for f,v in item.items() if v])
    (D/'cache/threads-check.json').write_text(json.dumps(data,indent=2),'utf8')
