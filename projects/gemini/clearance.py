"""Measure cross-section clearances on the moving fields during each swap.
The two strips span the full width and roll at each independent abscissa.
All distances use nominal artwork units at 100% scale.
"""
from instrument import *
from timing import LIFT
from weave import lens

def cubic(x):
    x=np.clip(x,0.,1.);return x*x*(3.-2.*x)
def sample(x,t,tension):
    u=x/1920.+.5
    k=.635*u+.235*cubic((u-.204)/.146)+.13*cubic((u-.65)/.151)
    span=lens(0)(np.clip(t,-.6,4.))[...,8]*304.
    s=k+t*0.
    z=[np.zeros_like(s) for i in range(3)]
    y=[z[i]+(0.,1.,-1.)[i]*span for i in range(3)]
    roll=[np.zeros_like(s) for i in range(3)];size=[np.ones_like(s) for i in range(3)]
    for i,origin in enumerate(LIFT):
        q=(t-origin-.531*np.clip(k,-.21,1.229))/.441
        g=np.clip(q,0.,1.);p=g**3*(g*(6.*g-15.)+10.)
        wave=np.sin(np.pi*p);carrier=np.sin(np.pi*g)
        trail=np.maximum(.0,q-.9)
        reg=1.+tension*np.exp(-5.73*trail)*np.sin(14.64*trail)*cubic((q-.76)/.24)
        for act,d in ((i,1.),(2,-1.)):
            y[act]-=span*d*p*reg
            z[act]+=d*(187.*wave+81.*carrier)
            roll[act]+=d*(-.527*wave+.161*np.sin(2.*np.pi*p));size[act]-=.117*carrier
    return [(yy+zz*1j,137.*ss*np.exp(1j*rr)) for yy,zz,rr,ss in zip(y,z,roll,size)]
def shortest(first,second):
    # Complex plane representations of the endpoints in y,z.
    # A finite intersection is distance zero, otherwise each minimum lies
    # at an endpoint on one strip projected against the other strip.
    p,x=first;q,y=second
    det=(x*y.conjugate()).imag
    valid=(np.abs(det)>1.e-7)
    d=np.where(valid,det,1.)
    a=((q-p)*y.conjugate()).imag/d;b=((q-p)*x.conjugate()).imag/d
    overlap=valid&(np.abs(a)<=1.)&(np.abs(b)<=1.)
    def distance(off,axis):
        return np.abs(off-axis*np.clip((off/axis).real,-1.,1.))
    return np.where(overlap,0.,np.minimum.reduce([distance(p+x-q,y),distance(p-x-q,y),
                                                  distance(q+y-p,x),distance(q-y-p,x)]))
def measure(tension):
    x=np.linspace(-1480.,1480.,681)[None,:]
    worst={}
    for times in np.array_split(np.linspace(.39,3.39,721),8):
        pts=sample(x,times[:,None],tension)
        for i,j in [(0,2),(1,2),(0,1)]:
            gap=shortest(pts[i],pts[j])
            r,c=np.unravel_index(gap.argmin(),gap.shape)
            now=(float(gap[r,c]),float(times[r]),float(x[0,c]))
            k=(ROWS[i][1],ROWS[j][1]);worst[k]=min(worst.get(k,now),now)
    return {f'{i} · {j}':[round(q,4) for q in values] for (i,j),values in worst.items()}
if __name__=='__main__':
    import json
    result={str(k):measure(k) for k in (.14,.099,.049)}
    print(json.dumps(result,ensure_ascii=False))
    (D/'cache'/'crossings.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')

