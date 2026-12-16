"""Read the actual three openings in the LOOP FOX print."""
from acts import *
import json
def measure_print(n=2.):
    page,c=sheet(1920.,432.,n)
    c.translate(.0,-324.)
    masthead(c,2)
    ink=alpha(page)[:,:,0]
    count,index,boxes,means=cv.connectedComponentsWithStats((ink<128).astype('u1'),8)
    data=[]
    for i,(l,t,w,h,area) in enumerate(boxes):
        cx,cy=means[i]/n-(960.,216.)
        if i==0 or w>210*n or h<82*n:continue
        contour=[]
        for y in range(t,t+h):
            x=np.where(index[y]==i)[0]
            if not len(x):continue
            u=(y+.5)/n-216.
            contour.append((u,(x.min()+.0)/n-960.+.076*u,(x.max()+1.)/n-960.+.076*u))
        p=np.asarray(contour)
        x0=np.median(.5*(p[:,1]+p[:,2]));y0=.5*(p[:,0].min()+p[:,0].max())
        y=abs(p[:,0]-y0)
        r=.5*(p[:,2]-p[:,1])
        rx=np.quantile(r,.93);ry=h*.5/n
        trial=[]
        for cap in np.arange(10.,ry,.25):
            for m in np.arange(1.7,4.2,.1):
                u=np.maximum(.0,1.-(ry-y)/cap)
                expected=rx*np.maximum(.0,1.-u**m)**(1./m)
                cost=np.sqrt(np.mean((expected-r)**2))
                trial.append((cost,cap,m))
        rms,cap,exponent=min(trial)
        d=dict(center=[x0,y0],radius=[rx,ry],cap=cap,exponent=exponent,rms=rms,recenter=np.max(abs(.5*(p[:,1]+p[:,2])-x0)))
        print(i, {k:np.round(v,3).tolist() for k,v in d.items()},flush=True)
        data.append(d)
    img=np.stack((ink,ink,ink),axis=-1)
    Image.fromarray(img).resize((960,216),Image.Resampling.LANCZOS).save(D/'cache'/'counter.png')
    (D/'cache'/'counter.json').write_text(json.dumps(data,indent=2),'utf8')
    return data
if __name__=='__main__':measure_print()

