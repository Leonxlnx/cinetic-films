"""Twenty-three refractive gates and the moving clock's two inscriptions."""
from design import *
from state import track,Screen,FORWARD,REWIND
from prism import project
N=23
FOCAL=2126.
@lru_cache(None)
def film_index():
    rows=json.loads((C/'phases.json').read_text('utf8'))
    return np.array([p['separation']for p in rows[4:]])
def cards():
    p=C/'inscriptions-4.npz'
    if not p.exists():
        s,c=paper(1920,1080,1.58)
        label(c,'23',448.,531.,633.,'DM638',-.009)
        label(c,'minutes',1253.,644.,835.,'Italic',-.017)
        one=rgba(s)[:,:,3].copy()
        s,c=paper(1920,1080,1.58)
        label(c,'in',275.,746.,182.,'Italic',-.019)
        label(c,'14',698.,501.,583.,'Roman',.012)
        label(c,'seconds.',1387.,759.,699.,'DM555',-.038)
        two=rgba(s)[:,:,3].copy()
        np.savez(p,one=np.stack([one,sdf(one)],-1),two=np.stack([two,sdf(two)],-1))
    return np.load(p)
def basis(x,y,z):
    a=cos(x);b=sin(x);d=cos(y);e=sin(y);f=cos(z);h=sin(z)
    # First two columns of Rz Ry Rx
    return (f*d,h*d,-e),(f*e*b-h*a,h*e*b+f*a,d*b)
def data(t,leg=0):
    late=t>30.
    k=t-35.467+16. if late else t
    reverse=-1. if late else 1.
    probe=Screen(min(t,35.9))
    target=REWIND if late else FORWARD
    mark=project(probe,target)-np.array([960.,540.])
    zoom=probe.camera[2]
    phase=np.interp(hypot(*probe.body[:2]),film_index(),np.arange(4,32))
    poses=[];right=[];down=[]
    for i in range(N):
        r=i/(N-1)
        if leg==0:
            a=g.ramp(k,16.235,16.702)
            b=g.ramp(k,16.382,17.257)
            c=g.step(k,16.798,17.199)
            s=g.ramp(k,16.228,16.59)
            reveal=g.ramp(k,16.181+.344*r,16.535+.486*r)
            arc=sin((r-.58)*pi*.781)
            theta=.846*k+3.74*r
            separation=g.mix(655.,1796.,b)
            x=g.mix(mark[0],344.+441.*b,a)-separation*r
            y=g.mix(mark[1],93.-47.*b,a)+(-473.*r+247.*r*r)*b+113.*sin(pi*(1.71*r-.26))*b
            x+=c*c*(447.+535.*r)
            y+=c*c*(146.+99.*r)
            x*=reverse
            height=(1.-s)*zoom*52.25+s*(1154.+332.*b)
            height*=(1.-.51*r)*(1.+.193*exp(-i*.26)*b+.32*c*c)
            depth=g.mix(2097.,1243.-398.*b,s)+i*63.3
            rx=.096*s-.094*b+.117*r
            ry=-.91*s+.113*b+.27*r*b+.023*r
            rz=-.181*s+.37*b-.29*r
            ry*=reverse;rz*=reverse
            flash=(1. if i==0 else reveal)
        else:
            layer=1 if t<19.52 else 2
            begin=17.204 if layer==1 else 19.52
            a=g.step(t,begin,begin+1.97)
            peak=g.arrival(t,begin,begin+.687,2.52)
            out=g.ease(t,begin+1.39,begin+2.35,1.83)
            delta=1.-peak
            if layer==1:
                x=(-638.*delta+755.*out)*(1.-1.61*r)+r*79.+29.-72.*a
                y=(143.*delta-119.*out)*(1.-1.48*r)+r*27.-34.+61.*a
                height=1069.+290.*delta+367.*out-84.*r+47.*a
                rx=.089-.834*delta+.627*out-.058*r
                ry=.048-.486*delta-.881*out-.061*r
                rz=.131*delta-.216*out+.027-.059*a
            else:
                x=(-135.+837.*r)*delta-r*67.+54.-72.*a
                y=(-469.*delta+42.*out)*(1.-1.21*r)-r*37.+27.-66.*a
                height=1004.+461.*delta+1142.*out-146.*r+95.*a
                rx=.136+1.052*delta-.193*out-.167*r
                ry=.157-.149*delta-.288*out-.082*r-.206*a
                rz=-.205*delta+.491*out-.067+.097*a
            if layer==2 and t>21.015:
                # The diagonal of the 4 becomes the spine of the pinhole foil.
                bridge=g.ramp(t,21.015,21.812)
                h=(1.-bridge)*height+bridge*(13804.+(t-21.81)*3248.)
                ry+=bridge*.89;rx-=.16*bridge;rz-=.866*bridge
                one,two=basis(rx,ry,rz)
                target=[((766.-960.)*a+(442.-540.)*b)*(h/1080.) for a,b in zip(one,two)]
                x=g.mix(x,-target[0],1.-(1.-bridge)**2.1)
                y=g.mix(y,-target[1],1.-(1.-bridge)**2.1)
                height=h
            depth=1621.+i*62.4-284.*a
            flash=1.
        ax,ay=basis(rx,ry,rz)
        unit=height*depth/FOCAL
        poses.extend((x*depth/FOCAL,y*depth/FOCAL,depth,unit))
        right.extend((*ax,flash))
        down.extend((*ay,float(phase)))
    return dict(models=poses,axisX=right,axisY=down,phase=float(phase),leg=leg,reversal=reverse)
def animated(t,leg):
    d=data(t,leg)
    if 16.918<t<17.38:
        e=data(t,1)
        phase=g.ramp(t,16.918,17.38)
        for key in ('models','axisX','axisY'):
            d[key]=g.mix(np.array(d[key]),np.array(e[key]),phase)
        for i in range(23):
            j=slice(i*4,i*4+3)
            x=d['axisX'][j]
            y=d['axisY'][j]
            x/=np.linalg.norm(x)
            y-=x*np.dot(y,x)
            y/=np.linalg.norm(y)
    return d

