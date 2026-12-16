"""Measure real contour margins as the nine values land under A, B and C."""
from typecase import *
import json
import threads as loom
import lettering as letters
import sheet as grid
import time

# Only the painted field bounds matter for this check. The four moving
# edges inside each field are intentionally left free to pass the letters.
def examine(sample,conservative=False):
    data={}
    envelope=np.asarray([[-.5,-.5],[-.5,.5],[.5,-.5],[.5,.5]])
    for t in sample:
        tx,ty,z=grid.pose(float(t))
        for k in range(3):
            for i in range(-1,3):
                text,source,family,src,dst,slant,start,end,bg,fg,key=loom.field(i,k,tx,ty,z)
                delay=.052*k+.048*(i+1)
                u=ee(30.171+delay,30.982+delay,t)
                advance=ee(30.292+delay,30.986+delay,t)
                box=[mix(a,b,u) for a,b in zip(start,end)]
                x,y,r,b=box
                pos=[mix(a,b,advance) for a,b in zip(src,dst)]
                pos[1]=mix((y+b)*.5,pos[1],.817)+advance*.183*(dst[1]-.5*(end[1]+end[3]))
                weight=step(30.273+delay,30.987+delay,t)
                if conservative:
                    q=envelope
                else:
                    p,v,_=letters.match(text,source,family)
                    q=p+v*weight
                px,py,w,h=pos
                ypts=h*q[:,1]
                xpts=q[:,0]*w+px+slant*(1.-weight)*ypts
                ypts+=py
                margins=[xpts.min()-x,ypts.min()-y,r-xpts.max(),b-ypts.max()]
                if text not in data:
                    data[text]=[dict(margin=1.e6) for _ in range(4)]
                for j,margin in enumerate(margins):
                    if margin<data[text][j]['margin']:
                        data[text][j]=dict(seconds=round(float(t),5),margin=round(float(margin),4))
    return data

def proof(name='registration',fps=240,conservative=False):
    sample=np.arange(30.17,31.281,1./fps)
    source=examine(sample,conservative)
    measurements={t:min(v,key=lambda x:x['margin']) for t,v in source.items()}
    for key,item in measurements.items():
        print(key,item)
    save=dict(samples=len(sample),frequency=fps,conservative=conservative,order=['left','top','right','bottom'],fields=source)
    (D/'cache'/f'{name}-clearance.json').write_text(json.dumps(save,indent=2),'utf8')
    return measurements
if __name__=='__main__':
    start=time.monotonic()
    if '--envelope' in sys.argv:proof('envelope',120,True)
    else:proof()
    print(round(time.monotonic()-start,3),'seconds')
